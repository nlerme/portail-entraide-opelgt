from __future__ import annotations

import json
import logging
import math
import re
import time
import unicodedata
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
from curl_cffi import CurlError
from scrapling.fetchers import FetcherSession

from app.common.config import section

LOGGER = logging.getLogger("portail.annonces.http")


@dataclass(frozen=True)
class Source:
    id: str
    name: str
    url: str
    host: str


LBC_MODEL_TERMS = (
    '"Opel GT 1900"', '"Opel GT 1100"', '"Opel GT/J"', '"Opel GT-J"',
    '"Opel GTJ"', '"Opel GT J"', '"Opel GT Junior"',
    '"Opel GT 1.9"', '"Opel GT 1,9"', '"Opel GT 1.1"', '"Opel GT 1,1"',
    '"Opel GT1900"', '"Opel GT1100"',
)
LBC_SEARCH_URL = "https://www.leboncoin.fr/recherche?" + urlencode({
    "category": 2, "text": " OR ".join(LBC_MODEL_TERMS), "u_car_brand": "OPEL",
    "u_car_model": "OPEL_GT", "regdate": "1968-1976",
})

SOURCES = (
    Source("lesanciennes", "lesAnciennes", "https://www.lesanciennes.com/annonces/voiture-collection/opel-gt/", "www.lesanciennes.com"),
    Source("leboncoin", "Leboncoin", LBC_SEARCH_URL, "www.leboncoin.fr"),
    Source("classicnumber", "Classic Number", "https://www.classicnumber.com/opel-gt-collection-m-58-2648.html", "www.classicnumber.com"),
    Source("classictrader", "Classic Trader", "https://www.classic-trader.com/fr/voitures/recherche/opel/gt", "www.classic-trader.com"),
    Source("carandclassic", "Car & Classic", "https://www.carandclassic.com/fr/voitures/opel/gt", "www.carandclassic.com"),
    Source("retrocalage", "Rétrocalage", "https://www.retrocalage.com/annonces?q=Opel", "www.retrocalage.com"),
    Source("paruvendu", "ParuVendu", "https://www.paruvendu.fr/a/voiture-occasion/opel/gt/", "www.paruvendu.fr"),
    Source("autoscout24", "AutoScout24", "https://www.autoscout24.fr/lst/opel/gt?atype=C&cy=F&fregfrom=1968&fregto=1976", "www.autoscout24.fr"),
    Source("carjager", "CarJager", "https://www.carjager.com/acheter/opel.html", "www.carjager.com"),
    Source("plethorecars", "Pléthore Cars", "https://www.plethorecars.fr/voiture-a-vendre", "www.plethorecars.fr"),
    Source("dyler", "Dyler", "https://dyler.com/cars/opel", "dyler.com"),
)
PHOTO_HOSTS = {"assets.lesanciennes.com", "images.lesanciennes.com", "www.lesanciennes.com", "img.leboncoin.fr", "images.leboncoin.fr", "www.classicnumber.com", "classicnumber.com", "cdn.classic-trader.com"}
PHOTO_HOSTS.update({"assets.carandclassic.com", "www.retrocalage.com", "img.paruvendu.fr", "media.paruvendu.fr",
                    "prod.pictures.autoscout24.net", "public.carjager.com", "www.plethorecars.fr", "edge.plethorecars.fr", "assets.dyler.com"})
EXTRA_AD_PATHS = {
    "www.carandclassic.com": r"/(?:fr/)?(?:voiture|car|la)/C\d+",
    "www.retrocalage.com": r"/api/annonces/\d+",
    "www.paruvendu.fr": r"/a/voiture-occasion/opel/gt/\d+[A-Za-z0-9]+",
    "www.autoscout24.fr": r"/offres/[a-zA-Z0-9_-]+",
    "www.carjager.com": r"/acheter/voiture-[a-z-]+/[a-zA-Z0-9+-]+-CJV[A-Z0-9]+\.html",
    "www.plethorecars.fr": r"/voiture-collection/[a-zA-Z0-9-]+\.html",
    "dyler.com": r"/cars/[a-z0-9-]+/[a-z0-9-]+/\d{4}/\d+/[a-z0-9-]+",
}
LBC_MAX_PAGES = 200


