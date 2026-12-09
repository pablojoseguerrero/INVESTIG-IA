"""INVESTIG-IA | Public synthetic demonstration for Khipus.ai Hackathon.
A standalone, auditable FastAPI application. No external AI or secrets required.
The diagnostic rules are heuristics, not scientific certification.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
import json
import os
import re
import unicodedata

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response, FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="INVESTIG-IA", version="1.9.0", docs_url="/api/docs")
DEMO_ONLY = os.getenv("PUBLIC_DEMO_ONLY", "1") == "1"

DEMO = {
    "title": "Estrategia didáctica para fortalecer las competencias investigativas de estudiantes universitarios",
    "problem": "Dificultades en el desarrollo de competencias investigativas de estudiantes universitarios.",
    "question": "¿Cómo fortalecer las competencias investigativas mediante una estrategia didáctica?",
    "general_objective": "Proponer una estrategia didáctica para fortalecer las competencias investigativas.",
    "specific_objectives": [
        "Sistematizar fundamentos teóricos sobre competencias investigativas y estrategias didácticas.",
        "Diagnosticar el nivel actual de competencias investigativas.",
        "Implementar la estrategia didáctica y evaluar el impacto en los estudiantes."
    ],
    "category_problem": "Competencias investigativas",
    "category_solution": "Estrategia didáctica",
    "analysis_unit": "Estudiantes universitarios",
    "context": "Facultad de Ciencias de la Educación, universidad pública",
    "academic_level": "Maestría",
    "research_type": "Propositiva sin implementación",
    "design": "No experimental",
    "methodology": "Enfoque mixto, diseño no experimental, estudio diagnóstico-propositivo.",
    "instruments": "Cuestionario para estudiantes y entrevista a docentes."
}
FIELDS = set(DEMO)

class RequestData(BaseModel):
    project: dict = Field(default_factory=dict)
    sources: dict[str, str] = Field(default_factory=dict)
    use_llm: bool = False
    semantic: bool = False

@app.middleware("http")
async def protect(request: Request, call_next):
    response = await call_next(request)
    response.headers.update({
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Cache-Control": "no-store",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data:",
    })
    return response

def words(value):
    text = "".join(ch for ch in unicodedata.normalize("NFKD", str(value).lower()) if not unicodedata.combining(ch))
    stop = {"para", "esta", "este", "como", "mediante", "sobre", "desde", "unas", "unos", "entre", "donde", "cual", "cuales", "porque"}
    return set(w for w in re.findall(r"[a-z0-9]+", text) if len(w) > 3 and w not in stop)

def finding(code, criterion, status, evidence, explanation, recommendation):
    return {"code":code, "criterion":criterion, "status":status,
            "evidence":str(evidence), "explanation":explanation,
            "recommendation":recommendation, "is_automatic":True}

def diagnose(project):
    p = {k: project.get(k, "" if k != "specific_objectives" else []) for k in FIELDS}
    if not isinstance(p["specific_objectives"], list):
        raise HTTPException(422, "specific_objectives debe ser una lista")
    p["specific_objectives"] = [str(x).strip() for x in p["specific_objectives"][:20]]
    for key, value in p.items():
        if key != "specific_objectives":
            if not isinstance(value, str):
                raise HTTPException(422, "Los campos deben ser cadenas de texto")
            p[key] = value.strip()[:12000]

    fs = []
    required = {"title":"Tema", "problem":"Problema", "question":"Pregunta", 
                "general_objective":"Objetivo general", "analysis_unit":"Unidad de análisis",
                "context":"Contexto"}
    missing = [label for key, label in required.items() if not p[key]]
    if not p["specific_objectives"]: missing.append("Objetivos específicos")
    fs.append(finding("R01", "Completitud estructural", "Revisar" if missing else "Coherente",
                      ", ".join(missing) if missing else "Campos mínimos completos",
                      "Se verifica la presencia de información, no su suficiencia científica.",
                      "Completar datos faltantes." if missing else "Revisar conceptos de manera manual."))

    overlap = words(p["question"]) & words(p["general_objective"])
    fs.append(finding("R02", "Pregunta ↔ objetivo general",
                      "Coherente" if overlap else "Revisar",
                      "Términos compartidos: " + (", ".join(sorted(overlap)[:12]) if overlap else "ninguno"),
                      "Coincidencia léxica orientativa; no demuestra coherencia conceptual.",
                      "Contrastar propósito, unidad de análisis y contexto con criterio experto."))

    is_propositional = "sin implement" in p["research_type"].lower()
    triggers = ("implementar", "aplicar la estrategia", "aplicar la propuesta", "ejecutar la intervención", "evaluar el impacto", "medir el impacto", "comprobar la efectividad", "pretest", "postest")
    suspicious = [f"OE{i}: " + ", ".join(t for t in triggers if t in objective.lower())
                  for i, objective in enumerate(p["specific_objectives"], 1)
                  if any(t in objective.lower() for t in triggers)] if is_propositional else []
    fs.append(finding("R03", "Alcance propositivo ↔ objetivos específicos",
                      "Inconsistente" if suspicious else "Coherente",
                      "; ".join(suspicious) if suspicious else "Sin patrones de intervención incompatibles",
                      "En un estudio propositivo sin aplicación, los objetivos de intervención o impacto requieren reconsiderar el diseño." if suspicious
                      else "Una regla léxica no descarta otras inconsistencias.",
                      "Reformular los objetivos de intervención o justificar un nuevo diseño." if suspicious
                      else "Contrastar manualmente los alcances de todos los objetivos."))

    shared = words(p["category_problem"]) & words(p["general_objective"])
    fs.append(finding("R04", "Categoría problema ↔ objetivo",
                      "Coherente" if shared else "Revisar",
                      "Coincidencias: " + (", ".join(sorted(shared)) if shared else "ninguna"),
                      "La revisión lexical puede omitir sinónimos y relaciones conceptuales.",
                      "Verificar correspondencia conceptual de la categoría problema."))

    fs.append(finding("R05", "Instrumentos ↔ metodología", "Revisar",
                      "Instrumentos: " + ("consignados" if p["instruments"] else "no consignados")
                      + "; metodología: " + ("consignada" if p["methodology"] else "ausente"),
                      "La adecuación de los instrumentos requiere comprobación experta incluso si ambos apartados existen.",
                      "Contrastar instrumentos con objetivos, categorías, población, enfoque y diseño."))
    summary = dict(Counter(item["status"] for item in fs))
    summary = {status:summary.get(status,0) for status in ("Coherente","Revisar","Inconsistente")}
    return {
        "project":p, "findings":fs, "summary":summary,
        "processing_log":["A1 Extractor: campos normalizados",
                          "A2 Metodólogo: cinco reglas aplicadas",
                          "A3 Documental: criterios operativos internos, sin RAG remoto",
                          "A4 Auditor: observaciones consolidadas para revisión humana"],
        "references":[{"id":"M-01","title":"Criterio operativo interno: coherencia metodológica",
                       "scope":"Regla ilustrativa, no fuente bibliográfica validada",
                       "text":"Comparar la pregunta, el objetivo, la unidad de análisis y el alcance."}],
        "generated_at":datetime.now(timezone.utc).isoformat(),
        "engine":"INVESTIG-IA V1.1 · reglas explicitas / sin LLM remoto"
    }

def prepared(payload:RequestData):
    if DEMO_ONLY and (payload.project != DEMO or payload.sources or payload.use_llm or payload.semantic):
        raise HTTPException(403, "Demostración pública: solo se permite el caso sintético.")
    if payload.use_llm or payload.semantic:
        raise HTTPException(501, "La demostración pública no incluye conexiones a modelos externos.")
    if set(payload.project) - FIELDS:
        raise HTTPException(422, "Campos no reconocidos en el proyecto")
    if len(json.dumps(payload.project, ensure_ascii=False)) > 45000:
        raise HTTPException(413, "Proyecto demasiado largo")
    if payload.sources and (len(payload.sources)>5 or any(len(x)>28000 for x in payload.sources.values())):
        raise HTTPException(413, "Fuentes demasiado extensas")
    result = diagnose(payload.project)
    return result

def make_pdf(d):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from xml.sax.saxutils import escape
    buf=BytesIO()
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="MainTitleCustom", parent=styles["Title"], alignment=TA_CENTER,
                               textColor=colors.HexColor("#12324C")))
    doc=SimpleDocTemplate(buf, leftMargin=44, rightMargin=44, topMargin=42,bottomMargin=40)
    story=[Paragraph("INVESTIG-IA | Informe de diagnóstico", styles["MainTitleCustom"]),
           Paragraph("Proyecto académico para Hackathon Khipus.ai", styles["Normal"]),Spacer(1,18)]
    story += [Paragraph("<b>Tema:</b> "+escape(d["project"]["title"]), styles["Normal"]),Spacer(1,10)]
    for item in d["findings"]:
        story.extend([Paragraph(escape(item["code"]+" · "+item["criterion"]+" — "+item["status"]),styles["Heading3"]),
                      Paragraph("<b>Evidencia:</b> "+escape(item["evidence"]), styles["Normal"]),
                      Paragraph("<b>Análisis:</b> "+escape(item["explanation"]), styles["Normal"]),
                      Paragraph("<b>Recomendación:</b> "+escape(item["recommendation"]),styles["Normal"]),Spacer(1,10)])
    story.append(Paragraph("Las reglas son heurísticas. El diagnóstico requiere validación humana.",styles["Italic"]))
    story.append(Paragraph("© PABLO JOSE GUERRERO · INVESTIG-IA · 2026",styles["Normal"]))
    doc.build(story)
    return buf.getvalue()

def make_docx(d):
    from docx import Document
    file=Document()
    file.add_heading("INVESTIG-IA | Diagnóstico de coherencia",0)
    file.add_paragraph("Autor: PABLO JOSE GUERRERO · Hackathon Khipus.ai")
    file.add_heading(d["project"]["title"],1)
    for item in d["findings"]:
        file.add_heading(item["code"]+". "+item["criterion"]+" — "+item["status"],2)
        for label,key in (("Evidencia","evidence"),("Análisis","explanation"),("Recomendación","recommendation")):
            file.add_paragraph(label+": "+item[key])
    file.add_paragraph("Nota: herramienta de apoyo. Se requiere validación humana.")
    buf=BytesIO()
    file.save(buf)
    return buf.getvalue()

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML

@app.get("/assets/local_lab.js", include_in_schema=False)
def local_lab_asset():
    """Código verificable de diagnóstico local; nunca envía entradas al servidor."""
    return FileResponse(Path(__file__).parent/"assets"/"local_lab.js",
                        media_type="application/javascript",
                        headers={"Cache-Control":"no-store"})

@app.get("/api/health")
def health():
    return {"status":"ok","project":"INVESTIG-IA","version":"1.9.0",
            "public_demo_only":DEMO_ONLY,"requires_credentials":False}

@app.get("/api/demo")
def demo():
    return DEMO

@app.get("/api/advanced-demo")
def advanced_demo():
    """Lectura documental sobre un corpus SINTÉTICO fijo, sin modelos ni datos privados."""
    from advanced.engine import workflow
    return workflow(DEMO)

@app.get("/api/matrix-demo")
def matrix_demo():
    """Matriz verificable para el ejemplo sintético autorizado."""
    from advanced.matrix import build_matrix
    return build_matrix(DEMO)

@app.get("/api/comparison-demo")
def comparison_demo():
    """Comparación controlada entre tres casos sintéticos del Hackathon."""
    from advanced.matrix import case_library
    return {"cases":case_library(DEMO),"model_invocations":0}

@app.get("/api/benchmark-demo")
def benchmark_demo():
    """Valida reglas heurísticas con expectativas sintéticas fijas, NO con evaluación experta."""
    from advanced.benchmark import evaluate_cases
    return evaluate_cases()

@app.get("/api/validation-protocol")
def validation_protocol():
    """Publica la rúbrica y los requisitos, nunca las evaluaciones privadas."""
    from advanced.expert_validation import RUBRIC,RUBRIC_VERSION
    return {
        "version":RUBRIC_VERSION,
        "rubric":list(RUBRIC),
        "process":["Preparar casos sintéticos y separar desarrollo/validación/reserva",
                   "Entregar a dos evaluadores una plantilla sin etiquetas esperadas",
                   "Registrar decisión, evidencia literal y justificación",
                   "Calcular concordancia y listar desacuerdos sin resolverlos automáticamente",
                   "Realizar adjudicación humana y documentar límites de validez"],
        "expert_reviews_completed":0,
        "no_private_data_published":True,
        "warning":"Esta ruta describe un protocolo. No existen dictámenes de expertos publicados ni validados."
    }

@app.get("/api/llm-audit-demo")
def llm_audit_demo():
    """Demostración de filtros con respuestas prediseñadas. Sin LLM ni textos privados."""
    from advanced.llm_audit import evaluate_mock_suite
    return evaluate_mock_suite(DEMO)

@app.get("/api/llm-status")
def llm_status():
    """Capacidades documentadas; no consulta secretos ni hace solicitudes externas."""
    return {
        "version":"1.7",
        "public_mode":"synthetic_only",
        "live_llm_enabled":False,
        "private_pipeline_implemented":True,
        "provider_contract_tested_with_mock":True,
        "real_provider_verified":False,
        "supported_demo_features":["five_rules","matrix","local_tfidf",
                                   "benchmark","expert_validation_protocol",
                                   "simulated_llm_audit","pdf_docx_json"],
        "message":"La conexión privada requiere consentimiento y credenciales propias. No hay llamadas a LLM en Render."
    }

@app.get("/api/cases")
def cases_catalog():
    from advanced.demo_cases import list_cases
    return {"cases":list_cases(DEMO),"model_invocations":0,"public_synthetic_only":True}

@app.get("/api/cases/{case_id}")
def case_detail(case_id:str):
    from advanced.demo_cases import get_case
    try:
        return get_case(case_id,DEMO)
    except KeyError:
        raise HTTPException(404,"Caso sintético no disponible")

@app.get("/api/analyze-case/{case_id}")
def analyze_case(case_id:str):
    from advanced.demo_cases import get_case
    try:
        sample=get_case(case_id,DEMO)
    except KeyError:
        raise HTTPException(404,"Caso sintético no disponible")
    result=diagnose(sample)
    return {"case_id":case_id,"diagnostic":result,"model_invocations":0,
            "method":"heuristic_only","human_review_required":True}

@app.get("/api/export-case/{case_id}/{format}")
def export_case(case_id:str,format:str):
    from advanced.demo_cases import get_case
    try:
        sample=get_case(case_id,DEMO)
    except KeyError:
        raise HTTPException(404,"Caso sintético no disponible")
    d=diagnose(sample)
    if format=="pdf":
        return Response(make_pdf(d),media_type="application/pdf",
                        headers={"Content-Disposition":f'attachment; filename="INVESTIG-IA_{case_id}.pdf"'})
    if format=="docx":
        return Response(make_docx(d),
                        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        headers={"Content-Disposition":f'attachment; filename="INVESTIG-IA_{case_id}.docx"'})
    if format=="json":
        return Response(json.dumps(d,indent=2,ensure_ascii=False),
                        media_type="application/json",
                        headers={"Content-Disposition":f'attachment; filename="INVESTIG-IA_{case_id}.json"'})
    raise HTTPException(404,"Formato no disponible")

@app.post("/api/analyze")
def analyze(payload:RequestData):
    d=prepared(payload)
    return {"diagnostic":d,"suggestions":{"mode":"desactivado","observaciones":[]},
            "orchestration":"deterministic","retrieved":0}

@app.post("/api/export/{format}")
def export(format:str,payload:RequestData):
    d=prepared(payload)
    if format=="pdf":
        return Response(make_pdf(d),media_type="application/pdf",
                        headers={"Content-Disposition":'attachment; filename="INVESTIG-IA_diagnostico.pdf"'})
    if format=="docx":
        return Response(make_docx(d),media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        headers={"Content-Disposition":'attachment; filename="INVESTIG-IA_diagnostico.docx"'})
    if format=="json":
        return Response(json.dumps(d,indent=2,ensure_ascii=False),media_type="application/json",
                        headers={"Content-Disposition":'attachment; filename="INVESTIG-IA_diagnostico.json"'})
    raise HTTPException(404,"Formato no disponible")

@app.post("/api/extract")
async def extract(request:Request):
    raise HTTPException(403,"La carga de documentos reales no está habilitada en esta demostración pública.")

HTML = """<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>INVESTIG-IA | Diagnóstico investigativo</title>
<style>
:root{font-family:Inter,system-ui,-apple-system,Arial,sans-serif;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:#071322;color:#e9f3fa}
main{max-width:1120px;margin:auto;padding:35px 20px 65px}
header{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:32px}
.brand{display:flex;align-items:center;gap:14px;font-size:25px;font-weight:800}.mark{display:grid;place-items:center;width:48px;height:48px;border-radius:15px;background:linear-gradient(140deg,#12c5ad,#4d92fc);color:#05223d}
.tag{padding:9px 13px;border-radius:999px;border:1px solid #2d5163;color:#a4d7d6;font-size:12px}
.hero{padding:30px 34px;border-radius:24px;background:linear-gradient(115deg,#102b40,#113d4b);border:1px solid #2c5168;margin-bottom:22px}
h1{font-size:clamp(28px,5vw,46px);line-height:1.14;margin:0 0 14px}h2{margin:0 0 16px;font-size:20px}
p{color:#b6c9d5;line-height:1.65}.two{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.panel{border:1px solid #23425b;background:#0d2034;border-radius:21px;padding:24px}
label{display:block;margin:12px 0 5px;font-weight:650;font-size:13px;color:#adc2d5}
select{width:100%;padding:12px;background:#061625;color:#edf7ff;border:1px solid #35516a;border-radius:10px;font:inherit}input,textarea{width:100%;padding:11px 12px;background:#061625;border:1px solid #35516a;border-radius:10px;color:#edf7ff;font:inherit;font-size:14px}
textarea{resize:vertical;min-height:78px}button{padding:12px 20px;border-radius:11px;border:0;background:linear-gradient(110deg,#26dabd,#5b9bf5);color:#07223c;font-weight:800;cursor:pointer}
button:disabled{opacity:.55;cursor:wait}.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.download{background:#203d54;color:white;border:1px solid #3c6380}.notice{font-size:13px;color:#9bafbb;margin-top:12px}
.stat{display:flex;gap:12px;flex-wrap:wrap;margin:12px 0 20px}
.stat span{padding:11px 14px;border-radius:12px;background:#122b40;font-weight:700}
.finding{padding:14px;border:1px solid #2c5065;border-radius:12px;margin-top:12px}
.finding h3{font-size:15px;margin:0 0 8px}.finding p{font-size:13px;margin:6px 0}
.coherente{border-left:4px solid #25c8ac}.revisar{border-left:4px solid #edb950}.inconsistente{border-left:4px solid #f77d7d}
footer{text-align:center;color:#829fb4;font-size:12px;margin-top:30px}
@media(max-width:840px){.two{grid-template-columns:1fr}.hero{padding:22px}header{flex-wrap:wrap}}
@media print {
 body{background:#fff;color:#111}
 main>header,main>.hero,main>section:not(#local-lab),main>.two,main>footer{display:none!important}
 #local-lab{background:#fff;color:#111;border:none;padding:0}
 #local-fields,#local-lab .actions,#local-lab>.notice{display:none!important}
 #local-results,.finding{color:#111!important;background:#fff!important}
 #local-results p,.finding p{color:#222!important}
 #local-results .stat span{background:#eee!important;color:#111!important}
}
</style></head><body><main>
<header><div class="brand"><div class="mark">IA</div>INVESTIG-IA</div><div class="tag">Hackathon Khipus.ai · AI for Social Good</div></header>
<section class="hero"><h1>Diagnóstico de coherencia investigativa</h1><p>Una herramienta de apoyo para revisar la correspondencia entre preguntas, objetivos, categorías y metodología. Esta versión pública trabaja con <b>casos sintéticos predefinidos</b>, sin enviar información a servicios externos.</p></section>
<section class="panel" style="margin-bottom:20px"><h2>Laboratorio interactivo de casos sintéticos · V1.8</h2>
<p>Selecciona uno de los tres proyectos de ejemplo. Podrás consultar su diagnóstico y descargar un informe independiente. Ningún campo permite enviar trabajos personales.</p>
<label for="case-select">Seleccionar proyecto de demostración</label>
<select id="case-select" aria-label="Caso sintético"></select>
<p class="notice" id="case-description">Selecciona un caso para comenzar.</p>
<div class="actions">
<button onclick="runSelectedCase()">Analizar caso seleccionado</button>
<button class="download" onclick="downloadSelectedCase('pdf')">PDF del caso</button>
<button class="download" onclick="downloadSelectedCase('docx')">Word del caso</button>
<button class="download" onclick="downloadSelectedCase('json')">JSON del caso</button></div>
<div id="case-results" aria-live="polite"><p class="notice">Aquí aparecerá el diagnóstico del caso seleccionado.</p></div>
</section>
<section id="local-lab" class="panel" style="margin-bottom:20px" aria-labelledby="local-title">
<h2 id="local-title">Laboratorio privado en tu navegador · V1.9</h2>
<p>Escribe los componentes de tu propia investigación y obtén una revisión heurística inicial <b>sin transmitir el contenido al servidor</b>. No utiliza IA generativa y no conserva el texto al cerrar la página. Evita introducir información sensible en equipos compartidos.</p>
<div id="local-fields"></div>
<div class="actions">
<button id="local-run" type="button">Analizar localmente</button>
<button id="local-download" class="download" type="button">Descargar JSON local</button>
<button id="local-print" class="download" type="button">Imprimir / guardar PDF</button>
<button id="local-reset" class="download" type="button">Limpiar todo</button>
</div>
<div class="notice">Diagnóstico orientativo basado en cinco heurísticas locales. No hay validación por expertos ni envío a ningún modelo externo. El archivo JSON y el PDF impreso quedan bajo tu control.</div>
<div id="local-results" aria-live="polite">Introduce la información de tu proyecto y selecciona Analizar localmente.</div>
</section>
<div class="two"><section class="panel"><h2>01 · Proyecto de demostración</h2><div id="fields"></div>
<div class="actions"><button id="analyze" onclick="analyze()">Analizar demostración</button></div>
<p class="notice">Los campos son de solo lectura. La edición y la carga de documentos reales están bloqueadas en este modo.</p></section>
<section class="panel"><h2>02 · Diagnóstico</h2><div id="results"><p>Ejecuta el análisis para visualizar los cinco criterios y las recomendaciones.</p></div>
<div class="actions"><button class="download" onclick="download('pdf')">Descargar PDF</button><button class="download" onclick="download('docx')">Descargar Word</button><button class="download" onclick="download('json')">Descargar JSON</button></div>
<p class="notice">Las observaciones proceden de reglas heurísticas y requieren validación de un investigador.</p>
<div class="actions"><button class="download" onclick="advancedDemo()">Analizar fuentes locales (V1.2)</button></div>
<div id="advanced" class="notice">Recuperación TF-IDF sobre criterios internos sintéticos. Sin LLM remoto.</div>
<div class="actions"><button class="download" onclick="matrixDemo()">Matriz de coherencia V1.3</button><button class="download" onclick="compareCases()">Comparar 3 casos</button></div>
<div id="matrix" class="notice">Matriz de siete relaciones; no asigna un puntaje ni certifica la investigación.</div>
<div class="actions"><button class="download" onclick="benchmarkDemo()">Evaluación técnica V1.4</button></div>
<div id="benchmark" class="notice">Pruebas sintéticas etiquetadas; no son resultados de campo ni validación por expertos.</div>
<div class="actions"><button class="download" onclick="expertProtocol()">Protocolo de validación V1.5</button></div>
<div id="expert" class="notice">Rúbrica y ruta de evaluación independiente. No hay dictámenes expertos aún.</div>
<div class="actions"><button class="download" onclick="llmAuditDemo()">Auditoría de respuestas IA V1.6</button></div>
<div id="llm-audit" class="notice">Prueba con respuestas simuladas. No se invoca ningún modelo externo.</div>
<div class="actions"><button class="download" onclick="llmStatus()">Estado de integración V1.7</button></div>
<div id="llm-status" class="notice">La conexión al modelo está aislada del entorno público.</div>
</section></div>
<footer>© PABLO JOSE GUERRERO · Red CTII.AI · INVESTIG-IA · 2026</footer></main>
<script>
let project=null;
const allowedCaseIds=new Set(['inconsistencia','corregido','incompleto']);
async function initCases(){
 try{
  const r=await fetch('/api/cases');if(!r.ok)throw Error('HTTP '+r.status);
  const data=await r.json();
  const sel=document.querySelector('#case-select');
  sel.innerHTML=data.cases.map(x=>'<option value="'+esc(x.id)+'">'+esc(x.label)+'</option>').join('');
  sel.onchange=()=>{
   const item=data.cases.find(x=>x.id===sel.value);
   document.querySelector('#case-description').textContent=item?item.description:'Caso no disponible';
   document.querySelector('#case-results').innerHTML='<p class="notice">Ejecuta el diagnóstico del caso seleccionado.</p>';
  };
  sel.onchange();
 }catch(e){document.querySelector('#case-description').textContent='No se pudo cargar el catálogo: '+e.message;}
}
function selectedCaseId(){
 const id=document.querySelector('#case-select').value;
 if(!allowedCaseIds.has(id))throw Error('Caso no autorizado');
 return id;
}
async function runSelectedCase(){
 const target=document.querySelector('#case-results');
 target.textContent='Ejecutando diagnóstico...';
 try{
  const id=selectedCaseId(),r=await fetch('/api/analyze-case/'+encodeURIComponent(id));
  if(!r.ok)throw Error('HTTP '+r.status);
  const d=(await r.json()).diagnostic;
  target.innerHTML='<div class="stat">'+Object.entries(d.summary).map(([k,v])=>'<span>'+esc(k)+': '+v+'</span>').join('')+'</div>'+
  d.findings.map(f=>'<div class="finding '+(f.status==='Coherente'?'coherente':f.status==='Revisar'?'revisar':'inconsistente')+
  '"><h3>'+esc(f.code+' · '+f.criterion+' — '+f.status)+'</h3><p><b>Evidencia:</b> '+esc(f.evidence)+
  '</p><p><b>Recomendación:</b> '+esc(f.recommendation)+'</p></div>').join('')+
  '<p class="notice">Resultado heurístico orientativo, no validación científica.</p>';
 }catch(e){target.textContent='Error: '+e.message;}
}
function downloadSelectedCase(format){
 try{
  const id=selectedCaseId();
  if(!['pdf','docx','json'].includes(format))throw Error('Formato inválido');
  const link=document.createElement('a');
  link.href='/api/export-case/'+encodeURIComponent(id)+'/'+format;
  link.download='INVESTIG-IA_'+id+'.'+format;document.body.appendChild(link);link.click();link.remove();
 }catch(e){document.querySelector('#case-results').textContent='Error: '+e.message;}
}

const labels={title:"Tema",problem:"Problema",question:"Pregunta central",general_objective:"Objetivo general",specific_objectives:"Objetivos específicos",category_problem:"Categoría problema",category_solution:"Categoría solución",analysis_unit:"Unidad de análisis",context:"Contexto",academic_level:"Nivel académico",research_type:"Tipo de investigación",design:"Diseño",methodology:"Metodología",instruments:"Instrumentos"};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function init(){let r=await fetch('/api/demo');project=await r.json();
document.querySelector('#fields').innerHTML=Object.entries(labels).map(([k,label])=>'<label>'+esc(label)+'</label><textarea rows="'+(k==='specific_objectives'?4:2)+'" disabled>'+esc(Array.isArray(project[k])?project[k].map((x,i)=>(i+1)+'. '+x).join('\\n'):project[k])+'</textarea>').join('');}
async function analyze(){if(!project)return;const b=document.querySelector('#analyze');b.disabled=true;
try{const r=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({project})});
if(!r.ok)throw Error('HTTP '+r.status);const data=await r.json(),d=data.diagnostic;
document.querySelector('#results').innerHTML='<div class="stat">'+Object.entries(d.summary).map(([k,v])=>'<span>'+esc(k)+': '+v+'</span>').join('')+'</div>'+d.findings.map(f=>'<div class="finding '+(f.status==='Coherente'?'coherente':f.status==='Revisar'?'revisar':'inconsistente')+'"><h3>'+esc(f.code+' · '+f.criterion)+' — '+esc(f.status)+'</h3><p><b>Evidencia:</b> '+esc(f.evidence)+'</p><p><b>Análisis:</b> '+esc(f.explanation)+'</p><p><b>Recomendación:</b> '+esc(f.recommendation)+'</p></div>').join('');
}catch(e){document.querySelector('#results').textContent='Error: '+e.message;}finally{b.disabled=false;}}
async function advancedDemo(){
const target=document.querySelector('#advanced');
target.textContent='Analizando fuentes locales...';
try{
 const r=await fetch('/api/advanced-demo');
 if(!r.ok)throw Error('HTTP '+r.status);
 const d=await r.json();
 const passages=d.retrieval.passages || [];
 const observations=d.deterministic.observations || [];
 target.innerHTML='<h3>V1.2 · Recuperación documental local</h3>'+
 '<p>Método: TF-IDF. Fuentes: criterios internos sintéticos. No equivale a RAG con embeddings.</p>'+
 '<p><b>Hallazgos:</b> '+observations.length+' · <b>Fragmentos recuperados:</b> '+passages.length+'</p>'+
 observations.map(x=>'<div class="finding inconsistente"><b>'+esc(x.criterion)+'</b><p>Evidence: '+esc(x.evidence)+'</p><p>'+esc(x.recommendation)+'</p></div>').join('')+
 passages.map(p=>'<div class="finding revisar"><b>Fuente: '+esc(p.source)+' · '+esc(p.citation_id)+'</b><p>'+esc(p.text.slice(0,500))+'</p></div>').join('')+
 '<p>Validación humana obligatoria. No se invocaron modelos externos.</p>';
}catch(e){target.textContent='No fue posible completar análisis documental: '+e.message;}
}
async function matrixDemo(){
 const target=document.querySelector('#matrix');
 target.textContent='Consultando matriz...';
 try{
  const r=await fetch('/api/matrix-demo');if(!r.ok)throw Error('HTTP '+r.status);
  const d=await r.json();
  target.innerHTML='<h3>Matriz de trazabilidad V1.3</h3>'+
   '<p>'+esc(d.limitations)+'</p>'+
   '<div class="stat">'+Object.entries(d.summary).map(([k,v])=>'<span>'+esc(k.replace('_',' '))+': '+v+'</span>').join('')+'</div>'+
   d.edges.map(x=>'<div class="finding '+(x.state==='alerta'?'inconsistente':'revisar')+
   '"><b>'+esc(x.id+' · '+x.title)+'</b><p><b>Estado:</b> '+esc(x.state.replace('_',' '))+
   '</p><p><b>Evidencia:</b> '+esc(x.evidence)+'</p><p>'+esc(x.recommendation)+'</p></div>').join('');
 }catch(e){target.textContent='Error de matriz: '+e.message;}
}
async function compareCases(){
 const target=document.querySelector('#matrix');
 target.textContent='Comparando casos sintéticos...';
 try{
  const r=await fetch('/api/comparison-demo');if(!r.ok)throw Error('HTTP '+r.status);
  const d=await r.json();
  target.innerHTML='<h3>Comparación de tres casos sintéticos</h3><p>Ejemplos con diferencias controladas; sin IA externa.</p>'+
  d.cases.map(c=>'<div class="finding revisar"><b>'+esc(c.label)+'</b><p>'+
  'Evidencia parcial: '+c.matrix.summary.evidencia_parcial+' · Revisar: '+c.matrix.summary.revisar+
  ' · Alertas: '+c.matrix.summary.alerta+'</p>'+
  c.matrix.edges.filter(x=>x.state==='alerta').map(x=>'<p><b>'+esc(x.id)+':</b> '+esc(x.evidence)+'</p>').join('')+
  '</div>').join('')+
  '<p>Estos conteos son estados de reglas, no una medida cuantitativa de calidad científica.</p>';
 }catch(e){target.textContent='Error en comparación: '+e.message;}
}
async function benchmarkDemo(){
 const target=document.querySelector('#benchmark');target.textContent='Ejecutando casos de prueba sintéticos...';
 try{
  const r=await fetch('/api/benchmark-demo');
  if(!r.ok)throw Error('HTTP '+r.status);
  const d=await r.json(),m=d.metrics,c=d.confusion_matrix;
  const asPct=n=>n===null?'N/A':(100*n).toFixed(1)+'%';
  target.innerHTML='<h3>Validación técnica V1.4</h3><p>'+esc(d.disclaimer)+'</p>'+
  '<div class="stat"><span>Precisión: '+asPct(m.precision)+'</span><span>Recall: '+asPct(m.recall)+'</span><span>F1: '+asPct(m.f1)+'</span></div>'+
  '<p><b>Confusión:</b> TP '+c.TP+', FP '+c.FP+', TN '+c.TN+', FN '+c.FN+'</p>'+
  d.cases.map(x=>'<div class="finding '+(x.correct?'coherente':'inconsistente')+
  '"><b>'+esc(x.id+' · '+x.name)+'</b><p>Esperado: '+(x.expected_alert?'Alerta':'Sin alerta')+
  ' · Detectado: '+(x.detected_alert?'Alerta':'Sin alerta')+
  '</p><p>'+esc(x.rationale)+'</p></div>').join('');
 }catch(e){target.textContent='Error de validación: '+e.message;}
}
async function expertProtocol(){
 const target=document.querySelector('#expert');target.textContent='Consultando protocolo...';
 try{
  const r=await fetch('/api/validation-protocol');if(!r.ok)throw Error('HTTP '+r.status);
  const d=await r.json();
  target.innerHTML='<h3>Protocolo de revisión experta V1.5</h3>'+
   '<p>'+esc(d.warning)+'</p>'+
   d.rubric.map(x=>'<div class="finding revisar"><b>'+esc(x.id+' · '+x.name)+'</b>'+
   '<p>'+esc(x.definition)+'</p><p><b>Exclusiones:</b> '+esc(x.exclusions)+
   '</p><p><b>Evidencia requerida:</b> '+esc(x.required_evidence)+'</p></div>').join('')+
   '<p><b>Procedimiento:</b></p><ol>'+d.process.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ol>'+
   '<p>Evaluaciones externas completadas: '+d.expert_reviews_completed+'. No se aceptan datos privados en esta página.</p>';
 }catch(e){target.textContent='Error: '+e.message;}
}
async function llmAuditDemo(){
 const target=document.querySelector('#llm-audit');
 target.textContent='Ejecutando auditoría de respuestas simuladas...';
 try{
  const r=await fetch('/api/llm-audit-demo');if(!r.ok)throw Error('HTTP '+r.status);
  const d=await r.json();
  target.innerHTML='<h3>V1.6 · Auditoría de salidas generativas SIMULADAS</h3>'+
  '<p>'+esc(d.conclusion)+'</p>'+
  '<p><b>Llamadas a LLM reales:</b> '+d.real_llm_calls+' · <b>Escenarios:</b> '+d.total_scenarios+'</p>'+
  d.scenarios.map(x=>'<div class="finding '+(x.rejected_count?'revisar':'coherente')+
    '"><b>'+esc(x.id+' · '+x.label)+'</b><p>Observaciones provisionalmente aceptadas: '+x.accepted_count+
    ' · rechazadas: '+x.rejected_count+'</p><p>'+esc(x.decision_reasons.join(', ')||'Evidencia localizada; revisión humana necesaria')+'</p></div>').join('')+
  '<p>Ninguna aceptación demuestra validez conceptual. La aplicación no envía datos a proveedores externos.</p>';
 }catch(e){target.textContent='Error: '+e.message;}
}
async function llmStatus(){
 const target=document.querySelector('#llm-status');
 target.textContent='Consultando capacidades...';
 try{
  const r=await fetch('/api/llm-status');if(!r.ok)throw Error('HTTP '+r.status);
  const d=await r.json();
  target.innerHTML='<h3>V1.7 · Integración de IA en laboratorio privado</h3>'+
  '<p>'+esc(d.message)+'</p>'+
  '<div class="stat"><span>Pipeline privado: implementado</span><span>Pruebas SDK: cliente simulado</span><span>Modelo real: no verificado</span></div>'+
  '<p>El docente puede continuar utilizando el diagnóstico sintético y las descargas originales.</p>';
 }catch(e){target.textContent='Error: '+e.message;}
}
async function download(kind){if(!project)return;let r=await fetch('/api/export/'+kind,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({project})});if(!r.ok){alert('Error exportando: '+r.status);return;}let url=URL.createObjectURL(await r.blob());let a=document.createElement('a');a.href=url;a.download='INVESTIG-IA_diagnostico.'+kind;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);}
init();initCases();
</script><script src="/assets/local_lab.js"></script></body></html>"""
