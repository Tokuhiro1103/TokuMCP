from __future__ import annotations

import hmac
from dataclasses import dataclass

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response


@dataclass(frozen=True)
class ApiKeyAuthConfig:
    api_key: str


class ApiKeyAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, config: ApiKeyAuthConfig):
        super().__init__(app)
        self.config = config

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # If api_key is not configured, reject to avoid accidental public exposure.
        if not self.config.api_key:
            return JSONResponse({"error": "Server is missing MCP_API_KEY configuration"}, status_code=500)

        auth = request.headers.get("authorization", "")
        prefix = "bearer "
        if not auth.lower().startswith(prefix):
            return JSONResponse({"error": "Unauthorized"}, status_code=401)

        token = auth[len(prefix) :].strip()
        # Constant-time comparison so response timing can't reveal the key prefix.
        if not hmac.compare_digest(token.encode(), self.config.api_key.encode()):
            return JSONResponse({"error": "Unauthorized"}, status_code=401)

        return await call_next(request)

