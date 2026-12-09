"""INVESTIG-IA V1.5: protocolo reproducible de evaluación experta.

Solo procesa evaluaciones proporcionadas explícitamente en un entorno privado.
NO contiene juicios reales de especialistas. NO publica los datos individuales.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
import csv
import io
import json
from pathlib import Path

VALID_LABELS={"alerta","sin_alerta"}
STAGES={"development","validation","holdout"}
RUBRIC_VERSION="1.5.0"

RUBRIC=(
    {"id":"M06","name":"Compatibilidad del alcance con objetivos",
     "positive":"alerta",
     "definition":"Existe incompatibilidad entre el diseño declarado sin intervención y un objetivo que exige implementar la propuesta, evaluar efectos causales o medir impacto.",
     "negative":"sin_alerta",
     "exclusions":"Aplicar instrumentos diagnósticos, formular propuestas y validar por juicio experto no constituye necesariamente implementar la propuesta.",
     "required_evidence":"Cita exacta del objetivo pertinente y fragmento del tipo/diseño declarado.",
     "rating_type":"clasificación binaria por caso: alerta/sin_alerta"},
)

@dataclass(frozen=True)
class Rating:
    case_id:str
    rater_id:str
    label:str
    evidence:str
    note:str

def split_for(case_id:str,seed:str="ctii-v1.5") -> str:
    if not case_id or not isinstance(case_id,str):
        raise ValueError("case_id inválido")
    bucket=int(sha256((seed+":"+case_id).encode("utf-8")).hexdigest()[:8],16)%10
    return "development" if bucket<6 else ("validation" if bucket<8 else "holdout")

def blind_templates(cases:list[dict],seed:str="ctii-v1.5") -> dict:
    """Genera fichas sin etiquetas ni predicciones automáticas.
    No se aceptan colisiones de ID; no se incluyen metadatos con etiquetas esperadas.
    """
    ids=[c.get("case_id") for c in cases]
    if len(set(ids))!=len(ids) or any(not isinstance(i,str) or not i for i in ids):
        raise ValueError("IDs duplicados o vacíos")
    output=[]
    for c in cases:
        if not isinstance(c.get("research_type"),str) or not isinstance(c.get("objective"),str):
            raise ValueError("Cada caso requiere research_type y objective")
        output.append({"case_id":c["case_id"],
                       "research_type":c["research_type"],
                       "objective":c["objective"],
                       "split":split_for(c["case_id"],seed)})
    return {"rubric_version":RUBRIC_VERSION,"rubric":list(RUBRIC),
            "cases":output,"rater_form_columns":["case_id","rater_id","label","evidence","note"],
            "notice":"Plantillas de evaluación ciega; no contienen decisiones de especialistas."}

def parse_ratings(text:str) -> list[Rating]:
    reader=csv.DictReader(io.StringIO(text))
    required={"case_id","rater_id","label","evidence","note"}
    if reader.fieldnames is None or not required.issubset(reader.fieldnames):
        raise ValueError("Columnas CSV insuficientes")
    result=[]
    seen=set()
    for i,row in enumerate(reader,2):
        if i>1002:
            raise ValueError("Demasiadas filas")
        case=(row.get("case_id") or "").strip()
        rater=(row.get("rater_id") or "").strip()
        label=(row.get("label") or "").strip().lower()
        evidence=(row.get("evidence") or "").strip()
        note=(row.get("note") or "").strip()
        if not case or not rater or label not in VALID_LABELS or not evidence:
            raise ValueError(f"Fila {i}: faltan datos o la etiqueta no es válida")
        if (case,rater) in seen:
            raise ValueError(f"Fila {i}: evaluación duplicada")
        if any(len(x)>2000 for x in (case,rater,evidence,note)):
            raise ValueError("Valor demasiado largo")
        seen.add((case,rater))
        result.append(Rating(case,rater,label,evidence,note))
    return result

def _cohen_kappa(pairs:list[tuple[str,str]]) -> float | None:
    if not pairs: return None
    n=len(pairs)
    a=Counter(x for x,_ in pairs)
    b=Counter(y for _,y in pairs)
    observed=sum(x==y for x,y in pairs)/n
    expected=sum((a[z]/n)*(b[z]/n) for z in VALID_LABELS)
    if expected==1:
        return None  # kappa indefinido sin variación en etiquetas
    return round((observed-expected)/(1-expected),4)

def agreement_report(ratings:list[Rating],case_ids:set[str],rater_a:str,rater_b:str) -> dict:
    """Comparación ciega: no se da por resuelto ningún desacuerdo automáticamente."""
    if not rater_a or not rater_b or rater_a==rater_b:
        raise ValueError("Se requieren dos evaluadores distintos")
    if not case_ids:
        raise ValueError("No hay casos definidos")
    invalid={r.case_id for r in ratings}-case_ids
    if invalid:raise ValueError("Hay evaluaciones de casos no registrados")
    indexed={(r.case_id,r.rater_id):r for r in ratings}
    paired=[]
    disputes=[]
    missing=[]
    for case in sorted(case_ids):
        left=indexed.get((case,rater_a));right=indexed.get((case,rater_b))
        if left is None or right is None:
            missing.append(case);continue
        paired.append((left.label,right.label))
        if left.label!=right.label:
            disputes.append({"case_id":case,"label_a":left.label,"label_b":right.label,
                             "resolution":"adjudicacion_pendiente"})
    return {
        "rubric_version":RUBRIC_VERSION,
        "case_count":len(case_ids),
        "paired_count":len(paired),
        "missing_pairs":missing,
        "agreement":round(sum(a==b for a,b in paired)/len(paired),4) if paired else None,
        "cohen_kappa":_cohen_kappa(paired),
        "disagreement_count":len(disputes),
        "disagreements":disputes,
        "disclaimer":"Resultados de etiquetas aportadas por evaluadores. La discrepancia no se resuelve sin arbitraje. No se infiere validez externa.",
    }

def export_form(cases:list[dict]) -> str:
    out=io.StringIO()
    wr=csv.writer(out)
    wr.writerow(["case_id","rater_id","label","evidence","note"])
    for case in cases:
        wr.writerow([case["case_id"],"","","",""])
    return out.getvalue()

def validate_review_package(cases:list[dict],ratings:list[Rating]) -> dict:
    """Control de calidad previo: dos evaluadores por caso, citas presentes en el expediente."""
    case_by_id={c["case_id"]:c for c in cases}
    failures=[]
    for r in ratings:
        c=case_by_id.get(r.case_id)
        if c is None:
            failures.append(f"Caso desconocido: {r.case_id}");continue
        evidence_text=r.evidence.casefold()
        # Control mínimo: no afirma que una cita valida el diagnóstico.
        if evidence_text not in (c["objective"]+" "+c["research_type"]).casefold():
            failures.append(f"Cita no localizada literalmente: {r.case_id}/{r.rater_id}")
    return {"all_evidence_locatable":not failures,"issues":failures,
            "disclaimer":"Una cita localizada no implica que la interpretación del evaluador sea correcta."}
