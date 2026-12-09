"""V1.9: prueba de motor navegador sin red, sin cookies y sin persistencia."""
from pathlib import Path
import json
import shutil
import subprocess
import pytest
from fastapi.testclient import TestClient
from web import app,DEMO

client=TestClient(app)
SCRIPT=Path(__file__).parent.parent/"assets"/"local_lab.js"


def run_js(project):
    if not shutil.which("node"):
        pytest.skip("Node no disponible en este entorno")
    js=SCRIPT.read_text(encoding="utf-8")
    program=(
        "const vm=require('vm');"
        "const source=process.argv[1];"
        "const p=JSON.parse(process.argv[2]);"
        "const ctx={window:{}};"
        "vm.runInNewContext(source,ctx,{timeout:1000});"
        "console.log(JSON.stringify(ctx.window.INVESTIGIALocal.analyze(p)));"
    )
    cmd=["node","-e",program,js,json.dumps(project,ensure_ascii=False)]
    completed=subprocess.run(cmd,capture_output=True,text=True,timeout=8,check=True)
    return json.loads(completed.stdout.strip())


def test_web_delivers_local_js():
    r=client.get("/assets/local_lab.js")
    assert r.status_code==200
    assert "javascript" in r.headers["content-type"]
    assert b"INVESTIGIALocal" in r.content


def test_local_component_visible():
    r=client.get("/")
    assert "Laboratorio privado en tu navegador" in r.text
    assert 'src="/assets/local_lab.js"' in r.text
    assert "local-reset" in r.text
    assert "local-download" in r.text
    assert "local-print" in r.text


def test_script_has_no_network_or_storage_calls():
    content=SCRIPT.read_text(encoding="utf-8")
    for forbidden in ("fetch(", "XMLHttpRequest(", "WebSocket(", "sendBeacon(",
                      "localStorage.", "sessionStorage.", "document.cookie",
                      "navigator.sendBeacon(", "indexedDB."):
        assert forbidden not in content


def test_local_diagnosis_finds_intervention():
    report=run_js(DEMO)
    assert report["processed_locally"] is True
    assert report["expert_validated"] is False
    assert next(x for x in report["findings"] if x["code"]=="L04")["status"]=="Alerta"


def test_local_diagnosis_accepts_reformulated_objective():
    p={**DEMO,"specific_objectives":"Diseñar los componentes de una estrategia didáctica."}
    report=run_js(p)
    assert next(x for x in report["findings"] if x["code"]=="L04")["status"]!="Alerta"


def test_questionnaire_not_incorrectly_flagged():
    p={**DEMO,"specific_objectives":"Aplicar un cuestionario para diagnosticar."}
    report=run_js(p)
    assert next(x for x in report["findings"] if x["code"]=="L04")["status"]!="Alerta"


def test_local_diagnosis_not_forced_to_pass_missing_fields():
    p={**DEMO,"question":"","specific_objectives":""}
    report=run_js(p)
    assert next(x for x in report["findings"] if x["code"]=="L01")["status"]=="Revisar"


def test_local_report_uses_only_five_heuristics():
    p={**DEMO,"specific_objectives":"Implementar la estrategia y medir el impacto."}
    report=run_js(p)
    assert len(report["findings"])==5
    assert sum(report["summary"].values())==5


def test_server_still_blocks_user_data():
    p={**DEMO,"title":"Una investigación privada de ejemplo"}
    r=client.post("/api/analyze",json={"project":p})
    assert r.status_code==403
    assert client.post("/api/extract",content=b"confidencial").status_code==403


def test_previous_reports_and_health_preserved():
    r=client.post("/api/export/pdf",json={"project":DEMO})
    assert r.content.startswith(b"%PDF")
    assert client.get("/api/cases").status_code==200
    assert client.get("/api/health").json()["version"]=="1.9.0"
