from __future__ import annotations

import hmac
import time
from collections import defaultdict, deque
from dataclasses import dataclass

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from src.security.client_ip import get_client_ip


@dataclass(frozen=True)
class ApiKeyAuthConfig:
    api_key: str
    # After max_failures wrong keys within failure_window seconds, the IP gets
    # 429 for lockout seconds without its key being checked at all.
    max_failures: int = 5
    failure_window: float = 600.0
    lockout: float = 900.0


class ApiKeyAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, config: ApiKeyAuthConfig):
        super().__init__(app)
        self.config = config
        self._failures: dict[str, deque[float]] = defaultdict(deque)
        self._locked_until: dict[str, float] = {}

    def _record_failure(self, ip: str, now: float) -> None:
        q = self._failures[ip]
        while q and q[0] < now - self.config.failure_window:
            q.popleft()
        q.append(now)
        if len(q) >= self.config.max_failures:
            self._locked_until[ip] = now + self.config.lockout
            del self._failures[ip]

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # If api_key is not configured, reject to avoid accidental public exposure.
        if not self.config.api_key:
            return JSONResponse({"error": "Server is missing MCP_API_KEY configuration"}, status_code=500)

        ip = get_client_ip(request)
        now = time.time()
        locked_until = self._locked_until.get(ip)
        if locked_until is not None:
            if now < locked_until:
                retry_after = str(int(locked_until - now) + 1)
                return JSONResponse({"error": "Too Many Requests"}, status_code=429, headers={"Retry-After": retry_after})
            del self._locked_until[ip]

        auth = request.headers.get("authorization", "")
        prefix = "bearer "
        token = auth[len(prefix) :].strip() if auth.lower().startswith(prefix) else ""
        # Constant-time comparison so response timing can't reveal the key prefix.
        if not token or not hmac.compare_digest(token.encode(), self.config.api_key.encode()):
            self._record_failure(ip, now)
            return JSONResponse({"error": "Unauthorized"}, status_code=401)

        self._failures.pop(ip, None)
        return await call_next(request)
