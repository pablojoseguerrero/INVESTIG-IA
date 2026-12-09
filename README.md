# INVESTIG-IA · Red CTII.AI

**Sistema de apoyo al diagnóstico de coherencia investigativa**  
**Proyecto:** Hackathon Khipus.ai · **Red:** CTII.AI  
**Autor:** PABLO JOSE GUERRERO · **Modalidad:** AI for Social Good · **Versión:** V1.9 (diagnóstico local de proyectos sin transmisión al servidor)

INVESTIG-IA revisa los componentes de un proyecto de investigación con reglas metodológicas explícitas, identifica posibles incompatibilidades y genera informes de diagnóstico en PDF, DOCX y JSON.

## Funciones de la demostración

- Interfaz web **FastAPI** y endpoints documentados en `/api/docs`.
- Cinco criterios de coherencia: completitud; relación pregunta/objetivo; alcance propositivo; categoría problema/objetivo; instrumentos/metodología.
- Cuatro etapas lógicas: extracción, análisis metodológico, consulta documental y auditoría.
- Casos de estudio **sintéticos** predefinidos. El modo público evita procesar documentos reales y no necesita claves de API.
- Exportación de resultados en PDF, DOCX y JSON.
- **V1.2:** botón «Analizar fuentes locales» con TF-IDF y citas rastreables sobre criterios sintéticos; modo LLM opcional para laboratorio privado.
- **V1.3:** matriz de siete relaciones, evidencia parcial/no concluyente, alertas metodológicas y comparación entre tres escenarios sintéticos.
- **V1.4:** nueve casos sintéticos etiquetados, tabla TP/FP/TN/FN y métricas de precisión, recall y F1 de la regla M06.
- **V1.5:** rúbrica de evaluación ciega, plantillas locales de valoración independiente, comprobación de evidencias, concordancia interevaluador y kappa de Cohen.
- **V1.6:** filtro de citas y formato para respuestas de IA, cinco escenarios simulados de auditoría y autorización explícita de llamadas privadas a LLM.
- **V1.7:** pipeline privado completo del caso sintético, control de evidencias y pruebas de contrato del SDK con proveedor simulado, sin habilitar llamadas a LLM en Render.
- **V1.8:** selección de tres casos sintéticos, diagnóstico de cada proyecto y exportaciones independientes PDF/DOCX/JSON; mejora de la regla R03 para diferenciar intervención de diagnóstico.
- **V1.9:** formulario para analizar proyectos escritos por el usuario en el navegador, sin enviarlos al backend; informe JSON, impresión/PDF y borrado de campos.
- Criterios reproducibles y observaciones que requieren validación humana.

**Importante:** la versión de demostración pública es determinista y no representa cuatro agentes autónomos con LLM. La capa V1.2 incorpora recuperación documental local TF-IDF y un conector LLM opcional para laboratorio privado, cuya ejecución remota todavía requiere validación. El repositorio muestra de manera segura el núcleo verificable del proyecto.

## Ejecución local

