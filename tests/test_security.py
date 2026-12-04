from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route
from starlette.testclient import TestClient

from src.security.auth import ApiKeyAuthConfig, ApiKeyAuthMiddleware
from src.security.client_ip import client_ip_from_forwarded
from src.security.rate_limiter import InMemoryRateLimitMiddleware, RateLimitConfig


def _ok(_request):
    return PlainTextResponse("ok")


def _app() -> Starlette:
    return Starlette(routes=[Route("/", _ok)])


# --- client_ip_from_forwarded ---------------------------------------------


def test_uses_entry_added_by_trusted_proxy() -> None:
    # Client spoofed "1.1.1.1"; Cloud Run appended the real address at the end.
    assert client_ip_from_forwarded("1.1.1.1, 203.0.113.5", "10.0.0.1", 1) == "203.0.113.5"


def test_two_trusted_hops() -> None:
    assert client_ip_from_forwarded("1.1.1.1, 203.0.113.5, 35.0.0.1", None, 2) == "203.0.113.5"


def test_falls_back_to_peer_without_header() -> None:
    assert client_ip_from_forwarded(None, "127.0.0.1", 1) == "127.0.0.1"


def test_ignores_header_when_no_trusted_proxy() -> None:
    assert client_ip_from_forwarded("1.1.1.1", "127.0.0.1", 0) == "127.0.0.1"


def test_header_shorter_than_hops_falls_back_to_peer() -> None:
    assert client_ip_from_forwarded("1.1.1.1", "127.0.0.1", 2) == "127.0.0.1"


# --- rate limiter ----------------------------------------------------------


def test_rate_limit_cannot_be_bypassed_by_spoofing_forwarded_for() -> None:
    app = _app()
    app.add_middleware(InMemoryRateLimitMiddleware, config=RateLimitConfig(per_minute=3))
    client = TestClient(app)
    real = "203.0.113.5"
    statuses = [
        client.get("/", headers={"x-forwarded-for": f"9.9.9.{i}, {real}"}).status_code
        for i in range(4)
    ]
    assert statuses == [200, 200, 200, 429]


# --- auth ------------------------------------------------------------------


def _auth_client(api_key: str) -> TestClient:
    app = _app()
    app.add_middleware(ApiKeyAuthMiddleware, config=ApiKeyAuthConfig(api_key=api_key))
    return TestClient(app)


def test_auth_accepts_correct_key() -> None:
    assert _auth_client("secret").get("/", headers={"authorization": "Bearer secret"}).status_code == 200


def test_auth_rejects_wrong_or_missing_key() -> None:
    client = _auth_client("secret")
    assert client.get("/", headers={"authorization": "Bearer nope"}).status_code == 401
    assert client.get("/").status_code == 401


def test_auth_fails_closed_without_configured_key() -> None:
    assert _auth_client("").get("/", headers={"authorization": "Bearer "}).status_code == 500
