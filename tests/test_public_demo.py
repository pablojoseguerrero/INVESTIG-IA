from fastapi.testclient import TestClient
from web import app, DEMO, diagnose

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_demo():
    assert client.get("/api/demo").json()["title"] == DEMO["title"]

def test_analyze():
    response = client.post("/api/analyze", json={"project": DEMO})
    assert response.status_code == 200
    found = response.json()["diagnostic"]["findings"]
    assert len(found) == 5
    assert any(f["code"]=="R03" and f["status"]=="Inconsistente" for f in found)

def test_pdf():
    response=client.post("/api/export/pdf", json={"project": DEMO})
    assert response.status_code==200
    assert response.content.startswith(b"%PDF")

def test_docx():
    response=client.post("/api/export/docx", json={"project": DEMO})
    assert response.status_code==200
    assert response.content.startswith(b"PK")

def test_json():
    response=client.post("/api/export/json", json={"project": DEMO})
    assert response.status_code==200
    assert response.json()["summary"]["Inconsistente"]==1

def test_no_file_upload():
    assert client.post("/api/extract", content=b"test").status_code==403

def test_synthetic_only():
    changed=dict(DEMO)
    changed["title"]="Otro proyecto"
    assert client.post("/api/analyze",json={"project":changed}).status_code==403

def test_reject_external_sources():
    assert client.post("/api/analyze",json={"project":DEMO,"sources":{"secret.txt":"datos"}}).status_code==403

def test_security_headers():
    r=client.get("/")
    assert r.headers["x-frame-options"]=="DENY"
    assert r.headers["cache-control"]=="no-store"

def test_original_input_untouched():
    p=dict(DEMO)
    original=list(p["specific_objectives"])
    diagnose(p)
    assert p["specific_objectives"]==original
