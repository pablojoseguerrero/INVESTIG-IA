import pytest
from advanced.engine import (
    chunk_document, retrieve, accepted_quote, deterministic_review, workflow, Passage,
)
from web import DEMO


def test_chunks_cover_source():
    t = "Investigación metodológica " * 100
    spans = chunk_document(t, size=220, overlap=40)
    assert spans
    assert spans[0][0] == 0
    assert spans[-1][0] + len(spans[-1][1]) == len(t)
    assert all(t[offset:offset+len(text)] == text for offset,text in spans)


def test_chunk_invalid():
    with pytest.raises(ValueError):
        chunk_document("hola", size=20, overlap=20)


def test_retrieval_ranks_matching_document():
    docs = {
        "metodos.txt":"Las competencias investigativas se diagnostican mediante cuestionarios.",
        "otro.txt":"La fotosíntesis ocurre en hojas verdes y necesita luz solar.",
    }
    hits=retrieve("Diagnóstico de competencias investigativas",docs, top_k=2)
    assert hits and hits[0].source == "metodos.txt"
    assert hits[0].citation_id


def test_retrieval_empty_query():
    assert retrieve("y el de",{"x":"Texto de prueba"}) == []


def test_substantiated_evidence():
    hits=[Passage("ejemplo",0,"Una fuente con datos académicos.",.9,"ID")]
    assert accepted_quote("datos académicos", {}, hits)
    assert not accepted_quote("evidencia inventada", {}, hits)


def test_deterministic_detects_design_mismatch():
    result=deterministic_review(DEMO)
    assert len(result["observations"]) == 1
    assert result["observations"][0]["status"] == "Inconsistente"


def test_workflow_offline():
    report=workflow(DEMO)
    assert report["retrieval"]["method"] == "tfidf_local"
    assert report["generative"]["mode"] == "disabled"
    assert report["deterministic"]["observations"]


def test_llm_opt_in_requires_client():
    with pytest.raises(RuntimeError):
        workflow(DEMO,llm=True)


def test_external_model_quotes_rejected():
    def bogus(project, passages):
        return {"observations":[
            {"criterion":"inventado","evidence":"frase ausente",
             "explanation":"no aparece","recommendation":"ignorar"}
        ]}
    report=workflow(DEMO,llm=True,invoke_model=bogus)
    assert report["generative"]["observations"] == []


def test_verified_quote_preserves_unvalidated_label():
    phrase=DEMO["specific_objectives"][2]
    def claim(project, passages):
        return {"observations":[{"criterion":"alcance","evidence":phrase,
                   "explanation":"requiere revisión","recommendation":"ajustar"}]}
    report=workflow(DEMO,llm=True,invoke_model=claim)
    item=report["generative"]["observations"][0]
    assert item["origin"]=="llm_unverified"


def test_semantic_mode_is_never_faked():
    with pytest.raises(ValueError):
        workflow(DEMO,semantic=True)


def test_llm_disabled_publicly(monkeypatch):
    from advanced.llm import evaluate
    monkeypatch.setenv("PUBLIC_DEMO_ONLY","1")
    with pytest.raises(RuntimeError):
        evaluate(DEMO,[])


def test_advanced_public_endpoint():
    from fastapi.testclient import TestClient
    from web import app
    r=TestClient(app).get("/api/advanced-demo")
    assert r.status_code == 200
    data=r.json()
    assert data["generative"]["mode"] == "disabled"
    assert data["retrieval"]["method"] == "tfidf_local"
    assert data["deterministic"]["observations"]
