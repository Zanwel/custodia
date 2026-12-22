# Plan · SPEC-027

## Resumen técnico

`internet` deja de ser un campo de la configuración. `core/sandbox.py` y `core/office.py` toman la red como activa cuando la configuración no la menciona. Solo una configuración construida en memoria por una prueba puede desactivarla.

## Contexto arquitectónico

- `validate` (`core/common.py`) construye la configuración campo a campo. Lo que no copia desaparece de `Office.conf`, de `motor.json` y de `/api/state`.
- `configured` y `settings` conservan las políticas de `POLICY` y las pasan por `validate`.
- `sandbox.profile`, `sandbox.invoke` y `Office.execute` son los únicos lectores del campo.
- `Office.document` llama a `sandbox.invoke` con el encargo de `spec.authoring_prompt` o con la lista de errores al continuar.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Se revisa antes de implementar |
| II. Simplicidad arquitectónica | Se retira un ajuste. No hay dependencias ni abstracciones nuevas |
| III. Seguridad y privacidad | III.7: especificación de tipo Seguridad con la autorización del responsable en las [aclaraciones](spec.md#aclaraciones). El proxy conserva sus filtros de destino |
| IV. Aislamiento de proyectos | OpenCode y las comprobaciones siguen en Bubblewrap. Las comprobaciones siguen sin red |
| V. Resiliencia e integridad | Un `motor.json` antiguo se carga sin error. Se conserva el reemplazo atómico y el turno único de inferencia |
| VI. Verificación independiente | Sin cambios en QA |
| VII. Compatibilidad | Cambio incompatible declarado, con su efecto y sin migración de archivos |
| VIII. Calidad y pruebas | Pruebas por criterio y recorrido en navegador |
| IX. Trazabilidad | Requisitos, criterios y tarea enlazados |
| X. Autonomía controlada | Decisión de producto y de seguridad tomada por el responsable |
| XI. Git y publicación | Commits locales. Ningún `push` sin autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/common.py` | `POLICY` y `validate` sin `internet` |
| `core/sandbox.py` | `profile` e `invoke` leen `conf.get("internet", True)` |
| `core/office.py` | `execute` pasa `conf.get("internet", True)` a `brief` y a `nudge`. `document` añade la indicación de red a las sesiones de OpenCode |
| `web/app.js` | Sin el interruptor, su nota ni el estado «Desactivado» de Context7. Ayuda actualizada en los dos idiomas |
| `tests/test_core.py`, `tests/test_net.py`, `tests/panel_reasoning.cjs` | Pruebas de los criterios |
| `README.md`, `README.en.md`, `docs/` | Textos que ofrecen o mencionan la opción |

## Diseño propuesto

1. En `core/common.py` se elimina `"internet"` de `POLICY` y la línea `internet=flag(...)` de `validate`. Nada más distingue el campo: `configure` combina los datos recibidos con la configuración anterior y `validate` descarta lo que no conoce.
2. En `core/sandbox.py`, un comentario junto a `online` explica que solo las pruebas pasan `internet=False` y que ninguna configuración validada contiene el campo.
3. En `core/office.py`, la indicación de red se comparte sin copiar las órdenes de implementación:
   - `NETWORK` contiene el acceso: «Tienes Internet mediante un proxy HTTP y HTTPS hacia destinos públicos, y la herramienta Context7 con documentación actual de bibliotecas: consúltala antes de usar una API que no domines. No hay acceso al equipo anfitrión ni a su red local.».
   - `brief` usa `NETWORK` seguida de la frase actual sobre la comprobación sin Internet y las dependencias en `/work`. Su texto no cambia.
   - `nudge` recibe `online=True` y añade «Tienes Internet mediante un proxy y la herramienta Context7.» si es verdadero. `receipt_prompt` no cambia.
   - `document`, solo con OpenCode, añade `NETWORK` al mensaje, tanto en la sesión nueva como al continuar, junto al recibo que ya añade. No incluye la frase de las dependencias, que contradiría que en `/work` solo van la documentación y los recursos. Si la configuración en memoria trae `internet=False`, usa «No hay acceso a Internet.», como `brief`.
4. En `web/app.js`:
   - Se retiran `toggle('Internet y Context7 para OpenCode', …)`, la nota «Claude Code y Codex conservan el acceso a la nube aunque desactives esta opción.» y sus traducciones.
   - En su lugar, una nota fija: «El modelo local siempre dispone de Internet y Context7 mediante un proxy que solo alcanza sitios públicos.».
   - El diagnóstico de Context7 usa `S.context7 ? 'Con clave' : 'Anónimo'`, en verde.
   - La ayuda «Controlar el acceso a la red» pasa a «Conocer el acceso a la red»: explica que todos los agentes salen a Internet por el proxy, que el modelo local puede enviar contenido del proyecto a sitios públicos y conviene mantener los secretos fuera, que Claude Code y Codex envían contenido a su proveedor y que las comprobaciones no tienen red.
5. Documentación:

| Archivo | Cambio |
| --- | --- |
| `README.md`, `README.en.md` | Inicio rápido (paso 3), Seguridad y Panel |
| `docs/reference/agent-environment.md` | Tabla de acceso y párrafo «trabajar sin servicios externos» |
| `docs/reference/configuration.md`, `docs/reference/api.md` | Se retira la fila `internet`. Configuración añade que un `internet` antiguo se ignora, sin citar la versión |
| `docs/architecture/sandbox-and-security.md`, `docs/architecture/frontend.md`, `docs/reference/glossary.md` | Menciones a «Internet activado» o «habilitado» |
| `docs/development/testing.md` | El modo sin red pertenece a las pruebas |

## Flujo de datos

`motor.json` o `configure` → `configured`/`validate` (descartan `internet`) → `Office.conf` → `sandbox.invoke` (red activa por ausencia del campo). Las pruebas entran directamente por `Office(config=…)` o `sandbox.invoke`.

## Interfaces y contratos

`configure`, `motor.json` y `config` de `/api/state` pierden `internet`, como detalla [Compatibilidad](spec.md#compatibilidad).

## Archivos relevantes

- `core/net.py`: proxy y Context7. No cambia.
- `tests/test_transport.py` y los bancos de medición: usan `internet=False` en memoria. No cambian.

## Dependencias

Ninguna.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Conservar el campo con valor `true` fijo | Mantiene en la API un dato que no informa de nada |
| Rechazar `internet` en `configure` | Una pestaña abierta durante la actualización dejaría de poder guardar otros ajustes |
| Renombrar el campo que usan las pruebas | Obliga a cambiar bancos y estados guardados de ensayos cerrados sin beneficio |

## Estrategia de implementación

Una sola tarea: el código, el panel y los textos describen el mismo cambio y no tiene sentido entregarlos por separado.

## Estrategia de pruebas

- `tests/test_core.py`: las pruebas que guardaban `internet="0"` comprueban ahora AC-003 y AC-004, incluido un `motor.json` antiguo.
- `tests/test_net.py`: el perfil por defecto tiene red (AC-001). Se conserva el perfil sin red en memoria (AC-007).
- `sandbox.invoke` con una configuración validada, con dobles de `net.services` y del proceso, comprueba que se arranca el proxy. Con `internet=False` en memoria no se arranca.
- `Office.cycle` con un doble de `sandbox.invoke` comprueba el encargo de desarrollo, el de documentación con OpenCode, su continuación y la de una tarea con sesión guardada.
- `tests/panel_reasoning.cjs`: ausencia del campo y diagnóstico de Context7 en los cuatro anchos y los dos idiomas (AC-002).
- `./custodia test` completo.

## Seguridad

La superficie aumenta para quien tuviera la opción desactivada: el modelo local puede enviar contenido del proyecto a sitios públicos. Es la decisión del responsable y se documenta. Se mantienen el filtro de direcciones no públicas, los puertos 80 y 443, el registro de destinos y la clave de Context7 fuera del agente.

## Privacidad

Los README y el entorno de los agentes advierten del posible envío de contenido y recomiendan mantener los secretos fuera del proyecto.

## Rendimiento

No aplica: no cambia el trabajo de cada sesión con red.

## Concurrencia

No aplica: no cambian bloqueos ni turnos.

## Persistencia

`motor.json` deja de contener el campo cuando se vuelve a guardar.

## Recuperación

La lectura de un archivo antiguo es idempotente. Una sesión en curso conserva la configuración con la que empezó y la siguiente usa la red.

## Compatibilidad

Descrita en [spec.md](spec.md#compatibilidad).

## Migraciones

Ninguna.

## Rollback

Volver a la versión anterior recupera la opción con su valor predeterminado, activado.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Alguien confiaba en la opción para no enviar datos | Incremento MAJOR, registro de cambios y documentación explícita |
| Un lector del campo conserva el valor por defecto anterior y corta la red | Prueba del perfil, del proxy y del encargo con una configuración validada |
