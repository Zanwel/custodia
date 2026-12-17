# Registro de cambios

Este registro resume el historial de Git de Custodia y solo recoge commits existentes. Para ver el detalle, ejecuta `git log --format='%h %ad %s' --date=short`.

Custodia no publica etiquetas ni paquetes. Una versión es un commit de `main`, y `custodia update` distribuye lo que llega a `origin/main`. La constante `VERSION` de `core/common.py` sigue en `2.0.0`. La política de versiones es una [decisión pendiente](specs/roadmap.md#decisiones-pendientes-del-responsable-del-proyecto).

## 2026-12-17

- [SPEC-007](specs/007-productividad/spec.md) mide tiempos y uso por turno, calcula el coste por aprobación y presenta los indicadores y la cobertura en Seguimiento. `d735d92` instrumenta los turnos, `810f9d6` guarda los acumulados y `0a087b2` incorpora la vista bilingüe.
- [SPEC-008](specs/008-revision-eficiente/spec.md) afina la revisión independiente: `850019e` acota los motivos de rechazo, `b36fa34` evita contexto duplicado y notas de desarrollo heredadas, `56a3ed4` libera las copias temporales de QA en cuanto dejan de hacer falta y `afe9da1` añade un banco simulado para comparar esfuerzos de razonamiento. El ensayo con motor real no está implementado: queda en el borrador [SPEC-010](specs/010-ensayo-real-revision/spec.md).
- [SPEC-009](specs/009-capturas/spec.md) incorpora un destino efímero para capturas y un diagnóstico Git por checkpoint. `a11d065` prepara el destino y `89be320` registra las imágenes versionadas.

## 2026-12-15

Rama `006-estabilidad-qa`, a partir de `506a9d2`.

- [SPEC-006](specs/006-estabilidad-qa/spec.md): estabilidad de las revisiones de QA, a raíz de una noche en la que 21 revisiones seguidas se descartaron.
  - `9874f87` Clasifica las diferencias de la copia de QA y `b70b700` conserva el dictamen cuando solo cambia documentos o imágenes. `a114310` Conserva el final de las rutas largas en el evento del descarte.
  - `8374886` El encargo de QA prohíbe modificar archivos versionados y las rutas descartadas llegan a la revisión siguiente.
  - `3fc9950` Al tercer descarte seguido de la misma entrega la tarea se bloquea sin rondas de recuperación. `0605f27` Desbloquear y Reanudar vacían la nota del bloqueo.
  - `b4c5580` Las copias de revisión y comprobación llevan un `.git` superficial si el almacén supera 1 GiB. `1d4b603` Con índice dividido usa la copia completa y copia `info/attributes`.
  - `ad351fe` Aviso informativo del crecimiento del repositorio gestionado. `6b2dfd7` Tolera un estado mal formado y precisa qué checkpoints se miden.
  - `92f9de0` Auditoría final: el tercer descarte conserva en el historial el dictamen perdido, los dos umbrales de crecimiento avisan por separado y una medición fallida no pierde el checkpoint.

Rama `005-sdd-foundation`, a partir de `b15dae7`.

- `1509bca` Traslada las propuestas de `docs/propuestas/` a `specs/`, que pasan a ser SPEC-001 a SPEC-004.
- [SPEC-005](specs/005-sdd-foundation/spec.md): adopción del desarrollo dirigido por especificaciones para el propio Custodia.
  - `4ad0447` La constitución 1.0.0 pasa a `specs/constitution.md`.
  - Flujo de trabajo, política de QA, Definition of Ready, Definition of Done, plantillas, índice de especificaciones y roadmap en `specs/`.
  - `docs/` se reorganiza por responsabilidades, con referencia, arquitectura, integraciones, guías de desarrollo, ADR y este registro.
  - `tests/test_docs.py` comprueba los enlaces, el índice de `docs/`, la sincronía de los README y los artefactos SDD.

## 2026-12-14

- `b15dae7` Mejora la recuperación y la integridad de las revisiones de QA. Incluye las propuestas que hoy son SPEC-002 y SPEC-003.

## 2026-12-13

- `6041679` Añade `custodia update` para actualizar desde `main` sin interrumpir sesiones.
- `05f96f1` Documenta los permisos de Git y revisa las guías de Custodia.
- `e9d24eb` Añade el razonamiento adaptativo y el relevo seguro para la inferencia local. Incluye la propuesta que hoy es SPEC-001.
- `065e121` Publica Custodia 2.0.0 con supervisión local, revisión independiente y panel bilingüe.
