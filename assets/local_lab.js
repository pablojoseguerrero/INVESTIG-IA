/* INVESTIG-IA · Red CTII.AI · V1.9 · análisis 100% en el navegador.
 * No fetch, XMLHttpRequest, WebSocket, sendBeacon, localStorage ni cookies.
 * Heurísticas orientativas, NO análisis científico ni semántico.
 */
(function () {
  "use strict";
  const FIELDS = [
    ["title","Tema de investigación"],
    ["problem","Problema de investigación"],
    ["question","Pregunta central"],
    ["general_objective","Objetivo general"],
    ["specific_objectives","Objetivos específicos (uno por línea)"],
    ["category_problem","Categoría problema / variable dependiente"],
    ["research_type","Tipo o alcance del estudio"],
    ["methodology","Metodología"],
    ["instruments","Instrumentos"]
  ];
  const STOP = new Set(["para","como","desde","sobre","entre","esta","este",
    "mediante","porque","donde","cual","cuales","unos","unas","hacia","través"]);
  const MAX_FIELD = 4000;
  function normalize(value) {
    return String(value || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }
  function words(value) {
    return new Set((normalize(value).match(/[a-z0-9]{4,}/g) || [])
      .filter(word => !STOP.has(word)));
  }
  function shared(a,b) {
    const wb=words(b);
    return Array.from(words(a)).filter(word => wb.has(word)).sort().slice(0,12);
  }
  function entry(code,criterion,status,evidence,recommendation) {
    return {code,criterion,status,evidence,recommendation,origin:"heurística_local"};
  }
  function analyze(project) {
    if (!project || typeof project !== "object") throw Error("Proyecto inválido");
    const values={};
    FIELDS.forEach(([key])=>{
      const value=String(project[key] || "");
      if (value.length > MAX_FIELD) throw Error("El campo " + key + " supera el límite");
      values[key]=value.trim();
    });
    const objectives=values.specific_objectives.split(/\r?\n/)
      .map(v=>v.trim()).filter(Boolean);
    if (objectives.length>20) throw Error("Máximo 20 objetivos específicos");
    const findings=[];
    const required=["title","problem","question","general_objective","specific_objectives"];
    const missing=required.filter(key=>!values[key]);
    findings.push(entry("L01","Completitud estructural",missing.length?"Revisar":"Información presente",
      missing.length?"Faltan: "+missing.join(", "):"Cinco campos estructurales presentes",
      "Comprobar la suficiencia y pertinencia científica de los componentes."));
    const pq=shared(values.question,values.general_objective);
    findings.push(entry("L02","Pregunta ↔ objetivo general",
      !values.question||!values.general_objective?"Revisar":pq.length?"Evidencia parcial":"Revisar",
      pq.length?"Coincidencias léxicas: "+pq.join(", "):"Sin evidencia léxica suficiente",
      "Verificar coherencia conceptual, propósito, unidad de análisis y contexto."));
    const pp=shared(values.category_problem,values.general_objective);
    findings.push(entry("L03","Categoría problema ↔ objetivo general",
      pp.length?"Evidencia parcial":"Revisar",
      pp.length?"Coincidencias: "+pp.join(", "):"No se encontraron coincidencias léxicas",
      "Revisar las relaciones conceptuales; la ausencia de sinónimos no prueba inconsistencia."));
    const propositional=normalize(values.research_type).includes("sin implement");
    const triggers=[
      "implementar","aplicar la estrategia","aplicar la propuesta","ejecutar la intervencion",
      "evaluar el impacto","medir el impacto","comprobar la efectividad",
      "pretest","postest"
    ];
    const alerts=[];
    if (propositional) objectives.forEach((objective,index)=>{
      const o=normalize(objective);
      const found=triggers.filter(trigger=>o.includes(trigger));
      if (found.length) alerts.push("OE"+(index+1)+": "+found.join(", "));
    });
    findings.push(entry("L04","Alcance propositivo ↔ objetivos específicos",
      alerts.length?"Alerta":!propositional?"Revisar":"Evidencia parcial",
      alerts.length?alerts.join("; "):!propositional?
        "No se declaró estudio propositivo sin implementación":"Sin activadores detectados",
      "Diferenciar aplicación de instrumentos diagnósticos e implementación de la propuesta."));
    findings.push(entry("L05","Metodología ↔ instrumentos","Revisar",
      "Metodología: "+(values.methodology?"consignada":"ausente")+
      "; instrumentos: "+(values.instruments?"consignados":"ausentes"),
      "Un instrumento consignado no implica por sí mismo pertinencia o validez."));
    const summary={"Alerta":0,"Revisar":0,"Evidencia parcial":0,"Información presente":0};
    findings.forEach(item=>summary[item.status]++);
    return {engine:"INVESTIG-IA V1.9 · heurísticas en navegador",processed_locally:true,
      input:values,findings,summary,expert_validated:false,
      disclaimer:"Diagnóstico local orientativo. Las coincidencias no demuestran coherencia científica."};
  }
  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g,char=>({
      "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
    })[char]);
  }
  let lastReport=null;
  function formValue() {
    const data={};
    FIELDS.forEach(([key])=>{
      const input=document.getElementById("local-"+key);
      if (!input) throw Error("No se encuentra el campo "+key);
      data[key]=input.value;
    });
    return data;
  }
  function clearReport() {
    lastReport=null;
    const output=document.getElementById("local-results");
    if(output) output.textContent="Introduce la información de tu proyecto y selecciona Analizar localmente.";
  }
  function reset() {
    FIELDS.forEach(([key])=>{
      const input=document.getElementById("local-"+key);
      if(input) input.value="";
    });
    clearReport();
  }
  function renderReport(result) {
    const node=document.getElementById("local-results");
    if(!node) return;
    const stats=Object.entries(result.summary).map(([k,v])=>"<span>"+escapeHtml(k)+": "+v+"</span>").join("");
    const blocks=result.findings.map(item=>{
      const cls=item.status==="Alerta"?"inconsistente":"revisar";
      return '<div class="finding '+cls+'"><h3>'+escapeHtml(item.code+" · "+item.criterion)+
        ' — '+escapeHtml(item.status)+'</h3><p><b>Evidencia:</b> '+escapeHtml(item.evidence)+
        '</p><p><b>Recomendación:</b> '+escapeHtml(item.recommendation)+"</p></div>";
    }).join("");
    node.innerHTML='<h3>Informe orientativo (generado en este navegador)</h3>'+
      '<p><b>Tema:</b> '+escapeHtml(result.input.title||"No informado")+'</p>'+
      '<div class="stat">'+stats+"</div>"+blocks+
      '<p class="notice">'+escapeHtml(result.disclaimer)+'</p>';
  }
  function run() {
    try {
      const result=analyze(formValue());
      lastReport=result;
      renderReport(result);
    }catch(err){
      const target=document.getElementById("local-results");
      if(target) target.textContent="No se pudo analizar: "+err.message;
    }
  }
  function downloadJson() {
    if(!lastReport){run();if(!lastReport)return;}
    const blob=new Blob([JSON.stringify(lastReport,null,2)],{type:"application/json;charset=utf-8"});
    const href=URL.createObjectURL(blob);
    const link=document.createElement("a");
    link.href=href;link.download="INVESTIG-IA_diagnostico_local_V1.9.json";
    document.body.appendChild(link);link.click();link.remove();
    URL.revokeObjectURL(href);
  }
  function printReport() {
    if(!lastReport){run();if(!lastReport)return;}
    window.print();
  }
  function init() {
    const form=document.getElementById("local-fields");
    if(!form) return;
    FIELDS.forEach(([key,label])=>{
      const id="local-"+key;
      const tag=document.createElement("label");
      tag.textContent=label;tag.htmlFor=id;
      const input=document.createElement("textarea");
      input.id=id;input.rows=key==="specific_objectives"?4:2;
      input.maxLength=MAX_FIELD;input.autocomplete="off";
      input.addEventListener("input",()=>{lastReport=null;});
      form.appendChild(tag);form.appendChild(input);
    });
    const actions={
      "local-run":run,"local-reset":reset,"local-download":downloadJson,
      "local-print":printReport
    };
    Object.entries(actions).forEach(([id,handler])=>{
      const element=document.getElementById(id);
      if(element) element.addEventListener("click",handler);
    });
  }
  if(typeof document!=="undefined"){
    if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",init);
    else init();
  }
  if(typeof window!=="undefined") window.INVESTIGIALocal={analyze,normalize};
})();
