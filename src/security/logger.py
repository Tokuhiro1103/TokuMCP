from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response


def _get_client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "unknown"


def _infer_target(request: Request) -> str:
    # MCP JSON-RPC request bodies contain "method" such as "tools/list" or "tools/call"
    # We keep it simple and log the path + method.
    return f"{request.method} {request.url.path}"


@dataclass(frozen=True)
class AccessLoggerConfig:
    logger_name: str = "mcp_access"


class JsonAccessLogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, config: AccessLoggerConfig | None = None):
        super().__init__(app)
        self.config = config or AccessLoggerConfig()
        self.logger = logging.getLogger(self.config.logger_name)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter("%(message)s"))
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start = time.time()
        response = await call_next(request)
        duration_ms = int((time.time() - start) * 1000)

        payload = {
            "timestamp": int(time.time()),
            "ip": _get_client_ip(request),
            "target": _infer_target(request),
            "status": response.status_code,
            "duration_ms": duration_ms,
        }
        self.logger.info(json.dumps(payload, ensure_ascii=False))
        return response

