# INVESTIG-IA · Hackathon Khipus.ai

**Sistema de apoyo al diagnóstico de coherencia investigativa**  
**Autor:** PABLO JOSE GUERRERO · **Modalidad:** AI for Social Good · **Versión:** V1.1 (demostración pública)

INVESTIG-IA revisa los componentes de un proyecto de investigación con reglas metodológicas explícitas, identifica posibles incompatibilidades y genera informes de diagnóstico en PDF, DOCX y JSON.

## Funciones de la demostración

- Interfaz web **FastAPI** y endpoints documentados en `/api/docs`.
- Cinco criterios de coherencia: completitud; relación pregunta/objetivo; alcance propositivo; categoría problema/objetivo; instrumentos/metodología.
- Cuatro etapas lógicas: extracción, análisis metodológico, consulta documental y auditoría.
- Caso de estudio **sintético** integrado. El modo público evita procesar documentos reales y no necesita claves de API.
- Exportación de resultados en PDF, DOCX y JSON.
- Criterios reproducibles y observaciones que requieren validación humana.

**Importante:** la versión de demostración pública es determinista y no representa cuatro agentes autónomos con LLM. El paquete de trabajo de INVESTIG-IA V1.1 contiene integraciones opcionales de IA y recuperación documental; su validación remota sigue pendiente. Este repositorio está diseñado para demostrar de manera segura el núcleo verificable del proyecto.

## Ejecución local

```bash
python -m pip install -r requirements.txt
python -m uvicorn web:app --host 127.0.0.1 --port 8000
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000) y presiona **Analizar demostración**.

## Despliegue

El repositorio incluye `Dockerfile` y `render.yaml` para desplegar en Render con `PUBLIC_DEMO_ONLY=1`. No agregues claves ni documentos privados. La aplicación pública solo procesa el ejemplo sintético.

## Limitaciones

Las reglas son heurísticas orientativas y no certifican la calidad científica. Los resultados deben ser evaluados por un investigador. No se almacenan respuestas ni proyectos en una base de datos. No existe aún validación empírica con expertos ni despliegue externo verificado.

## Licencia y créditos

© PABLO JOSE GUERRERO · INVESTIG-IA · 2026. Proyecto académico independiente para el Hackathon Khipus.ai. La marca Khipus.ai pertenece a sus titulares.

El código publicado se ofrece para la demostración académica; consulta `COPYRIGHT.md` para la información de uso y atribución. No se incluyen archivos .env, credenciales, expedientes privados ni componentes de laboratorios propietarios.
