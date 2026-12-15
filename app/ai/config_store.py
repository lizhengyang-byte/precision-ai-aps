"""AI / 数智员工运行配置：持久化到 data/ai_config.json，环境变量兜底。

配置来源优先级：环境变量（LLM_*）→ 配置文件 ai_config.json → 默认值。
API Key 只落盘、不随读取外泄（读取时打码），避免前端/日志泄露。
"""
from __future__ import annotations

import json
import os
import threading
from copy import deepcopy

from ..config import DATA_DIR

CONFIG_PATH = DATA_DIR / "ai_config.json"
_lock = threading.Lock()

DEFAULTS: dict = {
    "llm": {
        "base_url": os.getenv("LLM_BASE_URL", "https://api.deepseek.com"),
        "api_key": "",
        "model": os.getenv("LLM_MODEL", "deepseek-chat"),
        "temperature": 0.2,
        "timeout": 30.0,
    },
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


def get_config(mask_secret: bool = True) -> dict:
    with _lock:
        cfg = _load()
    if mask_secret:
        key = cfg["llm"].get("api_key", "")
        cfg["llm"]["api_key"] = mask(key)
        cfg["llm"]["api_key_set"] = bool(key)
    return cfg


def set_config(patch: dict) -> dict:
    with _lock:
        cfg = _load()
        _deep_merge(cfg, patch)
        _save(cfg)
    return get_config()


def resolve_llm() -> dict:
    """返回实际调用使用的 LLM 连接参数（api_key 取明文，供内部调用）。"""
    cfg = _load()
    llm = cfg["llm"]
    return {
        "base_url": llm.get("base_url") or os.getenv("LLM_BASE_URL", "https://api.deepseek.com"),
        "api_key": llm.get("api_key") or os.getenv("LLM_API_KEY", ""),
        "model": llm.get("model") or os.getenv("LLM_MODEL", "deepseek-chat"),
        "temperature": float(llm.get("temperature", 0.2)),
        "timeout": float(llm.get("timeout", 30.0)),
    }


def llm_available() -> bool:
    return bool(resolve_llm()["api_key"])


def tool_enabled(name: str) -> bool:
    return bool(_load().get("tools", {}).get(name, True))
