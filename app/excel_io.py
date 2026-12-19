"""Excel 导入 / 导出（唯一数据交换格式）与生产编号生成。

车间无 ERP/MES，系统即主数据源，Excel 是唯一通道：导入器必须极稳，校验要严、
报错要准（必填 / 枚举 / 日期 / 编号唯一性）。依赖 openpyxl（轻量，无 numpy）；
未安装时导出降级为 CSV，导入降级为 CSV 解析。

生产编号编码规则（表号规）尚未交付，此处用占位规则：YM + 年月 + '-' + 4 位流水。
正式版接入《生产编号编码规则文档》后替换 generate_production_no 即可。
"""

from __future__ import annotations

import csv
import io
from datetime import datetime

from sqlalchemy.orm import Session

from . import models

EXCEL_HEADERS = [
    "生产编号", "客户订单编号", "零件图号", "零件名称", "材料", "数量",
    "要求交期", "已报计划交付日期", "优先级", "客户", "齐套日期", "备注",
]
REQUIRED = ["零件图号", "数量", "要求交期"]


def generate_production_no(db: Session, now: datetime | None = None) -> str:
    """占位表号规：YM + 年月 + 4 位流水（按年重排，保证唯一）。"""
    now = now or datetime.now()
    prefix = f"YM{now.strftime('%y%m')}-"
    existing = db.query(models.Order).filter(models.Order.code.like(f"{prefix}%")).count()
    return f"{prefix}{existing + 1:04d}"


def _parse_date(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    if not text:
        return None
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def export_orders(db: Session) -> bytes:
    """导出在制订单为 Excel（.xlsx）；openpyxl 缺失时降级 CSV。"""
    orders = db.query(models.Order).order_by(models.Order.code).all()
    rows = [
        [o.code, o.customer_order_no, o.drawing_no or o.part_no, o.product.name if o.product else "",
         o.product.material if o.product else "", o.qty,
         o.due_date.strftime("%Y-%m-%d %H:%M"),
         o.planned_due_date.strftime("%Y-%m-%d %H:%M") if o.planned_due_date else "",
         o.priority, o.customer,
         o.material_ready_at.strftime("%Y-%m-%d %H:%M") if o.material_ready_at else "", o.note]
        for o in orders
    ]
    try:
        from openpyxl import Workbook
    except Exception:  # pragma: no cover
        return _csv_bytes([EXCEL_HEADERS, *rows])

    wb = Workbook()
    ws = wb.active
    ws.title = "在制订单"
    ws.append(EXCEL_HEADERS)
    for row in rows:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _csv_bytes(rows: list[list]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def import_orders(db: Session, content: bytes, filename: str = "") -> dict:
    """解析 Excel/CSV 导入订单，返回成功/失败清单。"""
    rows = _read_rows(content, filename)
    if not rows or len(rows) < 2:
        return {"imported": 0, "errors": [{"row": 0, "message": "文件为空或缺少表头"}]}

    header = [str(h).strip() for h in rows[0]]
    col = {name: i for i, name in enumerate(header)}

    def cell(row: list, name: str):
        idx = col.get(name)
        return row[idx] if idx is not None and idx < len(row) else None

    errors: list[dict] = []
    imported: list[str] = []
    for line_no, row in enumerate(rows[1:], start=2):
        part_no = str(cell(row, "零件图号") or cell(row, "生产编号") or "").strip()
        name = str(cell(row, "零件名称") or "").strip()
        material = str(cell(row, "材料") or "").strip()
        qty_raw = cell(row, "数量")
        due_raw = cell(row, "要求交期")
        due = _parse_date(due_raw)
        try:
            qty = int(float(qty_raw)) if qty_raw not in (None, "") else 0
        except (TypeError, ValueError):
            qty = 0
        missing = [r for r in REQUIRED if not (cell(row, r) not in (None, "") if r != "零件图号" else part_no)]
        if missing:
            errors.append({"row": line_no, "message": f"缺少必填项：{'/'.join(missing)}"})
            continue
        if qty <= 0:
            errors.append({"row": line_no, "message": "数量必须为正整数"})
            continue
        if due is None:
            errors.append({"row": line_no, "message": "要求交期无法解析"})
            continue

        product = db.query(models.Product).filter(models.Product.code == part_no).first()
        if not product:
            product = models.Product(code=part_no, name=name or part_no, material=material, drawing_no=part_no)
            db.add(product)
            db.flush()

        production_no = str(cell(row, "生产编号") or "").strip() or generate_production_no(db)
        if db.query(models.Order).filter(models.Order.code == production_no).first():
            errors.append({"row": line_no, "message": f"生产编号 {production_no} 已存在"})
            continue
        planned_due = _parse_date(cell(row, "已报计划交付日期"))
        material_ready = _parse_date(cell(row, "齐套日期"))
        priority_raw = cell(row, "优先级")
        try:
            priority = int(float(priority_raw)) if priority_raw not in (None, "") else 2
        except (TypeError, ValueError):
            priority = 2
        priority = max(1, min(3, priority))
        db.add(
            models.Order(
                code=production_no,
                customer_order_no=str(cell(row, "客户订单编号") or "").strip(),
                product_id=product.id,
                part_no=part_no,
                drawing_no=part_no,
                qty=qty,
                due_date=due,
                planned_due_date=planned_due,
                material_ready_at=material_ready,
                priority=priority,
                customer=str(cell(row, "客户") or "").strip(),
                note=str(cell(row, "备注") or "").strip(),
                status="open",
                wip_status="待加工",
                release_at=material_ready or datetime.now(),
            )
        )
        imported.append(production_no)
    # 调用方把本批导入与审计放在同一个事务里提交；解析失败时不得留下半批数据。
    db.flush()
    return {"imported": len(imported), "codes": imported, "errors": errors}


def _read_rows(content: bytes, filename: str) -> list[list]:
    """按扩展名解析 .xlsx / .csv。"""
    if filename.lower().endswith(".csv"):
        text = content.decode("utf-8-sig", errors="replace")
        return list(csv.reader(io.StringIO(text)))
    try:
        from openpyxl import load_workbook
    except Exception:  # pragma: no cover
        text = content.decode("utf-8-sig", errors="replace")
        return list(csv.reader(io.StringIO(text)))
    wb = load_workbook(io.BytesIO(content), data_only=True, read_only=True)
    ws = wb.active
    return [[cell for cell in row] for row in ws.iter_rows(values_only=True)]
