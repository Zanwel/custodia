# Plan · SPEC-023

## Resumen técnico

Cambios de documentación y de configuración del repositorio, sin código: un archivo `LICENSE`, la activación del aviso privado de vulnerabilidades por la API de GitHub, los procedimientos de `SECURITY.md` y `CODE_OF_CONDUCT.md`, una línea en `.gitignore` y la limpieza de las decisiones pendientes del roadmap.

## Contexto arquitectónico

Los documentos de la comunidad están en la raíz y `tests/test_docs.py` comprueba sus enlaces, sus anclas y la sincronía de los README. El roadmap conserva la sección «Decisiones pendientes del responsable del proyecto», a la que enlazan documentos históricos de `borradores/`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Cuatro tareas con QA propia |
| II. Simplicidad arquitectónica | Solo texto y una opción de GitHub, sin dependencias |
| III. Seguridad y privacidad | Canales privados sin publicar correos; `CLAUDE.local.md` excluido; perfiles de agentes fuera de Git |
| IV. Aislamiento de proyectos | No afecta a los proyectos gestionados |
| V. Resiliencia e integridad | No aplica: no cambia el producto |
| VI. Verificación independiente | Cada tarea pasa QA independiente |
| VII. Compatibilidad | Sin cambios en la CLI, la API ni la configuración |
| VIII. Calidad y pruebas | `./custodia test` y comprobaciones con `git check-ignore` y la API de GitHub |
| IX. Trazabilidad | Las decisiones quedan en las aclaraciones de esta especificación |
| X. Autonomía controlada | El responsable delegó las decisiones el 2026-12-21 |
| XI. Git y publicación | La activación del aviso privado es la única acción sobre GitHub y forma parte de la decisión delegada. Publicar `main` sigue necesitando la autorización de XI.2 |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `LICENSE` | Archivo nuevo, MIT |
| `README.md`, `README.en.md` | Sección de licencia |
| `CONTRIBUTING.md` | Licencia de las contribuciones |
| `SECURITY.md` | Aviso privado de vulnerabilidades y versiones con soporte |
| `CODE_OF_CONDUCT.md` | Procedimiento privado de incidentes |
| `.gitignore` | Exclusión de `CLAUDE.local.md` |
| `docs/development/claude-code.md` | Exclusión vigente y perfiles sin versionar |
| `docs/development/codex.md`, `docs/development/opencode.md` | Perfiles sin versionar |
| `specs/README.md` | Descripción del roadmap |
| `specs/roadmap.md` | Sin decisiones pendientes |
| Ajustes del repositorio en GitHub | Aviso privado de vulnerabilidades activado |

## Diseño propuesto

1. **Licencia.** `LICENSE` con el texto MIT estándar, `Copyright (c) 2026 Zanwel`. Una sección «Licencia» al final de cada README, con el mismo contenido en los dos idiomas. `CONTRIBUTING.md` sustituye la frase de la decisión pendiente por la licencia de las contribuciones.
2. **Vulnerabilidades.** `gh api -X PUT repos/Zanwel/custodia/private-vulnerability-reporting` y comprobación con `gh api repos/Zanwel/custodia/private-vulnerability-reporting`, que debe devolver `{"enabled":true}`. `SECURITY.md` explica que se informa desde la pestaña «Security» con «Report a vulnerability», que solo el responsable ve el aviso y qué no publicar. Las correcciones se publican en `main` y en una release nueva; `custodia update` las distribuye desde `main` y no se corrigen releases anteriores.
3. **Conducta.** `CODE_OF_CONDUCT.md`: issue «Solicitud de canal privado de conducta» sin detalles; el responsable crea un repositorio privado temporal e invita solo a quien informa; los detalles se comparten allí; el repositorio se elimina al cerrar el incidente. El apartado declara que el procedimiento exige una cuenta de GitHub y que el issue revela qué cuenta pidió el canal. Si el responsable está implicado, se usa la denuncia de abuso de GitHub.
4. **Exclusiones.** `CLAUDE.local.md` en la sección de perfiles de `.gitignore`. La guía de Claude Code dice que el archivo ya está excluido. Las guías de Claude Code, Codex y OpenCode dicen que los perfiles de agentes no se versionan, con enlace a esta especificación. `specs/README.md` describe el roadmap como propuestas sin especificación aprobada y decisiones del responsable.
5. **Roadmap.** La sección de decisiones pendientes se conserva sin filas, porque `borradores/` enlaza su ancla, con una frase que remite a esta especificación y resume las cinco decisiones, incluida la de no versionar los perfiles.

## Flujo de datos

No aplica.

## Interfaces y contratos

No cambia ningún contrato.

## Archivos relevantes

Los de componentes afectados y `tests/test_docs.py`.

## Dependencias

La CLI `gh` autenticada con la cuenta del repositorio, solo para activar el aviso.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Apache-2.0 | Su concesión de patentes no aporta en una herramienta local y su texto y obligaciones son más largos |
| GPL-3.0 | Obligaría a quien redistribuya versiones modificadas y limita la reutilización |
| Un correo de contacto | Publicaría un dato personal |
| Usar el aviso de vulnerabilidades también para conducta | Es un canal de seguridad y mezclaría los dos tipos de incidente |
| Versionar perfiles de agentes | Contienen configuración personal y credenciales; ver aclaraciones |

## Estrategia de implementación

T001 declara la licencia. T002 activa el aviso privado y actualiza `SECURITY.md`. T003 escribe el procedimiento de conducta. T004 añade la exclusión y limpia el roadmap.

## Estrategia de pruebas

`./custodia test` para enlaces, anclas y sincronía de los README. `LICENSE` frente a la plantilla de `gh api licenses/mit`. `git check-ignore` con archivos `CLAUDE.local.md` temporales en la raíz y en una subcarpeta. La API de GitHub para el aviso privado. La búsqueda exacta de AC-005. Tras publicar, la licencia detectada, anotada en el registro de validación.

## Seguridad

Activar el aviso privado solo permite a terceros enviar informes privados al responsable. No cambia permisos de escritura.

## Privacidad

Ningún documento publica correos ni datos personales. El titular de la licencia es el nombre público de la cuenta.

## Rendimiento

No aplica.

## Concurrencia

No aplica.

## Persistencia

El ajuste del aviso privado vive en GitHub.

## Recuperación

Si la API rechaza la activación, T002 se bloquea y `SECURITY.md` conserva su procedimiento; T003 y T004 no dependen de ella.

## Compatibilidad

Sin cambios en el producto.

## Migraciones

Ninguna.

## Rollback

Desactivar el aviso con `gh api -X DELETE` sobre el mismo recurso y revertir los commits. Una licencia publicada no se puede retirar para las copias ya obtenidas.

## Riesgos

- La licencia es irrevocable para lo ya publicado. Mitigación: MIT es la opción más neutra y el responsable delegó la decisión.
- Un informe de vulnerabilidad llega y nadie lo atiende. Mitigación: GitHub notifica al responsable por correo y en la pestaña de seguridad.
