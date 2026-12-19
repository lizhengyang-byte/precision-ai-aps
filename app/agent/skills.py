"""技能库：数智员工可复用能力的持久化、目录生成与导入解析。

一个 skill = 一段可复用方法/流程（name / title / description / instructions），
可由数智员工在对话里自主新建（``create_skill`` 工具），或由用户导入（REST API）。
技能库是全局共享的——注入到内置智能体循环的系统提示里，让模型在遇到匹配任务时
按「执行指引」来做，从而把一次性经验沉淀成可复用的能力。
"""
from __future__ import annotations

import json
import re
from datetime import datetime

from sqlalchemy.orm import Session

from ..models_ext import AgentSkill

NAME_MAX = 64
TITLE_MAX = 120
DESC_MAX = 4000
INSTR_MAX = 40000
CATEGORY_MAX = 32

# 注入系统提示时对目录做限制，避免撑爆上下文
_CATALOG_MAX_SKILLS = 30
_CATALOG_INSTR_LIMIT = 3000


def normalize_name(name: str) -> str:
    """把任意字符串规范成技能标识 slug：保留中文/字母/数字/下划线，其余转连字符。"""
    s = re.sub(r"[^\w-]+", "-", (name or "").strip(), flags=re.UNICODE)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s[:NAME_MAX].lower()


def _validate(name: str, title: str, description: str, instructions: str, category: str) -> str | None:
    if not normalize_name(name):
        return "技能缺少有效的 name（标识）"
    if not (instructions or "").strip():
        return "技能缺少执行指引（instructions）"
    if len(instructions or "") > INSTR_MAX:
        return f"执行指引过长（最多 {INSTR_MAX} 字）"
    if len(description or "") > DESC_MAX:
        return f"用途说明过长（最多 {DESC_MAX} 字）"
    if len(title or "") > TITLE_MAX:
        return f"名称过长（最多 {TITLE_MAX} 字）"
    return None


def list_skills(db: Session, enabled_only: bool = False, category: str | None = None) -> list[AgentSkill]:
    q = db.query(AgentSkill)
    if enabled_only:
        q = q.filter(AgentSkill.enabled.is_(True))
    if category:
        q = q.filter(AgentSkill.category == category)
    return q.order_by(AgentSkill.category, AgentSkill.name).all()


def get_skill(db: Session, ident) -> AgentSkill | None:
    """按 id 或 name 取技能。"""
    if isinstance(ident, int) or (isinstance(ident, str) and ident.isdigit()):
        row = db.get(AgentSkill, int(ident))
        if row:
            return row
    name = normalize_name(str(ident))
    if name:
        return db.query(AgentSkill).filter(AgentSkill.name == name).first()
    return None


def _apply(row: AgentSkill, *, name: str, title: str, description: str, instructions: str,
           category: str) -> None:
    row.name = normalize_name(name)
    row.title = (title or "").strip()[:TITLE_MAX] or row.name
    row.description = (description or "").strip()
    row.instructions = (instructions or "").strip()
    row.category = (category or "通用").strip()[:CATEGORY_MAX] or "通用"
    row.updated_at = datetime.now()


def create_skill(db: Session, *, name: str, title: str = "", description: str = "",
                 instructions: str = "", category: str = "通用", source: str = "created",
                 created_by: str = "", enabled: bool = True, actor=None, audit_action: str = "",
                 audit_ip: str = "") -> tuple[AgentSkill | None, str | None]:
    """新建技能；同名（slug 相同）时覆盖更新（幂等，方便数智员工反复沉淀）。"""
    err = _validate(name, title, description, instructions, category)
    if err:
        return None, err
    slug = normalize_name(name)
    existing = db.query(AgentSkill).filter(AgentSkill.name == slug).first()
    if existing:
        _apply(existing, name=slug, title=title, description=description,
               instructions=instructions, category=category)
        existing.enabled = enabled
        row = existing
    else:
        row = AgentSkill(name=slug, source=source, created_by=created_by, enabled=enabled)
        _apply(row, name=slug, title=title, description=description,
               instructions=instructions, category=category)
        db.add(row)
    if actor is not None:
        from .. import ops

        db.flush()
        ops.add_audit(db, actor, audit_action or "agent.tool.create_skill", "create_skill", {"name": slug}, audit_ip)
    db.commit()
    db.refresh(row)
    return row, None


