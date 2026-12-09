# INVESTIG-IA · Red CTII.AI — Laboratorio local V1.9

## Propósito

INVESTIG-IA V1.9 permite que un visitante escriba componentes de su investigación y obtenga un diagnóstico preliminar calculado **únicamente en su navegador**. Esta modalidad no ejecuta una llamada a los endpoints de análisis al procesar los textos y no utiliza un proveedor LLM.

El objetivo es habilitar una prueba práctica con texto aportado por el usuario **sin modificar la política de servidor `PUBLIC_DEMO_ONLY=1`**, sin guardar registros de investigación en el backend ni requerir una clave externa.

## Funciones del laboratorio

- Entrada de nueve componentes: tema, problema, pregunta, objetivo general, objetivos específicos (uno por línea), categoría problema, tipo de investigación, metodología e instrumentos.
- Cinco heurísticas locales:
  - L01: presencia de campos estructurales.
  - L02: coincidencias léxicas pregunta ↔ objetivo general.
  - L03: categoría problema ↔ objetivo general.
  - L04: detección de acciones de intervención incompatibles con estudios sin implementación.
  - L05: presencia de metodología e instrumentos.
- Resultados: **Alerta**, **Revisar**, **Evidencia parcial** e **Información presente**. Son señales descriptivas, no porcentajes de calidad.
- **Analizar localmente**, **Limpiar todo**, **Descargar JSON local** e **Imprimir / guardar PDF**.
- Una hoja de impresión que oculta los demás contenidos del portal y se centra en el diagnóstico local.

## Modelo de privacidad

El motor del laboratorio está en `assets/local_lab.js`; no contiene llamadas `fetch`, XHR, WebSocket ni API de almacenamiento persistente. No envía ni sincroniza el contenido del formulario con Render. Las entradas permanecen en el estado del documento abierto en el navegador; al recargar la página se pierden. Los resultados exportados se descargan en el dispositivo del usuario y quedan fuera del control del servidor.

**Advertencias:** no introducir información sensible en dispositivos compartidos; extensiones de navegador, software malicioso, capturas de pantalla o un equipo comprometido están fuera del alcance de estas salvaguardas. Se recomienda usar datos anonimizados. La aplicación HTTPS sigue entregando los scripts originales desde el servidor.

## Alcance científico

El análisis local aplica heurísticas explícitas sin embeddings, sin comparación semántica generativa y sin validación experimental con especialistas. Una coincidencia de palabras no acredita validez científica. Debe revisarse el contexto, la unidad de análisis, el diseño y las relaciones teóricas con criterio experto.

## Compatibilidad

No cambia la dirección pública https://investig-ia-demo.onrender.com/ ni el repositorio https://github.com/pablojoseguerrero/INVESTIG-IA. Los tres casos sintéticos V1.8, las exportaciones del servidor, las matrices y los módulos de pruebas privadas permanecen disponibles.

La ruta `/assets/local_lab.js` solo sirve el script de navegador y no recibe datos. `POST /api/analyze` y `POST /api/export/{formato}` siguen restringidos al proyecto sintético original.

## Verificación

`tests/test_local_browser_v19.py` ejecuta el motor JavaScript desde un entorno de pruebas Node sin acceso a navegador ni API de red, prueba inconsistencias, objetivos reformulados y aplicación de cuestionarios diagnósticos, comprueba el catálogo y las exportaciones anteriores, y verifica la ausencia de llamadas explícitas de transmisión o persistencia en el script.

**© PABLO JOSE GUERRERO · INVESTIG-IA · Red CTII.AI · 2026.**
