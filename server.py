import inspect
import logging
import os
import sys

from mcp.server.fastmcp import FastMCP  # pyright: ignore[reportMissingImports]
from mcp.server.transport_security import TransportSecuritySettings  # pyright: ignore[reportMissingImports]

from src.prompts.evaluate import register_prompts_evaluate_fit
from src.prompts.interview import register_prompts_interview
from src.prompts.summarize import register_prompts_summarize
from src.resources.profile import register_resources_profile
from src.resources.projects import register_resources_projects
from src.resources.resume import register_resources_resume
from src.tools.projects import register_tools_projects
from src.tools.search import register_tools_search
from src.tools.skill_match import register_tools_skill_match
from src.tools.skills import register_tools_skills
from src.tools.work_history import register_tools_work_history
from src.config import (
    ALLOWED_HOSTS,
    AUTH_FAILURE_WINDOW_SECONDS,
    AUTH_LOCKOUT_SECONDS,
    AUTH_MAX_FAILURES,
    MCP_API_KEY,
    MCP_TRANSPORT,
    PORT,
    RATE_LIMIT_PER_MINUTE,
)
from src.security.auth import ApiKeyAuthConfig, ApiKeyAuthMiddleware
from src.security.http_compat import EnsureStreamableHttpAcceptMiddleware
from src.security.logger import JsonAccessLogMiddleware
from src.security.rate_limiter import InMemoryRateLimitMiddleware, RateLimitConfig

mcp = FastMCP("toku-portfolio")

register_tools_search(mcp)
register_tools_projects(mcp)
register_tools_skills(mcp)
register_tools_work_history(mcp)
register_tools_skill_match(mcp)

register_resources_profile(mcp)
register_resources_resume(mcp)
register_resources_projects(mcp)

register_prompts_interview(mcp)
register_prompts_evaluate_fit(mcp)
register_prompts_summarize(mcp)

# Tool descriptions come from docstrings, which keep their source indentation.
# Clients (the portfolio passes them to Claude) get the cleaned text.
for _tool in mcp._tool_manager.list_tools():
    _tool.description = inspect.cleandoc(_tool.description or "")


def _transport_security(allowed_hosts: list[str]) -> TransportSecuritySettings:
    """Accept only our own Host names (DNS rebinding protection, SEC-04).

    Browsers send no Origin for the portfolio's server-to-server calls, so only
    local origins are allowed; a page on another site calling this server from
    a browser gets 403.
    """
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*", *allowed_hosts],
        allowed_origins=["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*"],
    )


def build_http_app(
    api_key: str = MCP_API_KEY,
    per_minute: int = RATE_LIMIT_PER_MINUTE,
    allowed_hosts: list[str] | None = None,
):
    """
    The HTTP (Streamable HTTP, /mcp) app with every middleware, as deployed.

    Request order, outermost first:
      EnsureAccept -> AccessLog -> RateLimit -> ApiKeyAuth (+ lockout) -> MCP (Host/Origin check)
    add_middleware puts each new middleware OUTSIDE the previous ones, so they are
    added innermost first. Logging and rate limiting sit outside auth so that
    rejected requests are also counted and recorded (SEC-08).
    Tests build the app with this function so they exercise the real stack.
    """
    hosts = ALLOWED_HOSTS if allowed_hosts is None else allowed_hosts
    if not hosts:
        logging.getLogger(__name__).warning(
            "MCP_ALLOWED_HOSTS is empty: only localhost Host headers are accepted (others get 421)."
        )
    security = _transport_security(hosts)
    mcp.settings.transport_security = security
    app = mcp.streamable_http_app()
    # FastMCP creates its session manager only once per process and keeps the
    # settings it was created with; update them so every build uses `hosts`.
    mcp._session_manager.security_settings = security
    app.add_middleware(
        ApiKeyAuthMiddleware,
        config=ApiKeyAuthConfig(
            api_key=api_key,
            max_failures=AUTH_MAX_FAILURES,
            failure_window=AUTH_FAILURE_WINDOW_SECONDS,
            lockout=AUTH_LOCKOUT_SECONDS,
        ),
    )
    app.add_middleware(InMemoryRateLimitMiddleware, config=RateLimitConfig(per_minute=per_minute))
    app.add_middleware(JsonAccessLogMiddleware)
    return EnsureStreamableHttpAcceptMiddleware(app)


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", MCP_TRANSPORT)
    if len(sys.argv) > 1:
        transport = sys.argv[1]

    if transport == "http":
        import uvicorn  # pyright: ignore[reportMissingImports]

        uvicorn.run(build_http_app(), host="0.0.0.0", port=int(os.environ.get("PORT", str(PORT))))
    else:
        mcp.run(transport="stdio")
