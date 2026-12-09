from copy import deepcopy
from fastapi.testclient import TestClient
from advanced.matrix import build_matrix, case_library
from web import DEMO, app

client=TestClient(app)

def test_matrix_has_seven_relations():
    m=build_matrix(DEMO)
    assert len(m["edges"])==7
    assert len(m["nodes"])==8
    assert m["method"]=="heuristic_traceability"

def test_demo_has_design_alert():
    m=build_matrix(DEMO)
    assert m["summary"]["alerta"]==1
    assert any(e["id"]=="M06" and e["state"]=="alerta" for e in m["edges"])

def test_corrected_objective_clears_alert():
    p=deepcopy(DEMO)
    p["specific_objectives"][2]="Diseñar los componentes de una estrategia didáctica."
    m=build_matrix(p)
    assert m["summary"]["alerta"]==0

def test_missing_fields_require_review():
    p=deepcopy(DEMO)
    p["question"]=""
    m=build_matrix(p)
    assert any(e["id"]=="M03" and e["state"]=="revisar" for e in m["edges"])

def test_case_library_does_not_modify_original():
    before=deepcopy(DEMO)
    c=case_library(DEMO)
    assert len(c)==3
    assert DEMO==before
    assert c[0]["matrix"]["summary"]["alerta"]==1
    assert c[1]["matrix"]["summary"]["alerta"]==0

def test_matrix_endpoint():
    r=client.get("/api/matrix-demo")
    assert r.status_code==200
    assert r.json()["summary"]["alerta"]==1

def test_comparison_endpoint():
    r=client.get("/api/comparison-demo")
    assert r.status_code==200
    assert len(r.json()["cases"])==3
    assert r.json()["model_invocations"]==0

def test_security_persists():
    p=deepcopy(DEMO);p["title"]="Proyecto privado"
    assert client.post("/api/analyze",json={"project":p}).status_code==403
    assert client.post("/api/extract",content=b"private").status_code==403

def test_report_exports_not_regressed():
    for fmt,signature in [("pdf",b"%PDF"),("docx",b"PK")]:
        r=client.post("/api/export/"+fmt,json={"project":DEMO})
        assert r.status_code==200
        assert r.content.startswith(signature)
