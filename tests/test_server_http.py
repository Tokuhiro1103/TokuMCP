"""End-to-end tests through the real HTTP middleware stack (build_http_app).

These speak MCP's Streamable HTTP protocol the way the portfolio does:
initialize -> notifications/initialized -> tools/list or tools/call.
"""

import json
import logging

import pytest
from starlette.testclient import TestClient

from server import build_http_app

KEY = "test-key-for-pytest"
AUTH = {"Authorization": f"Bearer {KEY}"}
EXPECTED_TOOLS = {
    "search_about_toku",
    "get_projects",
    "get_project_detail",
    "get_skills",
    "get_work_history",
    "check_skill_match",
}


def _rpc_result(response) -> dict:
    """The JSON-RPC message from a JSON or Server-Sent Events response."""
    if response.headers.get("content-type", "").startswith("text/event-stream"):
        data = [line[5:].strip() for line in response.text.splitlines() if line.startswith("data:")]
        return json.loads(data[-1])
    return response.json()


@pytest.fixture(scope="module")
def client():
    # One app per test module: FastMCP's session manager can only start once per process.
    with TestClient(build_http_app(api_key=KEY, per_minute=1000, allowed_hosts=["testserver"])) as c:
        yield c


@pytest.fixture(scope="module")
def session(client) -> dict:
    init = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "0"},
        },
    }
    r = client.post("/mcp", json=init, headers=AUTH)
    assert r.status_code == 200, r.text
    headers = {**AUTH, "mcp-session-id": r.headers["mcp-session-id"]}
    client.post("/mcp", json={"jsonrpc": "2.0", "method": "notifications/initialized"}, headers=headers)
    return headers


def _call(client, session, method: str, params: dict, rpc_id: int) -> dict:
    r = client.post("/mcp", json={"jsonrpc": "2.0", "id": rpc_id, "method": method, "params": params}, headers=session)
    assert r.status_code == 200, r.text
    return _rpc_result(r)["result"]


def test_requests_without_or_with_wrong_key_are_rejected(client):
    assert client.post("/mcp", json={}).status_code == 401
    assert client.post("/mcp", json={}, headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_tools_list_has_every_tool(client, session):
    tools = _call(client, session, "tools/list", {}, rpc_id=2)["tools"]
    assert {t["name"] for t in tools} == EXPECTED_TOOLS


def test_tool_call_returns_data(client, session):
    result = _call(client, session, "tools/call", {"name": "get_skills", "arguments": {"category": "language"}}, rpc_id=3)
    payload = json.loads(result["content"][0]["text"])
    assert payload["count"] > 0
    assert all(s["category"] == "language" for s in payload["skills"])


def test_resources_and_prompts_are_listed(client, session):
    resources = _call(client, session, "resources/list", {}, rpc_id=4)["resources"]
    assert {"portfolio://profile", "portfolio://resume"} <= {r["uri"] for r in resources}
    prompts = _call(client, session, "prompts/list", {}, rpc_id=5)["prompts"]
    assert {"evaluate_fit", "interview_toku", "summarize_toku"} <= {p["name"] for p in prompts}


def test_rejected_requests_are_rate_limited_and_logged(caplog):
    """SEC-08: logging and rate limiting run outside auth, so failed attempts
    are throttled and recorded too."""
    # No `with`: the lifespan (MCP session manager) is not started, which is fine
    # because every request here is rejected before it reaches MCP.
    c = TestClient(build_http_app(api_key=KEY, per_minute=2, allowed_hosts=["testserver"]))
    with caplog.at_level(logging.INFO):
        codes = [c.post("/mcp", json={}, headers={"Authorization": "Bearer wrong"}).status_code for _ in range(4)]
    assert codes == [401, 401, 429, 429]
    statuses = [json.loads(r.getMessage())["status"] for r in caplog.records if r.name == "mcp_access"]
    assert statuses == [401, 401, 429, 429]


def test_repeated_wrong_keys_lock_out_the_ip():
    """After 5 wrong keys the IP gets 429 for a while, even with the right key."""
    c = TestClient(build_http_app(api_key=KEY, per_minute=1000, allowed_hosts=["testserver"]))
    codes = [c.post("/mcp", json={}, headers={"Authorization": "Bearer wrong"}).status_code for _ in range(5)]
    assert codes == [401] * 5
    locked = c.post("/mcp", json={}, headers=AUTH)
    assert locked.status_code == 429
    assert int(locked.headers["Retry-After"]) > 0


def test_unknown_host_and_foreign_origin_are_rejected(client, session):
    """SEC-04: DNS rebinding protection checks Host and Origin (after auth)."""
    body = {"jsonrpc": "2.0", "id": 9, "method": "tools/list", "params": {}}
    assert client.post("/mcp", json=body, headers={**session, "Host": "evil.example.com"}).status_code == 421
    assert client.post("/mcp", json=body, headers={**session, "Origin": "https://evil.example.com"}).status_code == 403
    assert client.post("/mcp", json=body, headers=session).status_code == 200


def test_accepted_requests_are_access_logged(client, session, caplog):
    """Counterpart of the test above: the access log does work once auth passes."""
    with caplog.at_level(logging.INFO, logger="mcp_access"):
        _call(client, session, "tools/list", {}, rpc_id=6)
    assert any(r.name == "mcp_access" for r in caplog.records)


def test_tool_definitions_are_clean_and_self_describing(client, session):
    """The portfolio passes these definitions straight to Claude (stage 3-3)."""
    tools = {t["name"]: t for t in _call(client, session, "tools/list", {}, rpc_id=7)["tools"]}
    for tool in tools.values():
        assert "Use this" in tool["description"]  # tells Claude when to pick the tool
        assert "\n        " not in tool["description"]  # docstring indentation removed
        for name, prop in tool["inputSchema"].get("properties", {}).items():
            assert prop.get("description"), f"{tool['name']}.{name} has no description"
    assert "'AI/ML'" in tools["get_projects"]["inputSchema"]["properties"]["category"]["description"]
