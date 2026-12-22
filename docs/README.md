# Documentación de Custodia

Esta carpeta describe cómo funciona Custodia hoy: su arquitectura, su uso, su operación y su desarrollo. Las reglas y el proceso con que se desarrolla Custodia están en [specs/](../specs/README.md). Para instalarlo y probarlo por primera vez, empieza por el [README](../README.md).

Cada documento tiene una única responsabilidad. Cuando un dato aparece en varios lugares, el documento de este índice es su fuente y los demás lo enlazan.

## Arquitectura

| Documento | Responsabilidad |
| --- | --- |
| [Arquitectura](architecture/overview.md) | Módulos del supervisor y función de cada uno |
| [Panel](architecture/frontend.md) | Archivos del panel, vistas, sondeos, flujo de una acción y validaciones |
| [Cola](architecture/scheduling-and-concurrency.md) | Orden de la cola, carriles, proyectos simultáneos y elección de la siguiente tarea |
| [Ciclo de una tarea](architecture/orchestration.md) | Pasos de una entrega: sesión, recibo, checkpoint, comprobación aislada y revisión independiente |
| [Vigilancia y recuperación](architecture/recovery.md) | Vigilante de sesión, rondas de recuperación, contexto, interrupciones y reinicios |
| [Razonamiento del modelo local](architecture/reasoning.md) | Niveles de razonamiento, modo adaptativo y generación prolongada |
| [Telemetría](architecture/telemetry.md) | Medidores de Prefill y Decode, historial del motor y consumo por proyecto |
| [Datos](architecture/state-and-persistence.md) | Archivos de estado, su ubicación y las variables que la cambian |
| [Sandbox y seguridad](architecture/sandbox-and-security.md) | Límites de confianza, aislamiento con Bubblewrap, pasarela, proxy y secretos |

## Guías

| Documento | Responsabilidad |
| --- | --- |
| [Proyectos gestionados](guides/managed-projects.md) | Estados de un proyecto y convivencia con supervisores externos |
| [SDD en proyectos gestionados](guides/spec-driven-development.md) | Documentar con agentes, importar y releer especificaciones `custodia-sdd/1` |
| [Diagnóstico](guides/troubleshooting.md) | Localizar errores, sesiones y registros locales |

## Referencia

| Documento | Responsabilidad |
| --- | --- |
| [Contrato `custodia-sdd/1`](reference/managed-sdd-contract.md) | Estructura, manifiesto y validación de las especificaciones de los proyectos gestionados |
| [Entorno de los agentes](reference/agent-environment.md) | Qué ve y qué puede hacer cada agente: aislamiento, credenciales, red, pantalla virtual y sesiones |
| [API local](reference/api.md) | Rutas, validaciones, campos del estado y acciones JSON del panel |
| [Orden `custodia`](reference/cli.md) | Órdenes, opciones generales y de `add`, y códigos de salida |
| [Configuración](reference/configuration.md) | Variables de entorno, `motor.json`, archivos ajenos y límites |
| [Glosario](reference/glossary.md) | Términos propios de Custodia y el documento que los explica |

## Operación

| Documento | Responsabilidad |
| --- | --- |
| [Gestión del servicio](operations/service-management.md) | Instalación, servicio de usuario de systemd y actualización desde `main` |
| [Copias de seguridad y traslado](operations/backup-and-restore.md) | Qué guardar, cómo detener el trabajo y cómo comprobar la restauración |

## Integraciones

| Documento | Responsabilidad |
| --- | --- |
| [Agentes de programación](integrations/coding-agents.md) | Cómo Custodia lanza OpenCode, Claude Code y Codex, qué eventos lee y cómo reacciona a sus fallos |
| [Motores de inferencia](integrations/inference-engines.md) | Detección de motores y modelos, pasarela de inferencia y medición de velocidades |

## Desarrollo

| Documento | Responsabilidad |
| --- | --- |
| [Pruebas](development/testing.md) | Cómo ejecutar la suite, qué cubre, pruebas con inferencia real y límites |
| [Registro de validación](development/validation.md) | Validaciones registradas de cada cambio y sus resultados |
| [Entorno de desarrollo](development/setup.md) | Requisitos, datos y raíz temporales, pruebas y datos privados |
| [Convenciones de código](development/coding-standards.md) | Estructura, estilo de Python, idioma, errores, seguridad, pruebas y commits |
| [Proceso de publicación](development/release-process.md) | Qué distribuye una versión, autorización, pasos y versión |
| [Claude Code](development/claude-code.md) | El flujo de trabajo con Claude Code: CLAUDE.md, modelos, subagentes y revisor |
| [Codex](development/codex.md) | El flujo de trabajo con Codex CLI y de escritorio: AGENTS.md, modelos y sandbox |
| [OpenCode](development/opencode.md) | El flujo de trabajo con OpenCode: modelos locales, subagentes y permisos |

## Decisiones de arquitectura

| Documento | Responsabilidad |
| --- | --- |
| [ADR](adr/README.md) | Procedimiento, estados y registro de las decisiones de arquitectura, con su plantilla |

## Recursos

| Archivo | Uso |
| --- | --- |
| [plan-ejemplo.json](plan-ejemplo.json) | Plan manual de ejemplo del README. La suite comprueba que se carga |
| [panel.png](panel.png) y [panel.en.png](panel.en.png) | Capturas del panel que muestran los README en español y en inglés |
