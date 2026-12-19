"""数智员工 / AI 配置层测试：配置存储（含多源路由）、工具注册表、配置 API、RBAC、
流式对话、opencode 事件归一化、会话历史、只读权限与自动巡检。"""

import asyncio
import io
import json
import pathlib
from datetime import datetime
from types import SimpleNamespace

import pytest

from app.agent import automation, events, opencode_client, opencode_http
from app.agent.tools import TOOLS, WRITE_TOOLS, execute_tool, tool_schemas
from app.ai import config_store, llm
from app.ai.config_store import get_config, mask
from app.database import SessionLocal
from app.models_ext import AgentAutomation


def test_config_masking():
    assert mask("") == ""
    assert mask("short") == "****"
    assert "****" in mask("sk-abcdefghijklmnop")
    cfg = get_config()
    assert cfg["llm"]["model"]
    assert "api_key" in cfg["llm"]


def test_sources_and_routing(monkeypatch):
    """多 API 源：主用/备用顺序、打码密钥不回写、一键切换、关闭故障转移、停用不参与。"""
    path = pathlib.Path("data/test_ai_config_sources.json")
    if path.exists():
        path.unlink()
    monkeypatch.setattr(config_store, "CONFIG_PATH", path)
    cfg = config_store.set_config({
        "sources": [
            {"id": "a", "name": "主用", "base_url": "https://a.example", "api_key": "sk-aaaaaaaa", "model": "m-a"},
            {"id": "b", "name": "备用", "base_url": "https://b.example", "api_key": "sk-bbbbbbbb", "model": "m-b"},
        ],
        "routing": {"active": "a", "fallback": ["b"], "failover": True},
    })
    assert [s["id"] for s in cfg["sources"]] == ["a", "b"]
    assert "****" in cfg["sources"][0]["api_key"] and cfg["sources"][0]["api_key_set"] is True
    assert cfg["routing"]["active"] == "a"
    assert [s["id"] for s in config_store.resolve_route()] == ["a", "b"]
    assert config_store.resolve_llm()["model"] == "m-a"
    assert cfg["llm"]["model"] == "m-a"  # 旧结构镜像主用源

    # 打码密钥不回写，只改名字
    config_store.set_config({"sources": [{**cfg["sources"][0], "name": "主用改名"}, cfg["sources"][1]]})
    assert config_store.source_by_id("a")["api_key"] == "sk-aaaaaaaa"
    assert config_store.source_by_id("a")["name"] == "主用改名"

    # 一键切换：原主用降为备用
    switched = config_store.activate_source("b")
    assert switched["routing"]["active"] == "b" and "a" in switched["routing"]["fallback"]
    assert [s["id"] for s in config_store.resolve_route()] == ["b", "a"]

    # 关闭故障转移：只给主用
    config_store.set_config({"routing": {"failover": False}})
    assert [s["id"] for s in config_store.resolve_route()] == ["b"]

    # 停用或没密钥的源不参与路由
    config_store.set_config({"sources": [
        {"id": "a", "name": "主用", "base_url": "https://a.example", "api_key": "sk-aaaaaaaa", "model": "m-a"},
        {"id": "b", "name": "备用", "base_url": "https://b.example", "api_key": "sk-bbbbbbbb", "model": "m-b",
         "enabled": False},
    ], "routing": {"active": "a", "failover": True}})
    assert [s["id"] for s in config_store.resolve_route()] == ["a"]


class _FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


