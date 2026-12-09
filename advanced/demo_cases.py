"""V1.8 — catálogo cerrado de casos públicos sintéticos.

Nunca acepta documentos, textos ni campos aportados por un visitante.
Cada ejemplo se deriva de una copia independiente del único caso sintético autorizado.
"""
from __future__ import annotations
from copy import deepcopy

CASE_LABELS={
    "inconsistencia":"Caso 1 · Inconsistencia metodológica",
    "corregido":"Caso 2 · Objetivo reformulado",
    "incompleto":"Caso 3 · Componentes incompletos",
}
CASE_ORDER=tuple(CASE_LABELS)


def public_cases(base:dict)->dict[str,dict]:
    baseline=deepcopy(base)
    improved=deepcopy(base)
    improved["specific_objectives"][2]=(
        "Diseñar los componentes de una estrategia didáctica para fortalecer "
        "las competencias investigativas."
    )
    incomplete=deepcopy(base)
    incomplete["question"]=""
    incomplete["instruments"]=""
    return {"inconsistencia":baseline,"corregido":improved,"incompleto":incomplete}


def get_case(case_id:str,base:dict)->dict:
    if case_id not in CASE_ORDER:
        raise KeyError("Caso no disponible")
    # No devuelve una referencia al objeto compartido entre peticiones.
    return public_cases(base)[case_id]


def list_cases(base:dict)->list[dict]:
    cases=public_cases(base)
    return [{
        "id":case_id,"label":CASE_LABELS[case_id],
        "description":{
            "inconsistencia":"OE3 plantea implementar y evaluar impacto pese a ser un estudio sin implementación.",
            "corregido":"OE3 se reformula hacia el diseño de la propuesta, sin intervención.",
            "incompleto":"Faltan pregunta central e instrumentos; el diagnóstico identifica componentes ausentes.",
        }[case_id],
        "synthetic":True,
        "title":cases[case_id]["title"]
    } for case_id in CASE_ORDER]
