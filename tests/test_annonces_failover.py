"""Access compatibility without unbounded retries, session mixing or cache loss."""
from __future__ import annotations

import json
import time
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest

from app.annonces import collectors as c
from app.annonces import service as s
from app.annonces.tracking import read_json, write_json


def answer(code=200, body=b"page", headers=None):
    return SimpleNamespace(status=code, body=body, headers=headers or {}, encoding="utf-8")


@pytest.fixture
def network(monkeypatch):
    state = SimpleNamespace(sessions=[], calls=[], handler=lambda profile, url, method: answer())

    class Session:
        def __init__(self, options):
            self.options, self.cookies, self.closed = options, {}, 0
            state.sessions.append(self)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.closed += 1

        def get(self, url, **options):
            return self.send(url, "GET")

        def post(self, url, **options):
            return self.send(url, "POST")

        def send(self, url, method):
            profile = self.options["impersonate"]
            state.calls.append((profile, url, method))
            return state.handler(profile, url, method)

    monkeypatch.setattr(c, "FetcherSession", lambda **options: Session(options))
    monkeypatch.setattr(c.time, "sleep", lambda seconds: None)
    return state


def test_failed_profile_is_replaced_once_and_the_working_session_is_kept(network):
    source = c.SOURCES[1]
    network.handler = lambda profile, url, method: answer(403 if profile == "chrome" else 200)
    client = c.PublicClient(source)
    try:
        assert client._get(source.url) == "page"
        network.sessions[1].cookies["currency"] = "EUR"
        assert client._get(source.url + "&page=2") == "page"
        assert [p for p, _, _ in network.calls] == ["chrome", "firefox147", "firefox147"]
        assert len(network.sessions) == 2 and not network.sessions[0].cookies
        assert network.sessions[1].cookies == {"currency": "EUR"}
        assert client.diagnostics()["fallbacks"] == 1
        for session in network.sessions:
            assert session.options["verify"] is True and session.options["stealthy_headers"] is False
            assert "User-Agent" not in session.options["headers"] and "Referer" not in session.options["headers"]
    finally:
        client.close()
        client.close()
    assert all(session.closed == 1 for session in network.sessions)


def test_persistent_get_refusal_is_limited_and_diagnostics_exclude_query_secrets(network):
    client = c.PublicClient(c.SOURCES[0])
    network.handler = lambda *args: answer(403)
    try:
        with pytest.raises(c.AccessRestricted, match="HTTP 403") as exc:
            client._get(client.source.url + "?private=do-not-persist")
        assert [profile for profile, _, _ in network.calls] == list(c.HTTP_PROFILES)
        assert client.requests == 3 and client.diagnostics()["last_response"]["status"] == 403
        assert "do-not-persist" not in json.dumps(client.diagnostics()) + str(exc.value)
    finally:
        client.close()


@pytest.mark.parametrize("method,status", [("GET", 401), ("GET", 429), ("POST", 401), ("POST", 403), ("POST", 429)])
def test_authentication_rate_limits_and_json_posts_do_not_trigger_fallback(network, method, status):
    client = c.PublicClient(c.SOURCES[-1])
    network.handler = lambda *args: answer(status)
    try:
        with pytest.raises(c.AccessRestricted, match=str(status)):
            client._get(client.source.url, payload={} if method == "POST" else None)
        assert len(network.calls) == len(network.sessions) == 1
    finally:
        client.close()


def test_refusal_on_a_product_page_recovers_without_changing_later_pagination(network):
    client = c.PublicClient(c.SOURCES[4])
    product = "https://www.carandclassic.com/fr/voiture/C123"
    network.handler = lambda profile, url, method: answer(403 if url == product and profile == "chrome" else 200)
    try:
        assert client._get(client.source.url) == "page"
        assert client._get(product) == "page"
        assert client._get(client.source.url + "?page=2") == "page"
        assert [p for p, _, _ in network.calls] == ["chrome", "chrome", "firefox147", "firefox147"]
        assert network.calls[-1][1].endswith("?page=2")
    finally:
        client.close()


