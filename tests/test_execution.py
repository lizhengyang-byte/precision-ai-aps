"""ERP 执行闭环与受控文档的独立回归测试。"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from types import SimpleNamespace

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import database
from app.main import app as fastapi_app
from app.models import Machine, Order, Product, Routing, ScheduleVersion, Worker
from app.security import bootstrap_admin, create_token


def _seed_one_order(db, qty=5):
    product = Product(code="P-EXEC", name="闭环测试件", family="TEST")
    db.add(product)
    db.flush()
    db.add_all([
        Routing(product_id=product.id, seq=1, name="铣削", process_type="mill3", std_minutes=1,
                setup_minutes=0, first_article_minutes=0, required_level=1, min_precision=1,
                machine_type="mill3"),
        Routing(product_id=product.id, seq=2, name="终检", process_type="inspect", std_minutes=1,
                setup_minutes=0, first_article_minutes=0, required_level=1, min_precision=1,
                machine_type="inspect"),
    ])
    db.add_all([
        Machine(code="M-EXEC", name="测试机床", machine_type="mill3", capabilities={"mill3": 1}),
        Machine(code="Q-EXEC", name="测试检验台", machine_type="inspect", capabilities={"inspect": 1}),
        Worker(code="W-EXEC", name="测试工", skills={"mill3": 3, "inspect": 3}),
    ])
    now = datetime.now().replace(microsecond=0)
    db.add(Order(code="WO-EXEC", product_id=product.id, qty=qty, due_date=now + timedelta(days=3),
                 release_at=now, customer="测试客户"))
    db.commit()


def _publish(client):
    response = client.post("/api/schedule/solve", json={"strategy": "balanced", "time_limit": 2})
    assert response.status_code == 200, response.text
    body = response.json()
    assert not body["metrics"]["unscheduled"], body["metrics"]
    for action in ("submit", "approve", "publish"):
        response = client.post(f"/api/plan/{body['id']}/{action}", json={})
        assert response.status_code == 200, response.text
    return body


def _isolated_client(tmp_path, monkeypatch):
    """只替换应用数据库，不依赖 lifespan 给独立空库灌演示数据。"""
    path = tmp_path / "execution.db"
    engine = create_engine(f"sqlite:///{path.as_posix()}", connect_args={"check_same_thread": False})
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(database, "SessionLocal", factory)
    database.init_db()
    db = factory()
    _seed_one_order(db)
    bootstrap_admin(db)
    db.close()
    client = TestClient(fastapi_app)
    client.headers["Authorization"] = f"Bearer {create_token('admin', 'admin')}"
    client.__enter__()  # 注册依赖已动态读取 factory；上下文退出时不会删除临时库
    return client


def test_execution_requires_baseline_and_preserves_progress(tmp_path, monkeypatch):
    client = _isolated_client(tmp_path, monkeypatch)
    try:
        draft_response = client.post("/api/schedule/solve", json={"strategy": "balanced", "time_limit": 2})
        assert draft_response.status_code == 200, draft_response.text
        draft = draft_response.json()
        operations = sorted(draft["assignments"], key=lambda a: a["seq"])
        assert len(operations) == 2, draft
        assert client.get("/api/dispatch").json()["cards"] == []
        assert client.post("/api/progress/report", json={
            "assignment_id": operations[0]["id"], "good_qty": 1, "actual_minutes": 10,
        }).status_code == 409
        vid = draft["id"]
        for action in ("submit", "approve", "publish"):
            response = client.post(f"/api/plan/{vid}/{action}", json={})
            assert response.status_code == 200, response.text

        # 后道不能跳序；失败请求不能改变前道累计值。
        assert client.post("/api/progress/report", json={
            "assignment_id": operations[1]["id"], "good_qty": 1,
        }).status_code == 409
        assert client.post("/api/progress/report", json={
            "assignment_id": operations[0]["id"], "good_qty": 6,
        }).status_code == 400
        partial = client.post("/api/progress/report", json={
            "assignment_id": operations[0]["id"], "good_qty": 2, "actual_minutes": 10,
            "idempotency_key": "shift-1-operation-1",
        })
        assert partial.status_code == 200, partial.text
        assert partial.json()["assignment"]["status"] == "doing"
        assert partial.json()["order"]["status"] == "scheduled"
        assert partial.json()["order"]["wip_status"] == "加工中"

        replay = client.post("/api/progress/report", json={
            "assignment_id": operations[0]["id"], "good_qty": 2, "actual_minutes": 10,
            "idempotency_key": "shift-1-operation-1",
        })
        assert replay.status_code == 200 and replay.json()["idempotent_replay"] is True
        assert replay.json()["assignment"]["good_qty"] == 2
        assert replay.json()["assignment"]["actual_minutes"] == 10
        conflict = client.post("/api/progress/report", json={
            "assignment_id": operations[0]["id"], "good_qty": 3, "actual_minutes": 20,
            "idempotency_key": "shift-1-operation-1",
        })
        assert conflict.status_code == 409
        assert conflict.json()["detail"] == "同一幂等键不能用于不同的报工内容"

        newer_response = client.post("/api/schedule/solve", json={"strategy": "balanced", "time_limit": 2})
        assert newer_response.status_code == 200, newer_response.text
        newer = newer_response.json()
        db = database.SessionLocal()
        try:
            from app import services
            base = services.execution_version(db)
            assert base is not None and base.status == "published"
            assert [(a.task_key, a.good_qty, a.status) for a in base.assignments] == [
                ("WO-EXEC-1", 2, "doing"), ("WO-EXEC-2", 0, "planned")]
            problem, _ = services.build_problem(db, version=base)
            assert len(problem.tasks) == 2 and len(problem.fixed) == 2
            assert problem.status_keep["WO-EXEC-1"]["good_qty"] == 2
            from app.engine.cpsat_solver import solve_cpsat
            solved = solve_cpsat(problem, time_limit=2)
            assert "WO-EXEC-1" in solved["assignments"], solved
        finally:
            db.close()
        preserved = next((a for a in newer["assignments"] if a["task_key"] == "WO-EXEC-1"), None)
        assert preserved is not None, newer
        assert preserved["good_qty"] == 2 and preserved["actual_minutes"] == 10
        assert preserved["status"] == "doing"
        assert client.get("/api/dispatch").json()["version_id"] == vid
        assert client.post("/api/progress/report", json={
            "assignment_id": operations[0]["id"], "good_qty": 1,
        }).status_code == 200  # 新草稿不能冻结已发布的执行基线
    finally:
        client.close()
        database.engine.dispose()


def test_complete_inspect_receive_deliver_and_trace(tmp_path, monkeypatch):
    client = _isolated_client(tmp_path, monkeypatch)
    try:
        _publish(client)
        assert client.get("/api/dispatch").json()["version_id"]
        code = "WO-EXEC"
        assert client.post(f"/api/orders/{code}/receive").status_code == 409
        trace = client.get(f"/api/orders/{code}/trace").json()
        for op in sorted(trace["operations"], key=lambda a: a["seq"]):
            response = client.post("/api/progress/report", json={
                "assignment_id": op["id"], "good_qty": 5, "actual_minutes": 5, "status": "done",
            })
            assert response.status_code == 200, response.text
        trace = client.get(f"/api/orders/{code}/trace").json()
        assert trace["order"]["status"] == "done" and trace["order"]["wip_status"] == "待入库"
        assert len(trace["reports"]) == 2
        assert client.post(f"/api/orders/{code}/deliver").status_code == 409
        assert client.post(f"/api/orders/{code}/receive").json()["wip_status"] == "已入库"
        assert client.post(f"/api/orders/{code}/deliver").json()["wip_status"] == "已交付"
        assert len(client.get(f"/api/orders/{code}/trace").json()["operations"]) == 2
        first_operation = min(trace["operations"], key=lambda a: a["seq"])
        assert client.post("/api/progress/report", json={
            "assignment_id": first_operation["id"], "good_qty": 1,
        }).status_code == 409
        assert client.get(f"/api/orders/{code}/trace").json()["order"]["wip_status"] == "已交付"
    finally:
        client.close()
        database.engine.dispose()


def test_incomplete_plan_cannot_be_published(tmp_path, monkeypatch):
    client = _isolated_client(tmp_path, monkeypatch)
    try:
        db = database.SessionLocal()
        try:
            db.query(Routing).filter(Routing.process_type == "inspect").update({
                "required_level": 99,
            })
            db.commit()
        finally:
            db.close()
        draft = client.post("/api/schedule/solve", json={"strategy": "balanced", "time_limit": 2}).json()
        assert draft["status"] == "incomplete" and draft["metrics"]["unscheduled"]
        assert client.post(f"/api/plan/{draft['id']}/submit", json={}).status_code == 409
        db = database.SessionLocal()
        try:
            from app.models_ext import AuditLog
            assert not db.query(AuditLog).filter(AuditLog.action == "plan.submitted").count()
        finally:
            db.close()
    finally:
        client.close()
        database.engine.dispose()


def test_concurrent_report_retries_are_atomic(tmp_path, monkeypatch):
    client = _isolated_client(tmp_path, monkeypatch)
    try:
        draft = client.post("/api/schedule/solve", json={"strategy": "balanced", "time_limit": 2}).json()
        for action in ("submit", "approve", "publish"):
            assert client.post(f"/api/plan/{draft['id']}/{action}", json={}).status_code == 200
        assignment = next(a for a in draft["assignments"] if a["seq"] == 1)
        actor = SimpleNamespace(username="admin", role="admin")

        def submit_report(index):
            from app import execution

            db = database.SessionLocal()
            try:
                result = execution.report_progress(db, assignment_id=assignment["id"], good_qty=1,
                                                  idempotency_key="concurrent-retry", actor=actor)
                return result["assignment"]["good_qty"], result["idempotent_replay"]
            finally:
                db.close()

        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(submit_report, range(5)))
        assert sum(1 for _, replay in results if not replay) == 1
        assert all(good == 1 for good, _ in results)
        db = database.SessionLocal()
        try:
            from app.models import Assignment, ProgressReport
            from app.models_ext import AuditLog
            assert db.get(Assignment, assignment["id"]).good_qty == 1
            assert db.query(ProgressReport).filter(ProgressReport.assignment_id == assignment["id"]).count() == 1
            assert db.query(AuditLog).filter(AuditLog.action == "progress.reported").count() == 1
        finally:
            db.close()
    finally:
        client.close()
        database.engine.dispose()


def test_document_tools_readonly_proposal_and_path_guard(fresh_client):
    from types import SimpleNamespace

    from app.agent.tools import execute_tool

    db = database.SessionLocal()
    try:
        result = execute_tool("list_documents", db, {}, allow_write=False)
        assert result["documents"]
        assert not db.new and not db.dirty  # 查询不得写入镜像或留下提交副作用
        result = execute_tool("search_documents", db, {"query": "硬约束"}, allow_write=False)
        assert result["matches"], result
        match = result["matches"][0]
        assert match["path"].startswith("docs/") and match["line"] > 0
        content = execute_tool("read_document", db, {"path": match["path"], "offset": match["line"], "limit": 3})
        assert content["returned_lines"] >= 1 and str(match["line"]) in content["content"]
        denied = execute_tool("read_document", db, {"path": "../.env"})
        assert "白名单" in denied["error"] or "只能访问" in denied["error"]
        proposal = execute_tool("propose_document_change", db, {"path": match["path"], "content": "changed",
                                                                 "note": "test"}, allow_write=False)
        assert "只读模式" in proposal["error"]
        assert "无权" in execute_tool("propose_document_change", db, {
            "path": match["path"], "content": "changed", "note": "test"})["error"]
        proposal = execute_tool("propose_document_change", db, {"path": match["path"], "content": "changed",
                                                                 "note": "test"},
                                user=SimpleNamespace(username="admin", role="admin"))
        assert proposal["proposal"]["status"] == "proposed", proposal
        assert db.query(ScheduleVersion).count() == 0  # 文档操作没有副作用排产
        from app.agent.documents import read_document, review_change
        from app.models_ext import AuditLog
        proposal_id = proposal["proposal"]["id"]
        result = review_change(db, proposal_id, approve=False, reviewer="admin",
                               actor=SimpleNamespace(username="admin", role="admin"))
        assert result["document"]["status"] == "rejected" and "@@" in result["diff"]
        assert read_document(db, match["path"])["content"]
        assert db.query(AuditLog).filter(AuditLog.action == "document.reviewed").count() == 1
    finally:
        db.close()
