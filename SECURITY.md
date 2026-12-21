# Política de seguridad

Custodia ejecuta agentes de programación sobre repositorios locales. Sus garantías están en los principios [III](specs/constitution.md#iii-seguridad-y-privacidad) y [IV](specs/constitution.md#iv-aislamiento-de-proyectos) de la constitución, y su implementación en [Seguridad y aislamiento](docs/architecture/sandbox-and-security.md).

## Versiones con soporte

Solo la versión más reciente. Las correcciones se publican en `main` y en una [release](https://github.com/Zanwel/custodia/releases) nueva, y llegan a cada instalación con `custodia update`, que actualiza desde `main`, como explica la [gestión del servicio](docs/operations/service-management.md). Las releases anteriores no se corrigen.

## Cómo informar de una vulnerabilidad

Usa el aviso privado de vulnerabilidades de GitHub:

1. Abre la pestaña [Security](https://github.com/Zanwel/custodia/security) del repositorio y pulsa «Report a vulnerability».
2. Describe el problema, los pasos para reproducirlo y su impacto. Solo el responsable del proyecto ve el aviso.
3. El responsable responde en el propio aviso. Allí se acuerdan la corrección y, si procede, su publicación.

No publiques detalles de la vulnerabilidad en issues, pull requests, discusiones ni commits. Eso incluye los pasos para reproducirla, las pruebas de concepto, los registros y las capturas. Necesitas una cuenta de GitHub.

## Qué incluye

- El panel: escucha en loopback, validación del origen, del host y del token, escape de texto dinámico y ausencia de secretos en el HTML.
- El aislamiento con Bubblewrap de los comandos de los proyectos gestionados, la pasarela de inferencia y el proxy de red.
- La exposición de credenciales, registros o datos de `.local/`.
- La actualización con `custodia update`.

Los fallos de OpenCode, Claude Code, Codex o de los modelos se comunican a sus responsables. Una configuración que desactiva a propósito el aislamiento no es una vulnerabilidad de Custodia.

## Qué no compartir

En ningún canal público compartas archivos de `.local/`, configuraciones personales de agentes, claves, tokens ni registros completos.
