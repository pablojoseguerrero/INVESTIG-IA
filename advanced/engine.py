"""Motor de recuperación local y coordinación de agentes. No necesita API keys."""
from __future__ import annotations
from dataclasses import dataclass, asdict
import hashlib
import math
import re
import unicodedata
from collections import Counter

STOP = {"para","como","desde","sobre","entre","este","esta","esas",
        "unos","unas","mediante","estudio","investigacion","proyecto",
        "the","with","that","from","which","and","are"}

def tokens(text: str) -> list[str]:
    t = "".join(c for c in unicodedata.normalize("NFKD", str(text).lower())
                if not unicodedata.combining(c))
    return [w for w in re.findall(r"[a-z0-9]+", t)
            if len(w) > 3 and w not in STOP]

def chunk_document(text: str, size: int = 950, overlap: int = 120) -> list[tuple[int,str]]:
    """Fragmentos textuales con posiciones rastreables, conservando los saltos originales."""
    if not 0 <= overlap < size or size < 100:
        raise ValueError("Tamaño y solapamiento inválidos.")
    text = str(text).strip()
    if not text:
        return []
    spans = []
    start = 0
    while start < len(text):
        end = min(len(text),start+size)
        if end < len(text):
            split = text.rfind(" ",start+size//2,end)
            if split > start:
                end=split+1
        spans.append((start,text[start:end]))
        if end == len(text):
            break
        start=max(start+1,end-overlap)
    return spans

@dataclass(frozen=True)
class Passage:
    source: str
    offset: int
    text: str
    score: float
    citation_id: str
    method: str = "tfidf_local"

def retrieve(question: str, documents: dict[str,str], top_k:int = 4) -> list[Passage]:
    """TF-IDF coseno local, sin servicios externos ni afirmaciones de veracidad."""
    if not 1 <= top_k <= 20:
        raise ValueError("top_k fuera de rango")
    chunks=[]
    for name,content in sorted(documents.items()):
        if not name.strip() or len(content)>100000:
            raise ValueError("Fuente sin nombre o demasiado extensa")
        for start,part in chunk_document(content):
            ident=hashlib.sha256(f"{name}:{start}:{part}".encode()).hexdigest()[:12]
            chunks.append((name,start,part,ident,tokens(part)))
    if not chunks or not tokens(question):
        return []
    query=Counter(tokens(question))
    count=len(chunks)
    df=Counter(w for _,_,_,_,t in chunks for w in set(t))
    idf={w:math.log((count+1)/(df[w]+1))+1 for w in df}
    def vector(ct):
        return {w: (1+math.log(n))*idf.get(w,math.log(count+1)+1)
                for w,n in ct.items() if n}
    q=vector(query)
    qnorm=math.sqrt(sum(x*x for x in q.values()))
    results=[]
    for name,start,part,ident,term in chunks:
        d=vector(Counter(term))
        norm=math.sqrt(sum(v*v for v in d.values()))
        score=sum(q.get(w,0)*val for w,val in d.items())/(qnorm*norm) if qnorm*norm else 0
        if score > 0:
            results.append(Passage(name,start,part,round(score,5),ident))
    return sorted(results,key=lambda x:(-x.score,x.source,x.offset))[:top_k]

def accepted_quote(quote: str, project:dict, passages:list[Passage]) -> bool:
    """Una observación solo pasa si su cita literal aparece en la entrada o las fuentes."""
    quote=quote.strip()
    if not quote or len(quote)>300:
        return False
    fields=[str(x) for x in project.values() if not isinstance(x,(list,dict))]
    for x in project.values():
        if isinstance(x,list):
            fields.extend(str(i) for i in x)
    return any(quote in s for s in fields) or any(quote in p.text for p in passages)

SYNTHETIC_CRITERIA={
    "alcance": (
        "En una investigación propositiva sin implementación la propuesta no se aplica "
        "durante el estudio; no es coherente declarar una evaluación causal de su impacto "
        "sin un diseño de intervención adicional."),
    "trazabilidad": (
        "Una observación metodológica debe identificar el criterio de revisión, el pasaje "
        "que la sustenta y una recomendación. Las coincidencias léxicas no acreditan validez científica."),
    "instrumentos": (
        "Los instrumentos de recolección de datos se relacionan con objetivos, población, "
        "categorías y procedimientos del estudio; su sola mención no demuestra adecuación.")
}
SYNTHETIC_DOCS={"criterios_internos_demo.txt":"\n\n".join(SYNTHETIC_CRITERIA.values())}

def deterministic_review(project:dict) -> dict:
    """Análisis explícito y reproducible, con evidencia del texto del usuario."""
    kind=str(project.get("research_type","")).lower()
    objectives=project.get("specific_objectives",[])
    if not isinstance(objectives,list):
        raise ValueError("specific_objectives debe ser una lista")
    findings=[]
    if "sin implement" in kind:
        for i,s in enumerate(objectives[:20],1):
            if not isinstance(s,str):
                continue
            triggers=[t for t in ("implementar","evaluar el impacto","medir el impacto",
                                   "aplicar la estrategia","pretest","postest")
                      if t in s.lower()]
            if triggers:
                findings.append({
                    "criterion":"Alcance del estudio frente a objetivo específico",
                    "status":"Inconsistente",
                    "evidence":s[:300],
                    "explanation":"Se encontró una acción de intervención en un estudio declarado sin implementación.",
                    "recommendation":"Reformular el objetivo o justificar un diseño con intervención.",
                    "objective_number":i,"triggers":triggers,"origin":"rule",
                })
    return {"observations":findings,"method":"rules","reviewed_by_expert":False}

def workflow(project:dict, documents:dict[str,str]|None=None, semantic:bool=False,
             llm:bool=False, invoke_model=None) -> dict:
    """Agentes coordinados: extractor, documental, metodólogo y auditor.

    semantic=True requiere un recuperador externo configurado: no se simula.
    invoke_model es una función inyectable, que no se llama sin opt-in explícito.
    """
    if semantic:
        raise ValueError("No hay índice semántico conectado: use recuperación local TF-IDF.")
    sources=documents or SYNTHETIC_DOCS
    question=str(project.get("question") or project.get("title") or "")
    evidence=retrieve(question+" metodología coherencia objetivos implementación",sources)
    deterministic=deterministic_review(project)
    optional={"mode":"disabled","observations":[]}
    if llm:
        if invoke_model is None:
            raise RuntimeError("LLM solicitado sin cliente configurado.")
        optional=invoke_model(project,evidence)
    clean=[]
    for item in optional.get("observations",[])[:5]:
        if not isinstance(item,dict):
            continue
        quote=str(item.get("evidence",""))
        if not accepted_quote(quote,project,evidence):
            continue
        clean.append({
            "criterion":str(item.get("criterion",""))[:180],
            "evidence":quote,
            "explanation":str(item.get("explanation",""))[:1500],
            "recommendation":str(item.get("recommendation",""))[:1500],
            "origin":"llm_unverified"
        })
    return {
        "engine":"INVESTIG-IA V1.2",
        "workflow":["A1 extraction","A2 local retrieval","A3 methodological review",
                    "A4 audit with literal-evidence filter"],
        "retrieval":{"method":"tfidf_local","passages":[asdict(x) for x in evidence]},
        "deterministic":deterministic,
        "generative":{"mode":"llm_unverified" if llm else "disabled",
                      "observations":clean},
        "notice":"Dictamen orientativo. La coincidencia de citas no valida las conclusiones ni la fuente.",
    }
