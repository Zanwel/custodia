# Política de seguridad

Custodia ejecuta agentes de programación sobre repositorios locales. Sus garantías están en los principios [III](../specs/constitution.md#iii-seguridad-y-privacidad) y [IV](../specs/constitution.md#iv-aislamiento-de-proyectos) de la constitución, y su implementación en [Seguridad y aislamiento](../docs/architecture/sandbox-and-security.md).

## Versiones con soporte

Solo la rama `main`. Custodia no publica versiones etiquetadas: las correcciones llegan a cada instalación con `custodia update`, como explica la [gestión del servicio](../docs/operations/service-management.md).

## Cómo informar de una vulnerabilidad

Este repositorio no tiene ahora ningún canal privado para informar de vulnerabilidades. El aviso privado de vulnerabilidades de GitHub está desactivado. Habilitar un canal es una [decisión pendiente](../specs/roadmap.md#decisiones-pendientes-del-responsable-del-proyecto) del responsable del proyecto.

Mientras tanto:

1. No publiques detalles de la vulnerabilidad en issues, pull requests, discusiones ni commits. Eso incluye los pasos para reproducirla, las pruebas de concepto, los registros y las capturas.
2. Abre un issue titulado «Solicitud de canal privado de seguridad». Indica solo que necesitas comunicar un problema de seguridad, sin describirlo ni dar pistas sobre él.
3. Espera a que el responsable habilite un canal privado y te lo indique en ese issue. Comparte los detalles solo por ese canal.

Este documento se actualizará cuando exista un canal privado.

## Qué incluye

- El panel: escucha en loopback, validación del origen, del host y del token, escape de texto dinámico y ausencia de secretos en el HTML.
- El aislamiento con Bubblewrap de los comandos de los proyectos gestionados, la pasarela de inferencia y el proxy de red.
- La exposición de credenciales, registros o datos de `.local/`.
- La actualización con `custodia update`.

Los fallos de OpenCode, Claude Code, Codex o de los modelos se comunican a sus responsables. Una configuración que desactiva a propósito el aislamiento no es una vulnerabilidad de Custodia.

## Qué no compartir

En ningún canal público compartas archivos de `.local/`, configuraciones personales de agentes, claves, tokens ni registros completos.
