# INVESTIG-IA · Red CTII.AI — Registro de la versión V1.3

## Entregable

Se incorpora una matriz de **siete relaciones metodológicas** y una comparación controlada entre tres casos de investigación sintéticos. Todo opera sobre datos demostrativos públicos y sin llamadas a modelos externos.

### Matriz
- M01 Tema ↔ problema
- M02 Problema ↔ pregunta
- M03 Pregunta ↔ objetivo general
- M04 Objetivo general ↔ específicos
- M05 Categoría problema ↔ objetivo general
- M06 Alcance ↔ objetivos específicos
- M07 Metodología ↔ instrumentos

Los estados son `evidencia_parcial`, `revisar` y `alerta`. **Evidencia parcial** señala coincidencias léxicas, **no una certificación de coherencia conceptual**. No se calcula un porcentaje artificial.

### Biblioteca de casos

| Caso | Diferencia controlada | Comportamiento esperado |
|---|---|---|
| Propositivo con inconsistencia | OE3 plantea implementación y evaluación de impacto | M06 genera alerta |
| Objetivo ajustado | OE3 se orienta al diseño de la propuesta | M06 no genera esa alerta |
| Información incompleta | Se omiten pregunta e instrumentos | M03 y M07 requieren revisión |

### Endpoints
- `GET /api/matrix-demo`: matriz del caso de demostración.
- `GET /api/comparison-demo`: tres escenarios sintéticos.
- `POST /api/analyze`: análisis original; no se modifica.
- `POST /api/export/{pdf|docx|json}`: exportación original; no se modifica.

La demo original sigue estando disponible en https://investig-ia-demo.onrender.com/ . El repositorio es https://github.com/pablojoseguerrero/INVESTIG-IA .

## Seguridad y límites
El modo público `PUBLIC_DEMO_ONLY=1` permanece activo, sin carga de documentos personales ni acceso a llaves de servicios externos. Las reglas reflejan heurísticas internas y requieren evaluación por expertos antes de una utilización investigativa real.

## Siguientes pasos
Validación con expertos, evaluación de falsos positivos/negativos, corpus documental autorizado y un entorno privado de agentes/LLM autenticado. No se atribuyen a V1.3 capacidades de razonamiento semántico no probadas.

© PABLO JOSE GUERRERO · Red CTII.AI · 2026
