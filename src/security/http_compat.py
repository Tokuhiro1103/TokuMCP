from __future__ import annotations


class EnsureStreamableHttpAcceptMiddleware:
    """
    FastMCP streamable-http expects clients to accept BOTH:
      - application/json
      - text/event-stream

    Some simple clients (curl, Invoke-WebRequest) don't send an Accept header by default.
    This middleware patches the ASGI scope headers for /mcp requests to satisfy the requirement.
    """

    def __init__(self, app, path: str = "/mcp"):
        self.app = app
        self.path = path

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http" and scope.get("path") == self.path:
            headers = list(scope.get("headers") or [])
            accept_idx = None
            session_idx = None
            for i, (k, _) in enumerate(headers):
                if k.lower() == b"accept":
                    accept_idx = i
                if k.lower() == b"mcp-session-id":
                    session_idx = i
                if accept_idx is not None and session_idx is not None:
                    break

            required = {b"application/json", b"text/event-stream"}

            if accept_idx is None:
                headers.append((b"accept", b"application/json, text/event-stream"))
            else:
                current = headers[accept_idx][1].lower()
                ok = all(r in current for r in required)
                if not ok:
                    headers[accept_idx] = (b"accept", b"application/json, text/event-stream")

            scope = dict(scope)
            scope["headers"] = headers

        await self.app(scope, receive, send)

