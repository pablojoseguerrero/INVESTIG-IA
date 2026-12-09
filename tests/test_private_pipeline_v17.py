"""Pruebas de conexión privada V1.7 SIN red ni credenciales reales."""
import json
import sys
import types
from copy import deepcopy
import pytest
from fastapi.testclient import TestClient

from web import DEMO, app
from advanced.private_pipeline import private_analysis,validate_synthetic_project

client=TestClient(app)

def canned(project, passages):
    return {"observations":[{
        "criterion":"OE3 incompatible con el alcance",
        "evidence":project["specific_objectives"][2],
        "explanation":"Verificar el diseño del estudio.",
        "recommendation":"Reformular el objetivo o justificar intervención."
    }]}

def hallucinated(project, passages):
    return {"observations":[{
        "criterion":"Referencia inventada",
        "evidence":"Resultados publicados por una universidad imaginaria.",
        "explanation":"No hay respaldo.",
        "recommendation":"No usar."
    }]}

def test_private_pipeline_grounding(monkeypatch):
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","0")
    r=private_analysis(DEMO,authorized=True,invoke_model=canned)
    assert r["version"]=="1.7"
    assert len(r["generative_review"]["accepted"])==1
    assert r["generative_review"]["accepted"][0]["expert_validated"] is False
    assert r["matrix_summary"]["alerta"]==1
    assert r["source_set"]=="synthetic_internal_only"

def test_private_pipeline_discards_hallucinated_reference(monkeypatch):
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","0")
    r=private_analysis(DEMO,authorized=True,invoke_model=hallucinated)
    assert not r["generative_review"]["accepted"]
    assert r["generative_review"]["rejected"][0]["reason"]=="cita_no_localizada"

def test_public_pipeline_forbidden_even_with_injected_client(monkeypatch):
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","1")
    with pytest.raises(PermissionError):
        private_analysis(DEMO,authorized=True,invoke_model=canned)

def test_authorization_required(monkeypatch):
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","0")
    with pytest.raises(PermissionError):
        private_analysis(DEMO,invoke_model=canned)

def test_private_pipeline_rejects_changed_project(monkeypatch):
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","0")
    project=deepcopy(DEMO)
    project["title"]="Investigación privada"
    with pytest.raises(PermissionError):
        private_analysis(project,authorized=True,invoke_model=canned)

def test_private_pipeline_rejects_document_sources(monkeypatch):
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","0")
    with pytest.raises(PermissionError):
        private_analysis(DEMO,authorized=True,sources={"private.txt":"Información sensible"},
                         invoke_model=canned)

def test_private_pipeline_rejects_unknown_keys():
    with pytest.raises(ValueError):
        validate_synthetic_project({"title":"test","specific_objectives":[],
                                    "personal_records":"sensible"})

def test_private_pipeline_rejects_huge_payload():
    obj=deepcopy(DEMO)
    obj["problem"]="x"*20001
    with pytest.raises(ValueError):
        validate_synthetic_project(obj)

def test_public_api_never_offers_private_llm_execution():
    r=client.post("/api/analyze",json={"project":DEMO,"use_llm":True})
    assert r.status_code==403
    assert client.get("/api/health").json()["public_demo_only"] is True

def test_real_sdk_invocation_is_contract_test_without_network(monkeypatch):
    """Se comprueban argumentos del SDK mediante transporte falso, sin llamada a API."""
    from advanced.llm import evaluate
    from advanced.engine import Passage
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","0")
    monkeypatch.setenv("OPENAI_API_KEY","fake-test-key-no-network")
    monkeypatch.delenv("OPENAI_BASE_URL",raising=False)
    monkeypatch.delenv("AZURE_OPENAI_API_BASE",raising=False)
    calls=[]
    class Chat:
        def create(self,**kwargs):
            calls.append(kwargs)
            text=json.dumps(canned(DEMO,[]),ensure_ascii=False)
            return types.SimpleNamespace(choices=[types.SimpleNamespace(
                message=types.SimpleNamespace(content=text))])
    class FakeClient:
        def __init__(self,**kwargs):
            assert kwargs["api_key"]=="fake-test-key-no-network"
            self.chat=types.SimpleNamespace(completions=Chat())
    monkeypatch.setitem(sys.modules,"openai",types.SimpleNamespace(OpenAI=FakeClient))
    result=evaluate(DEMO,[Passage("criterios",0,"Texto autorizado.",.5,"cit123")],
                    authorized=True)
    assert len(result["observations"])==1
    assert calls[0]["response_format"]=={"type":"json_object"}
    sent=json.loads(calls[0]["messages"][1]["content"])
    assert sent["reference_excerpts"][0]["citation_id"]=="cit123"
    assert sent["project"]==DEMO

def test_no_regression_previous_versions():
    assert client.get("/api/llm-audit-demo").status_code==200
    assert client.get("/api/matrix-demo").status_code==200
    assert client.post("/api/export/docx",json={"project":DEMO}).content.startswith(b"PK")
