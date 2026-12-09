# Guía de despliegue — INVESTIG-IA

1. Comprueba que el repositorio es público, que `Dockerfile`, `render.yaml`, `web.py` y `requirements.txt` están en su raíz.
2. En [Render](https://dashboard.render.com/), selecciona **New → Blueprint** o un nuevo servicio web conectado al repositorio GitHub.
3. Selecciona el repositorio `pablojoseguerrero/INVESTIG-IA` y confirma el despliegue Docker gratuito cuando esté disponible.
4. Verifica la variable `PUBLIC_DEMO_ONLY=1`. **Nunca** configures claves ni datos reales para una demostración abierta.
5. Comprueba `/api/health`, abre la página principal, pulsa **Analizar demostración** y exporta un archivo PDF.
6. Graba una demostración real del navegador y enlázala en el formulario de Khipus.ai.

**Limitación:** este despliegue es un prototipo para un caso sintético, no una aplicación autenticada para usuarios reales. Antes de habilitar proyectos reales hacen falta autenticación, autorización, límite de solicitudes, protección de datos, monitoreo y validación experta.
