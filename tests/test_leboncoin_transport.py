"""Public HTML search contract, scope, pagination and interruption regressions."""
from __future__ import annotations

import copy
import json
import time
from urllib.parse import parse_qs, urlsplit

import pytest

from app.annonces import collectors as c
from app.annonces import leboncoin as lbc
from app.annonces import service as s
from app.annonces.tracking import read_json, write_json


def advert(ident, **changes):
    return {
        "list_id": ident, "category_id": "2", "status": "active", "ad_type": "offer",
        "subject": "Opel GT 1900", "body": "", "url": f"https://www.leboncoin.fr/ad/voitures/{ident}",
        "price": [17500], "attributes": [{"key": "regdate", "value": "1969"}],
        "owner": {"type": "private"}, "location": {"country_id": "FR", "city": "Limours", "department_id": "91", "zipcode": "91470"},
        "first_publication_date": "2026-10-24 10:00:00", "images": {"urls": ["https://img.leboncoin.fr/fixture.jpg"]}, **changes,
    }


def payload(ads, *, total=None, limit=35, **changes):
    return {"props": {"pageProps": {
        "search": {"limit": limit, "filters": {
            "enums": {"ad_type": ["offer"], "u_car_brand": ["OPEL"], "u_car_model": ["OPEL_GT"]},
            "category": {"id": "2"}, "keywords": {"text": " OR ".join(c.LBC_MODEL_TERMS)},
            "ranges": {"regdate": {"min": 1968, "max": 1976}},
        }},
        "searchData": {"ads": ads, "total": len(ads) if total is None else total, "max_pages": 1,
                       "total_private": 500, "total_pro": 500, **changes},
    }}}


def html(data, extra=""):
    return '<script id="__NEXT_DATA__" type="application/json">' + json.dumps(data) + '</script>' + extra


class Pages:
    def __init__(self, *answers):
        self.answers, self.urls = iter(answers), []
        self.deadline = time.monotonic() + 180

    def get(self, url):
        self.urls.append(url)
        answer = next(self.answers)
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture(autouse=True)
def no_wait(monkeypatch):
    monkeypatch.setattr(lbc.time, "sleep", lambda seconds: None)


def test_one_search_includes_both_sellers_and_ignores_unrelated_counters():
    client = Pages(html(payload([advert(1), advert(2, owner={"type": "pro"}, subject="Opel GT/J")])) )
    rows = c.collect_leboncoin(client)
    assert [row["seller_type"] for row in rows] == ["particulier", "professionnel"]
    assert [row["model"] for row in rows] == ["1900", "GT/J"]
    assert rows[0]["price"] == 17500 and rows[0]["postal_code"] == "91470"
    assert rows[0]["image_url"].startswith("https://img.leboncoin.fr/")
    query = parse_qs(urlsplit(client.urls[0]).query)
    assert query == {"category": ["2"], "text": [" OR ".join(c.LBC_MODEL_TERMS)], "u_car_brand": ["OPEL"],
                     "u_car_model": ["OPEL_GT"], "regdate": ["1968-1976"]}
    assert len(client.urls) == 1


def test_scope_and_missing_seller_or_price_data_are_preserved():
    ads = [advert(1), advert(2, subject="Opel GT 1100"), advert(3, subject="Opel GT/J"),
           advert(4, owner=None, attributes=[]), advert(5, attributes=[{"key": "regdate", "value": "2008"}]),
           advert(6, location={"country_id": "DE"}), advert(7, subject="Pièce détachée Opel GT 1900"),
           advert(8, subject="Opel Manta 1900"), advert(9, status="deleted"), advert(10, category_id="6"),
           advert(11, ad_type="request"), advert(12, price=None, price_cents=1234500, owner={"type": "other"})]
    rows = c.collect_leboncoin(Pages(html(payload(ads))))
    assert [row["id"] for row in rows] == [f"leboncoin:{i}" for i in [1, 2, 3, 4, 12]]
    assert rows[3]["year"] is None and rows[3]["seller_type"] == "inconnu"
    assert rows[-1]["price"] == 12345 and rows[-1]["seller_type"] == "inconnu"


def test_more_than_twenty_pages_keep_the_same_query_and_collect_every_result():
    client = Pages(*(html(payload([advert(i) for i in range(page * 35 + 1, (page + 1) * 35 + 1)], total=735))
                     for page in range(21)))
    rows = c.collect_leboncoin(client)
    assert len(rows) == 735 and len(client.urls) == 21
    initial = parse_qs(urlsplit(client.urls[0]).query)
    for page, url in enumerate(client.urls[1:], 2):
        query = parse_qs(urlsplit(url).query)
        assert query.pop("page") == [str(page)] and query == initial


def test_duplicate_highlights_are_not_counted_as_distinct_adverts():
    client = Pages(html(payload([advert(1), advert(2)], total=4, limit=2)),
                   html(payload([advert(2), advert(3)], total=4, limit=2)))
    assert len(c.collect_leboncoin(client)) == 3 and len(client.urls) == 2


def test_repeated_full_page_is_partial_and_does_not_loop():
    page = html(payload([advert(1), advert(2)], total=3, limit=2))
    client = Pages(page, page)
    with pytest.raises(c.PartialCollection, match="répétée") as caught:
        c.collect_leboncoin(client)
    assert len(caught.value.items) == 2 and caught.value.completed_sellers == set()
    assert not caught.value.restricted and len(client.urls) == 2


