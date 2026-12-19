"""生成 opencode 工程文件（opencode.json + AGENTS.md），把数智员工落地到 opencode。

opencode.json（opencode 1.x / V1 格式）里：
- provider.aps  用 @ai-sdk/openai-compatible 接任意 OpenAI 兼容大模型；
- permission    收紧为只读 + 排产 MCP 工具（禁 bash/edit/write/webfetch）；
- mcp.aps       以本地 stdio 方式启动 python -m app.agent.mcp_server，暴露排产工具；
- 人设与规则写在 AGENTS.md，由默认 build agent 加载。

API Key 不进文件：运行 opencode 前由 CLI / 配置页导出 APS_LLM_API_KEY 环境变量。
"""
from __future__ import annotations

import json
from pathlib import Path

from ..ai.config_store import get_config

ROOT = Path(__file__).resolve().parent.parent.parent


def sanitize_model_id(model: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "-" for c in model) or "chat"


def opencode_config() -> dict:
    """生成 opencode V1（opencode 1.x）配置。

    说明：
    - provider：OpenAI 兼容大模型（@ai-sdk/openai-compatible），密钥经 {env:APS_LLM_API_KEY} 注入；
    - permission：收紧为只读 + 排产 MCP 工具（禁 bash/edit/write/webfetch）；
    - mcp：本地 stdio 启动 python -m app.agent.mcp_server 暴露排产工具；
    - 人设与规则写在 AGENTS.md，由默认 build agent 加载。
    """
    cfg = get_config()
    model = cfg["llm"]["model"] or "deepseek-chat"
    model_key = sanitize_model_id(model)
    return {
        "$schema": "https://opencode.ai/config.json",
        "model": f"aps/{model_key}",
        "provider": {
            "aps": {
                "name": "APS LLM（由配置页/CLI 管理）",
                "npm": "@ai-sdk/openai-compatible",
                "options": {
                    "baseURL": "{env:APS_LLM_BASE_URL}",
                    "apiKey": "{env:APS_LLM_API_KEY}",
                },
                "models": {
                    model_key: {"name": model},
                },
            }
        },
        "permission": {
            "bash": "deny",
            "edit": "deny",
            "write": "deny",
            "webfetch": "deny",
            "external_directory": "deny",
            "question": "deny",
        },
        "mcp": {
            "aps": {
                "type": "local",
                "command": ["python", "-m", "app.agent.mcp_server"],
                "enabled": True,
            }
        },
    }


def agents_md() -> str:
    return (
        "# AGENTS.md\n\n"
        "本仓库是一个「精密加工 AI 智能排产与进度管控系统」，OpenCode 在此以「数智排产员工」身份工作。\n\n"
        "## 你的职责\n"
        "自动排班排产、控制产能、优化生产链路，并给出开发建议与改进思路。\n\n"
        "## 可用工具（MCP 服务器 aps）\n"
        "- solve_schedule：执行有限产能排产（strategy=auto/balanced/due_date/efficiency/changeover）\n"
        "- get_master_data：设备/人员/产品/工艺/订单台账\n"
        "- get_feasibility / get_warnings / get_risk_radar：交期可行性、三级预警、风险雷达\n"
        "- get_kpi / get_current_schedule / get_versions / diff_versions：排产结果与版本差异\n"
        "- report_progress：工序报工（良品/报废/实际工时）\n"
        "- register_event：登记故障/缺勤/插单等异常，可自动重排\n"
        "- get_capacity / get_oee / get_dispatch / get_strategy_advice：产能、OEE、已发布计划派工、策略\n"
        "- get_order_trace / receive_order / deliver_order：订单追溯、终检后入库与交付\n"
        "- search_documents / read_document / list_documents：检索和读取受控文档，引用路径与行号\n"
        "- propose_document_change：提交文档/结构变更提案，人工审批后生效，不直接覆写\n\n"
        "## 工作规则\n"
        "1. 先查再动：先读取主数据 / 当前排产 / 预警，再决定是否排产或报工。\n"
        "2. 只依据工具返回的真实数据回答，不得编造订单、设备或数字。\n"
        "3. 涉及写操作（生成排产草稿/报工/登记事件/文档提案）前，先向用户说明将做什么。\n"
        "4. 排产只生成草稿，不能绕过提交、审批、发布直接下发；报工仅针对已发布执行基线。\n"
        "5. 文档结论必须给出来源路径和行号；不得读取密钥、数据库、环境配置或越出文档白名单。\n"
        "6. 用简洁中文，先给结论再给依据。\n"
        "7. 不要执行与排产系统无关的 shell / 文件编辑。\n"
    )


def write_project_files(dest: Path | None = None) -> dict:
    dest = dest or ROOT
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "opencode.json").write_text(
        json.dumps(opencode_config(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (dest / "AGENTS.md").write_text(agents_md(), encoding="utf-8")
    return {
        "opencode.json": str(dest / "opencode.json"),
        "AGENTS.md": str(dest / "AGENTS.md"),
        "note": "运行 opencode 前请设置环境变量 APS_LLM_API_KEY / APS_LLM_BASE_URL / APS_LLM_MODEL。",
    }
