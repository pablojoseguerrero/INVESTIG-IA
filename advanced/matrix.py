"""Matriz de trazabilidad metodológica V1.3.

Una relación marcada como "evidencia parcial" NO equivale a validación conceptual.
Este módulo usa proyectos sintéticos y reglas transparentes; no utiliza modelos LLM.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass, asdict
from collections import Counter
import re
import unicodedata


def normalize(value: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", str(value).casefold())
                   if not unicodedata.combining(ch))


def terms(value: str) -> set[str]:
    stop = {"para","sobre","como","mediante","entre","desde","donde","cuales",
            "porque","deben","estudio","investigacion","proyecto","analisis"}
    return {w for w in re.findall(r"[a-z0-9]+", normalize(value))
            if len(w)>3 and w not in stop}


@dataclass
class Relation:
    id: str
    origin: str
    destination: str
    title: str
    state: str
    basis: str
    evidence: str
    recommendation: str


def relation(code, origin, destination, title, state, basis, evidence, recommendation):
    return Relation(code,origin,destination,title,state,basis,evidence,recommendation)


NODES = (
    ("tema","Tema"),
    ("problema","Problema"),
    ("pregunta","Pregunta"),
    ("objetivo_general","Objetivo general"),
    ("objetivos_especificos","Objetivos específicos"),
    ("categoria_problema","Categoría problema"),
    ("metodologia","Metodología"),
    ("instrumentos","Instrumentos"),
)
FIELDS = ("title","problem","question","general_objective","specific_objectives",
          "category_problem","research_type","methodology","instruments")


def build_matrix(project: dict) -> dict:
    """Produce siete relaciones y tres tipos: alerta, revisión y evidencia parcial.

    Nunca certifica coherencia por el solo hecho de que coincidan palabras.
    """
    p = deepcopy(project)
    if not isinstance(p.get("specific_objectives",[]),list):
        raise ValueError("Los objetivos específicos deben ser una lista.")
    for key in FIELDS:
        if key not in p:
            p[key]=[] if key=="specific_objectives" else ""
    general = str(p["general_objective"])
    objectives=[str(x) for x in p["specific_objectives"]]
    objectives_text=" ".join(objectives)
    edges=[]
    def lexical(code,start,end,title,a,b):
        if not a or not b:
            edges.append(relation(code,start,end,title,"revisar",
                        "Uno o ambos campos están vacíos.",
                        "Información insuficiente.",
                        "Completar ambos componentes y comprobar su relación."))
            return
        overlap=sorted(terms(a)&terms(b))
        edges.append(relation(code,start,end,title,"evidencia_parcial" if overlap else "revisar",
                    "Coincidencias de vocabulario, no inferencia semántica." if overlap
                    else "La ausencia de palabras comunes no prueba una contradicción.",
                    ", ".join(overlap[:8]) if overlap else "Sin coincidencias léxicas relevantes.",
                    "Verificar la relación conceptual y contextual con un especialista."))

    lexical("M01","tema","problema","Tema ↔ problema",p["title"],p["problem"])
    lexical("M02","problema","pregunta","Problema ↔ pregunta",p["problem"],p["question"])
    lexical("M03","pregunta","objetivo_general","Pregunta ↔ objetivo general",p["question"],general)
    lexical("M04","objetivo_general","objetivos_especificos","Objetivo general ↔ específicos",general,objectives_text)
    lexical("M05","categoria_problema","objetivo_general","Categoría problema ↔ objetivo",
            p["category_problem"],general)

    study=normalize(str(p["research_type"]))
    if "sin implement" in study:
        triggers=("implementar","aplicar la estrategia","evaluar el impacto","medir el impacto",
                  "ejecutar la intervencion","comprobar la efectividad",
                  "evaluar la eficacia","medir los efectos","pretest","postest")
        matched=[]
        for i,text in enumerate(objectives,1):
            normalized=normalize(text)
            found=[w for w in triggers if w in normalized]
            if found:
                matched.append(f"OE{i}: "+", ".join(found))
        if matched:
            edges.append(relation("M06","objetivos_especificos","metodologia",
                       "Alcance del estudio ↔ objetivos","alerta",
                       "El estudio se declara sin implementación pero aparecen acciones de aplicación o medición de impacto.",
                       "; ".join(matched),
                       "Reformular los objetivos o replantear el diseño metodológico."))
        else:
            edges.append(relation("M06","objetivos_especificos","metodologia",
                       "Alcance del estudio ↔ objetivos","evidencia_parcial",
                       "No se detectaron los verbos incompatibles contemplados por esta regla.",
                       "Sin patrones activadores encontrados.",
                       "Corroborar el diseño y los procedimientos manualmente."))
    else:
        edges.append(relation("M06","objetivos_especificos","metodologia",
                       "Alcance del estudio ↔ objetivos","revisar",
                       "El tipo de investigación requiere verificación contextual.",
                       "Tipo declarado: "+str(p["research_type"])[:180],
                       "Revisar si los verbos de los objetivos son alcanzables con el diseño."))

    instrument = str(p["instruments"])
    methodology = str(p["methodology"])
    edges.append(relation("M07","metodologia","instrumentos",
                "Metodología ↔ instrumentos","revisar",
                "La mera presencia de instrumentos no demuestra su pertinencia.",
                "Instrumentos "+("consignados" if instrument else "ausentes")
                +"; metodología "+("consignada" if methodology else "ausente"),
                "Contrastar instrumentos con población, categorías y objetivos."))
    summary=Counter(x.state for x in edges)
    return {
        "version":"1.3",
        "nodes":[{"id":key,"label":label} for key,label in NODES],
        "edges":[asdict(x) for x in edges],
        "summary":{x:summary.get(x,0) for x in ("evidencia_parcial","revisar","alerta")},
        "method":"heuristic_traceability",
        "limitations":"Las coincidencias léxicas solo ofrecen evidencia parcial. No se certifica coherencia ni se emiten puntajes.",
    }


def case_library(base:dict) -> list[dict]:
    """Tres ejemplos sintéticos fijos para una validación diferencial transparente."""
    bad=deepcopy(base)
    aligned=deepcopy(base)
    aligned["specific_objectives"][2] = (
        "Diseñar los componentes de una estrategia didáctica para fortalecer las competencias investigativas."
    )
    incomplete=deepcopy(base)
    incomplete["question"]=""
    incomplete["instruments"]=""
    cases=[
        ("con_inconsistencia","Proyecto propositivo con objetivo de impacto",bad),
        ("ajustado","Proyecto con objetivo reformulado",aligned),
        ("incompleto","Proyecto con componentes ausentes",incomplete),
    ]
    return [{"id":id,"label":label,"matrix":build_matrix(project)}
            for id,label,project in cases]