class CollectionError(RuntimeError):
    pass


class AccessRestricted(CollectionError):
    pass


class HTTPCollectionError(CollectionError):
    def __init__(self, status: int):
        super().__init__(f"La source retourne une erreur HTTP {status}.")
        self.status = status


class PartialCollection(CollectionError):
    """Validated observations from an interrupted Leboncoin collection."""

    def __init__(self, message: str, items: list[dict], completed_sellers: set[str], *, restricted: bool):
        super().__init__(message)
        self.items = items
        self.completed_sellers = frozenset(completed_sellers)
        self.restricted = restricted


def text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def fold(value: Any) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text(value).lower()) if not unicodedata.combining(c))


def safe_url(value: Any, base: str, *, photo: bool = False) -> str | None:
    url = urljoin(base, text(value))
    try:
        parsed = urlsplit(url)
        allowed = PHOTO_HOSTS if photo else {urlsplit(base).hostname}
        if parsed.scheme != "https" or parsed.hostname not in allowed or parsed.username or parsed.password or parsed.port not in (None, 443):
            return None
    except ValueError:
        return None
    if not photo and parsed.hostname in EXTRA_AD_PATHS:
        if not re.fullmatch(EXTRA_AD_PATHS[parsed.hostname], parsed.path):
            return None
        if parsed.hostname == "www.retrocalage.com" and parsed.query != "expanded=true":
            return None
        return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, parsed.query if parsed.hostname == "www.retrocalage.com" else "", ""))
    if not photo and not (parsed.path.startswith("/annonce/") or parsed.path.startswith("/ad/") or re.match(r"/[a-z_]+/\d+\.htm$", parsed.path) or (parsed.hostname == "www.classicnumber.com" and re.fullmatch(r"/[a-z0-9-]+-collection-a-vendre-\d+\.html", parsed.path)) or (parsed.hostname == "www.classic-trader.com" and re.fullmatch(r"/fr/voitures/annonce/[a-z0-9/-]+/\d+", parsed.path))):
        return None
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, parsed.query if photo else "", ""))


def iso_date(value: Any) -> str | None:
    raw = text(value)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return (parsed.astimezone(ZoneInfo("Europe/Paris")) if parsed.tzinfo else parsed).date().isoformat()
    except ValueError:
        try:
            return datetime.strptime(raw, "%d/%m/%Y").date().isoformat()
        except ValueError:
            return None


def department_code(region_code: Any = "", postal_code: Any = "") -> str | None:
    code = text(region_code).upper()
    if re.fullmatch(r"(?:0[1-9]|1[0-9]|2[1-9AB]|[3-8][0-9]|9[0-5]|97[1-8]|98[46-8])", code):
        return code
    postal = text(postal_code)
    if re.fullmatch(r"\d{5}", postal):
        if postal.startswith("20"):
            return "2A" if int(postal) < 20200 else "2B"
        return department_code(postal[:3] if postal.startswith(("97", "98")) else postal[:2])
    return None


def model_of(title: str, description: str, engine: Any, year: int | None) -> str | None:
    name = re.sub(r"\b(opel\s*gt)(?=1100|1900)", r"\1 ", fold(title))
    if not re.search(r"\bopel\s*gt(?:\b|j\b)", name):
        return None
    if year is not None and year >= 1990:
        return None
    if any(word in name for word in ("roadster", "cabriolet", "miniature", "echelle", "piece detachee")):
        return None
    if re.search(r"\bgt\s*[/ -]?\s*j\b|\bgtj\b|\bjunior\b", name):
        return "GT/J"
    displacement = re.sub(r"[^\d.,]", "", str(engine or ""))
    if re.search(r"\b1100\b|\b1[.,]1\s*(?:l|litre)?\b", name) or displacement in {"1100", "1078", "1.1", "1,1"}:
        return "1100"
    if re.search(r"\b1900\s*s?\b|\b1[.,]9\s*(?:l|litre)?\b", name) or displacement in {"1900", "1897", "1.9", "1,9"}:
        return "1900"
    if year is not None and 1968 <= year <= 1976:
        content = fold(f"{title} {description}")
        if re.search(r"\b1100\b|\b1078\b", content):
            return "1100"
        if re.search(r"\b1900\b|\b1897\b|\b1[.,]9\b", content):
            return "1900"
        return "Modèle non précisé"
    return None


