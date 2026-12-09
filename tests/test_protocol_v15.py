from fastapi.testclient import TestClient
from web import app,DEMO

client=TestClient(app)

def test_public_protocol_has_no_private_ratings():
    response=client.get("/api/validation-protocol")
    assert response.status_code==200
    data=response.json()
    assert data["expert_reviews_completed"]==0
    assert data["no_private_data_published"]
    assert data["rubric"][0]["id"]=="M06"
    assert "ratings" not in data

def test_version_health():
    assert tuple(map(int,client.get("/api/health").json()["version"].split("."))) >= (1,5,0)

def test_old_demo_and_exports_preserved():
    assert client.get("/api/matrix-demo").status_code==200
    assert client.get("/api/benchmark-demo").status_code==200
    assert client.post("/api/export/pdf",json={"project":DEMO}).content.startswith(b"%PDF")

def test_custom_research_upload_remains_blocked():
    assert client.post("/api/extract",content=b"tesis privada").status_code==403
