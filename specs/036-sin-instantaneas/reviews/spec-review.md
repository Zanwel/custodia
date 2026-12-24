# Revisión · SPEC-036

## Ronda 1 · 2026-12-24

- Especificación: SPEC-036
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-24
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/036-sin-instantaneas/spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Commit revisado: 96fa460f53ff

### Comprobaciones ejecutadas

Las sesiones usan `sandbox.invoke` con Bubblewrap, repositorios temporales y un modelo simulado que escribe un archivo y ejecuta `shell`. La opción se añadió en memoria a `sandbox.profile`, sin tocar el código. Las sesiones se repitieron con OpenCode 2.6.7, el instalado, y con 2.6.3, el de la integración continua, con el mismo resultado.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | Commit indicado, árbol limpio |
| `./custodia test` con datos y raíz temporales | 814 pruebas, `OK`, con OpenCode 2.6.7 |
| Sesión nueva con el perfil actual | Termina con `OK` y crea `.local/share/opencode/snapshot/<proyecto>/<carpeta>` |
| La misma sesión continúa con `snapshots=False` | Mismo identificador, `OK`, y el almacén conserva archivos, tamaños y fechas |
| Se borra el almacén y la sesión continúa con `snapshots=False` | Mismo identificador, `OK`, sin almacén nuevo |
| Vuelta al perfil actual con el almacén borrado | `OK`, y OpenCode crea otro almacén. La vuelta atrás del plan funciona |
| Sesión nueva en otro HOME con `snapshots=False` | El archivo existe y no hay almacén |
| Tres revisiones de entregas distintas con copias recortadas (`LIGHT_LIMIT` a 0) | El primer commit de la copia cambia en cada una. El perfil actual deja tres almacenes y `snapshots=False`, ninguno. Confirma el problema y el caso límite |
| Perfil con una opción inventada | `OK`. Confirma la invariante sobre versiones que no reconozcan la opción |
| Proyecto con `"snapshots": true` en `opencode.json`, `opencode.jsonc`, `.opencode/opencode.json` u `.opencode/opencode.jsonc`, y perfil con `snapshots=False` | En los cuatro casos se crea el almacén (R1-01) |
| El proyecto con `opencode.json`, con `OPENCODE_CONFIG_CONTENT={"snapshots":false}` en el entorno de la sesión | No se crea |
| Lectura de `core/sandbox.py` (`profile`, `isolated`, `invoke`) y de sus llamadas en `core/office.py` | Desarrollo, QA y documentación local pasan por `invoke` y por el mismo perfil |
| Lectura de `test_profile_limits` en `tests/test_core.py` | Ya comprueba que componer el perfil no cambia el del usuario, como pide AC-003 |
| Documentación de OpenCode sobre instantáneas | Activadas por defecto, se desactivan con `snapshots` y desactivarlas no borra las guardadas |
| Trazabilidad, formatos y Definition of Ready | Los 5 requisitos tienen criterio y tarea. El análisis no tiene hallazgos altos abiertos |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `specs/036-sin-instantaneas/spec.md:51`, `specs/036-sin-instantaneas/plan.md:37` | SPEC-036-FR-001 | La opción del perfil no basta para cumplir FR-001. OpenCode combina el perfil con la configuración del repositorio gestionado, y esta prevalece. Con `"snapshots": true` en el proyecto, la sesión crea el almacén aunque el perfil diga lo contrario, y ninguna prueba ni caso límite lo detecta. Es un caso poco probable, porque es el valor predeterminado, pero FR-001 no admite excepciones | Elegir una salida y registrarla en las aclaraciones. Una es imponer la opción por encima del proyecto: `OPENCODE_CONFIG_CONTENT` lo consigue en las dos versiones probadas, frente a un `opencode.json` del proyecto, y exige ajustar el plan, AC-003 y la prueba. La otra es limitar FR-001 a los proyectos que no activen las instantáneas y añadir el caso límite |
| R1-02 | LOW | `specs/036-sin-instantaneas/plan.md:57`, `specs/036-sin-instantaneas/tasks.md:15` | SPEC-036-FR-004 | `docs/architecture/sandbox-and-security.md:107` describe el perfil generado y enumera lo que desactiva: «Actualizaciones y automatizaciones desactivadas». Quedará incompleto y no figura entre los archivos de la tarea | Añadir el documento al plan y a T001, y citar ahí las instantáneas |
| R1-03 | LOW | `specs/036-sin-instantaneas/spec.md:80`, `specs/036-sin-instantaneas/plan.md:44` | SPEC-036-AC-004 | «Con el proyecto en pausa» no garantiza que no haya sesiones: la documentación puede ejecutarse durante la pausa (principio X.3), y su papel también tiene almacén | Pedir que no haya sesiones en marcha, tampoco de documentación, como hace `docs/operations/backup-and-restore.md` |

### Limitaciones

- No se comprobaron las cifras del proyecto real (130 GB, 98,7 GB, 173 almacenes y 29 GB), porque están en datos privados. El mecanismo que las explica sí se reprodujo. No bloquea la aceptación.
- Las autorizaciones que citan las aclaraciones no se pueden contrastar con el repositorio. El alcance no depende de la de borrar almacenes, que queda fuera.
- No se examinó si la configuración del proyecto puede cambiar también los permisos del perfil. Sería anterior a esta especificación y ajeno a su alcance.
- Una búsqueda en `docs/` hecha por error con `grep`, en lugar de `git grep`, mostró algunas líneas de un informe privado que Git ignora. No se consultó más ni se usó su contenido.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-24

