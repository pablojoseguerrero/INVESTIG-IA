# INVESTIG-IA V1.2 — Auditoría documental y asistente opcional

## Alcance

**V1.2 pública:** el botón «Analizar fuentes locales» muestra una capa documental basada en TF-IDF calculada sobre **criterios internos sintéticos**. No procesa documentos reales, no llama a Azure/OpenAI y no realiza RAG con embeddings. Se trata de un prototipo verificable de recuperación y trazabilidad; las citas describen los fragmentos consultados, no un dictamen científico.

**V1.2 en entorno local controlado:** el módulo `advanced/llm.py` permite invocar un modelo OpenAI-compatible como apoyo metodológico, únicamente mediante la CLI `--llm`, con `PUBLIC_DEMO_ONLY=0` y credenciales en variables de entorno. Es una **función opcional que requiere validación adicional**; las observaciones generativas se marcan no verificadas y se descartan si su supuesta cita no aparece literalmente en el proyecto o fragmentos recuperados. La verificación de citas evita atribuciones inventadas, pero NO prueba la validez de las conclusiones del modelo.

## Probar sin credenciales

```bash
pip install -r requirements.txt
python -m advanced.cli
python -m pytest -q
uvicorn web:app --host 127.0.0.1 --port 8000
```

Abre la web y pulsa «Analizar fuentes locales (V1.2)». También puedes visitar `/api/advanced-demo`.

## Utilizar una API de manera explícita (solo laboratorio privado)

```bash
pip install -r requirements-advanced.txt
export PUBLIC_DEMO_ONLY=0
export OPENAI_API_KEY="clave-local-no-compartir"
export LLM_MODEL="modelo-del-proveedor"
python -m advanced.cli --llm --output diagnostico_local.json
```

Para Azure compatible configura `AZURE_OPENAI_API_KEY` y `AZURE_OPENAI_API_BASE` conforme al recurso autorizado. No uses credenciales institucionales de terceros sin permiso. **No configures esas claves en Render público**.

## Limitaciones y ruta de evolución

- No hay aún evaluación con especialistas metodológicos ni mediciones de precisión, exhaustividad o falsos positivos.
- Las fuentes internas sintéticas son criterios operativos ilustrativos, no publicaciones académicas acreditadas.
- La recuperación TF-IDF no interpreta sinónimos complejos como una solución de embeddings.
- Para admitir tesis reales se necesita una aplicación privada con autenticación, permisos, consentimiento, límites de subida, eliminación de datos, seguimiento y medidas frente a inyección de instrucciones.
- Una nueva fase puede añadir una base vectorial y LangGraph tras pruebas y controles adicionales; no se confunden con funciones implementadas.

© PABLO JOSE GUERRERO · INVESTIG-IA · 2026
