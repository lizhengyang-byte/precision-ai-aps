"""数智员工 / AI 配置层测试：配置存储、工具注册表、配置 API 与 RBAC。"""

from app.ai.config_store import get_config, mask
from app.agent.tools import TOOLS, tool_schemas


def test_config_masking():
    assert mask("") == ""
    assert mask("short") == "****"
    assert "****" in mask("sk-abcdefghijklmnop")
    cfg = get_config()
    assert cfg["llm"]["model"]
    assert "api_key" in cfg["llm"]


def test_tool_registry():
    names = {t.name for t in TOOLS}
    assert {"solve_schedule", "get_master_data", "get_warnings", "report_progress"} <= names
    for t in TOOLS:
        assert t.name and t.description and isinstance(t.parameters, dict)
    schemas = tool_schemas()
    assert schemas and all(s["type"] == "function" for s in schemas)


def test_ai_config_endpoints(client):
    r = client.get("/api/ai/config")
    assert r.status_code == 200
    assert "llm" in r.json()

    r = client.get("/api/ai/tools")
    assert r.status_code == 200
    assert len(r.json()) >= 10

    r = client.post("/api/ai/run", json={"message": "现在最该担心哪张订单？"})
    assert r.status_code == 200
    assert "reply" in r.json()


def test_ai_config_write_requires_admin(operator_client):
    r = operator_client.put("/api/ai/config", json={"agent": {"max_rounds": 3}})
    assert r.status_code == 403


def test_ai_agent_chat_endpoint(client):
    """opencode 对话端点：未安装 opencode 时应优雅降级为 200 + ok=False。"""
    r = client.post("/api/ai/agent/chat", json={"message": "现在最该担心哪张订单？"})
    assert r.status_code == 200
    body = r.json()
    assert "reply" in body and "ok" in body and "session_id" in body