def price_value(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
        return round(number, 2) if math.isfinite(number) and 0 <= number <= 100_000_000 else None
    except (ValueError, TypeError):
        return None


def listing(source: Source, *, ident: Any, title: Any, description: Any = "", year: Any = None,
            engine: Any = None, country: Any = "", town: Any = "", region: Any = "", postal: Any = "",
            seller_type: Any = "", published_at: Any = None, image: Any = "", url: Any = "",
            price: Any = None, currency: Any = "EUR", price_label: Any = "") -> dict | None:
    try:
        numeric_year = int(year)
        if not 1900 <= numeric_year <= 2100:
            numeric_year = None
    except (TypeError, ValueError):
        numeric_year = None
    model = model_of(text(title), text(description), engine, numeric_year)
    if fold(country) not in {"fr", "france", "fra"} or model is None:
        return None
    destination = safe_url(url, source.url)
    if destination is None:
        raise CollectionError("Lien d'annonce inattendu ; récupération refusée.")
    seller = fold(seller_type)
    seller = "professionnel" if seller in {"pro", "professional", "professionnel", "dealer", "business"} else (
        "particulier" if seller in {"private", "particulier", "personal"} else "inconnu"
    )
    return {
        "id": f"{source.id}:{text(ident) or destination}", "source_id": source.id,
        "source_name": source.name, "url": destination, "title": text(title)[:300],
        "seller_type": seller, "model": model, "year": numeric_year,
        "location": text(town)[:150] or "Lieu non précisé", "department": department_code(region, postal),
        "postal_code": text(postal) if re.fullmatch(r"\d{5}", text(postal)) else None,
        "price": price_value(price), "currency": text(currency).upper() if re.fullmatch(r"[A-Za-z]{3}", text(currency)) else "EUR",
        "price_label": text(price_label)[:100] if price_value(price) is None else "",
        "published_at": iso_date(published_at), "image_url": safe_url(image, source.url, photo=True) if image else None,
    }


HTTP_PROFILES = ("chrome", "firefox147", "safari260_ios")


def restriction_hint(response, body: bytes | bytearray) -> str:
    """Classify an access refusal without persisting its tokens or HTML."""
    headers = {str(key).lower(): str(value).lower() for key, value in (getattr(response, "headers", None) or {}).items()}
    if headers.get("cf-mitigated") == "challenge":
        return "cloudflare-challenge"
    sample = bytes(body[:65536] if body else (getattr(response, "body", None) or b"")[:65536]).lower()
    if "x-datadome" in headers or "x-datadomeresponse" in headers or b"captcha-delivery.com" in sample:
        return "datadome-response"
    # A generic 403 alone does not establish an IP ban, a CAPTCHA, or even
    # which component denied the request. Do not invent a cause.
    return "unspecified-refusal"


@dataclass
class _RequestBudget:
    deadline: float
    requests: int = 0
    last_request: float = 0.0
    fallbacks: int = 0
    last_response: dict = field(default_factory=dict)


class PublicClient:
    """Stable HTTP session per source; bounded, isolated fallback on GET 403."""

    def __init__(self, source: Source, *, timeout: float = 20, deadline: float = 180,
                 preferred_profile: str | None = None, _budget: _RequestBudget | None = None):
        self.source = source
        self.timeout = min(30, max(2, timeout))
        self._budget = _budget or _RequestBudget(time.monotonic() + deadline)
        first = preferred_profile if preferred_profile in HTTP_PROFILES else HTTP_PROFILES[0]
        self._profiles = [first, *(profile for profile in HTTP_PROFILES if profile != first)]
        self._profile_index = 0
        self._sessions = ExitStack()
        self.session = self._open_session()
        self.robots: RobotFileParser | None = None

    @property
    def profile(self) -> str:
        return self._profiles[self._profile_index]

    @property
    def deadline(self) -> float:
        return self._budget.deadline

    @deadline.setter
    def deadline(self, value: float):
        self._budget.deadline = value

    @property
    def requests(self) -> int:
        return self._budget.requests

    @requests.setter
    def requests(self, value: int):
        self._budget.requests = value

    @property
    def last_request(self) -> float:
        return self._budget.last_request

    @last_request.setter
    def last_request(self, value: float):
        self._budget.last_request = value

    def _open_session(self):
        # curl-cffi supplies headers consistent with this TLS profile. Do not
        # add BrowserForge's separate header set or its synthetic Google Referer.
        # Each profile owns its connection pool and cookies; never mix them.
        return self._sessions.enter_context(FetcherSession(
            retries=1, follow_redirects=False, verify=True,
            impersonate=self.profile, stealthy_headers=False,
            headers={"Accept-Language": "fr-FR,fr;q=0.9"},
        ))

    def diagnostics(self) -> dict:
        return {
            "engine": "scrapling-http", "profile": self._budget.last_response.get("profile", self.profile),
            "requests": self.requests, "fallbacks": self._budget.fallbacks,
            # Only public host/path/status metadata: no queries, cookies,
            # tokens, response bodies or request headers are persisted.
            "last_response": dict(self._budget.last_response),
        }

    @contextmanager
    def for_source(self, source: Source):
        """Keep the same time/request budget for an explicitly selected API."""
        remote = PublicClient(source, timeout=self.timeout, preferred_profile=self.profile, _budget=self._budget)
        try:
            yield remote
        finally:
            remote.close()

    def close(self):
        self._sessions.close()

    def _get(self, url: str, *, payload: dict | None = None, headers: dict | None = None) -> str:
        redirects = 0
        while True:
            parsed = urlsplit(url)
            if parsed.scheme != "https" or parsed.hostname != self.source.host or parsed.port not in (None, 443) or parsed.username or parsed.password:
                raise CollectionError("Redirection hors de la source refusée.")
            remaining = self.deadline - time.monotonic()
            if remaining < 1 or self.requests >= 100:
                raise CollectionError("Délai ou nombre maximal de requêtes atteint ; données précédentes conservées.")
            interval = lbc_request_interval() if self.source.id == "leboncoin" else 0.5
            delay = max(0, interval - (time.monotonic() - self.last_request))
            if delay:
                time.sleep(delay)
            remaining = self.deadline - time.monotonic()
            if remaining < 1:
                raise CollectionError("Délai de collecte dépassé ; données précédentes conservées.")
            self.requests += 1
            self.last_request = time.monotonic()
            self._budget.last_response = {
                "host": parsed.hostname, "path": parsed.path[:300],
                "method": "GET" if payload is None else "POST", "status": None, "profile": self.profile,
            }
            send = self.session.get if payload is None else self.session.post
            options = {"json": payload} if payload is not None else {}
            if headers:
                options["headers"] = headers
            body = bytearray()
            interrupted = False

            def receive(chunk: bytes) -> int:
                nonlocal interrupted
                if len(body) + len(chunk) > 8 * 1024 * 1024 or time.monotonic() > self.deadline:
                    interrupted = True
                    return 0  # Abort the transfer before buffering a large response.
                body.extend(chunk)
                return len(chunk)

            try:
                response = send(url, timeout=min(self.timeout, remaining), retries=1,
                                follow_redirects=False, content_callback=receive, **options)
            except CurlError as exc:
                if interrupted:
                    raise CollectionError("Réponse trop volumineuse ou délai de collecte dépassé.") from exc
                raise CollectionError("Échec de la requête HTTP Scrapling (réseau ou délai dépassé).") from exc
            if interrupted or time.monotonic() > self.deadline:
                raise CollectionError("Réponse trop volumineuse ou délai de collecte dépassé.")
            self._budget.last_response["status"] = response.status
            response_headers = getattr(response, "headers", None) or {}
            retry_after = response_headers.get("retry-after") or response_headers.get("Retry-After")
            if response.status in {401, 403, 429}:
                self._budget.last_response["restriction"] = restriction_hint(response, body)
                self._budget.last_response["retry_after_present"] = bool(retry_after)
            if response.status == 403 and payload is None and not retry_after and self._profile_index + 1 < len(self._profiles):
                self._profile_index += 1
                self._budget.fallbacks += 1
                LOGGER.info("%s : HTTP 403 sur %s ; repli limité vers le profil %s.",
                            self.source.name, parsed.path[:180], self.profile)
                self.session = self._open_session()
                continue
            if response.status in {401, 403, 429}:
                hint = self._budget.last_response["restriction"]
                detail = {"cloudflare-challenge": " Challenge Cloudflare détecté.",
                          "datadome-response": " Réponse DataDome détectée."}.get(hint, "")
                raise AccessRestricted(
                    f"Accès automatisé restreint (HTTP {response.status}). "
                    f"{'GET' if payload is None else 'POST'} {parsed.path[:180]} ; profil {self.profile}.{detail}"
                )
            if response.status in {301, 302, 303, 307, 308}:
                if payload is not None:
                    raise CollectionError("Redirection d'une recherche structurée refusée.")
                redirects += 1
                if redirects >= 4:
                    raise CollectionError("Trop de redirections.")
                location = response.headers.get("location") or response.headers.get("Location")
                if not location:
                    raise CollectionError("Redirection de la source sans destination.")
                url = urljoin(url, location)
                continue
            if not 200 <= response.status < 300:
                raise HTTPCollectionError(response.status)
            # Use raw bytes: Scrapling's html_content serialises JSON as HTML.
            raw = bytes(body) if body else response.body
            if len(raw) > 8 * 1024 * 1024:
                raise CollectionError("Réponse trop volumineuse ou délai de collecte dépassé.")
            encoding = response.encoding or "utf-8"
            if encoding.lower() in {"iso-8859-1", "latin-1"}:
                encoding = "utf-8"
            try:
                return raw.decode(encoding, errors="replace")
            except LookupError:
                return raw.decode("utf-8", errors="replace")

    def _check_robots(self, url: str) -> None:
        if self.robots is None:
            robots_url = f"https://{self.source.host}/robots.txt"
            try:
                raw = self._get(robots_url)
            except HTTPCollectionError as exc:
                if exc.status != 404:
                    raise
                raw = "User-agent: *\nAllow: /"
            self.robots = RobotFileParser(robots_url)
            # urllib removes a trailing '?' from rule paths. Preserve that
            # query boundary: '/lst?' must not forbid '/lst/opel/gt'.
            marker = "__portail_robots_query_boundary__"
            lines = []
            for line in raw.splitlines():
                rule = line.split("#", 1)[0].rstrip()
                if re.match(r"\s*(?:allow|disallow)\s*:", rule, re.I) and rule.endswith("?"):
                    line = rule + marker
                lines.append(line)
            self.robots.parse(lines)
            for entry in [*self.robots.entries, self.robots.default_entry]:
                if entry:
                    for rule in entry.rulelines:
                        if rule.path.endswith("%3F" + marker):
                            rule.path = rule.path[:-len(marker)]
        if not self.robots.can_fetch("PortailEntraideOpelGT", url):
            raise AccessRestricted("La source restreint l'accès automatisé à ces annonces (robots.txt).")

    def get(self, url: str) -> str:
        self._check_robots(url)
        return self._get(url)

    def post_json(self, url: str, payload: dict, *, headers: dict | None = None) -> dict:
        self._check_robots(url)
        try:
            value = json.loads(self._get(url, payload=payload, headers=headers))
        except (ValueError, TypeError) as exc:
            raise CollectionError("Réponse de recherche structurée illisible.") from exc
        if not isinstance(value, dict):
            raise CollectionError("Réponse de recherche structurée non reconnue.")
        return value


def inertia_props(soup: BeautifulSoup, source_name: str = "lesAnciennes") -> dict | None:
    script = soup.select_one('script[data-page="app"][type="application/json"]')
    node = soup.select_one('div[data-page]')
    raw = script.get_text() if script else node.get("data-page", "") if node else ""
    if not raw:
        return None
    try:
        payload = json.loads(raw)
    except (ValueError, TypeError) as exc:
        raise CollectionError(f"Données structurées {source_name} illisibles.") from exc
    return payload.get("props") if isinstance(payload, dict) else None


def next_page(url: str, number: int) -> str:
    parsed = urlsplit(url)
    query = parse_qs(parsed.query)
    query["page"] = [str(number)]
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query, doseq=True), ""))


