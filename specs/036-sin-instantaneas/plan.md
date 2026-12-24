# Plan · SPEC-036

## Resumen técnico

Una opción en `sandbox.profile`, una prueba con OpenCode real y dos precisiones en la documentación.

## Contexto arquitectónico

[Sandbox y seguridad](../../docs/architecture/sandbox-and-security.md) describe el perfil y las copias de revisión. [Estado y persistencia](../../docs/architecture/state-and-persistence.md) describe `.local/agents/<id>/`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Sigue esta especificación |
| II. Simplicidad arquitectónica | Una línea de configuración, sin limpieza automática |
| III. Seguridad y privacidad | No amplía permisos, red ni acceso. Se guardan menos copias del código |
| IV. Aislamiento de proyectos | Bubblewrap no cambia |
| V. Resiliencia e integridad | La recuperación usa los commits de Custodia. FR-002 cubre las sesiones ya empezadas |
| VI. Verificación independiente | Revisión de especificación, de la tarea y auditoría final |
| VII. Compatibilidad | Sin cambios de contratos |
| VIII. Calidad y pruebas | Prueba con el OpenCode instalado dentro de Bubblewrap |
| IX. Trazabilidad | La tarea cita requisitos y criterios |
| X. Autonomía controlada | Petición registrada en las aclaraciones |
| XI. Git y publicación | Commits locales. La publicación requiere autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/sandbox.py` | Opción `snapshots` en `profile` |
| `tests/test_transport.py` | Prueba con el ejecutable real |
| `docs/` | Datos y problemas frecuentes |

## Diseño propuesto

1. `profile` añade `snapshots=False` junto a `automations` y `update`, con un comentario que diga por qué.
2. La prueba lanza `sandbox.invoke` con un HOME persistente y el modelo simulado `Model`, que escribe un archivo y usa `shell`:
   1. Con el perfil anterior, sin la opción, la sesión crea un almacén en `.local/share/opencode/snapshot`.
   2. La misma sesión continúa con el perfil nuevo. Conserva su identificador, termina con `OK` y el almacén no cambia: mismos archivos, tamaños y fechas.
   3. Se borra el almacén y la sesión continúa otra vez con `OK`, sin crearlo.
   4. Una sesión nueva en otro HOME escribe el archivo y no crea ningún almacén.
3. `state-and-persistence.md`: la fila de `.local/agents/<id>/` dice que las instantáneas de OpenCode están desactivadas.
4. `troubleshooting.md`: un apartado sobre el espacio que ocupa `.local/agents`. Indica la carpeta `snapshot` de cada papel, que se puede borrar con el proyecto en pausa, y que solo se pierde la posibilidad de deshacer cambios en sesiones antiguas.

## Flujo de datos

`profile` → `opencode.json` del HOME aislado → OpenCode.

## Interfaces y contratos

Sin cambios.

## Archivos relevantes

- `core/sandbox.py`, `tests/test_transport.py`.
- `docs/architecture/state-and-persistence.md`, `docs/guides/troubleshooting.md`, `docs/development/testing.md` si su tabla necesita la nueva cobertura.

## Dependencias

Ninguna.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Borrar los almacenes al terminar cada revisión | Más código, y OpenCode seguiría dedicando tiempo y disco a crearlos |
| Usar un HOME temporal en las revisiones | Perdería la sesión, que se retoma tras una pausa o un relevo |
| Dar a la copia recortada la misma identidad que al repositorio | Depende de detalles internos de OpenCode, y el almacén común seguiría creciendo |
| Borrar los almacenes existentes al actualizar | Elimina datos sin que el responsable lo decida |

## Estrategia de implementación

Una tarea.

## Estrategia de pruebas

La prueba del punto 2 falla sin la opción. Un prototipo con el OpenCode instalado, 2.6.7, y con el de la integración continua, 2.6.3, confirmó el efecto de la opción antes de redactar este plan.

## Seguridad

Sin cambios de superficie.

## Privacidad

Se guardan menos copias del código del proyecto en el equipo.

## Rendimiento

OpenCode deja de recorrer y copiar los archivos en cada paso. No se mide el ahorro de tiempo.

## Concurrencia

No aplica: cada sesión escribe su propio perfil, como ahora.

## Persistencia

No cambia el estado de Custodia. Los almacenes existentes se conservan.

## Recuperación

Una sesión reanudada recibe el perfil nuevo.

## Compatibilidad

Sin cambios de contratos.

## Migraciones

No aplica.

## Rollback

Revertir el commit de la tarea. OpenCode vuelve a crear los almacenes que necesite.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Otra versión de OpenCode no reconoce la opción | La prueba usa el ejecutable instalado, y la integración continua, una versión anterior |
| El responsable borra una carpeta equivocada | La documentación nombra la ruta exacta y pide pausar el proyecto |
