# INVESTIG-IA · Red CTII.AI — Evolución V1.4

## Qué incorpora

Se implementa una **evaluación técnica reproducible** de la regla M06 (alcance del estudio frente a objetivos específicos). El módulo `advanced/benchmark.py` proporciona nueve escenarios sintéticos redactados para comprobar comportamientos esperados:

- Cuatro casos etiquetados como incompatibilidades metodológicas.
- Cinco casos etiquetados sin incompatibilidad bajo la regla específica.
- Un caso negativo importante: **aplicar un cuestionario diagnóstico** no significa implementar la propuesta educativa.
- Un caso positivo adicional: **comprobar efectividad** sin aplicar la intervención.

## Métricas

La comprobación presenta TP, FP, TN, FN, precisión, exhaustividad (recall), F1 y exactitud. Las métricas se calculan contra etiquetas previamente redactadas para los nueve casos, **no** contra una muestra representativa de investigaciones ni contra expertos independientes. Un puntaje perfecto en estos nueve ejemplos no demuestra rendimiento fuera del corpus de prueba.

## Cómo utilizar

En la aplicación https://investig-ia-demo.onrender.com/:

1. Seleccionar **Analizar demostración**.
2. Abrir **Matriz de coherencia V1.3** o **Comparar 3 casos**.
3. Seleccionar **Evaluación técnica V1.4** y consultar la tabla de casos y métricas.
4. Descargar el informe PDF/Word/JSON del caso principal desde la misma página.

El servicio también publica `GET /api/benchmark-demo`, solo con datos sintéticos.

## Arquitectura y ética

Se conservan:

- FastAPI, cinco verificaciones diagnósticas, matriz de siete relaciones, análisis TF-IDF local y exportaciones.
- Las capas de revisión generativa y de conectores de modelos externos permanecen aisladas del despliegue público.
- `PUBLIC_DEMO_ONLY=1`; no se admiten tesis privadas, fuentes arbitrarias ni llamadas LLM desde Render.
- Las reglas son heurísticas de apoyo, no sustituyen validación metodológica ni juicio experto.

## Etapa futura

1. Ampliar el corpus de referencia con diversidad metodológica y ejemplos redactados por expertos independientes.
2. Definir sensibilidad, especificidad y tasas de falsos positivos con intervalos de confianza sobre datos no usados en el desarrollo.
3. Realizar pruebas de IA generativa en un entorno privado con consentimiento, control de acceso, presupuesto de tokens y rastreo de evidencias.
4. Incorporar recuperación semántica y fuentes académicas autorizadas, diferenciándolas de los criterios sintéticos.

© PABLO JOSE GUERRERO · Red CTII.AI · 2026
