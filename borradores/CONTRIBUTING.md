# Cómo contribuir

Gracias por tu interés en Custodia. Este documento explica cómo proponer un cambio. Las reglas completas están en [specs/](../specs/README.md): la [constitución](../specs/constitution.md) y el [flujo de trabajo](../specs/workflow.md). Si colaboras con un agente de programación, empieza por [AGENTS.md](../AGENTS.md).

El repositorio aún no declara licencia. Es una [decisión pendiente](../specs/roadmap.md#decisiones-pendientes-del-responsable-del-proyecto) del responsable del proyecto.

## Informar de un error

Abre un issue con:

- El commit de Custodia que usas. Lo indica `git rev-parse --short HEAD` en la carpeta de Custodia.
- Los pasos para reproducirlo y el resultado esperado.
- El resultado obtenido, con el mensaje de error.

No adjuntes archivos de `.local/`, configuraciones personales, claves ni registros completos. Para un problema de seguridad, sigue la [política de seguridad](../SECURITY.md) y no lo describas en público.

## Proponer un cambio

1. Comprueba si es **editorial menor** o **significativo** según el [flujo de trabajo](../specs/workflow.md#cuándo-se-necesita-una-especificación). Ante la duda, es significativo.
2. Un cambio editorial menor se propone directamente, con el [procedimiento editorial](../specs/workflow.md#procedimiento-editorial).
3. Un cambio significativo necesita una especificación en `specs/NNN-nombre/`, revisada por un revisor independiente antes de implementarla. Si no sabes cómo empezar, abre un issue que describa el problema y la propuesta.
4. Prepara tu entorno con [Entorno de desarrollo](../docs/development/setup.md). Usa datos temporales: no toques `.local/` ni el servicio activo.
5. Sigue las [convenciones de código](../docs/development/coding-standards.md) y añade pruebas proporcionales al cambio.
6. Ejecuta `./custodia test` antes de proponerlo. Si cambias `web/`, comprueba los flujos afectados en navegador, también con un ancho móvil.
7. Escribe los commits según [Commits e integración](../specs/workflow.md#commits-e-integración).

## Documentación

El español es el idioma principal. Cada documento de [docs/](../docs/README.md) tiene una única responsabilidad: enlaza en lugar de copiar. Si cambias `README.md`, cambia también `README.en.md` para que sigan sincronizados. `./custodia test` comprueba los enlaces, el índice y la sincronía de los README.

## Revisión y publicación

Cada cambio significativo pasa una revisión independiente según la [política de QA](../specs/qa-policy.md). Solo el responsable del proyecto integra en `main` y publica, como explica el [proceso de publicación](../docs/development/release-process.md).

## Conducta

Participar en el proyecto implica aceptar el [código de conducta](../CODE_OF_CONDUCT.md).
