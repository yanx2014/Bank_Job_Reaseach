"""Read-only HTTPS checks with bounded redirects, retries and origin constraints."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import http.client
import ipaddress
import socket
import ssl
import threading
import time
from urllib.parse import urljoin, urlsplit


class SourceAccessError(ValueError):
    """The source cannot be accessed within the approved transport contract."""


@dataclass(frozen=True)
class Response:
    """Transport result. Response bodies are only retained in memory."""

    status: int
    url: str
    body: str
    headers: dict[str, str]
    redirect_chain: tuple[str, ...] = ()


@dataclass(frozen=True)
class HealthResult:
    """HTTP reachability is separate from semantic career page usability."""

    url: str
    final_url: str
    status: int | None
    usable: bool
    reason: str
    redirect_chain: tuple[str, ...]
    checked_at: str

    def as_dict(self) -> dict:
        return asdict(self)


def https_host(url: str) -> str:
    """Validate an HTTPS URL before any network access; reject credentials and ports."""
    if not isinstance(url, str) or not url or any(ord(char) < 33 or ord(char) == 127 for char in url):
        raise SourceAccessError("invalid_https_url")
    try:
        parts = urlsplit(url)
        if (parts.scheme != "https" or not parts.hostname or parts.username is not None
                or parts.password is not None or parts.port not in (None, 443)):
            raise SourceAccessError("invalid_https_url")
        host = parts.hostname.lower().rstrip(".")
        if host in {"localhost", "localhost.localdomain"} or "." not in host:
            raise SourceAccessError("private_or_invalid_host")
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            pass
        else:
            if not address.is_global:
                raise SourceAccessError("private_or_invalid_host")
        return host
    except (ValueError, UnicodeError) as exc:
        raise SourceAccessError("invalid_https_url") from exc


class SafeHTTPS:
    """GET-only transport; each hop is allowlisted and DNS-pinned before TLS.

    Default host authority is the original exact hostname. Callers must explicitly
    supply additional verified hosts to authorize cross-origin redirects.
    """

    _lock = threading.Lock()
    _origin_locks: dict[str, threading.Lock] = {}
    _next: dict[str, float] = {}

    def __init__(self, *, timeout: float = 15, max_redirects: int = 5,
                 max_attempts: int = 3, max_body_bytes: int = 4_000_000,
                 minimum_interval: float = 0.2) -> None:
        self.timeout = timeout
        self.max_redirects = max_redirects
        self.max_attempts = max_attempts
        self.max_body_bytes = max_body_bytes
        self.minimum_interval = minimum_interval

    @staticmethod
    def _address(host: str) -> str:
        # Validate all resolved addresses including IPv6 and pin one for connection.
        addresses = {entry[4][0] for entry in socket.getaddrinfo(
            host, 443, type=socket.SOCK_STREAM)}
        if not addresses or any(not ipaddress.ip_address(address).is_global
                                for address in addresses):
            raise SourceAccessError("private_network_resolution")
        return sorted(addresses)[0]

    def _get_once(self, url: str, host: str) -> Response:
        ip = self._address(host)
        parts = urlsplit(url)
        target = parts.path or "/"
        if parts.query:
            target += "?" + parts.query
        with self._lock:
            origin_lock = self._origin_locks.setdefault(host, threading.Lock())
        # Serialize requests per origin while preserving parallel other-origin work.
        with origin_lock:
            time.sleep(max(0, self._next.get(host, 0) - time.monotonic()))
            connection = http.client.HTTPSConnection(
                host, timeout=self.timeout, context=ssl.create_default_context())
            # TLS SNI and certificate verification remain tied to the original host.
            connection._create_connection = lambda _address, timeout, source_address: (
                socket.create_connection((ip, 443), timeout, source_address)
            )
            try:
                connection.request("GET", target, headers={
                    "User-Agent": "AIApplicationReadOnly/1.0",
                    "Accept": "application/json,text/html,text/plain;q=0.9,*/*;q=0.1",
                    "Accept-Encoding": "identity",
                })
                response = connection.getresponse()
                headers = {key.lower(): value for key, value in response.getheaders()}
                body = response.read(self.max_body_bytes + 1)
                if len(body) > self.max_body_bytes:
                    raise SourceAccessError("response_too_large")
                return Response(response.status, url, body.decode("utf-8", errors="replace"), headers)
            finally:
                connection.close()
                self._next[host] = time.monotonic() + self.minimum_interval

    @staticmethod
    def _retry_delay(value: str, attempt: int) -> float:
        try:
            delay = float(value)
        except ValueError:
            try:
                delay = (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds()
            except (TypeError, ValueError, OverflowError):
                delay = float(2 ** attempt)
        return max(0, delay)

    def get(self, url: str, *, allowed_hosts: set[str] | None = None) -> Response:
        initial_host = https_host(url)
        permitted = {value.lower().rstrip(".") for value in (allowed_hosts or {initial_host})}
        chain: list[str] = []
        current = url
        for _hop in range(self.max_redirects + 1):
            host = https_host(current)
            if host not in permitted:
                raise SourceAccessError("unapproved_redirect_origin")
            if current in chain:
                raise SourceAccessError("redirect_loop")
            chain.append(current)
            for attempt in range(self.max_attempts):
                try:
                    result = self._get_once(current, host)
                except (OSError, http.client.HTTPException):
                    if attempt + 1 == self.max_attempts:
                        raise
                    time.sleep(2 ** attempt)
                    continue
                if result.status not in {429, 500, 502, 503, 504} or attempt + 1 == self.max_attempts:
                    break
                delay = self._retry_delay(result.headers.get("retry-after", ""), attempt)
                # A long server-requested cooldown is reported rather than violated.
                if delay > 15:
                    break
                time.sleep(delay)
            if result.status not in {301, 302, 303, 307, 308}:
                return Response(result.status, current, result.body, result.headers, tuple(chain))
            destination = result.headers.get("location")
            if not destination:
                raise SourceAccessError("redirect_without_location")
            current = urljoin(current, destination)
        raise SourceAccessError("redirect_limit")


def get_response(transport, url: str, *, allowed_hosts: set[str] | None = None) -> Response:
    """Apply URL policy even with a fixture transport; verify its returned redirect chain."""
    hostname = https_host(url)
    allowed = allowed_hosts or {hostname}
    if hostname not in allowed:
        raise SourceAccessError("unapproved_request_origin")
    response = (transport or SafeHTTPS()).get(url, allowed_hosts=allowed)
    for endpoint in (*response.redirect_chain, response.url):
        if https_host(endpoint) not in allowed:
            raise SourceAccessError("unapproved_redirect_origin")
    return response


def blocked_page(body: str) -> str:
    """Detect explicit challenge/soft-error page signals without broad keyword rejection."""
    lower = body.lower()
    markers = {
        "<title>access denied": "access_denied",
        "<title>just a moment": "challenge",
        "<title>sign in": "login_required",
        "<title>login": "login_required",
        "<title>page not found": "soft_404",
        "<title>404": "soft_404",
        'id="challenge-form"': "challenge",
        'id="captcha"': "challenge",
    }
    return next((reason for marker, reason in markers.items() if marker in lower), "")


def check_url(url: str, *, transport=None, allowed_hosts: set[str] | None = None) -> HealthResult:
    """Check exact HTTP status and known challenge pages; never infer listing availability."""
    now = datetime.now(timezone.utc).isoformat()
    try:
        result = get_response(transport, url, allowed_hosts=allowed_hosts)
        reason = blocked_page(result.body) if result.status == 200 else f"http_{result.status}"
        if result.status == 200 and not result.body.strip():
            reason = "empty_page"
        if result.status == 200 and urlsplit(url).path not in {"", "/"} and urlsplit(result.url).path in {"", "/"}:
            reason = reason or "redirected_to_homepage"
        return HealthResult(url, result.url, result.status, result.status == 200 and not reason,
                            reason or "http_healthy", result.redirect_chain, now)
    except (SourceAccessError, OSError, http.client.HTTPException) as exc:
        reason = str(exc) if isinstance(exc, SourceAccessError) else type(exc).__name__
        return HealthResult(url, "", None, False, reason, (), now)
