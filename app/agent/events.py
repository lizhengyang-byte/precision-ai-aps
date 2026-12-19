"""数智员工流式对话的事件协议（前后端单一事实源）。

无论是内置智能体循环（loop.py）还是 opencode（opencode_client.py），都把执行过程
归一化成同一套事件，前端只认这套协议：

| type       | 字段                                   | 含义                       |
|------------|----------------------------------------|----------------------------|
| start      | engine, model                          | 会话开始，告知实际使用的引擎 |
| session    | session_id                             | 续接用的会话号（opencode 引擎尽早给出） |
| status     | phase / message                        | 阶段提示（思考中/心跳/引擎降级） |
| reasoning  | text                                   | 推理链增量（可选）          |
| delta      | text                                   | 助手正文增量（流式输出）    |
| tool       | name, label, state, ok, ms, summary    | 工具调用开始(running)/结束(done) |
| error      | message                                | 出错，流程终止              |
| done       | ok, reply, session_id, engine, tool_calls, seconds | 结束 |

传输用 SSE：每条事件一行 ``data: {json}\\n\\n``。
"""
from __future__ import annotations

import json

# 工具名 -> 界面展示用中文短标签
TOOL_LABELS: dict[str, str] = {
    "solve_schedule": "执行排产",
    "get_master_data": "读取主数据",
    "get_feasibility": "交期可行性测算",
    "get_warnings": "扫描三级预警",
    "get_risk_radar": "交付风险雷达",
    "get_kpi": "读取 KPI",
    "get_current_schedule": "读取当前排产",
    "get_versions": "读取历史版本",
    "diff_versions": "对比版本差异",
    "report_progress": "工序报工",
    "register_event": "登记异常",
    "get_capacity": "产能负荷预测",
    "get_oee": "计算 OEE",
    "get_dispatch": "生成派工单",
    "get_strategy_advice": "策略推荐",
    "get_order_trace": "追溯生产订单",
    "receive_order": "办理完工入库",
    "deliver_order": "确认订单交付",
    "search_documents": "检索受控文档",
    "read_document": "读取受控文档",
    "list_documents": "列出受控文档",
    "propose_document_change": "提交文档变更提案",
    "create_skill": "新建技能",
    "list_skills": "读取技能库",
    "delete_skill": "删除技能",
}


def tool_label(name: str) -> str:
    return TOOL_LABELS.get(name, name)


def normalize_tool_name(name: str, known: set[str] | None = None) -> str:
    """把 opencode 侧的 MCP 工具名还原成注册表里的名字。

    opencode 调用 MCP 工具时会加服务器前缀（如 ``aps_get_warnings`` / ``aps-get-warnings``），
    这里按已知工具名做后缀匹配，匹配不到就原样返回。
    """
    if not name:
        return ""
    if known is None:
        from .tools import TOOL_MAP

        known = set(TOOL_MAP)
    if name in known:
        return name
    for sep in ("_", "-", "."):
        if sep in name:
            tail = name.rsplit(sep, 1)[-1]
            if tail in known:
                return tail
    for candidate in known:
        if name.endswith(candidate):
            return candidate
    return name


def tool_summary(name: str, result: object) -> str:
    """把工具返回值压成一句可读摘要（用于对话气泡上方的工具芯片）。"""
    if not isinstance(result, dict):
        return ""
    if result.get("error"):
        return str(result["error"])[:60]
    try:
        if name == "solve_schedule":
            kpis = result.get("kpis") or {}
            parts = [f"版本 #{result['id']}"] if result.get("id") else []
            if kpis.get("on_time_rate") is not None:
                parts.append(f"按期率 {float(kpis['on_time_rate']):.0%}")
            if kpis.get("orders_late") is not None:
                parts.append(f"拖期 {kpis['orders_late']} 单")
            return " · ".join(parts)
        if name == "get_master_data":
            return (f"设备 {len(result.get('machines') or [])} · "
                    f"人员 {len(result.get('workers') or [])} · "
                    f"订单 {len(result.get('orders') or [])}")
        if name == "get_warnings":
            s = result.get("summary") or {}
            return f"红 {s.get('red', 0)} · 黄 {s.get('yellow', 0)} · 橙 {s.get('orange', 0)}"
        if name == "get_risk_radar":
            risks = result.get("risks") or []
            high = sum(1 for r in risks if r.get("level") == "高")
            return f"{len(risks)} 单在评 · 高风险 {high}"
        if name == "get_kpi":
            kpis = result.get("kpis") or {}
            if kpis.get("on_time_rate") is not None:
                return f"按期率 {float(kpis['on_time_rate']):.0%}"
            return ""
        if name == "get_current_schedule":
            return f"{len(result.get('assignments') or [])} 道工序"
        if name == "get_versions":
            return f"{len(result.get('versions') or [])} 个版本"
        if name == "diff_versions":
            changed = result.get("changed") or result.get("summary") or {}
            if isinstance(changed, dict):
                return " · ".join(f"{k} {v}" for k, v in list(changed.items())[:3])
            return ""
        if name == "get_capacity":
            summary = result.get("summary") or {}
            peak = summary.get("peak")
            return f"峰值负荷 {float(peak):.0%}" if peak is not None else f"{len(result.get('days') or [])} 天"
        if name == "get_oee":
            overall = result.get("overall") or {}
            value = overall.get("oee")
            return f"整体 OEE {float(value):.0%}" if value is not None else ""
        if name == "get_dispatch":
            summary = result.get("summary") or {}
            return f"{summary.get('tasks', 0)} 项派工"
        if name == "report_progress":
            a = result.get("assignment") or {}
            return f"{a.get('order_code', '')} {a.get('op_name', '')}".strip()
        if name == "register_event":
            return str(result.get("message") or result.get("kind") or "")[:40]
        if name == "get_feasibility":
            orders = result.get("orders") or []
            return f"{len(orders)} 单已测算"
        if name in ("receive_order", "deliver_order"):
            order = result.get("order") or {}
            return f"{order.get('code', '')} · {order.get('wip_status', '')}"
        if name == "get_order_trace":
            return f"{len(result.get('operations') or [])} 道工序 · {len(result.get('reports') or [])} 次报工"
        if name == "search_documents":
            return f"{len(result.get('matches') or [])} 处原文"
        if name == "read_document":
            return f"{result.get('path', '')} · {result.get('returned_lines', 0)} 行"
        if name == "list_documents":
            return f"{len(result.get('documents') or [])} 份文档"
        if name == "propose_document_change":
            p = result.get("proposal") or {}
            return f"提案 #{p.get('id', '')} · 待审批"
        if name == "create_skill":
            s = result.get("skill") or {}
            return f"技能 {s.get('name', '')} {s.get('title', '')}".strip()
        if name == "list_skills":
            return f"{len(result.get('skills') or [])} 个技能"
        if name == "delete_skill":
            return "已删除技能" if result.get("deleted") else "删除失败"
    except Exception:  # noqa: BLE001 摘要失败不影响主流程
        return ""
    return ""


def sse(event: dict) -> str:
    """把事件序列化为一条 SSE 帧。"""
    return "data: " + json.dumps(event, ensure_ascii=False, default=str) + "\n\n"