def collect_lesanciennes(client: PublicClient) -> list[dict]:
    source = SOURCES[0]
    result: dict[str, dict] = {}
    pages = 1
    expected = None
    seen = set()
    for page in range(1, 21):
        html = client.get(source.url if page == 1 else next_page(source.url, page))
        soup = BeautifulSoup(html, "html.parser")
        props = inertia_props(soup)
        if not props or not isinstance(props.get("listings"), list):
            raise CollectionError("Structure lesAnciennes non reconnue ; données précédentes conservées.")
        raw_items = props["listings"]
        pagination = props.get("pagination") or {}
        pages = max(pages, int(pagination.get("last_page") or 1))
        if pages > 20:
            raise CollectionError("Pagination lesAnciennes trop importante ; catalogue incomplet refusé.")
        if expected is None and pagination.get("total") is not None:
            expected = int(pagination["total"])
        if not raw_items and pages > 1:
            raise CollectionError("Page lesAnciennes vide au milieu de la pagination.")
        cards = soup.select('article[data-testid="card-listing"]')
        for raw in raw_items:
            seen.add(raw["id"])
            if raw.get("isSold"):
                continue
            location = raw.get("location") or {}
            attributes = raw.get("attributes") or {}
            seller = raw.get("seller") or {}
            # A missing badge is not proof that the seller is a private person.
            seller_kind = raw.get("sellerType") or seller.get("type") or (
                "professionnel" if "/traders/" in str(seller.get("thumbnailUrl", "")) else ""
            )
            card = next((node for node in cards if any(a.get("href") == raw.get("url") for a in node.select('a[href]'))), None)
            if not seller_kind and card:
                badge = card.select_one('[data-testid="seller-type"], .seller-type')
                if badge:
                    seller_kind = badge.get_text(" ", strip=True)
            images = raw.get("images") or []
            photo = images[0].get("url", "") if images and isinstance(images[0], dict) else ""
            if photo.startswith("/"):
                photo = urljoin("https://assets.lesanciennes.com/", photo)
            item = listing(
                source, ident=raw["id"], title=raw.get("title"), description=raw.get("shortDescription"),
                year=raw.get("year"), engine=attributes.get("engineSize"), country=location.get("countryCode"),
                town=location.get("town"), region=location.get("regionCode"), postal=location.get("postalCode"),
                seller_type=seller_kind, published_at=(raw.get("advert") or {}).get("createdAt"),
                image=photo, url=raw.get("url"),
                price=(raw.get("price") or {}).get("value") / 100 if price_value((raw.get("price") or {}).get("value")) is not None else None,
                currency=((raw.get("price") or {}).get("currency") or {}).get("name", "EUR"),
            )
            if item:
                result[item["id"]] = item
        if page >= pages:
            break
    if expected is not None and len(seen) != expected:
        raise CollectionError("Pagination lesAnciennes incomplète ; données précédentes conservées.")
    return list(result.values())


