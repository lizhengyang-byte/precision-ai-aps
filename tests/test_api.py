"""API 集成测试：主数据、排产、风险雷达、自然语言指令。"""


def test_meta_and_master(client):
    assert client.get("/api/meta").json()["name"].startswith("精密加工")
    master = client.get("/api/master").json()
    assert len(master["machines"]) >= 8
    assert len(master["workers"]) >= 8
    assert len(master["orders"]) >= 10
    assert master["products"][0]["routings"]


def test_solve_and_current(client):
    resp = client.post("/api/schedule/solve", json={"strategy": "balanced", "time_limit": 3})
    assert resp.status_code == 200
    version = resp.json()
    assert version["assignments"]
    assert version["metrics"]["kpis"]["scheduled_tasks"] > 0
    current = client.get("/api/schedule/current").json()
    assert current["assignments"]
    assert current["version"]["id"] == version["id"]


def test_advice_and_radar(client):
    advice = client.get("/api/ai/advice").json()
    assert advice["strategy"] in ("balanced", "due_date", "efficiency", "changeover")
    assert 0 < advice["confidence"] <= 1
    radar = client.get("/api/ai/radar").json()
    assert "risks" in radar and "bottleneck" in radar


def test_natural_language_query(client):
    reply = client.post("/api/ai/chat", json={"message": "现在哪些订单有延期风险？", "execute": True}).json()
    assert "版本" in reply["reply"] or "风险" in reply["reply"]
    assert reply["parsed"]["intent"] == "query"


def test_report_progress(client):
    current = client.get("/api/schedule/current").json()
    assignment = min(current["assignments"], key=lambda a: (a["order_code"], a["seq"]))
    # 草稿不能直接报工，先履行审批发布。
    assert client.post("/api/progress/report", json={
        "assignment_id": assignment["id"], "good_qty": 1,
    }).status_code == 409
    vid = current["version"]["id"]
    client.post(f"/api/plan/{vid}/submit", json={})
    client.post(f"/api/plan/{vid}/approve", json={})
    client.post(f"/api/plan/{vid}/publish", json={})
    good = min(20, assignment["quantity"] - 1)
    resp = client.post("/api/progress/report", json={
        "assignment_id": assignment["id"], "good_qty": good,
        "scrap_qty": 1, "actual_minutes": 180,
    })
    assert resp.status_code == 200, resp.text
    assert resp.json()["assignment"]["good_qty"] == good
    assert resp.json()["assignment"]["actual_minutes"] == 180


def test_feasibility_and_warnings(client):
    feas = client.get("/api/feasibility").json()
    assert feas["summary"]["orders_total"] >= 10
    assert "load_heatmap" in feas and feas["orders"][0]["production_no"]
    warnings = client.get("/api/warnings").json()
    assert set(["red", "yellow", "orange", "summary"]).issubset(warnings.keys())


def test_excel_export_and_import(client):
    resp = client.get("/api/excel/export")
    assert resp.status_code == 200 and len(resp.content) > 0
    # 导入新订单（CSV 文本便于测试）
    import io
    csv = "零件图号,零件名称,材料,数量,要求交期,优先级,客户\nHT-99,测试件,6061,10,2026-12-30,2,测试客户\n"
    r = client.post("/api/excel/import", files={"file": ("orders.csv", io.BytesIO(csv.encode("utf-8-sig")), "text/csv")})
    assert r.status_code == 200
    data = r.json()
    assert data["imported"] == 1 and not data["errors"]