- Especificación: SPEC-036
- Alcance: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-24
- Revisor: el mismo subagente de Claude Code de la ronda 1, sin participación en las correcciones
- Modelo: Claude Opus 5.6
- Documentos evaluados: `specs/036-sin-instantaneas/spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Commit revisado: 12b715a2f3f1

### Comprobaciones ejecutadas

El diseño del plan (`FORCED` y `OPENCODE_CONFIG_CONTENT` en `isolated`) se aplicó en un clon temporal del commit revisado. Las sesiones usan `sandbox.invoke` con Bubblewrap y un modelo simulado que escribe un archivo, ejecuta `shell` y lee un archivo externo a `/work`. Salvo donde se indica, se ejecutaron con OpenCode 2.6.7 y 2.6.3, con el mismo resultado.

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` y diff desde 96fa460f53ff | Commit indicado, árbol limpio. Solo cambian los artefactos de la especificación y el informe |
| `./custodia test` en el clon con el diseño aplicado, con OpenCode 2.6.7 | 814 pruebas, `OK`. Dos se omiten porque el clon no tiene la pantalla virtual |
| `tests.test_transport` en el mismo clon, con OpenCode 2.6.3 | 13 pruebas, `OK` |
| AC-001: proyecto con las instantáneas activadas en `opencode.json` y `.opencode/opencode.json` | Con la opción, los archivos existen y no hay almacén. Con `FORCED` vacío, lo hay. La configuración del proyecto no cambia |
| AC-002: la sesión empezada sin la opción continúa con ella, con el almacén y tras borrarlo | Mismo identificador y `OK`. El almacén conserva archivos, tamaños y fechas en el primer caso y no reaparece en el segundo |
| Cada una de las cuatro rutas de configuración por separado, y un proyecto sin configuración | Sin almacén |
| Tres copias recortadas de entregas distintas, con las instantáneas activadas en el proyecto | El primer commit cambia en cada una y no se crea ningún almacén |
| Opción inventada en la variable | `OK`. Confirma la invariante |
| NFR-001: herramientas anunciadas y lectura externa, con la opción y sin ella | Mismas herramientas y misma denegación. La variable se combina con el perfil y no lo sustituye |
| Proyecto que abre permisos en `opencode.json` | La lectura externa pasa a permitirse y aparece una herramienta más, con la opción y sin ella. Es anterior a este cambio, como dice el análisis |
| Proyecto que cambia `model`, y con 2.6.7 también `agents` y `providers` | Todas las peticiones conservan el modelo configurado (R2-02) |
| Búsqueda de la variable en las 53 páginas en inglés de la documentación de OpenCode | No aparece. El ejecutable la lee (R2-01) |

### Hallazgos

Estado de los anteriores:

| Id | Estado |
| --- | --- |
| R1-01 | Corregido. FR-001 cubre los proyectos que activan las instantáneas, la opción prevalece en las cuatro rutas y la prueba prevista falla sin ella |
| R1-02 | Corregido. El plan y T001 incluyen `docs/architecture/sandbox-and-security.md` |
| R1-03 | Corregido. AC-004, el plan y los riesgos piden que no haya ninguna sesión en marcha |

Hallazgos nuevos:

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `specs/036-sin-instantaneas/plan.md:123`, `specs/036-sin-instantaneas/spec.md:42` | SPEC-036-FR-001 | El diseño depende de `OPENCODE_CONFIG_CONTENT`, que no figura en la documentación pública consultada. Los riesgos solo mencionan que una versión no reconozca la opción, no la variable. La prueba lo detectaría, porque el proyecto activa las instantáneas | Añadir la variable a ese riesgo y decir que su prevalencia se comprobó con los ejecutables |
| R2-02 | LOW | `specs/036-sin-instantaneas/analysis.md:37`, `specs/036-sin-instantaneas/plan.md:69` | — | Dicen que la configuración del proyecto prevalece también sobre el modelo. Los permisos sí cambian, pero el modelo no: Custodia lo pasa con `--model` | Limitar la propuesta del roadmap a los permisos, o a lo que se compruebe al redactarla |
| R2-03 | LOW | `specs/036-sin-instantaneas/spec.md:91` | — | «Cuando esté aprobada» no dice si se refiere a esta revisión o al cierre. Leída de la primera forma, permitiría publicar sin implementación ni auditoría final | Precisar que se trata de la especificación en `VERIFIED` |

Ninguno impide la aprobación. Pueden resolverse en T001 o al registrar esta ronda, sin cambiar requisitos ni criterios.

### Limitaciones

- La autorización de publicación no se puede contrastar con el repositorio. Esta aprobación solo cubre los artefactos: no la valida ni sustituye las condiciones de XI.2. No bloquea la aceptación.
- Las cifras del proyecto real siguen sin comprobarse, como en la ronda 1.
- El clon con el diseño aplicado sirve para evaluar la viabilidad. No sustituye la revisión de T001.

- Veredicto: APPROVED
