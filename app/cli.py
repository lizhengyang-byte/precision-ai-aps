"""数智员工 CLI：终端控制系统，直接调用排产内核（无需起 Web 服务）。

用法示例：
    python -m app.cli init                     # 首次灌入演示数据
    python -m app.cli solve --strategy auto    # 执行排产
    python -m app.cli kpi                      # 查看 KPI
    python -m app.cli warnings                 # 三级交期预警
    python -m app.cli master orders            # 查看订单台账
    python -m app.cli config set --api-key sk-xxx --model deepseek-chat
    python -m app.cli config test              # 测试 LLM 连通性
    python -m app.cli agent ask "现在最该担心哪张订单？"
    python -m app.cli agent export-opencode    # 生成 opencode.json + AGENTS.md
    python -m app.cli agent opencode "帮我排一次产"   # 交给 opencode 执行
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import click

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from .database import SessionLocal, init_db  # noqa: E402
from .seed import seed_if_empty  # noqa: E402


def _db(seed: bool = True):
    init_db()
    db = SessionLocal()
    if seed:
        seed_if_empty(db)
    return db


def _dump(obj) -> None:
    click.echo(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def _tool(name: str, params: dict | None = None) -> dict:
    from .agent.tools import WRITE_TOOLS, execute_tool
    from .models_ext import User

    db = _db()
    try:
        user = None
        if name in WRITE_TOOLS:
            username = os.getenv("APS_CLI_USERNAME", "").strip()
            user = db.query(User).filter(User.username == username, User.active.is_(True)).first()
            if user is None:
                return {"error": "写操作需要 APS_CLI_USERNAME 指向有效账号；未认证不会以管理员执行"}
        return execute_tool(name, db, params or {}, user=user)
    finally:
        db.close()


@click.group()
def cli() -> None:
    """精密加工数智员工 CLI：排产、主数据、预警、报工、AI 配置与智能体。"""


# ---------------------------------------------------------------- 数据 / 排产

@cli.command()
def init() -> None:
    """初始化数据库并灌入一木乐业演示数据（幂等，仅空库时灌数）。"""
    db = _db(seed=False)
    try:
        created = seed_if_empty(db)
    finally:
        db.close()
    click.echo("演示数据已就绪" if created else "数据库已有数据，跳过灌数")


@cli.command()
@click.option("--strategy", type=click.Choice(["auto", "balanced", "due_date", "efficiency", "changeover"]), default="auto")
@click.option("--time-limit", type=float, default=20.0, help="求解时间上限（秒）")
@click.option("--note", default="CLI 排产", help="排产备注")
@click.option("--no-freeze", is_flag=True, help="不冻结已开工/临近工序")
def solve(strategy: str, time_limit: float, note: str, no_freeze: bool) -> None:
    """执行一次有限产能排产。"""
    v = _tool("solve_schedule", {"strategy": strategy, "time_limit": time_limit, "note": note, "freeze": not no_freeze})
    k = v.get("metrics", {}).get("kpis", {})
    click.echo(f"版本 #{v.get('id')} | 策略 {v.get('strategy')} | 求解器 {v.get('solver')} | 用时 {v.get('solve_seconds')}s")
    click.echo(f"订单 {k.get('orders_total')} 张，按期 {k.get('orders_on_time')} 张，拖期 {k.get('orders_late')} 张，按期率 {k.get('on_time_rate', 0):.0%}")
    click.echo(f"完工跨度 {k.get('makespan_hours')} 工时，瓶颈 {k.get('bottleneck', {}).get('code')} 利用率 {k.get('bottleneck', {}).get('utilization', 0):.0%}")
    for w in v.get("metrics", {}).get("warnings", [])[:5]:
        click.echo("警告：", w)


@cli.command()
@click.argument("kind", type=click.Choice(["machines", "workers", "products", "orders", "all"]), default="all")
def master(kind: str) -> None:
    """查看主数据（设备/人员/产品/订单）。"""
    data = _tool("get_master_data")
    if kind != "all":
        _dump(data.get(kind, []))
        return
    click.echo(f"设备 {len(data['machines'])} 台 / 人员 {len(data['workers'])} 名 / 产品 {len(data['products'])} 个 / 订单 {len(data['orders'])} 张")
    for m in data["machines"][:8]:
        click.echo(f"  {m['code']:<14} {m['name']}  {m.get('workshop', '')}  状态 {m['status']}")


@cli.command()
def feasibility() -> None:
    """交期可行性测算（无限产能）。"""
    _dump(_tool("get_feasibility"))


@cli.command()
def warnings() -> None:
    """三级交期预警（红/黄/橙）。"""
    data = _tool("get_warnings")
    click.echo(f"红 {data['summary']['red']} / 黄 {data['summary']['yellow']} / 橙 {data['summary']['orange']}")
    for item in data["red"]:
        click.echo(f"  [红] {item['production_no']} {item['reason']}")


@cli.command()
def radar() -> None:
    """交付风险雷达。"""
    _dump(_tool("get_risk_radar"))


@cli.command()
def kpi() -> None:
    """当前版本 KPI。"""
    data = _tool("get_kpi")
    k = data.get("kpis", {})
    if not k:
        click.echo("暂无排产版本，请先 `python -m app.cli solve`")
        return
    click.echo(f"版本 #{data['version'].get('id')} | 按期率 {k.get('on_time_rate', 0):.0%} | 拖期 {k.get('orders_late')} 单 | 任务完成率 {data.get('progress', {}).get('progress_rate', 0):.0%}")
    _dump(k)


@cli.command()
def schedule() -> None:
    """当前排产版本 + 工序任务。"""
    _dump(_tool("get_current_schedule"))


@cli.command()
def versions() -> None:
    """历史排产版本。"""
    data = _tool("get_versions")
    for v in data.get("versions", []):
        click.echo(f"#{v['id']}  {v['strategy']:<12} {v['solver']:<10} {v['created_at']}  按期率 {v['metrics'].get('kpis', {}).get('on_time_rate', 0):.0%}")


@cli.command()
@click.option("--base", type=int, required=True)
@click.option("--target", type=int, required=True)
def diff(base: int, target: int) -> None:
    """对比两个版本的工序差异。"""
    _dump(_tool("diff_versions", {"base": base, "target": target}))


@cli.command()
@click.option("--assignment-id", type=int, required=True)
@click.option("--good", type=int, required=True, help="良品数")
@click.option("--scrap", type=int, default=0, help="报废数")
@click.option("--minutes", type=int, default=None, help="实际工时（分钟）")
@click.option("--status", type=click.Choice(["planned", "doing", "done"]), default=None)
@click.option("--operator", default="", help="报工人员")
@click.option("--note", default="")
def report(assignment_id: int, good: int, scrap: int, minutes: int | None, status: str | None, operator: str, note: str) -> None:
    """工序报工（良品/报废/实际工时）。"""
    params = {"assignment_id": assignment_id, "good_qty": good, "scrap_qty": scrap}
    if minutes is not None:
        params["actual_minutes"] = minutes
    if status:
        params["status"] = status
    if operator:
        params["operator_name"] = operator
    if note:
        params["note"] = note
    _dump(_tool("report_progress", params))


@cli.command()
@click.option("--kind", type=click.Choice(["breakdown", "leave", "maintenance", "insert", "quantity", "outsource"]), required=True)
@click.option("--message", default="", help="事件描述")
@click.option("--minutes", type=int, default=None, help="持续分钟数")
@click.option("--machine", default="", help="设备编号（故障/保养）")
@click.option("--worker", default="", help="人员姓名（缺勤）")
@click.option("--no-reschedule", is_flag=True, help="登记后不自动重排")
def event(kind: str, message: str, minutes: int | None, machine: str, worker: str, no_reschedule: bool) -> None:
    """登记现场异常事件，可自动触发重排。"""
    params = {"kind": kind, "message": message, "auto_reschedule": not no_reschedule}
    if minutes:
        params["duration_minutes"] = minutes
    if machine:
        params["machine_code"] = machine
    if worker:
        params["worker_name"] = worker
    _dump(_tool("register_event", params))


@cli.command()
@click.option("--days", type=int, default=7)
def capacity(days: int) -> None:
    """未来 N 天产能负荷预测。"""
    _dump(_tool("get_capacity", {"days": days}))


@cli.command()
def oee() -> None:
    """设备与整体 OEE。"""
    _dump(_tool("get_oee"))


@cli.command()
@click.option("--day", default=None, help="派工日期 YYYY-MM-DD")
def dispatch(day: str | None) -> None:
    """当日派工单。"""
    _dump(_tool("get_dispatch", {"day": day}))


@cli.command()
def advice() -> None:
    """排产策略推荐。"""
    _dump(_tool("get_strategy_advice"))


# ---------------------------------------------------------------- 配置

@cli.group()
def config() -> None:
    """管理 LLM / 智能体 / opencode 配置（写入 data/ai_config.json）。"""


@config.command("get")
def config_get() -> None:
    """查看当前配置（API Key 打码）。"""
    from .ai.config_store import get_config
    _dump(get_config())


@config.command("set")
@click.option("--base-url", default=None, help="LLM Base URL（OpenAI 兼容）")
@click.option("--api-key", default=None, help="LLM API Key")
@click.option("--model", default=None, help="模型名")
@click.option("--temperature", type=float, default=None)
@click.option("--timeout", type=float, default=None)
@click.option("--max-rounds", type=int, default=None, help="智能体最大工具轮次")
@click.option("--opencode", default=None, help="opencode 可执行文件名/路径")
def config_set(base_url: str | None, api_key: str | None, model: str | None,
               temperature: float | None, timeout: float | None,
               max_rounds: int | None, opencode: str | None) -> None:
    """写入配置项（缺省参数保持不变）。"""
    from .ai.config_store import set_config
    llm_patch = {}
    if base_url:
        llm_patch["base_url"] = base_url
    if api_key:
        llm_patch["api_key"] = api_key
    if model:
        llm_patch["model"] = model
    if temperature is not None:
        llm_patch["temperature"] = temperature
    if timeout is not None:
        llm_patch["timeout"] = timeout
    patch = {}
    if llm_patch:
        patch["llm"] = llm_patch
    if max_rounds is not None:
        patch.setdefault("agent", {})["max_rounds"] = max_rounds
    if opencode:
        patch.setdefault("opencode", {})["command"] = opencode
    if not patch:
        click.echo("未提供任何配置项")
        return
    _dump(set_config(patch))
    click.echo("已保存，配置生效于后续命令 / 请求。")


@config.command("test")
@click.option("--message", default="请回复「连接成功」四个字。")
def config_test(message: str) -> None:
    """测试 LLM 连通性。"""
    from .ai import llm
    from .ai.config_store import llm_available, resolve_llm
    if not llm_available():
        click.echo("未配置 API Key（`aps config set --api-key ...`）")
        return
    reply = llm.chat([{"role": "user", "content": message}], timeout=15)
    if reply is None:
        click.echo("连接失败：请检查 base_url / api_key / 网络。")
        return
    click.echo(f"连接成功（模型 {resolve_llm()['model']}）：{reply}")


# ---------------------------------------------------------------- 智能体

@cli.group()
def agent() -> None:
    """数智员工：本地智能体 / opencode / 工具导出。"""


@agent.command("ask")
@click.argument("text")
def agent_ask(text: str) -> None:
    """本地智能体问答（OpenAI 工具调用，无需 opencode）。"""
    from .agent.loop import run_agent
    db = _db()
    try:
        result = run_agent(db, text)
    finally:
        db.close()
    click.echo(result["reply"])
    for step in result.get("trace", []):
        click.echo(f"  · 调用工具 {step['tool']}({json.dumps(step['args'], ensure_ascii=False, default=str)})")


@agent.command("tools")
def agent_tools() -> None:
    """列出数智员工可用工具。"""
    from .agent.tools import TOOLS
    for t in TOOLS:
        mark = "写" if not t.read_only else "读"
        state = "启用" if t.enabled() else "停用"
        click.echo(f"[{state}][{mark}] {t.name:<20} {t.description}")


@agent.command("export-opencode")
@click.option("--dir", "dest", type=click.Path(file_okay=False), default=None, help="输出目录（默认项目根）")
def agent_export_opencode(dest: str | None) -> None:
    """生成 opencode.json + AGENTS.md，落地到 opencode。"""
    from .agent import opencode_gen
    out = opencode_gen.write_project_files(Path(dest) if dest else None)
    click.echo(f"已生成：{out['opencode.json']}")
    click.echo(f"已生成：{out['AGENTS.md']}")
    click.echo(out["note"])


@agent.command("opencode")
@click.argument("text")
def agent_opencode(text: str) -> None:
    """把指令交给 opencode 数智员工执行（需已安装 opencode）。"""
    from .agent import opencode_gen
    from .ai.config_store import get_config, resolve_llm

    llm = resolve_llm()
    if not llm["api_key"]:
        click.echo("未配置 API Key（`aps config set --api-key ...`）")
        return
    opencode_gen.write_project_files()
    cmd = (get_config().get("opencode", {}).get("command")) or "opencode"
    env = os.environ.copy()
    env["APS_LLM_API_KEY"] = llm["api_key"]
    env["APS_LLM_BASE_URL"] = llm["base_url"]
    env["APS_LLM_MODEL"] = llm["model"]
    try:
        proc = subprocess.run([cmd, "run", "--auto", text],
                              cwd=str(opencode_gen.ROOT), env=env,
                              capture_output=True, text=True, timeout=900)
    except FileNotFoundError:
        click.echo(f"未找到 {cmd}，请先安装 opencode：npm i -g opencode-ai")
        return
    if proc.stdout:
        click.echo(proc.stdout)
    if proc.stderr:
        click.echo(proc.stderr, err=True)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    cli()
