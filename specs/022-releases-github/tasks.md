# Tareas · SPEC-022

## Orden y paralelismo

T002 depende de T001 porque el flujo usa la herramienta. T003 depende de ambas para documentar las órdenes reales. T004 depende de las tres y necesita la autorización del responsable para enviar las etiquetas y publicar las releases.

## Implementación

### [ ] T001 — Extraer las notas y proponer el commit de cada versión

- Estado: PENDING
- Requisitos: SPEC-022-FR-001, SPEC-022-FR-002, SPEC-022-NFR-001, SPEC-022-NFR-002
- Criterios asociados: SPEC-022-AC-001, SPEC-022-AC-002
- Dependencias: ninguna
- Archivos: `tests/release_notes.py`, `tests/test_release_notes.py`
- Implementación: órdenes `notas`, `versiones` y `comprobar` del plan, con la biblioteca estándar y el analizador de secciones del registro de `tests/test_docs.py` si se puede reutilizar.
- Aceptación: las pruebas cubren los casos de la estrategia de pruebas del plan. `versiones` sobre la historia real propone un commit para cada versión del registro, con la regla `citada` solo en 2.0.0, 2.1.0 y 2.2.0, y con el commit de verificación en las demás.
- Validación: `./custodia test` y `python3 tests/release_notes.py versiones`
- Evidencias: salida de las órdenes en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Crear las releases desde GitHub Actions

- Estado: PENDING
- Requisitos: SPEC-022-FR-003, SPEC-022-FR-004
- Criterios asociados: SPEC-022-AC-003
- Dependencias: T001
- Archivos: `.github/workflows/release.yml`
- Implementación: flujo del plan con disparo por etiqueta y manual sobre `main`, permisos de escritura de contenido, acciones fijadas, validación de la etiqueta por `env`, comprobación del commit, creación o edición de la release y marca de la más reciente.
- Aceptación: la lectura del archivo cumple FR-004. Los pasos de comprobación y extracción, ejecutados en local con `gh` sustituido por un registro de llamadas, rechazan una etiqueta mal formada o en otro commit y producen las llamadas, títulos, notas y marca esperados.
- Validación: `./custodia test`, análisis del YAML y la ejecución local de los pasos
- Evidencias: diff y enlaces a las ejecuciones.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Documentar la publicación de versiones

- Estado: PENDING
- Requisitos: SPEC-022-FR-005
- Criterios asociados: SPEC-022-AC-004
- Dependencias: T001, T002
- Archivos: `docs/development/release-process.md`, `docs/development/testing.md`, `CHANGELOG.md`
- Implementación: paso de etiquetar y publicar en la guía, con la petición de autorización que nombra etiqueta, commit y release; mención de la herramienta en la guía de pruebas; y una frase en la introducción del registro que remite a la página de releases.
- Aceptación: las órdenes documentadas coinciden con las de la herramienta y del flujo, y la suite documental pasa.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T004 — Publicar las versiones existentes

- Estado: PENDING
- Requisitos: SPEC-022-FR-006, SPEC-022-NFR-001
- Criterios asociados: SPEC-022-AC-005, SPEC-022-AC-003
- Dependencias: T001, T002, T003
- Archivos: `docs/development/validation.md`
- Implementación: con `main` integrado y publicado, crear las etiquetas anotadas de la tabla de `versiones`, pedir la autorización con la tabla y las ejecuciones manuales previstas, enviarlas y ejecutar el flujo a mano para cada etiqueta cuyo commit no lo contiene. Repetir una ejecución para comprobar que edita sin duplicar. Registrar la tabla y las ejecuciones.
- Aceptación: cada versión del registro tiene su etiqueta en el commit propuesto y su release con el título y las notas de su sección; la mayor está marcada como la más reciente; la repetición no crea otra release.
- Validación: `gh release list` y `git ls-remote --tags origin`
- Evidencias: tabla y enlaces en `validation.md` y en el commit.
- Commit: pendiente
- QA: pendiente
