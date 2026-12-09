"""V1.8: pruebas de interacción con catálogo sintético cerrado."""
from copy import deepcopy
from fastapi.testclient import TestClient
from web import app,DEMO
from advanced.demo_cases import public_cases,get_case,list_cases
import pytest

client=TestClient(app)


def test_catalog_contains_only_three_synthetic_cases():
    res=client.get("/api/cases")
    assert res.status_code==200
    body=res.json()
    assert body["public_synthetic_only"] is True
    assert body["model_invocations"]==0
    assert [x["id"] for x in body["cases"]]==["inconsistencia","corregido","incompleto"]


def test_every_sample_matches_public_whitelist():
    cases=public_cases(DEMO)
    for case_id,sample in cases.items():
        res=client.get("/api/cases/"+case_id)
        assert res.status_code==200 and res.json()==sample
        assert set(sample)==set(DEMO)


def test_catalog_does_not_modify_shared_demo():
    before=deepcopy(DEMO)
    project=get_case("corregido",DEMO)
    project["title"]="Modified"
    project["specific_objectives"][2]="not intended"
    assert DEMO==before
    assert get_case("corregido",DEMO)["title"]==before["title"]


def test_original_and_corrected_diagnostics_contrast():
    before=client.get("/api/analyze-case/inconsistencia").json()
    after=client.get("/api/analyze-case/corregido").json()
    assert before["diagnostic"]["summary"]["Inconsistente"]==1
    assert after["diagnostic"]["summary"]["Inconsistente"]==0
    assert before["model_invocations"]==0
    assert after["human_review_required"] is True


def test_incomplete_case_marks_missing_fields():
    data=client.get("/api/analyze-case/incompleto").json()["diagnostic"]
    assert data["findings"][0]["status"]=="Revisar"
    assert "Pregunta" in data["findings"][0]["evidence"]


def test_each_export_format_all_cases():
    formats={"pdf":b"%PDF","docx":b"PK","json":b"{"}
    for case_id in ("inconsistencia","corregido","incompleto"):
        for fmt,magic in formats.items():
            r=client.get(f"/api/export-case/{case_id}/{fmt}")
            assert r.status_code==200
            assert r.content.startswith(magic)
            assert f"INVESTIG-IA_{case_id}.{fmt}" in r.headers["content-disposition"]


def test_json_reports_match_selected_case():
    for case in ("inconsistencia","corregido","incompleto"):
        json_report=client.get(f"/api/export-case/{case}/json").json()
        single=client.get(f"/api/analyze-case/{case}").json()["diagnostic"]
        assert json_report["project"]==single["project"]
        assert json_report["summary"]==single["summary"]


def test_path_traversal_and_unknown_case_not_available():
    for case in ("nueva-tesis","private","desconocido"):
        assert client.get(f"/api/cases/{case}").status_code==404
        assert client.get(f"/api/analyze-case/{case}").status_code==404
        assert client.get(f"/api/export-case/{case}/pdf").status_code==404


def test_exports_reject_unsupported_formats():
    for fmt in ("csv","html","exe"):
        assert client.get("/api/export-case/corregido/"+fmt).status_code==404


def test_private_documents_still_rejected():
    altered=deepcopy(DEMO)
    altered["title"]="Tesis privada"
    assert client.post("/api/analyze",json={"project":altered}).status_code==403
    assert client.post("/api/extract",content=b"archivo privado").status_code==403


def test_public_demo_regression():
    assert client.get("/api/demo").json()==DEMO
    assert client.post("/api/export/pdf",json={"project":DEMO}).content.startswith(b"%PDF")
    assert tuple(map(int,client.get("/api/health").json()["version"].split("."))) >= (1,8,0)

def test_r03_does_not_confuse_diagnostic_questionnaire_with_intervention():
    from web import diagnose
    p=deepcopy(DEMO)
    p["specific_objectives"]=["Aplicar un cuestionario para diagnosticar necesidades formativas."]
    result=diagnose(p)
    rule=next(x for x in result["findings"] if x["code"]=="R03")
    assert rule["status"]!="Inconsistente"

def test_r03_still_detects_real_intervention():
    from web import diagnose
    p=deepcopy(DEMO)
    p["specific_objectives"]=["Implementar una estrategia y evaluar el impacto."]
    rule=next(x for x in diagnose(p)["findings"] if x["code"]=="R03")
    assert rule["status"]=="Inconsistente"
