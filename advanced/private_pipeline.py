"""V1.7: pipeline privado para un proveedor real o transporte inyectado.

El código diferencia tres tipos de evidencia:
  1) regla metodológica determinista,
  2) observación LLM con cita literal provisional,
  3) rechazo por cita o estructura inválida.
NO certifica validez científica y NO expone endpoints privados.
"""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha256
import json

from advanced.engine import Passage, retrieve, SYNTHETIC_DOCS
from advanced.matrix import build_matrix
from advanced.llm_audit import review_generation

SAFE_PROJECT_KEYS={
    "title","problem","question","general_objective","specific_objectives",
    "category_problem","category_solution","analysis_unit","context",
    "academic_level","research_type","design","methodology","instruments"
}

def validate_synthetic_project(project: dict) -> None:
    if not isinstance(project,dict) or not project:
        raise ValueError("El proyecto debe ser un objeto no vacío.")
    if set(project)-SAFE_PROJECT_KEYS:
        raise ValueError("Campos no reconocidos; no se admiten fuentes arbitrarias.")
    if not isinstance(project.get("specific_objectives"),list):
        raise ValueError("Los objetivos específicos deben ser una lista.")
    if len(project["specific_objectives"])>20:
        raise ValueError("Demasiados objetivos específicos.")
    for key,value in project.items():
        if isinstance(value,str):
            if len(value)>12000:raise ValueError("Campo excesivamente largo.")
        elif key=="specific_objectives":
            if any(not isinstance(x,str) or len(x)>12000 for x in value):
                raise ValueError("Objetivos específicos inválidos.")
        else:
            raise ValueError("Campo no textual.")
    if len(json.dumps(project,ensure_ascii=False))>20000:
        raise ValueError("Proyecto demasiado largo.")

def private_analysis(project:dict, *, authorized:bool=False, invoke_model=None,
                     sources:dict[str,str]|None=None) -> dict:
    """Analiza el caso sintético sin exposición de datos personales.

    invoke_model(project, passages) puede inyectarse para pruebas.
    Si no se inyecta, usa un cliente real SOLO con autorización y demo pública desactivada.
    """
    from os import getenv
    if getenv("PUBLIC_DEMO_ONLY","1")=="1":
        raise PermissionError("El pipeline LLM no está disponible en la demo pública.")
    if not authorized:
        raise PermissionError("Es obligatorio autorizar explícitamente el tratamiento externo.")
    validate_synthetic_project(project)
    from web import DEMO
    if project != DEMO:
        raise PermissionError("V1.7 solo permite analizar el caso sintético integrado.")
    if sources is not None and sources!=SYNTHETIC_DOCS:
        raise PermissionError("No se aceptan otras fuentes documentales en V1.7.")
    docs=SYNTHETIC_DOCS
    passages=retrieve(
        str(project["question"])+" objetivos metodología intervención",
        docs,top_k=4)
    fn=invoke_model
    if fn is None:
        from advanced.llm import evaluate
        fn=lambda p,refs: evaluate(p,refs,authorized=True)
    raw=fn(project,passages)
    checked=review_generation(raw,project,passages)
    matrix=build_matrix(project)
    summary={
        "version":"1.7",
        "processing":"private_model_or_injected_transport",
        "model_validation":"not_expert_validated",
        "source_set":"synthetic_internal_only",
        "project_fingerprint":sha256(
             json.dumps(project,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:16],
        "matrix_summary":matrix["summary"],
        "retrieval_method":"tfidf_local",
        "retrieved_citation_ids":[p.citation_id for p in passages],
        "generative_review":checked,
        "generated_at":datetime.now(timezone.utc).isoformat(),
        "note":"Las observaciones con citas existentes son provisionales. No constituyen un dictamen académico.",
    }
    return summary