def test_short_last_page_then_repeated_highlight_can_finish_despite_stale_total():
    client = Pages(html(payload([advert(1), advert(2)], total=198, limit=2)),
                   html(payload([advert(3)], total=198, limit=2)),
                   html(payload([advert(3)], total=198, limit=2)))
    assert len(c.collect_leboncoin(client)) == 3 and len(client.urls) == 3


def test_empty_page_before_a_known_total_is_reached_is_partial():
    client = Pages(html(payload([advert(1), advert(2)], total=3, limit=2)), html(payload([], total=3)))
    with pytest.raises(c.PartialCollection, match="incomplète"):
        c.collect_leboncoin(client)


def test_explicit_next_link_overrides_a_stale_low_total():
    client = Pages(html(payload([advert(1)], limit=1), '<a rel="next" href="?page=2">2</a>'),
                   html(payload([advert(2)], total=2, limit=1)))
    assert len(c.collect_leboncoin(client)) == 2 and len(client.urls) == 2


@pytest.mark.parametrize("failure", [c.AccessRestricted("HTTP 403"), c.CollectionError("HTTP 503")])
def test_later_refusal_preserves_observations_and_does_not_claim_a_seller_complete(failure):
    client = Pages(html(payload([advert(1)], total=2, limit=1)), failure)
    with pytest.raises(c.PartialCollection) as caught:
        c.collect_leboncoin(client)
    assert len(caught.value.items) == 1 and not caught.value.completed_sellers
    assert caught.value.restricted == isinstance(failure, c.AccessRestricted)
    assert len(client.urls) == 2


def test_page_bound_and_deadline_keep_valid_partial_observations(monkeypatch):
    monkeypatch.setattr(c, "LBC_MAX_PAGES", 1)
    with pytest.raises(c.PartialCollection, match="maximal de pages"):
        c.collect_leboncoin(Pages(html(payload([advert(1)], total=2, limit=1))))
    monkeypatch.setattr(c, "LBC_MAX_PAGES", 200)
    client = Pages(html(payload([advert(1)], total=2, limit=1)))
    client.deadline = time.monotonic() + 1
    with pytest.raises(c.PartialCollection, match="Délai"):
        c.collect_leboncoin(client)


@pytest.mark.parametrize("path,value", [
    (("searchData", "total"), None), (("searchData", "total"), True), (("searchData", "total"), -1),
    (("searchData", "ads"), {}), (("searchData", "ads"), [None]), (("search", "limit"), 0),
    (("search", "filters", "enums", "u_car_brand"), ["OTHER"]),
    (("search", "filters", "enums", "ad_type"), ["request"]),
    (("search", "filters", "ranges", "regdate"), {"min": 2007, "max": 2010}),
    (("search", "filters", "keywords", "text"), "opel"),
])
def test_invalid_or_broadened_search_never_becomes_an_empty_success(path, value):
    data = copy.deepcopy(payload([]))
    target = data["props"]["pageProps"]
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    with pytest.raises(c.CollectionError):
        c.collect_leboncoin(Pages(html(data)))


@pytest.mark.parametrize("body", ["<html>Maintenance</html>", "<script id=__NEXT_DATA__>{invalid</script>", html({})])
def test_unknown_html_is_not_an_empty_success(body):
    with pytest.raises(c.CollectionError):
        c.collect_leboncoin(Pages(body))


def test_captcha_is_reported_as_restricted_and_a_confirmed_empty_search_is_valid():
    with pytest.raises(c.AccessRestricted):
        c.collect_leboncoin(Pages('<iframe src="https://geo.captcha-delivery.com/fixture"></iframe>'))
    assert c.collect_leboncoin(Pages(html(payload([])))) == []


def test_complete_recovery_updates_success_date_and_preserves_numbers_map_and_preferences(tmp_path, monkeypatch):
    monkeypatch.setattr(s, "directory", lambda: tmp_path)
    rows = c.collect_leboncoin(Pages(html(payload([advert(i) for i in range(1, 6)]))))
    for number, row in enumerate(rows, 1):
        row.update(number=number, geo={"lat": 48.6463, "lon": 2.0823, "precision": "commune", "label": "Limours"})
    write_json(tmp_path / "leboncoin.json", {"items": rows, "status": "failed", "last_success_at": None})
    preferences = {"favorites": ["leboncoin:1"], "hidden": ["leboncoin:2"]}
    write_json(tmp_path / "users/test.json", preferences)
    for source in c.SOURCES:
        monkeypatch.setitem(s.COLLECTORS, source.id, c.collect_leboncoin if source.id == "leboncoin" else lambda client: [])
    monkeypatch.setattr(c.PublicClient, "get", lambda self, url: html(payload([advert(i) for i in range(1, 6)])))
    assert s.synchronize() == 0
    saved = read_json(tmp_path / "leboncoin.json")
    assert saved["status"] == "ok" and saved["last_success_at"] and len(saved["items"]) == 5
    assert [row["number"] for row in saved["items"]] == list(range(1, 6))
    assert all(row.get("geo") for row in saved["items"])
    assert read_json(tmp_path / "users/test.json") == preferences