```bash
python -m pip install -r requirements.txt
python -m uvicorn web:app --host 127.0.0.1 --port 8000
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000) y presiona **Analizar demostración**.

## Extensión V1.2

La demostración web muestra una sección adicional **«Analizar fuentes locales (V1.2)»** y el endpoint `GET /api/advanced-demo`. Estas funciones operan con criterios sintéticos predefinidos, sin modelo externo.

El módulo `advanced/engine.py` integra segmentación, TF-IDF local y auditoría de citas. `advanced/llm.py` habilita análisis generativo solo mediante configuración explícita y uso local privado: **no se ha validado la conexión remota** y no debe activarse en Render público.

Para instrucciones, limitaciones y guía de uso revisa [Arquitectura V1.2](docs/ARQUITECTURA_V1.2.md).

## Extensión V1.3

El botón **Matriz de coherencia V1.3** permite visualizar siete relaciones entre tema, problema, pregunta, objetivos, categoría y metodología. El botón **Comparar 3 casos** confronta tres proyectos sintéticos para mostrar cómo cambian las alertas ante una corrección o información faltante. No representa validación científica ni análisis semántico autónomo.

Documentación técnica: [Avances V1.3](docs/AVANCES_V1.3.md).

## Evaluación V1.4

El botón **Evaluación técnica V1.4** permite comparar las predicciones de una regla contra nueve casos sintéticos de referencia y visualizar métricas calculadas. Este experimento **no** constituye validación por expertos ni medición de modelos generativos. Documento de [avances V1.4](docs/AVANCES_V1.4.md).

## Validación metodológica V1.5

La aplicación incluye el botón **Protocolo de validación V1.5**, que presenta criterios y procedimientos de evaluación independiente **sin publicar respuestas personales de expertos**. El módulo privado `advanced/expert_cli.py` permite preparar plantillas CSV y calcular concordancia cuando existan valoraciones reales. **Actualmente no se han recibido evaluaciones de especialistas**.

[Guía de validación V1.5](docs/VALIDACION_EXPERTOS_V1.5.md)

## Auditoría de respuestas generativas V1.6

La interfaz incorpora **Auditoría de respuestas IA V1.6** con cinco ejemplos *simulados*: cita válida, cita inventada, intento de inyección textual, estructura incorrecta y salida mixta. **No se invoca un modelo externo en Render.** El módulo privado solicita consentimiento explícito antes de enviar el caso sintético a una API compatible.

[Documentación de auditoría V1.6](docs/AUDITORIA_LLM_V1.6.md)

## Laboratorio privado de IA V1.7

El endpoint público `/api/llm-status` y el botón **Estado de integración V1.7** informan de las capacidades implementadas, sin ejecutar modelos externos. El flujo privado solo acepta el caso sintético y exige `--llm --authorize-external-processing`, credenciales propias y `PUBLIC_DEMO_ONLY=0`. La conexión con un modelo real continúa pendiente de verificación.

[Arquitectura del pipeline V1.7](docs/PIPELINE_LLM_V1.7.md)

## Laboratorio interactivo V1.8

La aplicación pública incorpora un selector de **tres proyectos sintéticos**. El docente puede analizar un proyecto con inconsistencia, otro con objetivo corregido y un tercero con información incompleta; todos disponen de sus propias descargas PDF, Word y JSON. El visitante no puede subir o escribir datos académicos reales en estos endpoints.

Consulta la [guía de uso V1.8](docs/LABORATORIO_CASOS_V1.8.md).

## Laboratorio privado en navegador V1.9

El usuario puede completar nueve componentes de su estudio y obtener un diagnóstico local aplicando cinco heurísticas transparentes. **No existe transmisión del texto al servidor ni conexión a modelos LLM** en esta modalidad; las exportaciones se producen en el navegador. Los ejemplos sintéticos y las exportaciones previas permanecen sin cambios.

[Guía de laboratorio V1.9](docs/LABORATORIO_LOCAL_V1.9.md)

## Acceso a la aplicación

**Demo pública:** https://investig-ia-demo.onrender.com/

## Despliegue

El repositorio incluye `Dockerfile` y `render.yaml` para desplegar en Render con `PUBLIC_DEMO_ONLY=1`. No agregues claves ni documentos privados. El servidor solo procesa los ejemplos sintéticos permitidos; el laboratorio V1.9 analiza datos adicionales dentro del navegador sin enviarlos al servidor.

## Limitaciones

Las reglas son heurísticas orientativas y no certifican la calidad científica. Los resultados deben ser evaluados por un investigador. No se almacenan respuestas ni proyectos en una base de datos; los textos del laboratorio V1.9 se conservan solo mientras el usuario mantiene abierta la página y pueden exportarse a su equipo. No existe aún validación empírica con expertos. La generación y descarga del diagnóstico PDF desde la demo pública fue confirmada por el usuario; no se ha realizado una auditoría integral de producción.

## Licencia y créditos

© PABLO JOSE GUERRERO · Red CTII.AI · INVESTIG-IA · 2026. Proyecto académico independiente para el Hackathon Khipus.ai. La marca Khipus.ai pertenece a sus titulares.

El código publicado se ofrece para la demostración académica; consulta `COPYRIGHT.md` para la información de uso y atribución. No se incluyen archivos .env, credenciales, expedientes privados ni componentes de laboratorios propietarios.
