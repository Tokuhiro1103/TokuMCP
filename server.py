import inspect
import os
import sys

from mcp.server.fastmcp import FastMCP  # pyright: ignore[reportMissingImports]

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
from src.config import MCP_API_KEY, MCP_TRANSPORT, PORT, RATE_LIMIT_PER_MINUTE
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


class HostRewriteMiddleware:
    """Cloud Run のホスト名を localhost に書き換えて DNS リバインディング保護を回避する。"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            port = os.environ.get("PORT", str(PORT))
            new_host = f"localhost:{port}".encode()
            scope["headers"] = [
                (k, new_host) if k == b"host" else (k, v)
                for k, v in scope.get("headers", [])
            ]
        await self.app(scope, receive, send)


def build_http_app(
    api_key: str = MCP_API_KEY,
    per_minute: int = RATE_LIMIT_PER_MINUTE,
):
    """
    The HTTP (Streamable HTTP, /mcp) app with every middleware, as deployed.

    Request order, outermost first:
      HostRewrite -> EnsureAccept -> ApiKeyAuth -> RateLimit -> AccessLog -> MCP
    (add_middleware puts each new middleware outside the previous ones.)
    Tests build the app with this function so they exercise the real stack.
    """
    app = mcp.streamable_http_app()
    app.add_middleware(JsonAccessLogMiddleware)
    app.add_middleware(InMemoryRateLimitMiddleware, config=RateLimitConfig(per_minute=per_minute))
    app.add_middleware(ApiKeyAuthMiddleware, config=ApiKeyAuthConfig(api_key=api_key))
    app = EnsureStreamableHttpAcceptMiddleware(app)
    # Cloud Run のドメインを localhost に書き換えて DNS rebinding 保護を回避
    return HostRewriteMiddleware(app)


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", MCP_TRANSPORT)
    if len(sys.argv) > 1:
        transport = sys.argv[1]

    if transport == "http":
        import uvicorn  # pyright: ignore[reportMissingImports]

        uvicorn.run(build_http_app(), host="0.0.0.0", port=int(os.environ.get("PORT", str(PORT))))
    else:
        mcp.run(transport="stdio")
