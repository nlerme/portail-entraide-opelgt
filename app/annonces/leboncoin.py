"""Leboncoin public search pages, fetched by the shared Scrapling HTTP client."""
from __future__ import annotations

import json
import time
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

from bs4 import BeautifulSoup

from app.annonces import collectors as c


def search_page(html: str) -> tuple[BeautifulSoup, dict, dict]:
    soup = BeautifulSoup(html, "html.parser")
    script = soup.select_one("script#__NEXT_DATA__")
    if script is None:
        if any(marker in html.lower() for marker in ("captcha-delivery.com", "datadome", "cf-chl-")):
            raise c.AccessRestricted("Leboncoin présente un contrôle d'accès au client HTTP Scrapling.")
        raise c.CollectionError("Structure de la recherche Leboncoin non reconnue.")
    try:
        props = json.loads(script.get_text())["props"]["pageProps"]
        search, data = props["search"], props["searchData"]
        expected = {
            "enums": {"ad_type": ["offer"], "u_car_brand": ["OPEL"], "u_car_model": ["OPEL_GT"]},
            "category": {"id": "2"},
            "keywords": {"text": " OR ".join(c.LBC_MODEL_TERMS)},
            "ranges": {"regdate": {"min": 1968, "max": 1976}},
        }
        filters = search["filters"]
        if any(filters.get(key) != value for key, value in expected.items()):
            raise c.CollectionError("Les filtres renvoyés par Leboncoin ne correspondent pas aux Opel GT d'époque recherchées.")
        if not isinstance(data["ads"], list) or type(data["total"]) is not int or data["total"] < 0:
            raise ValueError("Invalid search data")
        if type(search["limit"]) is not int or not 1 <= search["limit"] <= 100:
            raise ValueError("Invalid page size")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise c.CollectionError("Données structurées ou pagination Leboncoin non reconnues.") from exc
    return soup, search, data


def advert(source: c.Source, raw: dict) -> dict | None:
    if not isinstance(raw, dict) or not str(raw.get("list_id", "")).isdigit():
        raise c.CollectionError("Annonce Leboncoin sans identifiant valide.")
    if (str(raw.get("category_id")) != "2" or raw.get("status") not in (None, "active")
            or raw.get("ad_type") not in (None, "offer")):
        return None
    attributes = raw.get("attributes") or []
    location = raw.get("location") or {}
    if not isinstance(attributes, list) or any(not isinstance(a, dict) for a in attributes) or not isinstance(location, dict):
        raise c.CollectionError("Caractéristiques d'une annonce Leboncoin non reconnues.")
    values = {}
    for attribute in attributes:
        alternatives = attribute.get("values")
        values[attribute.get("key")] = attribute.get("value") or (
            alternatives[0] if isinstance(alternatives, list) and alternatives else None
        )
    owner = raw.get("owner")
    images = raw.get("images")
    photos = (images.get("urls") or images.get("urls_large") or []) if isinstance(images, dict) else []
    if not isinstance(photos, list):
        photos = []
    price = raw.get("price")
    if isinstance(price, list):
        price = price[0] if price else None
    if price is None and type(raw.get("price_cents")) in (int, float):
        price = raw["price_cents"] / 100
    return c.listing(
        source, ident=raw["list_id"], title=raw.get("subject"), description=raw.get("body"),
        year=values.get("regdate"), engine=values.get("cubic_capacity"),
        country=location.get("country_id") or ("FR" if location.get("department_id") or location.get("zipcode") else ""),
        town=location.get("city_label") or location.get("city"), region=location.get("department_id"),
        postal=location.get("zipcode"), seller_type=owner.get("type") if isinstance(owner, dict) else "",
        published_at=raw.get("first_publication_date"), image=photos[0] if photos else "",
        url=raw.get("url"), price=price,
    )


def collect(client: c.PublicClient) -> list[dict]:
    source = next(source for source in c.SOURCES if source.id == "leboncoin")
    interval = c.lbc_request_interval()
    result, seen = {}, set()
    received, expected = 0, 0
    last_page_short = False
    parsed = urlsplit(source.url)
    params = parse_qs(parsed.query)
    try:
        for page in range(1, c.LBC_MAX_PAGES + 1):
            if page > 1:
                if client.deadline - time.monotonic() < interval + 1:
                    raise c.CollectionError("Délai maximal Leboncoin atteint ; données précédentes conservées.")
                time.sleep(interval)
                params["page"] = [str(page)]
            url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(params, doseq=True), ""))
            soup, search, data = search_page(client.get(url))
            ads = data["ads"]
            expected = max(expected, data["total"])
            if not ads:
                if (received == 0 and expected == 0) or (received and (received >= expected or last_page_short)):
                    return list(result.values())
                raise c.CollectionError("Pagination Leboncoin incomplète ; données précédentes conservées.")
            previous = len(seen)
            for raw in ads:
                item = advert(source, raw)
                seen.add(str(raw["list_id"]))
                if item:
                    result[item["id"]] = item
            if page > 1 and len(seen) == previous:
                if last_page_short:
                    return list(result.values())
                raise c.CollectionError("Pagination Leboncoin répétée sans nouvelle annonce ; données précédentes conservées.")
            received += len(ads)
            last_page_short = page > 1 and len(ads) < search["limit"]
            # Use the actual result count, never the unrelated seller counters.
            # An explicit next link takes precedence over a stale low total.
            if received >= expected and c.next_result_link(soup, source, page) is None:
                return list(result.values())
        raise c.CollectionError("Nombre maximal de pages Leboncoin atteint ; données précédentes conservées.")
    except c.CollectionError as exc:
        if result:
            raise c.PartialCollection(str(exc), list(result.values()), set(), restricted=isinstance(exc, c.AccessRestricted)) from exc
        raise
