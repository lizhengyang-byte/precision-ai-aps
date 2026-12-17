"""AI / 数智员工运行配置：持久化到 data/ai_config.json，环境变量兜底。

配置来源优先级：环境变量（LLM_*）→ 配置文件 ai_config.json → 默认值。
API Key 只落盘、不随读取外泄（读取时打码），避免前端/日志泄露。

多 API 源与路由（类似 ccswitch 的「多套配置一键切换」）：
- `sources`  是若干套连接参数（base_url / api_key / model / 温度 / 超时 / 启用）；
- `routing`  指定主用源 `active` 与备用源 `fallback`，`failover=true` 时主用不可用自动切备用；
- `llm`     旧结构，读取时始终镜像当前主用源，保证老界面与老调用方不受影响。
"""
from __future__ import annotations

import json
import os
import threading
import uuid
from copy import deepcopy
from pathlib import Path

from ..config import DATA_DIR

CONFIG_PATH = Path(os.getenv("APS_AI_CONFIG", "") or (DATA_DIR / "ai_config.json"))
_lock = threading.Lock()

DEFAULTS: dict = {
    "llm": {
        "base_url": os.getenv("LLM_BASE_URL", "https://api.deepseek.com"),
        "api_key": "",
        "model": os.getenv("LLM_MODEL", "deepseek-chat"),
        "temperature": 0.2,
        "timeout": 30.0,
    },
    "sources": [],
    "routing": {"active": "", "fallback": [], "failover": True},
    "agent": {
        "enabled": True,
        "max_rounds": 8,
        "system_prompt": "",
    },
    "opencode": {
        "enabled": True,
        "command": "opencode",
    },
    # 工具开关：name -> bool（缺省视为启用）
    "tools": {},
}


