# Plan · SPEC-033

## Resumen técnico

Dos reglas al final de los permisos de `sandbox.profile` y textos del encargo ajustados.

## Contexto arquitectónico

[Sandbox y seguridad](../../docs/architecture/sandbox-and-security.md) y [Entorno de los agentes](../../docs/reference/agent-environment.md) describen el perfil y la carpeta.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Sigue esta especificación |
| II. Simplicidad arquitectónica | Dos reglas de configuración. Se retira el rodeo de la copia |
| III. Seguridad y privacidad | III.7: especificación de Seguridad con la autorización del responsable. Ver Seguridad |
| IV. Aislamiento de proyectos | Bubblewrap no cambia. La carpeta es privada de cada ejecución |
| V. Resiliencia e integridad | No aplica: el perfil se genera en cada sesión |
| VI. Verificación independiente | Revisión de especificación, de la tarea y auditoría final |
| VII. Compatibilidad | Sin cambios de contratos |
| VIII. Calidad y pruebas | Prueba con el OpenCode instalado dentro de Bubblewrap |
| IX. Trazabilidad | La tarea cita requisitos y criterios |
| X. Autonomía controlada | Autorización registrada en las aclaraciones |
| XI. Git y publicación | Commits locales. La publicación requiere autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/sandbox.py` | Constante `CAPTURES` y reglas en `profile` |
| `core/office.py` | `TOOLS_ORDER`, `SCREENSHOT_ORDER`, encargo visual y `nudge` |
| `tests/` | Permisos con el ejecutable real y textos |
| `docs/` | Permiso y límite |

## Diseño propuesto

1. `CAPTURES = "/tmp/custodia-capturas"` en `core/sandbox.py`. `isolated` la usa en lugar del literal, sin cambiar su valor.
2. `profile` añade después de las denegaciones, en este orden:

   | `action` | `resource` | `effect` |
   | --- | --- | --- |
   | `external_directory` | `/tmp/custodia-capturas/*` | `allow` |
   | `edit` | `/tmp/custodia-capturas/*` | `deny` |
   | `write` | `/tmp/custodia-capturas/*` | `deny` |

   La versión instalada evalúa `write` y `edit` con la acción `edit`. Se deniegan las dos por si una versión las separa.
3. `TOOLS_ORDER` pasa a decir que las herramientas de archivos alcanzan `/work` y, solo para leer, `/tmp/custodia-capturas`. Para el resto de `/tmp` se usa `shell`.
4. `SCREENSHOT_ORDER` pierde la excepción de la copia auxiliar. Una función `screenshot_order(vision)` añade, si el modelo admite imágenes, «Examina con read, en /tmp/custodia-capturas, solo las que necesites para comprobar el criterio». `brief` ya recibe `vision`. `nudge` gana un parámetro `vision=False`, que `execute` rellena con la configuración.
5. El texto de la QA visual pide tomar la captura en la carpeta y examinarla con `read` allí, y conserva la frase sobre la falta de evidencia.

## Flujo de datos

La imagen va de la carpeta temporal a `read` y de ahí al motor local por la pasarela, como una imagen de `/work`.

## Interfaces y contratos

Sin cambios.

## Archivos relevantes

- `core/sandbox.py`, `core/office.py`.
- `tests/test_transport.py`: `CaptureModel` y su prueba, que hoy exige la denegación, pasan a comprobar AC-001 y AC-002. `tests/test_core.py`: textos.
- `docs/architecture/sandbox-and-security.md`, `docs/reference/agent-environment.md`, `docs/architecture/orchestration.md`, `docs/development/testing.md`.

## Dependencias

SPEC-032, porque las dos cambian los mismos encargos.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Extender a todas las sesiones la copia en `/work` | Ensucia el repositorio y puede acabar en un checkpoint en desarrollo |
| Mover la carpeta a `/work/.custodia` | Cambia un contrato público de SPEC-009 y mezcla diagnósticos con el proyecto |
| Permitir todo `/tmp` | Más amplio de lo que hace falta y de lo autorizado |
| Permitir también la escritura | Fuera de la autorización y sin utilidad: `shell` ya escribe |

## Estrategia de implementación

Una tarea.

## Estrategia de pruebas

Una sesión real de OpenCode en Bubblewrap con un modelo simulado recorre AC-001 y AC-002. El perfil propuesto se probó así antes de redactar este plan. Los textos se comprueban con todas las fases y modos.

## Seguridad

- Superficie: `read`, `glob` y `grep` sobre una carpeta temporal privada. El contenido lo ha creado la propia sesión.
- Un enlace simbólico dentro de la carpeta permite a `read` llegar a otra ruta visible del aislamiento, como el directorio personal de la sesión. `shell` ya lee esas rutas, así que no se expone nada nuevo. Las credenciales del usuario no están montadas en las sesiones de OpenCode.
- La regla también permite a `shell` usar la carpeta como directorio de trabajo. No da acceso a datos nuevos.
- Un enlace dentro de `/work` hacia `/tmp` ya se sigue con el perfil actual. No cambia.
- El orden de las reglas importa. Las específicas van al final y una prueba con el ejecutable real lo vigila.

## Privacidad

Las capturas no salen del equipo: las recibe el motor configurado, igual que el código. No se guardan al terminar.

## Rendimiento

Una imagen ocupa contexto del modelo. Solo se pide examinar las capturas de la tarea.

## Concurrencia

Cada ejecución tiene su propio `/tmp`.

## Persistencia

No aplica.

## Recuperación

Una sesión reanudada recibe el perfil nuevo y una carpeta vacía. Las capturas anteriores se vuelven a generar, como ahora.

## Compatibilidad

Sin cambios de contratos.

## Migraciones

No aplica.

## Rollback

Revertir el commit de la tarea.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Una versión de OpenCode interpreta las reglas de otra forma | La prueba usa el ejecutable instalado |
| El modelo examina demasiadas imágenes | El encargo se limita a las capturas necesarias para el criterio |
