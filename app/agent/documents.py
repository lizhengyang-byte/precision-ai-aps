"""受控文档库与检索：白名单文件只读访问，业务文档变更走提案/审批/版本。

查询不落库、不刷新镜像；密钥、数据库、配置和仓库元数据永不进入文档工具。
静态文件的提案获批后只成为受控文档版本，不宣称已经覆写磁盘源文件。
"""
from __future__ import annotations

import re
from pathlib import Path

from sqlalchemy.orm import Session

from .. import models, ops
from ..domain import BusinessRuleError

ROOT = Path(__file__).resolve().parent.parent.parent
ALLOWED_FILES = ("README.md", "CLAUDE.md", "AGENTS.md")
ALLOWED_SUFFIXES = {".md", ".txt"}
MAX_DOCUMENT_BYTES = 512 * 1024
MAX_QUERY_CHARS = 160


def _safe_path(path: str) -> Path:
    raw = str(path or "").strip().replace("\\", "/").lstrip("/")
    if not raw or len(raw) > 255 or "\x00" in raw:
        raise BusinessRuleError("文档路径无效", 400)
    root = ROOT.resolve()
    candidate = (root / raw).resolve(strict=False)
    try:
        rel = candidate.relative_to(root)
    except ValueError as exc:
        raise BusinessRuleError("只能访问项目白名单内的文档", 403) from exc
    normalized = rel.as_posix()
    if candidate.suffix.lower() not in ALLOWED_SUFFIXES:
        raise BusinessRuleError("只允许读取 Markdown/TXT 文档", 403)
    if normalized not in ALLOWED_FILES and not normalized.startswith("docs/"):
        raise BusinessRuleError("只能访问 README、项目说明或 docs/ 下的文档", 403)
    # resolve 后再验证白名单，符号链接也不能把 docs/ 指到私密目录。
    return candidate


def _title(text: str, fallback: str) -> str:
    return next((line.lstrip("# ").strip() for line in text.splitlines() if line.startswith("#")), fallback)[:200]


