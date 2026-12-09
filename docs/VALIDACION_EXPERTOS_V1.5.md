# INVESTIG-IA · Red CTII.AI — Protocolo V1.5 de validación independiente

**Estado:** herramienta de validación implementada; **no** se han realizado dictámenes reales por expertos.

## Propósito

Evaluar la capacidad de la regla M06 para distinguir objetivos metodológicos compatibles e incompatibles con un estudio propositivo **sin implementación**. Se necesita una referencia humana independiente, no únicamente los nueve casos construidos por el desarrollador.

## Diseño sugerido

- Seleccionar al menos dos especialistas independientes en metodología de investigación; recoger sus decisiones **sin mostrarles las alertas generadas por INVESTIG-IA**.
- Preparar un conjunto de proyectos sintéticos diversificados; separar desarrollo, validación y reserva (holdout) antes de ajustar reglas. La separación V1.5 usa un hash reproducible por ID de caso.
- Solicitar por cada caso: decisión binaria `alerta` / `sin_alerta`, evidencia textual exacta y comentario.
- Revisar discrepancias mediante un tercer especialista o adjudicación documentada, sin modificar silenciosamente las etiquetas.
- Solo después de fijar la referencia definitiva, comparar la regla con las etiquetas y calcular sensibilidad, especificidad, precisión, F1 y falsos positivos. Reservar el conjunto holdout para una sola evaluación final.
- Mantener anonimizado el material y solicitar consentimiento si se incorporan textos reales; **no publicarlos en GitHub**.

## Rúbrica M06

**Alerta:** hay contradicción entre un diseño declarado sin intervención y un objetivo que requiere implementar una intervención, evaluar causalmente sus efectos o medir el impacto.

**Sin alerta:** objetivos de diagnóstico, formulación/diseño de la propuesta o validación por especialistas sin implementación de la propuesta.

**Ambigüedad:** el especialista deberá dejar constancia de la incertidumbre antes de la adjudicación; la clasificación binaria actual requiere resolver la ambigüedad mediante arbitraje. No convertirla en 'sin alerta' por defecto.

## Uso local

```bash
python -m pip install -r requirements.txt
python -m advanced.expert_cli template --output-dir evaluaciones_locales
```

Se generan `cases.json` (fichas ciegas, sin etiquetas esperadas) y `ratings.csv` (plantilla vacía). Cada evaluador debe llenar su copia de `ratings.csv` con ID distinto y las filas se combinan únicamente en un entorno privado. Se recomienda revisar primero que las evidencias sean citas literales exactas del objetivo o tipo de investigación.

```bash
python -m advanced.expert_cli agreement \
  --cases evaluaciones_locales/cases.json \
  --ratings evaluaciones_locales/ratings.csv \
  --rater-a E1 --rater-b E2 \
  --output evaluaciones_locales/resumen_agregado.json
```

El informe incluye proporción de acuerdo, kappa de Cohen y listado de IDs con decisiones discrepantes. Si faltan parejas, se informa. **Si ambos evaluadores usan una sola categoría**, el kappa no está definido y se devuelve `null`. Los casos con desacuerdo quedan pendientes de adjudicación.

## Alcance y limitaciones

- El código no certifica la competencia metodológica de los especialistas ni la calidad de las etiquetas.
- La comprobación de citas literales garantiza localización, no exactitud conceptual.
- La separación por hash fija la asignación de los casos a subconjuntos, pero no previene por sí sola filtraciones entre conjuntos. Las personas que ajusten reglas deben reservar y proteger el holdout.
- Los nueve escenarios de la demo son ejemplos de desarrollo; **no deben utilizarse para afirmar desempeño externo**.
- Los resultados reales de especialistas no deben publicarse automáticamente. El endpoint `/api/validation-protocol` muestra únicamente la rúbrica y las instrucciones.
- No se han ejecutado llamadas a modelos generativos autenticados. Las pruebas de la capa LLM siguen pendientes de credenciales y evaluación especializada.

**Identidad:** INVESTIG-IA · Red CTII.AI · © PABLO JOSE GUERRERO · 2026.