def lbc_request_interval() -> float:
    value = section("annonces", "leboncoin").get("request_interval_seconds", 2)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 2 <= value <= 30:
        raise CollectionError("annonces.leboncoin.request_interval_seconds doit être compris entre 2 et 30 secondes.")
    return float(value)


def collect_leboncoin(client: PublicClient) -> list[dict]:
    from app.annonces.leboncoin import collect

    return collect(client)


def french_price(value: str) -> tuple[float | None, str]:
    raw = text(value)
    if "€" in raw:
        match = re.search(r"(\d[\d\s.,]*)\s*€", raw)
        if match:
            number = re.sub(r"\s", "", match[1]).replace(",", ".")
            return price_value(number), ""
    for marker, label in (("encheres", "Enchères"), ("sur demande", "Prix sur demande"), ("faire offre", "Faire offre")):
        if marker in fold(raw):
            return None, label
    return None, ""


def next_result_link(soup: BeautifulSoup, source: Source, page: int) -> str | None:
    for link in soup.select('a[rel~="next"], .pagination a[href], a[href*="page="]'):
        href = urljoin(source.url, str(link.get("href", "")))
        parsed = urlsplit(href)
        if parsed.hostname != source.host:
            continue
        number = (parse_qs(parsed.query).get("page") or [""])[0]
        if "next" in (link.get("rel") or []) or number == str(page + 1) or text(link.get_text()) == str(page + 1):
            return href
    return None


