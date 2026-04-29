from __future__ import annotations

import time
from collections import defaultdict, deque
from dataclasses import dataclass

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response


@dataclass(frozen=True)
class RateLimitConfig:
    per_minute: int = 30


class InMemoryRateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, config: RateLimitConfig):
        super().__init__(app)
        self.config = config
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def _client_ip(self, request: Request) -> str:
        # Cloud Run / proxies: X-Forwarded-For may include multiple IPs
        xff = request.headers.get("x-forwarded-for")
        if xff:
            return xff.split(",")[0].strip()
        if request.client:
            return request.client.host
        return "unknown"

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        limit = max(1, int(self.config.per_minute))
        ip = self._client_ip(request)

        now = time.time()
        window_start = now - 60.0
        q = self._hits[ip]
        while q and q[0] < window_start:
            q.popleft()

        if len(q) >= limit:
            return JSONResponse({"error": "Too Many Requests"}, status_code=429)

        q.append(now)
        return await call_next(request)

