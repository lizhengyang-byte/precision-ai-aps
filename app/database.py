"""SQLite / Postgres 通用数据库连接。"""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import DATABASE_URL


class Base(DeclarativeBase):
    pass


connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def init_db() -> None:
    from . import models, models_ext  # noqa: F401 确保模型注册

    Base.metadata.create_all(engine)
    # 轻量增量升级：已有车间库无需删库；复杂迁移再引入 Alembic。
    additions = {
        "orders": {
            "completed_at": "TIMESTAMP NULL",
            "delivered_at": "TIMESTAMP NULL",
        },
        "progress_reports": {
            "idempotency_key": "VARCHAR(80) NULL",
            "request_hash": "VARCHAR(64) NOT NULL DEFAULT ''",
        },
    }
    with engine.begin() as conn:
        for table, columns in additions.items():
            existing = {col["name"] for col in inspect(conn).get_columns(table)}
            for name, ddl in columns.items():
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
        indexes = {row["name"] for row in inspect(conn).get_indexes("progress_reports")}
        if engine.dialect.name == "sqlite":
            exists_published = conn.execute(text(
                "SELECT 1 FROM sqlite_master WHERE type = 'index' AND name = 'uq_schedule_single_published'"
            )).first() is not None
        else:
            exists_published = any(
                row["name"] == "uq_schedule_single_published"
                for row in inspect(conn).get_indexes("schedule_versions")
            )
        if not exists_published:
            duplicates = conn.execute(text(
                "SELECT COUNT(*) FROM schedule_versions WHERE status = 'published'"
            )).scalar()
            if duplicates and duplicates > 1:
                raise RuntimeError("数据库存在多个已发布执行基线，请先完成数据修复再启动")
            conn.execute(text(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_schedule_single_published "
                "ON schedule_versions ((1)) WHERE status = 'published'"
            ))
        if "uq_progress_assignment_idempotency" not in indexes:
            conn.execute(text(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_progress_assignment_idempotency "
                "ON progress_reports (assignment_id, idempotency_key)"
            ))


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
