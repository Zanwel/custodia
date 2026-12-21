# Calidad de los requisitos · SPEC-020

## Claridad

- [x] CHK-001 Cada requisito expresa una sola obligación con MUST, SHOULD o MAY. FR-003 enumera los cambios no invalidantes de la política sin añadir otros.
- [x] CHK-002 Los términos propios están definidos. «Candidato», «alcance» y «aprobación vigente» se definen en el diseño del plan.

## Consistencia

- [x] CHK-003 Los requisitos no se contradicen entre sí ni contradicen la constitución. La decisión sobre cada candidato sigue siendo del coordinador, como exige la política de QA.

## Completitud

- [x] CHK-004 Se cubren los casos límite, los escenarios de error y la compatibilidad: commit ajeno a la historia, informe mal formado, cambios mixtos en `tasks.md` y tareas posteriores.

## Viabilidad

- [x] CHK-005 Los requisitos se pueden cumplir con Git local y los analizadores existentes de `tests/test_docs.py`.

## Verificabilidad

- [x] CHK-006 Cada criterio describe una observación concreta: clasificación, código de salida, duración y texto del flujo.