def _static_text(path: str) -> tuple[str, str] | None:
    file_path = _safe_path(path)
    if not file_path.is_file():
        return None
    # is_file + 白名单已排除目录穿越；大小在打开前和读取后都检查。
    if file_path.stat().st_size > MAX_DOCUMENT_BYTES:
        raise BusinessRuleError("文档超过 512KB 限制", 413)
    text = file_path.read_text(encoding="utf-8", errors="replace")
    if len(text.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise BusinessRuleError("文档超过 512KB 限制", 413)
    return text, _title(text, path)


def _static_paths() -> list[str]:
    paths = list(ALLOWED_FILES)
    docs = ROOT / "docs"
    if docs.is_dir():
        for item in docs.rglob("*"):
            if item.suffix.lower() not in ALLOWED_SUFFIXES:
                continue
            resolved = item.resolve()
            try:
                rel = resolved.relative_to(ROOT.resolve()).as_posix()
            except ValueError:
                continue
            if rel.startswith("docs/") and item.is_file():
                paths.append(rel)
    return sorted(set(paths))


def _approved_rows(db: Session) -> dict[str, models.ProductionDocument]:
    rows = (db.query(models.ProductionDocument)
            .filter(models.ProductionDocument.status == "approved")
            .order_by(models.ProductionDocument.path, models.ProductionDocument.revision.desc())
            .all())
    result: dict[str, models.ProductionDocument] = {}
    for row in rows:
        _safe_path(row.path)
        result.setdefault(row.path, row)
    return result


def _effective_content(row: models.ProductionDocument | None, path: str) -> tuple[str, str, int, int | None]:
    """白名单文件实时读取；已有人工修订的受控业务文档以已批准版本为准。"""
    live = _static_text(path) if path in ALLOWED_FILES or path.startswith("docs/") else None
    if row is None:
        if live is None:
            raise BusinessRuleError("文档不存在或尚未登记", 404)
        return live[0], live[1], 0, None
    if row.revision == 1 and not row.created_by and live is not None:
        return live[0], live[1], row.revision, row.id
    return row.content, row.title, row.revision, row.id


def _serialize(row: models.ProductionDocument, include_content: bool = False) -> dict:
    result = {
        "id": row.id,
        "path": row.path,
        "revision": row.revision,
        "title": row.title,
        "status": row.status,
        "change_note": row.change_note,
        "created_by": row.created_by,
        "created_at": row.created_at.isoformat(timespec="seconds") if row.created_at else None,
        "reviewed_by": row.reviewed_by,
        "reviewed_at": row.reviewed_at.isoformat(timespec="seconds") if row.reviewed_at else None,
    }
    if include_content:
        result["content"] = row.content
        result["proposed_content"] = row.proposed_content
    return result


def list_documents(db: Session) -> list[dict]:
    """只读列出当前有效版本；绝不为了查询而 commit 或同步镜像。"""
    rows = _approved_rows(db)
    paths = sorted(set(rows) | set(_static_paths()))
    pending = {
        r.path: r.revision for r in db.query(models.ProductionDocument)
        .filter(models.ProductionDocument.status == "proposed").all()
    }
    result = []
    for path in paths:
        content, title, revision, row_id = _effective_content(rows.get(path), path)
        row = rows.get(path)
        item = _serialize(row) if row else {
            "id": None, "path": path, "revision": revision, "title": title,
            "status": "approved", "change_note": "", "created_by": "system",
            "created_at": None, "reviewed_by": None, "reviewed_at": None,
        }
        item.update(id=row_id, revision=revision, title=title, lines=len(content.splitlines()),
                    pending_revision=pending.get(path), source="controlled")
        result.append(item)
    return result


def search_documents(db: Session, query: str, limit: int = 8) -> dict:
    if len(query or "") > MAX_QUERY_CHARS:
        raise BusinessRuleError(f"检索关键词不能超过 {MAX_QUERY_CHARS} 字", 400)
    terms = [t.casefold() for t in re.split(r"\s+", (query or "").strip()) if t]
    if not terms:
        raise BusinessRuleError("检索关键词不能为空", 400)
    limit = max(1, min(int(limit), 20))
    rows = _approved_rows(db)
    results = []
    for path in sorted(set(rows) | set(_static_paths())):
        content, title, _, _ = _effective_content(rows.get(path), path)
        heading = ""
        for number, line in enumerate(content.splitlines(), 1):
            if line.lstrip().startswith("#"):
                heading = line.lstrip("# ").strip()
            folded = f"{heading}\n{line}".casefold()
            if not all(term in folded for term in terms):
                continue
            results.append({
                "path": path, "title": title, "line": number, "snippet": line.strip()[:500],
                "source": f"{path}#L{number}", "score": sum(folded.count(term) for term in terms),
            })
    results.sort(key=lambda r: (-r["score"], r["path"], r["line"]))
    return {"query": query, "total": len(results), "matches": results[:limit]}


def read_document(db: Session, path: str, offset: int = 1, limit: int = 160) -> dict:
    _safe_path(path)
    content, title, revision, _ = _effective_content(_approved_rows(db).get(path), path)
    lines = content.splitlines()
    offset = max(1, int(offset))
    limit = max(1, min(int(limit), 400))
    selected = lines[offset - 1:offset - 1 + limit]
    return {
        "path": path, "title": title, "revision": revision, "offset": offset,
        "returned_lines": len(selected), "total_lines": len(lines),
        "has_more": offset - 1 + limit < len(lines),
        "content": "\n".join(f"{offset + i}: {line}" for i, line in enumerate(selected)),
    }


def create_document(db: Session, path: str, title: str, content: str,
                    created_by: str = "", links: list[dict] | None = None) -> dict:
    if not content.strip():
        raise BusinessRuleError("文档内容不能为空", 400)
    if len(content.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise BusinessRuleError("文档超过 512KB 限制", 400)
    if not path.startswith("docs/"):
        raise BusinessRuleError("新业务文档只能建在 docs/ 下；项目规则文件不可由 AI 覆写", 403)
    _safe_path(path)
    if db.query(models.ProductionDocument).filter(models.ProductionDocument.path == path).first():
        raise BusinessRuleError("该文档路径已存在，请使用变更提案")
    row = models.ProductionDocument(path=path, revision=1, title=title.strip()[:200] or path,
                                    content=content, status="approved", created_by=created_by)
    db.add(row)
    db.flush()
    for link in links or []:
        kind = str(link.get("entity_type") or "")
        code = str(link.get("entity_code") or "").strip()
        if kind not in ("order", "product", "routing", "machine") or not code:
            raise BusinessRuleError("文档关联类型或编号无效", 400)
        db.add(models.DocumentLink(document_id=row.id, entity_type=kind, entity_code=code))
    db.commit()
    return {"document": _serialize(row)}


def propose_change(db: Session, path: str, content: str, note: str, created_by: str = "", actor=None) -> dict:
    if not content.strip() or not note.strip():
        raise BusinessRuleError("拟议内容和变更原因不能为空", 400)
    if len(content.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise BusinessRuleError("文档超过 512KB 限制", 400)
    _safe_path(path)
    rows = (db.query(models.ProductionDocument).filter(models.ProductionDocument.path == path)
            .order_by(models.ProductionDocument.revision.desc()).all())
    if any(r.status == "proposed" for r in rows):
        raise BusinessRuleError("该文档已有待审批提案，请先处理现有提案")
    approved = next((r for r in rows if r.status == "approved"), None)
    base_content, title, base_revision, _ = _effective_content(approved, path)
    row = models.ProductionDocument(path=path, revision=base_revision + 1, title=title,
                                    content=base_content, proposed_content=content, status="proposed",
                                    change_note=note.strip(), created_by=created_by)
    db.add(row)
    db.flush()
    ops.add_audit(db, actor, "document.proposed", f"{path}#R{row.revision}", {"note": note})
    db.commit()
    return {"proposal": _serialize(row, include_content=True),
            "message": "已保存变更提案，需人工审批后才成为有效文档；原文件未被改写"}


def review_change(db: Session, proposal_id: int, approve: bool, reviewer: str = "", actor=None) -> dict:
    from datetime import datetime
    from difflib import unified_diff

    row = db.get(models.ProductionDocument, proposal_id)
    if row is None or row.status != "proposed":
        raise BusinessRuleError("待审批文档提案不存在", 404)
    diff = "\n".join(unified_diff(row.content.splitlines(), (row.proposed_content or "").splitlines(),
                                  fromfile=row.path, tofile=f"{row.path}#R{row.revision}", lineterm=""))
    if approve:
        row.content = row.proposed_content
        row.proposed_content = ""
        row.status = "approved"
        for previous in db.query(models.ProductionDocument).filter(
                models.ProductionDocument.path == row.path,
                models.ProductionDocument.id != row.id,
                models.ProductionDocument.status == "approved"):
            previous.status = "superseded"
    else:
        row.status = "rejected"
    row.reviewed_by = reviewer
    row.reviewed_at = datetime.now()
    ops.add_audit(db, actor, "document.reviewed", f"{row.path}#R{row.revision}",
                  {"approved": bool(approve), "source_file_updated": False})
    db.commit()
    return {"document": _serialize(row, include_content=True), "diff": diff[:100_000],
            "source_file_updated": False,
            "message": "受控文档版本已审批；磁盘源文件未自动改写"}