def test_llm_chat_raw_failover(monkeypatch):
    """一次性调用：主用源报错时自动切到备用源。"""
    calls: list[str] = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(url)
        if "bad" in url:
            raise RuntimeError("连接失败")
        return _FakeResponse({"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr(llm.httpx, "post", fake_post)
    sources = [
        {"id": "bad", "name": "坏源", "base_url": "https://bad.example", "api_key": "k",
         "model": "m", "temperature": 0.2, "timeout": 5},
        {"id": "good", "name": "好源", "base_url": "https://good.example", "api_key": "k",
         "model": "m", "temperature": 0.2, "timeout": 5},
    ]
    msg = llm.chat_raw([{"role": "user", "content": "hi"}], sources=sources)
    assert msg == {"content": "ok"}
    assert len(calls) == 2


class _FakeStream:
    def __init__(self, lines):
        self._lines = lines

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def raise_for_status(self):
        return None

    def iter_lines(self):
        return iter(self._lines)


class _FakeClient:
    def __init__(self, timeout=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def stream(self, method, url, headers=None, json=None):
        if "bad" in url:
            raise RuntimeError("连接失败")
        frames = [
            'data: {"choices":[{"delta":{"content":"你好"}}]}',
            'data: {"choices":[{"delta":{"content":"，世界"}}]}',
            "data: [DONE]",
        ]
        return _FakeStream(frames)


def test_llm_stream_failover(monkeypatch):
    """流式调用：主用源在产出内容前失败 → 产出 switch 增量并切到备用源。"""
    monkeypatch.setattr(llm.httpx, "Client", _FakeClient)
    sources = [
        {"id": "bad", "name": "坏源", "base_url": "https://bad.example", "api_key": "k",
         "model": "m", "temperature": 0.2, "timeout": 5},
        {"id": "good", "name": "好源", "base_url": "https://good.example", "api_key": "k",
         "model": "m", "temperature": 0.2, "timeout": 5},
    ]
    deltas = list(llm.stream_raw([{"role": "user", "content": "hi"}], sources=sources))
    switches = [d["switch"] for d in deltas if d.get("switch")]
    assert len(switches) == 1 and switches[0]["from"] == "坏源" and switches[0]["to"] == "好源"
    assert "".join(d["content"] for d in deltas) == "你好，世界"


def test_llm_stream_all_sources_fail(monkeypatch):
    monkeypatch.setattr(llm.httpx, "Client", _FakeClient)
    sources = [{"id": "bad", "name": "坏源", "base_url": "https://bad.example", "api_key": "k",
                "model": "m", "temperature": 0.2, "timeout": 5}]
    try:
        list(llm.stream_raw([{"role": "user", "content": "hi"}], sources=sources))
    except RuntimeError as exc:
        assert "所有 API 源均不可用" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("应当抛出异常")


def test_tool_registry():
    names = {t.name for t in TOOLS}
    assert {"solve_schedule", "get_master_data", "get_warnings", "report_progress"} <= names
    for t in TOOLS:
        assert t.name and t.description and isinstance(t.parameters, dict)
    schemas = tool_schemas()
    assert schemas and all(s["type"] == "function" for s in schemas)


def test_readonly_hides_and_blocks_write_tools(monkeypatch):
    """只读模式：工具表里没有写工具；强行执行写工具被拒且不触发排产。"""
    called: list[str] = []
    monkeypatch.setattr("app.agent.tools.services.run_schedule",
                        lambda *a, **k: called.append("solve") or {})

    read_only = {s["function"]["name"] for s in tool_schemas(allow_write=False)}
    assert read_only and not (read_only & WRITE_TOOLS)
    assert WRITE_TOOLS == {"solve_schedule", "report_progress", "register_event", "create_skill", "delete_skill",
                           "propose_document_change", "receive_order", "deliver_order"}
    assert {s["function"]["name"] for s in tool_schemas()} >= WRITE_TOOLS

    db = SessionLocal()
    try:
        result = execute_tool("solve_schedule", db, {}, allow_write=False)
    finally:
        db.close()
    assert "只读模式" in result["error"] and called == []

    # 未知工具优先报未知，而不是只读
    assert "未知工具" in execute_tool("nope", db, {}, allow_write=False)["error"]


def test_loop_readonly_never_runs_write_tool(client, monkeypatch):
    """内置循环只读：不给模型写工具；模型硬调写工具时返回未执行、不落任何改动。"""
    from app.agent import loop

    seen_tools: list[list[str]] = []
    rounds = {"n": 0}

    def fake_stream(messages, tools=None, **kwargs):
        seen_tools.append([t["function"]["name"] for t in (tools or [])])
        rounds["n"] += 1
        if rounds["n"] == 1:
            yield {"reasoning": "", "content": "",
                   "tool_calls": [{"index": 0, "id": "c1",
                                   "function": {"name": "solve_schedule", "arguments": "{}"}}]}
        else:
            yield {"reasoning": "", "content": "需要先切换到可执行模式。", "tool_calls": []}

    called: list[str] = []
    monkeypatch.setattr(loop, "llm_available", lambda: True)
    monkeypatch.setattr(loop.llm, "stream_raw", fake_stream)
    monkeypatch.setattr("app.agent.tools.services.run_schedule",
                        lambda *a, **k: called.append("solve") or {})

    db = SessionLocal()
    try:
        evts = list(loop.run_agent_stream(db, "排一次产", allow_write=False))
    finally:
        db.close()

    assert seen_tools and all("solve_schedule" not in names for names in seen_tools)
    tool_evts = [e for e in evts if e["type"] == "tool"]
    assert tool_evts[-1]["state"] == "done" and tool_evts[-1]["ok"] is False
    assert "只读模式" in tool_evts[-1]["summary"]
    assert called == []
    assert evts[-1]["type"] == "done" and "可执行" in evts[-1]["reply"]


def test_stream_endpoint_passes_mode(client, monkeypatch):
    """流式端点把 mode 透传为 readonly，并在事件里回显。"""
    captured: list[bool] = []

    def fake_stream(db, message, history=None, session_id=None, engine="auto", readonly=False,
                    actor="", user=None):
        captured.append(readonly)
        yield {"type": "start", "engine": "local", "model": "m"}
        yield {"type": "delta", "text": "好"}
        yield {"type": "done", "ok": True, "reply": "好", "engine": "local", "seconds": 0}

    monkeypatch.setattr("app.api.agent.stream_agent", fake_stream)

    with client.stream("POST", "/api/ai/agent/chat/stream", json={"message": "看预警", "mode": "read"}) as r:
        evts = _sse_events(r)
    with client.stream("POST", "/api/ai/agent/chat/stream", json={"message": "看预警"}) as r:
        evts2 = _sse_events(r)
    assert captured == [True, True]
    assert evts[0]["mode"] == "read" and evts2[0]["mode"] == "read"


def test_mcp_readonly_lists_only_read_tools(monkeypatch):
    pytest.importorskip("mcp")
    from app.agent import mcp_server

    monkeypatch.setenv("APS_AGENT_READONLY", "1")
    names = {t.name for t in asyncio.run(mcp_server._list_tools(None, None)).tools}
    assert names and not (names & WRITE_TOOLS)
    monkeypatch.setenv("APS_AGENT_READONLY", "0")
    names_all = {t.name for t in asyncio.run(mcp_server._list_tools(None, None)).tools}
    assert "solve_schedule" in names_all
    assert mcp_server.readonly() is False


def test_mcp_requires_valid_actor_for_read_and_write(monkeypatch):
    pytest.importorskip("mcp")
    from mcp.types import CallToolRequestParams

    from app.agent import mcp_server

    monkeypatch.setenv("APS_AGENT_READONLY", "0")
    monkeypatch.delenv("APS_AGENT_ACTOR", raising=False)
    response = asyncio.run(mcp_server._call_tool(None, CallToolRequestParams(name="get_kpi", arguments={})))
    assert response.is_error is True and "未认证" in response.content[0].text
    monkeypatch.setenv("APS_AGENT_ACTOR", "missing-user")
    response = asyncio.run(mcp_server._call_tool(None, CallToolRequestParams(name="get_kpi", arguments={})))
    assert response.is_error is True and "未认证" in response.content[0].text


def test_agent_tool_role_matrix_and_atomic_audit(client):
    from app import database, models
    from app.models_ext import AuditLog, User
    from app.security import hash_password

    db = database.SessionLocal()
    try:
        db.add_all([
            User(username="matrix-viewer", role="viewer", password_hash=hash_password("local-test"), active=True),
            User(username="matrix-operator", role="operator", password_hash=hash_password("local-test"), active=True),
            User(username="matrix-planner", role="planner", password_hash=hash_password("local-test"), active=True),
        ])
        db.commit()
        for username in ("matrix-viewer", "matrix-operator", "matrix-planner"):
            user = db.query(User).filter(User.username == username).one()
            result = execute_tool("solve_schedule", db, {"strategy": "balanced", "time_limit": 1}, user=user)
            if username == "matrix-planner":
                assert "id" in result
                assert db.query(AuditLog).filter(AuditLog.action == "schedule.draft_created",
                                                 AuditLog.actor == username).count() == 1
            else:
                assert "无权" in result["error"]
        assert db.query(models.ScheduleVersion).count() == 1
        operator = db.query(User).filter(User.username == "matrix-operator").one()
        denied = execute_tool("register_event", db, {"kind": "breakdown", "machine_code": "invalid",
                                                    "auto_reschedule": False}, user=operator)
        assert "不存在" in denied["error"]
        assert db.query(models.EventLog).count() == 0
        assert db.query(AuditLog).filter(AuditLog.action == "event.created").count() == 0
        auto = execute_tool("register_event", db, {"kind": "maintenance", "machine_code": "YM-SC-CNC02"}, user=operator)
        assert "自动重排需计划员" in auto["error"]
        assert db.query(models.EventLog).count() == 0
        registered = execute_tool("register_event", db, {"kind": "maintenance", "machine_code": "YM-SC-CNC02",
                                                        "auto_reschedule": False}, user=operator)
        assert registered["event_id"] and "version" not in registered
    finally:
        db.rollback()
        db.close()


def test_automation_next_run():
    wed = datetime(2026, 12, 16, 10, 0)  # 周三
    assert automation.next_run("08:00", [], wed) == datetime(2026, 12, 17, 8, 0)
    assert automation.next_run("08:00", [2], datetime(2026, 12, 16, 7, 0)) == datetime(2026, 12, 16, 8, 0)
    assert automation.next_run("08:00", [0], wed) == datetime(2026, 12, 21, 8, 0)
    assert automation.next_run("bad", [], wed) is None
    assert automation.next_run("25:00", [], wed) is None


def test_automation_run_due_claims_once():
    """到期任务只执行一次：执行后 next_run_at 前移，第二次轮询不再命中。"""
    db = SessionLocal()
    try:
        row = AgentAutomation(username="admin", name="预警", kind="warnings", time_of_day="08:00", weekdays=[],
                              enabled=True, next_run_at=datetime(2026, 12, 16, 8, 0))
        db.add(row)
        db.commit()
        db.refresh(row)
        assert automation.run_due(db, datetime(2026, 12, 16, 8, 1)) == 1
        db.refresh(row)
        assert row.next_run_at == datetime(2026, 12, 17, 8, 0)
        assert row.last_status == "ok" and row.last_summary
        assert automation.run_due(db, datetime(2026, 12, 16, 8, 1)) == 0

        # 停用后即使到期也不跑
        row.enabled = False
        row.next_run_at = datetime(2026, 12, 16, 9, 0)
        db.commit()
        assert automation.run_due(db, datetime(2026, 12, 16, 9, 1)) == 0
    finally:
        db.close()


def test_automation_endpoints(client, operator_client):
    kinds = client.get("/api/ai/automations/kinds").json()
    assert {k["key"] for k in kinds} == set(automation.KINDS)

    created = client.post("/api/ai/automations", json={"kind": "warnings", "time_of_day": "08:00",
                                                       "weekdays": [0, 1, 2, 3, 4]})
    assert created.status_code == 200, created.text
    task = created.json()
    assert task["kind"] == "warnings" and task["enabled"] is True and task["next_run_at"]
    assert task["weekdays"] == [0, 1, 2, 3, 4]

    assert client.post("/api/ai/automations", json={"kind": "nope"}).status_code == 400
    assert any(t["id"] == task["id"] for t in client.get("/api/ai/automations").json())

    run = client.post(f"/api/ai/automations/{task['id']}/run")
    assert run.status_code == 200
    body = run.json()
    assert body["run"]["status"] == "ok" and body["run"]["trigger"] == "manual"
    digest = body["run"]["digest"]
    assert digest["kind"] == "warnings" and digest["headline"] and isinstance(digest["metrics"], list)
    assert body["automation"]["last_status"] == "ok"

    runs = client.get(f"/api/ai/automations/{task['id']}/runs").json()
    assert len(runs) == 1 and runs[0]["id"] == body["run"]["id"]

    patched = client.patch(f"/api/ai/automations/{task['id']}", json={"enabled": False, "time_of_day": "07:30"})
    assert patched.json()["enabled"] is False and patched.json()["next_run_at"] is None

    # 按账号隔离 + RBAC（角色检查先于归属检查，操作工一律 403）
    assert operator_client.get("/api/ai/automations").status_code == 403
    assert operator_client.post("/api/ai/automations", json={"kind": "warnings"}).status_code == 403
    assert operator_client.post(f"/api/ai/automations/{task['id']}/run").status_code == 403

    assert client.delete(f"/api/ai/automations/{task['id']}").json() == {"ok": True}
    assert client.get(f"/api/ai/automations/{task['id']}/runs").status_code == 404
    assert client.post(f"/api/ai/automations/{task['id']}/run").status_code == 404


def test_automation_kinds_are_read_only():
    """巡检只用只读工具，不会改动数据。"""
    for key, spec in automation.KINDS.items():
        tool = next(t for t in TOOLS if t.name == spec["tool"])
        assert tool.read_only, f"{key} 使用了写工具 {tool.name}"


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


def _sse_events(response) -> list[dict]:
    return [json.loads(line[5:]) for line in response.iter_lines() if line.startswith("data:")]


def test_agent_chat_stream_endpoint(client, monkeypatch):
    """流式端点：SSE 帧序列为 start → … → done；未配置大模型时走规则兜底。"""
    monkeypatch.setattr("app.agent.stream.llm_available", lambda: False)
    with client.stream("POST", "/api/ai/agent/chat/stream",
                       json={"message": "现在最该担心哪张订单？", "engine": "auto"}) as r:
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("text/event-stream")
        evts = _sse_events(r)
    kinds = [e["type"] for e in evts]
    assert kinds[0] == "start" and kinds[-1] == "done"
    assert "delta" in kinds
    assert evts[-1]["ok"] is True
    assert "".join(e["text"] for e in evts if e["type"] == "delta") == evts[-1]["reply"]


def test_agent_chat_stream_requires_role(operator_client):
    r = operator_client.post("/api/ai/agent/chat/stream", json={"message": "排产"})
    assert r.status_code == 403


def test_agent_chat_stream_rejects_empty(client):
    r = client.post("/api/ai/agent/chat/stream", json={"message": "  "})
    assert r.status_code == 400


def test_chat_history_endpoints(client, monkeypatch):
    """会话历史：流式对话自动落库、列表/详情/续接/删除。"""
    monkeypatch.setattr("app.agent.stream.llm_available", lambda: False)

    with client.stream("POST", "/api/ai/agent/chat/stream",
                       json={"message": "现在最该担心哪张订单？"}) as r:
        evts = _sse_events(r)
    chat_id = evts[0]["chat_id"]
    assert chat_id and evts[-1]["chat_id"] == chat_id

    sessions = client.get("/api/ai/chat/sessions").json()
    assert any(s["id"] == chat_id and s["messages"] == 2 for s in sessions)

    detail = client.get(f"/api/ai/chat/sessions/{chat_id}").json()
    assert [m["role"] for m in detail["messages"]] == ["user", "assistant"]
    assert detail["messages"][0]["content"] == "现在最该担心哪张订单？"
    assert detail["messages"][1]["content"]

    # 续接同一会话：上下文从历史里取，消息累积
    with client.stream("POST", "/api/ai/agent/chat/stream",
                       json={"message": "再看产能负荷", "chat_id": chat_id}) as r:
        evts2 = _sse_events(r)
    assert evts2[0]["chat_id"] == chat_id
    detail2 = client.get(f"/api/ai/chat/sessions/{chat_id}").json()
    assert len(detail2["messages"]) == 4

    assert client.delete(f"/api/ai/chat/sessions/{chat_id}").json() == {"ok": True}
    assert client.get(f"/api/ai/chat/sessions/{chat_id}").status_code == 404
    assert client.delete(f"/api/ai/chat/sessions/{chat_id}").status_code == 404


def test_chat_history_is_per_user(client, operator_client):
    """历史按账号隔离：操作工看不到管理员的会话。"""
    sessions = operator_client.get("/api/ai/chat/sessions").json()
    assert sessions == []
    assert operator_client.get("/api/ai/chat/sessions/1").status_code == 404


def test_session_title_drops_context_prefix():
    """带「@ 引用上下文」前缀的消息，会话标题只取正文。"""
    from app.agent import history

    assert history._title("现在最该担心哪张订单？") == "现在最该担心哪张订单？"
    assert history._title("> 上下文：订单 YM2512-0001（五轴叶轮 × 12 · 交期 12-19 18:00）\n用交期优先策略排一次产") == "用交期优先策略排一次产"
    assert history._title("> 上下文：设备 YM-SC-CNC02") == ""


def test_tool_event_helpers():
    assert events.tool_label("solve_schedule") == "执行排产"
    assert events.tool_label("unknown_tool") == "unknown_tool"
    assert events.normalize_tool_name("aps_get_warnings") == "get_warnings"
    assert events.normalize_tool_name("get_warnings") == "get_warnings"
    assert events.tool_summary("get_warnings", {"summary": {"red": 1, "yellow": 2, "orange": 0}}) == "红 1 · 黄 2 · 橙 0"
    assert events.tool_summary("get_master_data", {"error": "炸了"}) == "炸了"
    assert events.sse({"type": "delta", "text": "你好"}).startswith("data: {")
    assert events.sse({"type": "delta", "text": "你好"}).endswith("\n\n")


class _FakeProc:
    """假的 opencode 子进程：按行吐出预置的 NDJSON。"""

    def __init__(self, out_lines, err_lines=()):
        self.stdout = io.StringIO("".join(line + "\n" for line in out_lines))
        self.stderr = io.StringIO("".join(line + "\n" for line in err_lines))
        self.killed = False

    def poll(self):
        return 0

    def kill(self):
        self.killed = True

    def wait(self, timeout=None):
        return 0


def _fake_opencode(monkeypatch, out_lines, err_lines=()):
    """把 opencode 逼到 CLI 回退路径：服务端拉不起来，子进程吐预置 NDJSON。"""
    proc = _FakeProc(out_lines, err_lines)
    monkeypatch.setattr(opencode_client, "available", lambda: True)
    monkeypatch.setattr(opencode_client, "command", lambda: "opencode")
    monkeypatch.setattr(opencode_client, "_run_env", dict)
    monkeypatch.setattr(opencode_client.opencode_gen, "write_project_files", lambda: {})

    def _no_server(*a, **k):
        raise RuntimeError("测试环境不拉服务端")

    monkeypatch.setattr(opencode_http, "ensure_server", _no_server)
    monkeypatch.setattr(opencode_client, "subprocess",
                        SimpleNamespace(Popen=lambda *a, **k: proc, DEVNULL=-3, PIPE=-1))
    return proc


def test_opencode_stream_events(monkeypatch):
    """CLI 回退路径：NDJSON → 归一化事件（片段增量按 part.id 去重、工具事件、done）。"""
    lines = [
        json.dumps({"type": "step_start", "sessionID": "ses_1", "part": {}}),
        json.dumps({"type": "tool_use", "sessionID": "ses_1", "part": {
            "tool": "aps_get_warnings",
            "state": {"status": "completed", "input": {},
                      "output": json.dumps({"summary": {"red": 1, "yellow": 2, "orange": 0}}),
                      "time": {"start": 1000, "end": 1250}}}}),
        json.dumps({"type": "text", "sessionID": "ses_1", "part": {"id": "p1", "text": "结论："}}),
        json.dumps({"type": "text", "sessionID": "ses_1", "part": {"id": "p1", "text": "结论：有 1 张红单"}}),
        "not json",
    ]
    _fake_opencode(monkeypatch, lines)

    evts = list(opencode_client.chat_stream("现在最该担心哪张订单？", actor="admin"))
    kinds = [e["type"] for e in evts]
    assert kinds == ["status", "status", "tool", "delta", "delta", "done"]  # 第一条 status 是降级提示

    tool = evts[2]
    assert tool["name"] == "get_warnings" and tool["label"] == "扫描三级预警"
    assert tool["ok"] is True and tool["ms"] == 250 and tool["summary"] == "红 1 · 黄 2 · 橙 0"

    # 第二条 text 是同一片段的全文，客户端只推送增量
    assert [e["text"] for e in evts if e["type"] == "delta"] == ["结论：", "有 1 张红单"]

    done = evts[-1]
    assert done["ok"] is True and done["session_id"] == "ses_1" and done["engine"] == "opencode"
    assert done["reply"] == "结论：有 1 张红单" and done["tool_calls"] == 1


def test_opencode_chat_consumes_stream(monkeypatch):
    """一次性接口复用流式实现，并沿用 session_id。"""
    lines = [json.dumps({"type": "text", "sessionID": "ses_9", "part": {"id": "p1", "text": "好的"}})]
    _fake_opencode(monkeypatch, lines)
    result = opencode_client.chat("你好", session_id="ses_9", actor="admin")
    assert result == {"reply": "好的", "session_id": "ses_9", "ok": True}


def test_opencode_stream_error(monkeypatch):
    """opencode 报错时产出 error 事件（而不是抛异常）。"""
    lines = [json.dumps({"type": "error", "sessionID": "ses_2",
                         "error": {"data": {"message": "模型不可用"}}})]
    _fake_opencode(monkeypatch, lines)
    evts = list(opencode_client.chat_stream("你好", actor="admin"))
    assert evts[-1]["type"] == "error" and "模型不可用" in evts[-1]["message"]
    assert opencode_client.chat("你好")["ok"] is False


def _evt(kind: str, **props) -> dict:
    return {"type": kind, "properties": props}


def _part(pid: str, ptype: str, message_id: str, **extra) -> dict:
    return _evt("message.part.updated", part={"id": pid, "type": ptype, "sessionID": "ses_1",
                                              "messageID": message_id, **extra})


def _delta(part_id: str, message_id: str, text: str, session: str = "ses_1") -> dict:
    return _evt("message.part.delta", sessionID=session, messageID=message_id,
                partID=part_id, field="text", delta=text)


def test_opencode_http_stream_state():
    """服务端事件流归一化：token 级增量、推理链、工具状态机、忽略用户片段与其他会话。"""
    state = opencode_http.StreamState("ses_1")
    feed = [
        # 用户消息：不应输出
        _evt("message.updated", sessionID="ses_1", info={"id": "m_user", "role": "user"}),
        _part("p_user", "text", "m_user", text="提问"),
        _delta("p_user", "m_user", "提问"),
        # 助手：推理链
        _evt("message.updated", sessionID="ses_1", info={"id": "m_ai", "role": "assistant"}),
        _part("p_reason", "reasoning", "m_ai", text=""),
        _delta("p_reason", "m_ai", "先查预警"),
        # 工具：pending → running → completed（running 只发一次）
        _part("p_tool", "tool", "m_ai", tool="aps_get_warnings", state={"status": "pending"}),
        _part("p_tool", "tool", "m_ai", tool="aps_get_warnings",
              state={"status": "running", "input": {}, "time": {"start": 1000}}),
        _part("p_tool", "tool", "m_ai", tool="aps_get_warnings",
              state={"status": "completed", "input": {},
                     "output": json.dumps({"summary": {"red": 1, "yellow": 2, "orange": 0}}),
                     "time": {"start": 1000, "end": 1200}}),
        # 正文：增量到达，updated 只是快照
        _part("p_text", "text", "m_ai", text=""),
        _delta("p_text", "m_ai", "结论"),
        _delta("p_text", "m_ai", "：1 张红单"),
        _part("p_text", "text", "m_ai", text="结论：1 张红单"),
        # 其他会话的事件：忽略
        _delta("p_text", "m_ai", "别人的内容", session="ses_other"),
        _evt("session.error", sessionID="ses_other", error={"data": {"message": "别人的错误"}}),
    ]
    out = [event for evt in feed for event in state.feed(evt)]

    assert [e["type"] for e in out] == ["reasoning", "tool", "tool", "delta", "delta"]
    assert out[0]["text"] == "先查预警"
    assert out[1]["state"] == "running" and out[1]["name"] == "get_warnings"
    assert out[2]["state"] == "done" and out[2]["ok"] is True
    assert out[2]["ms"] == 200 and out[2]["summary"] == "红 1 · 黄 2 · 橙 0"
    assert [e["text"] for e in out if e["type"] == "delta"] == ["结论", "：1 张红单"]

    assert state.reply() == "结论：1 张红单"
    assert state.tool_count == 1
    assert state.errors == []


def test_opencode_http_stream_state_errors_and_snapshot_fallback():
    """错误事件入 errors；没有增量时用片段快照兜底（仅限明确的助手消息）。"""
    state = opencode_http.StreamState("ses_1")
    for evt in [
        _evt("message.updated", sessionID="ses_1", info={"id": "m_ai", "role": "assistant"}),
        _part("p_text", "text", "m_ai", text="完整答案"),
        _evt("session.error", sessionID="ses_1", error={"data": {"message": "模型不可用"}}),
    ]:
        state.feed(evt)
    assert state.reply() == "完整答案"
    assert state.errors == ["模型不可用"]

    # 角色未到达时不能把片段快照当回复（可能是用户提问）
    unknown = opencode_http.StreamState("ses_2")
    unknown.feed(_part("p_x", "text", "m_unknown", text="不该出现"))
    assert unknown.reply() == ""



# ---------------------------------------------------------------- 技能库

def test_skills_crud_endpoints(client):
    """技能库：新建/列表/更新/删除，全局共享、登录可读。"""
    assert client.get("/api/ai/skills").status_code == 200

    r = client.post("/api/ai/skills", json={
        "name": "weekly-warning-report",
        "title": "每周预警周报",
        "description": "生成每周交期预警周报",
        "instructions": "1. 调 get_warnings 取三级预警；2. 调 get_risk_radar 取风险雷达；3. 汇总成周报。",
        "category": "报表",
    })
    assert r.status_code == 200, r.text
    skill = r.json()["skill"]
    assert skill["name"] == "weekly-warning-report" and skill["source"] == "created"

    assert any(s["id"] == skill["id"] for s in client.get("/api/ai/skills").json())

    r = client.patch(f"/api/ai/skills/{skill['id']}", json={"title": "周报（改）", "enabled": False})
    assert r.status_code == 200
    assert r.json()["skill"]["title"] == "周报（改）" and r.json()["skill"]["enabled"] is False

    assert client.delete(f"/api/ai/skills/{skill['id']}").status_code == 200
    assert all(s["id"] != skill["id"] for s in client.get("/api/ai/skills").json())
    assert client.delete(f"/api/ai/skills/{skill['id']}").status_code == 404


def test_skills_import_json_markdown_plain(client):
    """导入：JSON / Markdown frontmatter / 纯文本 三种格式都能解析。"""
    cases = [
        ({"text": json.dumps({"name": "a-json", "title": "JSON 技能", "description": "d", "instructions": "步骤"})}, "a-json"),
        ({"text": "---\nname: b-md\ntitle: Markdown 技能\ndescription: md 描述\n---\n1. 第一步\n2. 第二步"}, "b-md"),
        ({"text": "纯文本技能\n这里是执行步骤"}, "纯文本技能"),
    ]
    ids = []
    for payload, expected in cases:
        r = client.post("/api/ai/skills/import", json=payload)
        assert r.status_code == 200, r.text
        s = r.json()["skill"]
        assert s["name"] == expected and s["source"] == "imported", s
        ids.append(s["id"])
    for sid in ids:
        client.delete(f"/api/ai/skills/{sid}")


def test_skills_rbac_and_validation(operator_client, client):
    """RBAC：operator 只读；缺少执行指引返回 400。"""
    assert operator_client.get("/api/ai/skills").status_code == 200
    assert operator_client.post("/api/ai/skills", json={"name": "x", "instructions": "y"}).status_code == 403
    assert client.post("/api/ai/skills", json={"name": "x", "instructions": ""}).status_code == 400
    assert client.post("/api/ai/skills/import", json={"text": "  "}).status_code == 400


def test_skill_tools_and_catalog():
    """工具层：create/list/delete 与 skill_catalog 注入；只读模式拒绝写技能工具。"""
    from app.agent.skills import normalize_name, skill_catalog

    assert normalize_name(" 每周 预警 (v2) ") == "每周-预警-v2"
    assert any(t["function"]["name"] == "create_skill" for t in tool_schemas(True))
    assert not any(t["function"]["name"] == "create_skill" for t in tool_schemas(False))

    db = SessionLocal()
    try:
        r = execute_tool("create_skill", db, {"name": "my-skill", "title": "我的技能",
                                              "instructions": "先查再报"},
                         user=SimpleNamespace(username="admin", role="admin"))
        assert "skill" in r, r

        r = execute_tool("list_skills", db, {})
        assert any(s["name"] == "my-skill" for s in r["skills"])

        assert "my-skill" in skill_catalog(db)

        r = execute_tool("create_skill", db, {"name": "x", "instructions": "y"}, allow_write=False)
        assert "error" in r

        r = execute_tool("delete_skill", db, {"name": "my-skill"},
                         user=SimpleNamespace(username="admin", role="admin"))
        assert r.get("deleted") is True
    finally:
        db.close()
