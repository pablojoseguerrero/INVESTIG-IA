"""INVESTIG-IA V1.4 — validación offline del detector de incoherencias.

La biblioteca es SINTÉTICA, creada para probar reglas lexicales R03/M06.
No equivale a validación externa con expertos ni a medir la calidad de un LLM.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from web import DEMO
from advanced.matrix import build_matrix

@dataclass(frozen=True)
class Scenario:
    id: str
    name: str
    research_type: str
    objective: str
    expected_alert: bool
    rationale: str

SCENARIOS=(
    Scenario("B01","Impacto en proyecto sin aplicación",
             "Propositiva sin implementación",
             "Implementar la estrategia y evaluar el impacto de la intervención.",
             True,"Se describe intervención y evaluación del impacto, incompatibles con no aplicación."),
    Scenario("B02","Solo diseño de propuesta",
             "Propositiva sin implementación",
             "Diseñar los componentes de una estrategia didáctica innovadora.",
             False,"Solo propone diseño, sin intervención."),
    Scenario("B03","Evaluación de impacto experimental",
             "Experimental con intervención",
             "Implementar la estrategia y evaluar el impacto de la intervención.",
             False,"El alcance declarado no afirma que la propuesta carezca de aplicación."),
    Scenario("B04","Aplicación de estrategia sin intervención",
             "Propositiva sin implementación",
             "Aplicar la estrategia en aula y analizar los resultados.",
             True,"Aplicación explícita en un estudio declarado sin implementación."),
    Scenario("B05","Diagnóstico del estado actual",
             "Propositiva sin implementación",
             "Diagnosticar competencias investigativas mediante cuestionarios.",
             False,"Un diagnóstico es compatible con la fase diagnóstica del estudio."),
    Scenario("B06","Análisis posprueba sin aplicación",
             "Propositiva sin implementación",
             "Realizar postest para evaluar resultados de los participantes.",
             True,"Alude a una medición posterior a la intervención."),
    Scenario("B07","Aplicación de encuesta diagnóstica",
             "Propositiva sin implementación",
             "Aplicar un cuestionario para diagnosticar necesidades formativas.",
             False,"Aplicar un instrumento de diagnóstico no significa implementar la propuesta."),
    Scenario("B08","Evaluación de efectividad sin intervención",
             "Propositiva sin implementación",
             "Comprobar la efectividad de la estrategia en el rendimiento estudiantil.",
             True,"Exige valorar un efecto sin que exista intervención en el diseño declarado."),
    Scenario("B09","Validación por expertos",
             "Propositiva sin implementación",
             "Validar la pertinencia de la propuesta mediante juicio de expertos.",
             False,"La valoración experta no presupone aplicación de la propuesta."),
)

def evaluate_cases() -> dict:
    results=[]
    for case in SCENARIOS:
        project=deepcopy(DEMO)
        project["research_type"]=case.research_type
        project["specific_objectives"]=[case.objective]
        matrix=build_matrix(project)
        alert=any(x["id"]=="M06" and x["state"]=="alerta" for x in matrix["edges"])
        results.append({
            "id":case.id,"name":case.name,"expected_alert":case.expected_alert,
            "detected_alert":alert,"correct":alert==case.expected_alert,
            "rationale":case.rationale,"objective":case.objective,
        })
    tp=sum(r["expected_alert"] and r["detected_alert"] for r in results)
    fp=sum(not r["expected_alert"] and r["detected_alert"] for r in results)
    tn=sum(not r["expected_alert"] and not r["detected_alert"] for r in results)
    fn=sum(r["expected_alert"] and not r["detected_alert"] for r in results)
    def safe(n,d): return round(n/d,4) if d else None
    precision=safe(tp,tp+fp);recall=safe(tp,tp+fn)
    f1=safe(2*tp,2*tp+fp+fn)
    return {
        "version":"1.4",
        "scope":"simulated_cases_only",
        "label_type":"manually_authored_synthetic_expectations",
        "rule":"M06: alcance ↔ objetivos",
        "confusion_matrix":{"TP":tp,"FP":fp,"TN":tn,"FN":fn},
        "metrics":{"precision":precision,"recall":recall,"f1":f1,
                   "accuracy":safe(tp+tn,len(results))},
        "cases":results,
        "disclaimer":"Resultados ilustrativos únicamente sobre casos sintéticos. No hay evaluación de expertos ni LLM.",
    }
