import os
import pathlib

os.environ["DATABASE_URL"] = "sqlite:///./data/test_aps.db"
os.environ["AUTO_SCHEDULE_ON_START"] = "0"
os.environ["AUTH_REQUIRED"] = "1"
os.environ["AUTH_SECRET"] = "test-secret-only"
os.environ["ADMIN_USERNAME"] = "admin"
os.environ["ADMIN_PASSWORD"] = "Test@123456"
# 自动巡检调度线程在测试里不启动：调度逻辑由 test_agent.py 直接调用 run_due 验证
os.environ["AGENT_AUTOMATION_ENABLED"] = "0"
# 与运行库隔离：测试不读 data/ai_config.json（否则会带上本机真实密钥去调大模型）
os.environ["APS_AI_CONFIG"] = "data/test_ai_config.json"

db_file = pathlib.Path("data/test_aps.db")
if db_file.exists():
    db_file.unlink()
cfg_file = pathlib.Path("data/test_ai_config.json")
if cfg_file.exists():
    cfg_file.unlink()

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        resp = c.post("/api/auth/login", json={"username": "admin", "password": "Test@123456"})
        assert resp.status_code == 200, resp.text
        c.headers.update({"Authorization": f"Bearer {resp.json()['token']}"})
        yield c


@pytest.fixture()
def fresh_client():
    """独立空库的业务闭环测试，避免会话级共享数据影响数量和发布状态。"""
    original_url = os.environ["DATABASE_URL"]
    original_db = pathlib.Path("data/test_aps.db")
    fd, name = __import__("tempfile").mkstemp(prefix="aps-case-", suffix=".db", dir="data")
    os.close(fd)
    path = pathlib.Path(name)
    try:
        os.environ["DATABASE_URL"] = f"sqlite:///{path.as_posix()}"
        import app.config
        import app.database

        original_config_url = app.config.DATABASE_URL
        original_engine = app.database.engine
        original_session = app.database.SessionLocal
        app.config.DATABASE_URL = os.environ["DATABASE_URL"]
        app.database.engine = __import__("sqlalchemy").create_engine(
            os.environ["DATABASE_URL"], connect_args={"check_same_thread": False}
        )
        app.database.SessionLocal = __import__("sqlalchemy.orm", fromlist=["sessionmaker"]).sessionmaker(
            bind=app.database.engine, autoflush=False, expire_on_commit=False
        )
        app.database.init_db()
        from app import security
        from app.main import app as fastapi_app

        db = app.database.SessionLocal()
        security.bootstrap_admin(db)
        db.close()
        with TestClient(fastapi_app) as c:
            resp = c.post("/api/auth/login", json={"username": "admin", "password": "Test@123456"})
            assert resp.status_code == 200, resp.text
            c.headers.update({"Authorization": f"Bearer {resp.json()['token']}"})
            yield c
        app.database.engine.dispose()
        app.config.DATABASE_URL = original_config_url
        app.database.engine = original_engine
        app.database.SessionLocal = original_session
    finally:
        try:
            app.database.engine.dispose()
            app.config.DATABASE_URL = original_config_url
            app.database.engine = original_engine
            app.database.SessionLocal = original_session
        except (NameError, UnboundLocalError):
            pass
        os.environ["DATABASE_URL"] = original_url
        if path.exists():
            path.unlink()
        # 保留原测试库路径引用，避免误删会话库。
        assert original_db.name == "test_aps.db"


@pytest.fixture()
def operator_client(client):
    """只读/操作角色：用于验证 RBAC。"""
    client.post("/api/users", json={"username": "op1", "password": "Op@123456", "role": "operator", "full_name": "一号操作工"})
    with TestClient(app) as c:
        resp = c.post("/api/auth/login", json={"username": "op1", "password": "Op@123456"})
        assert resp.status_code == 200, resp.text
        c.headers.update({"Authorization": f"Bearer {resp.json()['token']}"})
        yield c