def test_leboncoin_fallback_also_observes_the_configured_request_interval(network, monkeypatch):
    clock = [100.0]
    requested_at = []
    monkeypatch.setattr(c.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(c.time, "sleep", lambda seconds: clock.__setitem__(0, clock[0] + seconds))
    monkeypatch.setattr(c, "lbc_request_interval", lambda: 2.0)
    def request(profile, url, method):
        requested_at.append(clock[0])
        return answer(403 if profile == "chrome" else 200)
    network.handler = request
    client = c.PublicClient(c.SOURCES[1])
    try:
        client._get(client.source.url)
        client._get(client.source.url + "&page=2")
        assert requested_at == [100.0, 102.0, 104.0]
    finally:
        client.close()


@pytest.mark.parametrize("preferred,expected", [("firefox147", "firefox147"), ("safari260_ios", "safari260_ios"),
                                                ("unknown", "chrome"), (None, "chrome")])
def test_only_a_supported_preferred_profile_is_used(network, preferred, expected):
    client = c.PublicClient(c.SOURCES[0], preferred_profile=preferred)
    try:
        client._get(client.source.url)
        assert [p for p, _, _ in network.calls] == [expected]
    finally:
        client.close()


def test_robots_disallow_still_stops_the_source_after_a_profile_recovery(network):
    client = c.PublicClient(c.SOURCES[1])
    network.handler = lambda profile, url, method: answer(403) if profile == "chrome" else answer(body=b"User-agent: *\nDisallow: /")
    try:
        with pytest.raises(c.AccessRestricted, match="robots.txt"):
            client.get(client.source.url)
        assert len(network.calls) == 2 and all(url.endswith('/robots.txt') for _, url, _ in network.calls)
    finally:
        client.close()


def test_fallback_does_not_extend_the_request_or_time_budget(network):
    client = c.PublicClient(c.SOURCES[0])
    client.requests = 99
    network.handler = lambda *args: answer(403)
    try:
        with pytest.raises(c.CollectionError, match="maximal"):
            client._get(client.source.url)
        assert client.requests == 100 and len(network.calls) == 1
        client.deadline = time.monotonic() - 1
        with pytest.raises(c.CollectionError):
            client._get(client.source.url)
        assert len(network.calls) == 1
    finally:
        client.close()


def test_public_api_child_shares_time_and_request_limits_and_closes(network):
    client = c.PublicClient(c.SOURCES[-2], deadline=3)
    client.requests = 99
    remote_source = c.Source("plethorecars", "Pléthore Cars", "https://api.example.test/search", "api.example.test")
    try:
        with client.for_source(remote_source) as child:
            assert child.deadline == client.deadline
            child._get(remote_source.url, payload={})
            assert client.requests == child.requests == 100
        assert network.sessions[-1].closed == 1
        assert client.diagnostics()["last_response"]["host"] == "api.example.test"
        with pytest.raises(c.CollectionError):
            client._get(client.source.url)
        assert len(network.calls) == 1
    finally:
        client.close()


def test_fallback_never_follows_a_redirect_outside_the_source(network):
    client = c.PublicClient(c.SOURCES[0])
    network.handler = lambda profile, url, method: answer(403) if profile == "chrome" else answer(302, headers={"Location": "https://127.0.0.1/private"})
    try:
        with pytest.raises(c.CollectionError, match="hors de la source"):
            client._get(client.source.url)
        assert len(network.calls) == 2
        assert all(urlsplit(url).hostname == client.source.host for _, url, _ in network.calls)
    finally:
        client.close()


@pytest.mark.parametrize("headers,body,expected", [
    ({"cf-mitigated": "challenge", "set-cookie": "private-clearance"}, b"challenge", "cloudflare-challenge"),
    ({"x-datadome": "private-token"}, b"denied", "datadome-response"),
    ({}, b'<iframe src="https://geo.captcha-delivery.com/captcha/?secret=private-token"></iframe>', "datadome-response"),
    ({"server": "cloudflare"}, b"application refused this request", "unspecified-refusal"),
])
def test_refusal_diagnostics_identify_only_observed_evidence_and_exclude_tokens(network, headers, body, expected):
    client = c.PublicClient(c.SOURCES[0])
    network.handler = lambda *args: answer(403, body=body, headers=headers)
    try:
        with pytest.raises(c.AccessRestricted):
            client._get(client.source.url)
        diagnostic = client.diagnostics()
        assert diagnostic["last_response"]["restriction"] == expected
        assert "private-token" not in json.dumps(diagnostic) and "private-clearance" not in json.dumps(diagnostic)
    finally:
        client.close()


def test_retry_after_on_a_403_stops_without_a_profile_retry(network):
    client = c.PublicClient(c.SOURCES[0])
    network.handler = lambda *args: answer(403, headers={"Retry-After": "600"})
    try:
        with pytest.raises(c.AccessRestricted):
            client._get(client.source.url)
        assert len(network.calls) == 1 and client.diagnostics()["fallbacks"] == 0
        assert client.diagnostics()["last_response"]["retry_after_present"] is True
    finally:
        client.close()


def test_successful_profile_survives_updates_and_a_failure_preserves_the_cache(network, monkeypatch, tmp_path):
    source = c.SOURCES[0]
    monkeypatch.setattr(s, "SOURCES", [source])
    monkeypatch.setattr(s, "directory", lambda: tmp_path)
    monkeypatch.setitem(s.COLLECTORS, source.id, lambda client: (client.get(source.url), [])[1])
    write_json(tmp_path / f'{source.id}.json', {"items": [], "last_successful_profile": "firefox147"})
    network.handler = lambda profile, url, method: answer(body=b"User-agent: *\nAllow: /") if url.endswith('/robots.txt') else answer()
    assert s.synchronize() == 0
    previous = read_json(tmp_path / f'{source.id}.json')
    assert previous["last_successful_profile"] == "firefox147"
    assert previous["transport"]["profile"] == "firefox147"
    assert all(p == "firefox147" for p, _, _ in network.calls)
    network.handler = lambda *args: answer(403)
    assert s.synchronize() == 1
    failed = read_json(tmp_path / f'{source.id}.json')
    assert failed["status"] == "restricted" and failed["items"] == previous["items"]
    assert failed["last_success_at"] == previous["last_success_at"]
    assert failed["last_successful_profile"] == "firefox147"
    assert failed["transport"]["requests"] == 3
    assert s.snapshot()["sources"][0]["transport"] == failed["transport"]