def _deep_merge(base: dict, patch: dict) -> dict:
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def _load() -> dict:
    cfg = deepcopy(DEFAULTS)
    if CONFIG_PATH.exists():
        try:
            _deep_merge(cfg, json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
        except Exception:
            pass
    return cfg


def _save(cfg: dict) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(CONFIG_PATH)


def mask(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "****"
    return f"{secret[:3]}****{secret[-4:]}"


def _as_float(value, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _norm_source(raw: dict, index: int, defaults: dict) -> dict:
    return {
        "id": str(raw.get("id") or f"src{index + 1}"),
        "name": str(raw.get("name") or f"API 源 {index + 1}"),
        "base_url": str(raw.get("base_url") or defaults["base_url"]).rstrip("/"),
        "api_key": str(raw.get("api_key") or ""),
        "model": str(raw.get("model") or defaults["model"]),
        "temperature": _as_float(raw.get("temperature"), defaults["temperature"]),
        "timeout": _as_float(raw.get("timeout"), defaults["timeout"]),
        "enabled": bool(raw.get("enabled", True)),
    }


def _raw_sources(cfg: dict) -> list[dict]:
    """配置文件里的源列表；没配过就按旧 `llm` 块合成一个默认源。"""
    defaults = cfg["llm"]
    raw = cfg.get("sources") or []
    if raw:
        return [_norm_source(item, i, defaults) for i, item in enumerate(raw) if isinstance(item, dict)]
    return [_norm_source({"id": "default", "name": "默认源", **defaults}, 0, defaults)]


def _env_llm() -> dict:
    return {
        "id": "env",
        "name": "环境变量",
        "base_url": os.getenv("LLM_BASE_URL", DEFAULTS["llm"]["base_url"]).rstrip("/"),
        "api_key": os.getenv("LLM_API_KEY", ""),
        "model": os.getenv("LLM_MODEL", DEFAULTS["llm"]["model"]),
        "temperature": DEFAULTS["llm"]["temperature"],
        "timeout": DEFAULTS["llm"]["timeout"],
        "enabled": True,
    }


def _routing(cfg: dict, sources: list[dict]) -> dict:
    raw = cfg.get("routing") or {}
    ids = [s["id"] for s in sources]
    active = str(raw.get("active") or "")
    if active not in ids:
        active = next((s["id"] for s in sources if s["enabled"] and s["api_key"]), ids[0] if ids else "")
    fallback = [str(i) for i in (raw.get("fallback") or []) if str(i) in ids and str(i) != active]
    return {"active": active, "fallback": fallback, "failover": bool(raw.get("failover", True))}


def resolve_route() -> list[dict]:
    """按路由给出可用的源顺序：主用 → 备用 → 其余启用源；failover 关闭时只给主用。"""
    cfg = _load()
    sources = _raw_sources(cfg)
    routing = _routing(cfg, sources)
    by_id = {s["id"]: s for s in sources}
    order = [routing["active"], *routing["fallback"], *[s["id"] for s in sources]]
    out: list[dict] = []
    seen: set[str] = set()
    for sid in order:
        src = by_id.get(sid)
        if not src or not src["enabled"] or not src["api_key"] or sid in seen:
            continue
        seen.add(sid)
        out.append(src)
        if not routing["failover"]:
            break
    if not out:
        env = _env_llm()
        if env["api_key"]:
            out.append(env)
    return out


def resolve_llm() -> dict:
    """返回实际调用使用的 LLM 连接参数（api_key 取明文，供内部调用）。"""
    route = resolve_route()
    if route:
        src = route[0]
        return {
            "id": src["id"],
            "name": src["name"],
            "base_url": src["base_url"],
            "api_key": src["api_key"],
            "model": src["model"],
            "temperature": src["temperature"],
            "timeout": src["timeout"],
        }
    env = _env_llm()
    return {
        "id": env["id"], "name": env["name"], "base_url": env["base_url"], "api_key": env["api_key"],
        "model": env["model"], "temperature": env["temperature"], "timeout": env["timeout"],
    }


def source_by_id(source_id: str) -> dict | None:
    """取某个源的明文参数（用于按源测试连接）。"""
    for src in _raw_sources(_load()):
        if src["id"] == source_id:
            return src
    return None


def llm_available() -> bool:
    return bool(resolve_llm()["api_key"])


def tool_enabled(name: str) -> bool:
    return bool(_load().get("tools", {}).get(name, True))


def get_config(mask_secret: bool = True) -> dict:
    with _lock:
        cfg = _load()
    sources = _raw_sources(cfg)
    routing = _routing(cfg, sources)
    route = resolve_route()
    active = route[0] if route else None

    if active:
        cfg["llm"] = {
            "base_url": active["base_url"],
            "api_key": active["api_key"],
            "model": active["model"],
            "temperature": active["temperature"],
            "timeout": active["timeout"],
        }
    if mask_secret:
        key = cfg["llm"].get("api_key", "")
        cfg["llm"]["api_key"] = mask(key)
        cfg["llm"]["api_key_set"] = bool(key)
        masked = []
        for src in sources:
            item = dict(src)
            item["api_key"] = mask(src["api_key"])
            item["api_key_set"] = bool(src["api_key"])
            masked.append(item)
        sources = masked
    cfg["sources"] = sources
    cfg["routing"] = routing
    return cfg


def _merge_sources(cfg: dict, incoming: list) -> list[dict]:
    """写入源列表：打码或留空的 api_key 视为「不改」，沿用已存的密钥。"""
    existing = {s["id"]: s for s in _raw_sources(cfg)}
    defaults = cfg["llm"]
    out: list[dict] = []
    for i, raw in enumerate(incoming or []):
        if not isinstance(raw, dict):
            continue
        item = dict(raw)
        sid = str(item.get("id") or "").strip() or f"src-{uuid.uuid4().hex[:8]}"
        item["id"] = sid
        key = str(item.get("api_key") or "")
        if not key or "****" in key:
            item["api_key"] = existing.get(sid, {}).get("api_key", "")
        out.append(_norm_source(item, i, defaults))
    return out


def set_config(patch: dict) -> dict:
    with _lock:
        cfg = _load()
        patch = deepcopy(patch or {})
        sources = patch.pop("sources", None)
        routing = patch.pop("routing", None)
        _deep_merge(cfg, patch)
        if sources is not None:
            cfg["sources"] = _merge_sources(cfg, sources)
        if routing is not None:
            cfg["routing"] = {**(cfg.get("routing") or {}), **routing}
        _save(cfg)
    return get_config()


def activate_source(source_id: str) -> dict:
    """把某个源设为当前主用（ccswitch 式一键切换）。"""
    with _lock:
        cfg = _load()
        sources = _raw_sources(cfg)
        ids = [s["id"] for s in sources]
        if source_id not in ids:
            raise KeyError(source_id)
        routing = _routing(cfg, sources)
        cfg["routing"] = {
            "active": source_id,
            "fallback": [i for i in [*routing["fallback"], routing["active"]] if i and i != source_id],
            "failover": routing["failover"],
        }
        _save(cfg)
    return get_config()
