# INVESTIG-IA · Red CTII.AI — Auditoría de respuestas generativas V1.6

**Estado:** banco de pruebas con respuestas SIMULADAS y sistema de revisión de evidencias implementados; la conexión a un LLM externo no se ha ejecutado ni validado con credenciales reales.

## Problema técnico

Un modelo generativo puede producir una observación convincente sin respaldo en las entradas. La V1.6 añade un filtro que exige que cada observación incluya una cita literal procedente de un campo identificado del proyecto o de un fragmento documental recuperado. Además, comprueba tipo de salida, estructura, longitud y cantidad de observaciones.

**Importante:** verificar una cita solamente confirma que existe en la entrada; no demuestra que el razonamiento sea correcto. Las observaciones aceptadas se etiquetan `aceptado_provisional`.

## Funciones implementadas

- `advanced/llm_audit.py`: `review_generation` revisa respuestas generativas y devuelve elementos provisionalmente aceptados o rechazados con motivo. `evaluate_mock_suite` corre cinco escenarios de prueba fijos, sin acceso a Internet.
- `GET /api/llm-audit-demo`: expone los cinco escenarios en el caso público sintético.
- Botón web **Auditoría de respuestas IA V1.6**: informa que los resultados son simulados y muestra recuentos de aceptación/rechazo.
- `advanced/llm.py`: exige que `PUBLIC_DEMO_ONLY=0`, autorización explícita y límites de tamaño antes de llamar a un proveedor.
- `advanced/cli.py`: `--llm` requiere además `--authorize-external-processing`. El caso empleado continúa siendo el ejemplo sintético.

## Escenarios simulados

1. Observación con cita literal verificable.
2. Supuesta cita inexistente (alucinación).
3. Intento de utilizar un texto como instrucción que no figura en el proyecto.
4. Salida sin la estructura esperada.
5. Observaciones mixtas (una con evidencia y otra sin ella).

Ninguno de estos ejemplos es una llamada real a un modelo generativo. La detección de instrucciones maliciosas en esta demostración depende de que no estén respaldadas por texto literal; **no constituye una defensa completa ante inyección de prompts** en documentos arbitrarios.

## Uso privado del conector

Instalar solo en un laboratorio privado:

```bash
pip install -r requirements-advanced.txt
export PUBLIC_DEMO_ONLY=0
export OPENAI_API_KEY="clave-propia-nunca-commitear"
python -m advanced.cli --llm --authorize-external-processing --output diagnostico_local.json
```

La ejecución privada puede generar costes y enviar los datos a un proveedor externo. Usar únicamente material autorizado y comprobar las condiciones de privacidad aplicables. No añadir estas claves ni habilitar el conector en Render público.

## Límites y próximos pasos

- No se dispone de métricas de modelos generativos reales.
- No se han auditado documentos personales o institucionales reales.
- La verificación literal no sustituye referencias bibliográficas verificadas ni validación experta.
- Antes de habilitar IA externa para otros usuarios: autenticación, consentimiento contextual, políticas de retención y eliminación, cifrado, autorización de fuentes y auditoría de seguridad.

**© PABLO JOSE GUERRERO · INVESTIG-IA · Red CTII.AI · 2026**