def collect_classicnumber(client: PublicClient) -> list[dict]:
    source = SOURCES[2]
    result, seen = {}, set()
    url = source.url
    expected = None
    for page in range(1, 21):
        soup = BeautifulSoup(client.get(url), "html.parser")
        heading = soup.select_one("h1")
        if not heading or "opel gt" not in fold(heading.get_text()):
            raise CollectionError("Structure Classic Number non reconnue ; données précédentes conservées.")
        if expected is None:
            total = re.search(r"(\d+)\s+vehicules?\s+trouve", fold(soup.get_text(" ", strip=True)))
            if not total:
                raise CollectionError("Nombre d'annonces Classic Number absent ; pagination invérifiable.")
            expected = int(total[1])
        for card in soup.select("ul.searchList .gridint"):
            anchor = card.select_one("h3 a.carhit[href]")
            if not anchor:
                raise CollectionError("Carte Classic Number incomplète.")
            ident = anchor.get("carid") or anchor["href"]
            seen.add(ident)
            title = anchor.get_text(" ", strip=True)
            year_node = card.select_one(".car-list-infos-1 li")
            year = text(year_node.get_text()) if year_node else None
            if model_of(title, "", None, int(year) if year and year.isdigit() else None) is None:
                continue
            flag = card.select_one(".car_grid_pays")
            country = flag.get_text(" ", strip=True) if flag else ""
            if country and fold(country) not in {"france", "fr"}:
                continue
            destination = safe_url(anchor["href"], source.url)
            if not destination:
                raise CollectionError("Lien Classic Number inattendu.")
            detail = BeautifulSoup(client.get(destination), "html.parser")
            name = detail.select_one("h1")
            if not name or "opel gt" not in fold(name.get_text()):
                raise CollectionError("Fiche Classic Number non reconnue.")
            address = detail.select_one(".seller-address")
            place = text(address.get_text(" ", strip=True)) if address else ""
            mapping = address.select_one("a[adresse]") if address else None
            if not country and mapping and "france" in fold(mapping.get("adresse")):
                country = "FR"
            location = re.search(r"\(([0-9AB]{2,3})\)\s*-\s*(.*?)\s*\((\d{5})\)", place, re.I)
            badge = detail.select_one(".pro-part")
            seller = text(badge.get_text()) if badge else ""
            seller = "pro" if seller.upper() == "PRO" else "private" if seller.upper() in {"PART", "PARTICULIER"} else ""
            date_node = next((n for n in detail.select(".car_info_date") if "Annonce publiée le" in n.get_text()), None)
            date = re.search(r"\d{2}/\d{2}/\d{4}", date_node.get_text()) if date_node else None
            photo = detail.select_one('meta[property="og:image"]')
            price_node = card.select_one(".adprice")
            price, label = french_price(price_node.get_text(" ", strip=True) if price_node else "")
            if price_node and price_node.select_one('img[alt="Enchères"]'):
                price, label = None, "Enchères"
            item = listing(
                source, ident=ident, title=title, year=year, country=country,
                town=location[2] if location else place, region=location[1] if location else "", postal=location[3] if location else "",
                seller_type=seller, published_at=date[0] if date else None,
                image=photo.get("content", "") if photo else "", url=destination, price=price, price_label=label,
            )
            if item:
                result[item["id"]] = item
        if len(seen) >= expected:
            return list(result.values())
        url = next_result_link(soup, source, page)
        if not url:
            raise CollectionError("Pagination Classic Number incomplète ; données précédentes conservées.")
    raise CollectionError("Nombre maximal de pages Classic Number atteint.")


