from __future__ import annotations

from starlette.requests import Request

from src.config import TRUSTED_PROXY_HOPS


def client_ip_from_forwarded(
    forwarded_for: str | None, peer_host: str | None, trusted_hops: int
) -> str:
    """Return the client IP as seen by the outermost trusted proxy.

    Each proxy appends the address it received the request from to the END of
    X-Forwarded-For, so everything left of the entries added by our own proxies
    is client-controlled and must not be trusted. With one trusted proxy
    (Cloud Run's front end), the real client is the last entry.
    """
    if trusted_hops > 0 and forwarded_for:
        entries = [e.strip() for e in forwarded_for.split(",") if e.strip()]
        if len(entries) >= trusted_hops:
            return entries[-trusted_hops]
    return peer_host or "unknown"


def get_client_ip(request: Request) -> str:
    return client_ip_from_forwarded(
        request.headers.get("x-forwarded-for"),
        request.client.host if request.client else None,
        TRUSTED_PROXY_HOPS,
    )
