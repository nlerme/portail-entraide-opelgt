"""Shared HTTP transport: raw JSON, bounded transfers and safe failures."""
from __future__ import annotations

import time
from types import SimpleNamespace

import pytest
from curl_cffi import CurlError

from app.annonces import collectors as c


@pytest.fixture
def transport(monkeypatch):
    class Session:
        def __init__(self):
            self.answers, self.calls, self.options, self.closed = [], [], {}, 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.closed += 1

        def send(self, url, **options):
            self.calls.append((url, options))
            answer = self.answers.pop(0)
            if isinstance(answer, Exception):
                raise answer
            if callable(answer):
                return answer(options)
            return answer

        get = send
        post = send

    session = Session()

    def factory(**options):
        session.options = options
        return session

    monkeypatch.setattr(c, "FetcherSession", factory)
    monkeypatch.setattr(c.time, "sleep", lambda seconds: None)
    return session


def response(status=200, body=b"page", headers=None, encoding="utf-8"):
    return SimpleNamespace(status=status, body=body, headers=headers or {}, encoding=encoding)


@pytest.mark.parametrize("source", c.SOURCES, ids=lambda source: source.id)
def test_every_source_uses_the_same_http_transport_and_closes_its_session(transport, source):
    client = c.PublicClient(source)
    transport.answers = [response(body=b"User-agent: *\nAllow: /"), response()]
    try:
        assert client.get(source.url) == "page" and len(transport.calls) == 2
        assert transport.options["verify"] is True
        assert transport.options["follow_redirects"] is False and transport.options["retries"] == 1
        assert transport.options["stealthy_headers"] is False
        assert transport.options["impersonate"] == "chrome"
        assert "Referer" not in transport.options["headers"]
    finally:
        client.close()
        client.close()
    assert transport.closed == 1


@pytest.mark.parametrize("status", [401, 403, 429])
@pytest.mark.parametrize("structured", [False, True])
def test_refusals_have_a_bounded_get_fallback_and_never_repeat_posts(transport, status, structured):
    client = c.PublicClient(c.SOURCES[0])
    attempts = len(c.HTTP_PROFILES) if status == 403 and not structured else 1
    transport.answers = [response(status)] * attempts
    try:
        with pytest.raises(c.AccessRestricted, match=str(status)):
            client._get(client.source.url, payload={"search": "Opel"} if structured else None)
        assert len(transport.calls) == attempts and all(call[1]["retries"] == 1 for call in transport.calls)
    finally:
        client.close()


@pytest.mark.parametrize("url", ["http://www.lesanciennes.com/x", "https://evil.test/x",
                                     "https://www.lesanciennes.com.evil.test/x", "https://user:pass@www.lesanciennes.com/x",
                                     "https://www.lesanciennes.com:8080/x", "https://127.0.0.1/x"])
def test_invalid_destination_is_rejected_before_a_request(transport, url):
    client = c.PublicClient(c.SOURCES[0])
    try:
        with pytest.raises(c.CollectionError):
            client._get(url)
        assert not transport.calls
    finally:
        client.close()


def test_redirect_is_validated_before_the_second_request(transport):
    client = c.PublicClient(c.SOURCES[0])
    transport.answers = [response(302, headers={"Location": "https://other.test/x"})]
    try:
        with pytest.raises(c.CollectionError, match="hors de la source"):
            client._get(client.source.url)
        assert len(transport.calls) == 1
        transport.answers = [response(302, headers={"location": "/resultats"}), response(body="été".encode())]
        assert client._get(client.source.url) == "été"
        assert transport.calls[-1][0] == "https://www.lesanciennes.com/resultats"
    finally:
        client.close()


def test_structured_search_is_never_reposted_after_a_redirect(transport):
    client = c.PublicClient(c.SOURCES[0])
    transport.answers = [response(307, headers={"Location": "/other"})]
    try:
        with pytest.raises(c.CollectionError, match="structurée"):
            client._get(client.source.url, payload={"page": 1})
        assert len(transport.calls) == 1
    finally:
        client.close()


def test_streamed_json_uses_original_bytes_with_private_context_kept_out_of_html(transport):
    client = c.PublicClient(c.SOURCES[-1])

    def streamed(options):
        assert options["json"] == {"search": "Opel", "page": 1}
        assert options["headers"] == {"X-CSRF-Token": "fixture-only"}
        for chunk in [b'{"message":"', 'été'.encode(), b'","ads":[]}']:
            assert options["content_callback"](chunk) == len(chunk)
        # Scrapling receives an empty body when a content callback is supplied.
        return response(body=b"")

    transport.answers = [response(404), streamed]
    try:
        assert client.post_json(client.source.url, {"search": "Opel", "page": 1}, headers={"X-CSRF-Token": "fixture-only"}) == {"message": "été", "ads": []}
        assert len(transport.calls) == 2
    finally:
        client.close()


@pytest.mark.parametrize("body", [b"<html>Maintenance</html>", b"[]", b"null", b'{"ads":'])
def test_invalid_json_does_not_become_a_successful_empty_search(transport, body):
    client = c.PublicClient(c.SOURCES[-1])
    transport.answers = [response(404), response(body=body)]
    try:
        with pytest.raises(c.CollectionError, match="structurée"):
            client.post_json(client.source.url, {"page": 1})
    finally:
        client.close()


def test_body_limit_aborts_during_transfer_and_preserves_a_readable_error(transport):
    client = c.PublicClient(c.SOURCES[0])

    def oversized(options):
        assert options["content_callback"](b"a" * (8 * 1024 * 1024)) == 8 * 1024 * 1024
        assert options["content_callback"](b"x") == 0
        raise CurlError("write aborted")

    transport.answers = [oversized]
    try:
        with pytest.raises(c.CollectionError, match="volumineuse"):
            client._get(client.source.url)
        assert len(transport.calls) == 1
    finally:
        client.close()


@pytest.mark.parametrize("exhaustion", ["deadline", "requests"])
def test_exhausted_budget_prevents_a_new_request(transport, exhaustion):
    client = c.PublicClient(c.SOURCES[0])
    if exhaustion == "deadline":
        client.deadline = time.monotonic() - 1
    else:
        client.requests = 100
    try:
        with pytest.raises(c.CollectionError):
            client._get(client.source.url)
        assert not transport.calls
    finally:
        client.close()


def test_network_failure_has_no_automatic_retry(transport):
    client = c.PublicClient(c.SOURCES[0])
    transport.answers = [CurlError("fixture timeout")]
    try:
        with pytest.raises(c.CollectionError, match="Scrapling"):
            client._get(client.source.url)
        assert len(transport.calls) == 1
    finally:
        client.close()


def test_robots_error_other_than_404_does_not_allow_the_results_request(transport):
    client = c.PublicClient(c.SOURCES[0])
    transport.answers = [response(503)]
    try:
        with pytest.raises(c.HTTPCollectionError):
            client.get(client.source.url)
        assert len(transport.calls) == 1
    finally:
        client.close()
