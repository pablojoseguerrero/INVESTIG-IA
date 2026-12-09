from fastapi.testclient import TestClient
from web import app, DEMO
from advanced.benchmark import evaluate_cases,SCENARIOS
from advanced.matrix import build_matrix

client=TestClient(app)

def test_synthetic_benchmark_total():
    data=evaluate_cases()
    c=data["confusion_matrix"]
    assert len(data["cases"])==len(SCENARIOS)==9
    assert sum(c.values())==9
    assert data["scope"]=="simulated_cases_only"

def test_ground_truth_alerts():
    data=evaluate_cases()
    expected={x["id"] for x in data["cases"] if x["expected_alert"]}
    detected={x["id"] for x in data["cases"] if x["detected_alert"]}
    assert expected=={"B01","B04","B06","B08"}
    assert detected==expected

def test_metrics_synthetic_only():
    data=evaluate_cases()
    assert data["metrics"]["precision"]==1.0
    assert data["metrics"]["recall"]==1.0
    assert data["metrics"]["f1"]==1.0
    assert "sintéticos" in data["disclaimer"]

def test_guard_on_diagnostic_questionnaire():
    p=dict(DEMO)
    p["specific_objectives"]=["Aplicar un cuestionario para diagnosticar necesidades formativas."]
    m=build_matrix(p)
    assert next(x for x in m["edges"] if x["id"]=="M06")["state"]!="alerta"

def test_detect_effectiveness():
    p=dict(DEMO)
    p["specific_objectives"]=["Comprobar la efectividad de la estrategia en el rendimiento estudiantil."]
    m=build_matrix(p)
    assert next(x for x in m["edges"] if x["id"]=="M06")["state"]=="alerta"

def test_public_benchmark_endpoint():
    r=client.get("/api/benchmark-demo")
    assert r.status_code==200
    assert r.json()["metrics"]["f1"]==1.0

def test_previous_exports_preserved():
    r=client.post("/api/export/pdf",json={"project":DEMO})
    assert r.status_code==200 and r.content.startswith(b"%PDF")

def test_public_upload_still_forbidden():
    assert client.post("/api/extract",content=b"private thesis").status_code==403
