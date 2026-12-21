# SPEC-019 · Integración continua de la suite

- Identificador: SPEC-019
- Estado: CHANGES_REQUESTED
- Tipo: Proceso
- Creada: 2026-12-21
- Dependencias: ninguna
- Relacionadas: SPEC-005
- Incremento: PATCH
- Versión: pendiente

## Contexto

El hallazgo H8 de la [investigación de SPEC-005](../005-sdd-foundation/research.md#hallazgos-de-la-auditoría) señaló que el repositorio es público y no tiene integración continua. El [roadmap](../roadmap.md) lo mantiene como propuesta. La suite se ejecuta con `./custodia test` y necesita Python 3.11 o posterior, Git, Bubblewrap y OpenCode, según el [entorno de desarrollo](../../docs/development/setup.md). La comprobación del panel usa `node --check web/app.js`. El recorrido de navegador necesita además Playwright y Chromium, que no están en el repositorio.

## Problema

Nada comprueba de forma automática los cambios que llegan a `main` o a una propuesta de cambio. La evidencia depende de que cada agente ejecute la suite en su equipo y lo declare en el commit. Un `custodia update` distribuye lo que haya en `main` aunque nadie haya repetido la suite en un entorno limpio.

## Motivación

Custodia se actualiza desde `main` de GitHub. Repetir la suite en un entorno limpio en cada envío detecta dependencias del equipo local y regresiones antes de que lleguen a quien actualiza.

## Objetivos

- O1. Ejecutar la suite completa en GitHub en cada envío a `main` y en cada propuesta de cambio.
- O2. Hacerlo con permisos mínimos, acciones fijadas y sin secretos.
- O3. Documentar el flujo y cómo leer un fallo.

## Alcance

- Un flujo de GitHub Actions en `.github/workflows/`.
- La preparación de Bubblewrap, OpenCode y Node en el ejecutor.
- La documentación de pruebas y de publicación.

## Fuera de alcance

- Proteger ramas o exigir la comprobación para integrar, que decide el responsable en GitHub.
- Publicar versiones, etiquetas o paquetes.
- Las pruebas con inferencia real y los ensayos con el motor.
- Añadir dependencias al producto.

## Comportamiento existente relevante

`./custodia test` ejecuta `unittest discover` sobre `tests/`. La prueba de pantalla virtual se omite si Xvfb no está preparado. Las pruebas usan repositorios temporales, agentes simulados y servidores en loopback, y no necesitan red salvo para instalar herramientas.

## Historias de usuario

- HU1. Como responsable, quiero ver en GitHub si un envío rompe la suite, para no distribuir una versión defectuosa con `custodia update`.

## Requisitos funcionales

- **SPEC-019-FR-001** (MUST) Ejecutar `./custodia test` con datos y raíz temporales en cada envío a `main` y en cada propuesta de cambio, con la versión mínima admitida de Python y con una versión actual.
- **SPEC-019-FR-002** (MUST) Instalar Git, Bubblewrap y una versión fijada de OpenCode. Si el ejecutor restringe los espacios de nombres de usuario que necesita Bubblewrap, habilitarlos en el flujo o fallar con un mensaje claro, nunca omitir las pruebas en silencio.
- **SPEC-019-FR-003** (MUST) Comprobar la sintaxis del panel con `node --check web/app.js`.
- **SPEC-019-FR-004** (MUST) Usar solo permisos de lectura del contenido, acciones fijadas por SHA de commit y ningún secreto.
- **SPEC-019-FR-005** (SHOULD) Ejecutar en un trabajo aparte el recorrido de navegador con Playwright y Chromium instalados solo en el ejecutor.
- **SPEC-019-FR-006** (MUST) Documentar en las guías de pruebas y de publicación qué comprueba el flujo, qué omite y cómo reproducir un fallo en local.

## Requisitos no funcionales

- **SPEC-019-NFR-001** (MUST) Sin dependencias nuevas en el producto ni cambios en su comportamiento.
- **SPEC-019-NFR-002** (SHOULD) El flujo completo termina en menos de 15 minutos.

## Invariantes

- La suite sigue pasando en local sin GitHub.
- Ningún secreto ni dato de `.local/` llega al ejecutor.

## Casos límite

- La instalación de OpenCode falla por la red: el trabajo falla y lo indica, sin dar la suite por buena.
- Una propuesta de cambio desde un fork: se ejecuta con los mismos permisos de lectura y sin secretos.

## Escenarios de error

- Bubblewrap no puede crear el espacio de nombres: el trabajo falla con la causa y la orden para reproducirlo.

## Criterios de aceptación

- **SPEC-019-AC-001** (SPEC-019-FR-001, SPEC-019-FR-002, SPEC-019-FR-003) Given un envío a una rama de prueba, When se ejecuta el flujo, Then pasan la suite con las dos versiones de Python y la comprobación del panel, y el registro muestra las versiones de Bubblewrap y OpenCode.
- **SPEC-019-AC-002** (SPEC-019-FR-002) Given una prueba que falla a propósito o una herramienta ausente, When se ejecuta el flujo, Then el trabajo falla y no aparece como correcto.
- **SPEC-019-AC-003** (SPEC-019-FR-004, SPEC-019-NFR-001) Given el archivo del flujo, When se inspecciona, Then declara permisos de solo lectura, fija cada acción por SHA y no usa secretos, y el producto no cambia.
- **SPEC-019-AC-004** (SPEC-019-FR-005, SPEC-019-NFR-002) Given el trabajo del navegador, When termina, Then el recorrido pasa en ambos idiomas y anchos, y el flujo completo dura menos de 15 minutos.
- **SPEC-019-AC-005** (SPEC-019-FR-006) Given la documentación, When se sigue para reproducir un fallo, Then las órdenes coinciden con las del flujo.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`.

## Aclaraciones

2026-12-21. El responsable pidió redactar esta especificación. Probar el flujo en GitHub exige enviar commits: cada push necesita su autorización expresa, según la [regla XI](../constitution.md#xi-git-y-publicación).

2026-12-21. El responsable delegó en el coordinador las decisiones abiertas. El flujo se ejecuta en los envíos a `main`, en las propuestas de cambio contra `main` y a petición manual. Las ramas de trabajo no lo ejecutan en cada envío, para no exigir un push por cada checkpoint. Exigirlo para integrar es un ajuste de GitHub que queda fuera de alcance: se recomendará al responsable cuando el flujo lleve tiempo estable.

## Suposiciones

- Los ejecutores Ubuntu 24.04 de GitHub restringen los espacios de nombres sin privilegios mediante AppArmor. La [investigación](research.md) elige desactivar la restricción en el ejecutor efímero y se confirmará en la primera ejecución.
- El repositorio es público y los minutos de GitHub Actions no tienen coste. Se confirmará antes del primer envío.

## Criterios de éxito

- Cada envío a `main` muestra en GitHub el resultado de la suite en un entorno limpio.