def astro_value(value: Any) -> Any:
    """Decode Astro's public [type, value] JSON props, without evaluating JS."""
    if isinstance(value, dict):
        return {key: astro_value(item) for key, item in value.items()}
    if isinstance(value, list) and len(value) == 2 and isinstance(value[0], int):
        kind, payload = value
        if kind == 0:
            return astro_value(payload)
        if kind == 1 and isinstance(payload, list):
            return [astro_value(item) for item in payload]
        return None
    return value


def collect_classictrader(client: PublicClient) -> list[dict]:
    source = SOURCES[3]
    result, seen = {}, set()
    expected = None
    url = source.url
    for page in range(1, 21):
        soup = BeautifulSoup(client.get(url), "html.parser")
        heading = soup.select_one("h1")
        if not heading or "opel gt" not in fold(heading.get_text()):
            raise CollectionError("Structure Classic Trader non reconnue ; données précédentes conservées.")
        if expected is None:
            for script in soup.select('script[type="application/ld+json"]'):
                try:
                    payload = json.loads(script.get_text())
                    for entity in payload.get("mainEntity", []) if isinstance(payload, dict) else []:
                        total = re.search(r"\((\d+)\s+offres?\)", text(entity.get("name")))
                        if total:
                            expected = int(total[1])
                except (ValueError, TypeError, AttributeError):
                    continue
            if expected is None:
                raise CollectionError("Nombre d'annonces Classic Trader absent ; pagination invérifiable.")
        cards = soup.select('astro-island[component-export="ResultPageCarDataClassifiedAd"][props]')
        for card in cards:
            try:
                raw = astro_value(json.loads(card["props"]))["vehicleAd"]
            except (ValueError, TypeError, KeyError) as exc:
                raise CollectionError("Données Classic Trader illisibles.") from exc
            seen.add(raw["id"])
            if raw.get("state") != "published" or raw.get("type") != "CarAd":
                continue
            location, seller, vehicle, price = (raw.get(key) or {} for key in ("location", "seller", "vehicle", "price"))
            photos = raw.get("images") or []
            item = listing(
                source, ident=raw["id"], title=raw.get("title"), year=raw.get("yearOfProduction"), engine=vehicle.get("cubicCapacity"),
                country=location.get("countryCode"), town=location.get("city"), postal=location.get("postalCode"),
                seller_type="pro" if seller.get("isDealer") else "private" if seller.get("isPrivate") else "",
                published_at=raw.get("publishDate"), image=photos[0].get("originalImageUrl", "") if photos else "",
                url=raw.get("canonicalUrl") or raw.get("url"), price=None if price.get("isOnRequest") else price.get("amount"),
                currency=price.get("currency", "EUR"), price_label="Prix sur demande" if price.get("isOnRequest") else "",
            )
            if item:
                result[item["id"]] = item
        if len(seen) >= expected:
            return list(result.values())
        url = next_result_link(soup, source, page)
        if not url:
            raise CollectionError("Pagination Classic Trader incomplète ; données précédentes conservées.")
    raise CollectionError("Nombre maximal de pages Classic Trader atteint.")


COLLECTORS = {"lesanciennes": collect_lesanciennes, "leboncoin": collect_leboncoin,
              "classicnumber": collect_classicnumber, "classictrader": collect_classictrader}


def _marketplace_collector(ident):
    def collect(client):
        from app.annonces.marketplaces import collect_source
        return collect_source(ident, client)
    return collect


for _source in SOURCES[4:]:
    COLLECTORS[_source.id] = _marketplace_collector(_source.id)