def update_skill(db: Session, ident, actor=None, audit_ip: str = "", **fields) -> tuple[AgentSkill | None, str | None]:
    row = get_skill(db, ident)
    if row is None:
        return None, "技能不存在"
    merged = {
        "name": fields.get("name", row.name),
        "title": fields.get("title", row.title),
        "description": fields.get("description", row.description),
        "instructions": fields.get("instructions", row.instructions),
        "category": fields.get("category", row.category),
    }
    err = _validate(merged["name"], merged["title"], merged["description"],
                    merged["instructions"], merged["category"])
    if err:
        return None, err
    # 改名后不能与其它技能冲突
    new_slug = normalize_name(merged["name"])
    clash = db.query(AgentSkill).filter(AgentSkill.name == new_slug, AgentSkill.id != row.id).first()
    if clash:
        return None, f"技能标识 {new_slug} 已被占用"
    if "enabled" in fields:
        row.enabled = bool(fields["enabled"])
        fields.pop("enabled")
    _apply(row, **merged)
    if actor is not None:
        from .. import ops

        ops.add_audit(db, actor, "ai.skill.update", str(row.id), {"name": row.name}, audit_ip)
    db.commit()
    db.refresh(row)
    return row, None


def delete_skill(db: Session, ident, actor=None, audit_action: str = "", audit_ip: str = "") -> bool:
    row = get_skill(db, ident)
    if row is None:
        return False
    name = row.name
    db.delete(row)
    if actor is not None:
        from .. import ops

        ops.add_audit(db, actor, audit_action or "agent.tool.delete_skill", "delete_skill", {"name": name}, audit_ip)
    db.commit()
    return True


def serialize(skill: AgentSkill) -> dict:
    return {
        "id": skill.id,
        "name": skill.name,
        "title": skill.title,
        "description": skill.description,
        "instructions": skill.instructions,
        "category": skill.category,
        "source": skill.source,
        "enabled": skill.enabled,
        "created_by": skill.created_by,
        "created_at": skill.created_at.isoformat(timespec="minutes") if skill.created_at else None,
        "updated_at": skill.updated_at.isoformat(timespec="minutes") if skill.updated_at else None,
    }


def skill_catalog(db: Session) -> str:
    """生成注入系统提示的技能目录文本；无技能时返回空串。"""
    rows = list_skills(db, enabled_only=True)[:_CATALOG_MAX_SKILLS]
    if not rows:
        return ""
    blocks = [
        "【可用技能】下面是从技能库加载的可复用方法。当用户的任务与某个技能匹配时，"
        "严格按其「执行指引」执行，并在回复末尾说明使用了哪个技能；不匹配时忽略。"
    ]
    for s in rows:
        instr = s.instructions or ""
        if len(instr) > _CATALOG_INSTR_LIMIT:
            instr = instr[:_CATALOG_INSTR_LIMIT] + "\n…（指引过长已截断）"
        blocks.append(f"### 技能 {s.name}：{s.title}\n用途：{s.description or '（无）'}\n执行指引：\n{instr}")
    blocks.append(
        "如需把新的可复用方法沉淀下来，用 create_skill 工具自主新建或更新技能；"
        "用 list_skills 查看现有技能；用 delete_skill 删除不再需要的技能。"
    )
    return "\n\n".join(blocks)


# ---------------------------------------------------------------- 导入解析

def _parse_frontmatter(fm: str) -> dict:
    data: dict = {}
    for line in fm.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip().strip('"\'')
        v = v.strip().strip('"\'')
        if k and v:
            data[k] = v
    return data


def _parse_import_text(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        return {}
    # 1) JSON
    if text.startswith("{"):
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                return obj
        except Exception:  # noqa: BLE001
            pass
    # 2) Markdown frontmatter（--- 元信息 --- 正文）
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.DOTALL)
    if m:
        fm, body = m.group(1), m.group(2).strip()
        data = _parse_frontmatter(fm)
        if body:
            data.setdefault("instructions", body)
        return data
    # 3) 纯文本：首行作标题，全文作执行指引
    first = next((ln.lstrip("# \t").strip() for ln in text.splitlines() if ln.strip()), "")
    return {"title": first, "instructions": text}


def import_skill(db: Session, payload, created_by: str = "", actor=None,
                 audit_ip: str = "") -> tuple[AgentSkill | None, str | None]:
    """导入技能：payload 可以是 dict（结构化）或 str（JSON / Markdown / 纯文本）。"""
    data = payload
    if isinstance(payload, str):
        data = _parse_import_text(payload)
    if not isinstance(data, dict):
        return None, "无法解析技能定义（需 JSON / Markdown / 纯文本）"
    name = str(data.get("name") or "")
    title = str(data.get("title") or "")
    description = str(data.get("description") or "")
    instructions = str(data.get("instructions") or "")
    category = str(data.get("category") or "通用")
    if not instructions.strip() and isinstance(payload, str):
        instructions = payload.strip()
    if not name:
        name = normalize_name(title)
    if not name:
        return None, "技能缺少 name（标识），且无法从标题生成"
    return create_skill(db, name=name, title=title, description=description,
                        instructions=instructions, category=category,
                        source="imported", created_by=created_by, actor=actor,
                        audit_action="ai.skill.import", audit_ip=audit_ip)
