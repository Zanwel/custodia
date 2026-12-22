# SPEC-027 · Internet permanente para el modelo local

- Identificador: SPEC-027
- Estado: IN_SPEC_REVIEW
- Tipo: Seguridad
- Creada: 2026-12-22
- Dependencias: ninguna
- Relacionadas: ninguna
- Incremento: MAJOR
- Versión: pendiente

## Contexto

Las sesiones de OpenCode con el modelo local salen a Internet por el proxy de `core/net.py` y consultan Context7 mediante una pasarela. La opción **Internet y Context7 para OpenCode** de Configuración (`internet` en `motor.json`, `true` por defecto) permite cortar esa salida. Consulta el [entorno de los agentes](../../docs/reference/agent-environment.md#elegir-qué-puede-salir-del-equipo).

## Problema

Con la opción desactivada, el modelo local trabaja sin documentación actual de las bibliotecas y no puede instalar dependencias. El [perfil](../../core/sandbox.py) le deniega `webfetch` y Context7, y `core/office.py` le indica «No hay acceso a Internet.». La documentación que recibe da por hecho que puede consultar Context7 e instalar paquetes, así que un interruptor olvidado bloquea tareas sin que la causa sea evidente.

## Motivación

El responsable quiere que el modelo local tenga siempre esas capacidades y ha pedido retirar la opción.

## Objetivos

- O1. Toda sesión de OpenCode que inicia Custodia dispone de proxy, `webfetch` y Context7.
- O2. Ningún ajuste del producto puede retirárselos.

## Alcance

- La opción del panel, el campo `internet` de la acción `configure`, de `motor.json` y de la configuración que devuelve `/api/state`.
- El valor que aplican `core/sandbox.py` y `core/office.py` cuando la configuración no menciona la red.
- La documentación y los textos de ayuda que describen la opción.

## Fuera de alcance

- Los destinos que admite el proxy, los montajes, las credenciales y las herramientas permitidas o denegadas.
- La red de las comprobaciones independientes, que siguen aisladas.
- **El modelo acepta imágenes**: describe una capacidad del modelo, no un permiso. Marcarla sin que el modelo la admita rompería sus peticiones.
- La pantalla virtual, que es un ajuste del proyecto y consume recursos del equipo.
- El supervisor de escalado, que usa un modelo de nube.

## Comportamiento existente relevante

- `validate` (`core/common.py`) convierte `internet` en booleano y `POLICY` lo conserva en modo automático y al recuperar una configuración dañada.
- `sandbox.profile` y `sandbox.invoke` leen `conf.get("internet")`. Sin el campo se comportan como si estuviera desactivado.
- `Office.execute` pasa ese valor a `brief`. Una sesión guardada continúa con `nudge`, que no menciona la red.
- La documentación con OpenCode usa `spec.authoring_prompt`, que solo dice que el acceso a Context7 es opcional.
- Las pruebas de transporte y los bancos de medición (`tests/live.py`, `tests/live_queue.py`, `tests/review_trial.py`, `tests/hard_pilot.py`, `tests/adaptive_trial.py`) añaden `internet=False` a una configuración ya validada para que sus resultados no dependan de la red.

## Historias de usuario

- HU1. Como responsable, quiero que el modelo local siempre pueda consultar documentación e instalar dependencias, para que no se atasque por un ajuste.

## Requisitos funcionales

- **SPEC-027-FR-001** (MUST) Toda sesión de OpenCode que inicia Custodia con su configuración dispone del proxy, `webfetch` y Context7. Su encargo lo indica tanto al documentar como al desarrollar, corregir, revisar y auditar, y también al continuar una sesión guardada, salvo en el mensaje que solo corrige el formato del recibo, que prohíbe usar herramientas.
- **SPEC-027-FR-002** (MUST) El panel no ofrece ningún control para desactivar la red del modelo local.
- **SPEC-027-FR-003** (MUST) `configure` ignora el campo `internet`. No se guarda en `motor.json` ni figura en la configuración de `/api/state`.
- **SPEC-027-FR-004** (MUST) Una configuración guardada con `internet` desactivado se carga sin error, conserva sus demás campos y deja la red activa.
- **SPEC-027-FR-005** (MUST) La documentación y la ayuda del panel explican que el modelo local siempre tiene salida a Internet y que por ella puede enviar a sitios públicos contenido del proyecto.

## Requisitos no funcionales

- **SPEC-027-NFR-001** (MUST) No cambian los destinos y puertos del proxy, el resto de permisos del perfil ni el aislamiento de red de las comprobaciones independientes.
- **SPEC-027-NFR-002** (MUST) Las pruebas y los bancos de medición pueden seguir ejecutando OpenCode sin red mediante la configuración que pasan en memoria, sin que esa vía sea accesible desde el panel, la CLI o `motor.json`.

## Invariantes

- El agente nunca alcanza el equipo anfitrión ni su red local.
- La clave de Context7 no llega al agente.

## Casos límite

- `motor.json` solo contiene `{"internet": false}`: se aplica la detección automática con la red activa.
- Una sesión guardada empezó con la opción desactivada y conserva «No hay acceso a Internet.» en su contexto: el mensaje de continuación indica que la red está disponible.
- Una pestaña abierta antes de actualizar envía `internet=0`: se aceptan los demás campos y se ignora ese.

## Escenarios de error

- El equipo no tiene conexión: el proxy responde con error y la sesión continúa, como hasta ahora con la opción activada.

## Criterios de aceptación

- **SPEC-027-AC-001** (SPEC-027-FR-001) Given una configuración validada, When se genera el perfil y se inicia una sesión, Then el perfil permite `webfetch` y `context7_*` y declara el servidor de Context7, y la sesión recibe el proxy. Los encargos de desarrollo, corrección, revisión y auditoría, el de documentación con OpenCode y los mensajes de continuación contienen «Tienes Internet». El mensaje que corrige el formato del recibo no la contiene, y el de documentación no contiene la orden de dejar dependencias en `/work`.
- **SPEC-027-AC-002** (SPEC-027-FR-002) Given el panel en Configuración, en español e inglés, en escritorio y en móvil, When se muestra el formulario, Then no hay ningún campo `internet` y el diagnóstico de Context7 solo distingue «Con clave» y «Anónimo».
- **SPEC-027-AC-003** (SPEC-027-FR-003) Given una acción `configure` con `internet` a `0` y otro campo cambiado, When se guarda, Then el otro campo cambia y ni `motor.json` ni la configuración de `/api/state` contienen `internet`.
- **SPEC-027-AC-004** (SPEC-027-FR-004) Given un `motor.json` con `internet` a `false` y campos personalizados, When Custodia lo carga, Then conserva los campos personalizados y el perfil resultante permite la red.
- **SPEC-027-AC-005** (SPEC-027-FR-005) Given la documentación, los README y la ayuda del panel, When se busca la opción retirada, Then ningún texto vigente ofrece desactivarla, y tanto [Entorno de los agentes](../../docs/reference/agent-environment.md) como la ayuda en español e inglés indican que el modelo local puede enviar contenido del proyecto a sitios públicos.
- **SPEC-027-AC-006** (SPEC-027-NFR-001) Given el diff de la especificación, When se compara con la versión anterior, Then `core/net.py`, los montajes y las herramientas denegadas no cambian, y `sandbox.check` sigue sin proxy.
- **SPEC-027-AC-007** (SPEC-027-NFR-002) Given una configuración en memoria con `internet=False`, When una prueba genera el perfil o inicia OpenCode, Then la sesión no recibe proxy ni Context7 y las pruebas de transporte pasan.

## Compatibilidad

- `internet` deja de tener efecto en la acción `configure` y en `motor.json`, y desaparece de `/api/state`. Quien la tuviera desactivada pasa a tener red en la siguiente sesión.
- No hay migración de archivos: el campo antiguo se ignora y desaparece la próxima vez que se guarde la configuración.
- La CLI, `projects.json` y `custodia-sdd/1` no cambian.
- Incremento justificado: el ajuste retirado podía usarse para trabajar sin servicios externos y deja de respetarse.
- Incompatibilidad: la configuración (`motor.json`) y la API (`configure` y `config` de `/api/state`).

## Aclaraciones

- 2026-12-22. Autorización del responsable (principio III.7): «quiero que no se pueda deshabilitar el internet ni nada al modelo local, quita esa opcion».
- 2026-12-22. Se interpreta «ni nada» como las capacidades de red que gobierna esa opción: proxy, `webfetch` y Context7. Los demás ajustes no quitan capacidades al modelo local, como explica [Fuera de alcance](#fuera-de-alcance).
- 2026-12-22. Quien necesite trabajar sin conexión puede desconectar el equipo. Custodia ya no lo ofrece como ajuste.

## Suposiciones

- El campo desconocido se ignora en lugar de rechazarse, para no romper una pestaña abierta durante la actualización. Se comprueba con SPEC-027-AC-003.

## Criterios de éxito

- Ningún ajuste del panel, de la API o de `motor.json` deja al modelo local sin red.
