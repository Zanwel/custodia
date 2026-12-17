# Comprobación manual · SPEC-008

## Preparación

Desde la raíz, usar datos y raíz temporales según [entorno](../../docs/development/setup.md). El banco creará repositorios sintéticos y aislados. El motor local solo se necesita para el ensayo opcional. Para ese modo preparar el [perfil temporal](contracts/ensayo.md#preparación-del-perfil) antes de ejecutar el banco y contar con una persona independiente para clasificar los rechazos a ciegas.

## Pasos

1. Ejecutar `PYTHONPATH=. python3 tests/live_review.py --simulate` con los casos del [ensayo](research.md). Comprobar matriz completa, un falso OK añadido, cobertura parcial y ausencia de peso correcto, dos FAIL del caso B, clasificación ausente, reinicio de ronda y perfil ausente o incompatible.
2. Solo con motor local libre y compatible, sin red externa, usar `PYTHONPATH=. python3 tests/live_review.py --local`. Exigir selección explícita de un modo. No iniciar si el motor está ocupado. En esta especificación el modo valida las condiciones y se cierra con código 1. El recorrido real, con un carril, 45 minutos por revisión y cuatro horas por plan completo, pertenece a [SPEC-010](../010-ensayo-real-revision/spec.md).

## Resultado esperado

AC-006 y AC-007. La simulación detecta la regresión aunque reduzca el coste. Registrar el ensayo real como pendiente de SPEC-010.

## Límites y cierre

No cambiar el servicio activo. Cerrar solo recursos del ensayo. Publicar agregados y limitaciones, nunca sesiones.
