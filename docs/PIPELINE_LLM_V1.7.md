# INVESTIG-IA · Red CTII.AI — Pipeline de análisis generativo privado V1.7

## Estado real

**Código integrado, testado con proveedor simulado. Conexión a proveedor real aún no verificada.**

En esta versión no se crea ninguna API pública para ejecutar un modelo. La dirección de Render que ya recibió el docente conserva el caso académico sintético y las herramientas de diagnóstico, recuperación documental, matrices, evaluación técnica y exportación.

## Arquitectura del pipeline privado

```mermaid
flowchart TD
  A[Autorización explícita] --> B{PUBLIC_DEMO_ONLY=0}
  B -->|No| X[Acceso denegado]
  B -->|Sí| C[Validar caso sintético autorizado]
  C --> D[Recuperación TF-IDF interna]
  D --> E[Proveedor LLM compatible]
  E --> F[Control de estructura y límites]
  F --> G{Cita literal localizada}
  G -->|No| H[Rechazo y motivo]
  G -->|Sí| I[Aceptación provisional]
  I --> J[Revisión humana]
```

Archivos principales:

- `advanced/private_pipeline.py`: autorización, datos permitidos, selección de evidencias y verificación de observaciones.
- `advanced/llm.py`: contrato de mensajes de un proveedor OpenAI-compatible, ejecución bajo autorización explícita y rechazo de acceso desde el modo público.
- `advanced/llm_audit.py`: validación de estructura, localización literal de citas y motivos de rechazo.
- `advanced/cli.py`: interfaz local para ejecutar la función opcional.
- `tests/test_private_pipeline_v17.py`: pruebas sin red que emulan la respuesta del proveedor y verifican los argumentos de la llamada.
- `GET /api/llm-status`: estado informativo del módulo; no inspecciona credenciales ni ejecuta servicios externos.

## Prueba local sin conexión a modelos

```bash
pip install -r requirements.txt
pytest -q
python -m advanced.cli
```

El flujo por defecto es determinista y no envía datos a terceros.

## Uso privado con modelo real (solo con autorización)

1. Crear un ambiente local privado y obtener consentimiento antes de transmitir cualquier contenido.
2. Instalar el cliente opcional `pip install -r requirements-advanced.txt`.
3. Configurar `PUBLIC_DEMO_ONLY=0`, `OPENAI_API_KEY` y el identificador `LLM_MODEL` mediante variables de entorno, **nunca en GitHub**.
4. Ejecutar exclusivamente el caso sintético incluido:

```bash
python -m advanced.cli --llm --authorize-external-processing --output diagnostico_avanzado.json
```

5. Interpretar `generative_review.accepted` como *evidencia textual localizada pero no validada científicamente*. El filtro descarta citas no rastreables y conserva las causas de rechazo.

El laboratorio privado V1.7 **no permite cargar tesis reales ni fuentes arbitrarias**. Esta restricción es intencional hasta incorporar autenticación, retención/eliminación, confidencialidad, controles presupuestarios y una auditoría de seguridad.

## Límites

- No se ha verificado la disponibilidad de ningún proveedor real en este proyecto.
- La salida del modelo no es por sí sola una valoración de coherencia científica.
- La verificación de citas literales es una salvaguardia limitada; los documentos pueden contener instrucciones hostiles aunque sus citas sean localizables.
- TF-IDF no equivale a un RAG semántico con embeddings.
- Las métricas perfectas de la batería de nueve casos sintéticos de V1.4 no prueban precisión con investigadores reales.

**© PABLO JOSE GUERRERO · Red CTII.AI · 2026.**
