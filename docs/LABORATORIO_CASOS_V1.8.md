# INVESTIG-IA · Red CTII.AI — Laboratorio público V1.8

## Objetivo de la actualización

Permitir que el docente explore tres escenarios metodológicos **sin enviar datos propios**. El módulo es una demostración heurística reproducible, no un entorno con análisis generativo conectado.

## Tres proyectos sintéticos seleccionables

| Caso | Cambio metodológico | Diagnóstico esperado |
|---|---|---|
| Inconsistencia | OE3 declara implementar una estrategia y evaluar su impacto pese a tratarse de una investigación propositiva sin implementación | R03 identifica incompatibilidad |
| Corregido | OE3 se reformula para diseñar los componentes de la propuesta | Se elimina la incompatibilidad R03 |
| Incompleto | Se suprimen la pregunta central y el instrumento | R01 requiere completar información |

Los tres escenarios utilizan una copia del mismo proyecto sintético base; ningún texto del visitante se incorpora al servidor.

## Uso desde el navegador

1. Abrir https://investig-ia-demo.onrender.com/ .
2. Localizar la sección **Laboratorio interactivo de casos sintéticos · V1.8**.
3. Seleccionar **Caso 1**, **Caso 2** o **Caso 3**.
4. Ejecutar **Analizar caso seleccionado**.
5. Descargar el reporte exclusivo de ese caso en PDF, Word o JSON.

El análisis original, las matrices V1.3, el benchmark V1.4, los protocolos V1.5 y las pruebas V1.6–V1.7 continúan disponibles.

## Nuevos endpoints

- `GET /api/cases`: catálogo público cerrado y descripciones.
- `GET /api/cases/{case_id}`: proyecto sintético predefinido.
- `GET /api/analyze-case/{case_id}`: diagnóstico de ese proyecto.
- `GET /api/export-case/{case_id}/{pdf|docx|json}`: archivo de ese proyecto.

Solo son válidos los identificadores `inconsistencia`, `corregido` e `incompleto`. Los endpoints no aceptan formularios de tesis, documentos personales ni fuentes arbitrarias. Los endpoints originales `POST /api/analyze` y `POST /api/export/{format}` siguen protegidos mediante la lista estricta de entrada sintética.

## Mejora correctiva R03

La regla R03 ya no considera que cualquier verbo **aplicar** indique implementación de la propuesta. Distingue una acción específica de intervención, por ejemplo «aplicar la estrategia», de «aplicar un cuestionario diagnóstico». Se conserva la necesidad de evaluación experta de los resultados.

## Seguridad y límites

- Sin claves LLM en Render ni carga de archivos personales.
- Sin atribuir validación científica a las coincidencias léxicas.
- Los resultados reflejan exclusivamente el funcionamiento de las reglas sobre ejemplos sintéticos.
- Todas las versiones permanecen bajo las URL existentes; los archivos descargados tienen nombres diferenciados por caso.
- La prueba con un modelo generativo real permanece pendiente de credenciales y condiciones de privacidad adecuadas.

© PABLO JOSE GUERRERO · Red CTII.AI · INVESTIG-IA · 2026.
