# Revisión · SPEC-007

## Ronda 1 · 2026-12-17

- Especificación: SPEC-007
- Alcance: auditoría final de la implementación integrada, `quickstart.md` y Definition of Done
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto al implementador, revisor de T001, T002 y T003
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `specs/index.md` y los artefactos de SPEC-007, incluidas sus revisiones y listas de comprobación. Contraste con los dos README, el changelog y la documentación de arquitectura, API, inferencia y validación que modifica la entrega.
- Commit revisado: fd86671d89a7

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, `git log -18 --oneline`, `git diff --check 7811567..HEAD` y revisión del diff integrado | Árbol limpio al inicio, commit solicitado y diff sin errores de formato. Las modificaciones pertenecen a los intervalos y uso de los turnos, la agregación, la presentación y sus pruebas y documentos. |
| `git merge-base --is-ancestor` y contraste de los archivos afectados entre las revisiones y HEAD | Las aprobaciones de especificación y tareas constan en commits antecesores. Cada aprobación de tarea contiene el commit citado en `tasks.md`. El cambio de T002 en `Office.finish` consume la medición de T001 en la reserva vigente. T003 consume el agregado de T002. Los cambios posteriores a la revisión de T003 son administrativos y documentales. |
| `./custodia test` con raíz y datos temporales | 278 pruebas superadas, incluidas 17 de productividad. Pasan la migración, la comprobación independiente de QA, la repetición, la cancelación, la corrupción, la rotación, el descarte de duplicados y la recarga tras 1.000 cierres. |
| `node --check web/app.js` y `PYTHONPATH=. python3 tests/panel_reasoning.py` con Chromium 149.0.7827.55 y datos temporales | Sintaxis válida. Seguimiento pasó a 360 y 1280 px en ES y EN. El recorrido de razonamiento también pasó a 320 y 390 px en ambos idiomas. Se verificaron la carga, un fallo 503 inducido y la recuperación, sin desbordamientos ni errores de consola ajenos al fallo inducido. |
| Ensayo independiente desde `Office.claim` y `Office.finish` hasta `GET /api/state` y Seguimiento | Se cerraron seis turnos sintéticos, se reinició Office y se abrió un turno con consumo pendiente de consolidar. Chromium mostró dos aprobaciones, 50 % (1/2) en primera QA, media de 0,5 vueltas, coberturas 6/6 global y 3/3 QA, 1 min y 30 tokens de salida por aprobación, y 180 unidades/h. El refresco mantuvo los valores mientras el turno abierto seguía en ejecución. Se reprodujo a 360 px en ES y 1280 px en EN. |

### Cobertura de requisitos

| Requisito y criterio | Evidencia reproducida |
| --- | --- |
| SPEC-007-FR-001, SPEC-007-AC-001 | QA de 100 s con copia de 10 s, agente de 60 s, comprobación de 15 s, repetición de 5 s, resto de 10 s y dos intentos. Se comprobó el cierre y su representación en la ficha. |
| SPEC-007-FR-002, SPEC-007-AC-002 | Metadatos y deltas vacíos preceden al primer delta útil. La espera, la generación y el tiempo del agente fuera de petición dan 12, 33 y 15 s dentro de los 60 s de agente. Pasan las regresiones de eventos de varias líneas, finales LF, CRLF y CR y límite del búfer. La vista deja los tiempos internos sin valor cuando falta cobertura. |
| SPEC-007-FR-003, SPEC-007-AC-003 | Dos aprobaciones, peso total 6, 90 min activos y 3.000/600 tokens producen 4 unidades/h, 45 min y 1.500/300 tokens por aprobación. |
| SPEC-007-FR-004, SPEC-007-AC-004 | El caso directo y el que pasa por FAIL y QA_GATE producen 50 % (1/2) y una vuelta por aprobación. El ensayo integrado con un solo regreso a FIX mostró 0,5 vueltas repartidas entre dos aprobaciones. |
| SPEC-007-FR-005, SPEC-007-AC-005 | La suite conserva 30 de 100 tokens como salida descartada, incluido el tercer descarte convertido a HALT. Los 20 tokens de FAIL integran el denominador. Seguimiento muestra 30 %. |
| SPEC-007-FR-006, SPEC-007-AC-006 | La cobertura de salida global es 1/2 en ambas variantes. Para QA se ve 0/1 con descarte sin valor, o 1/1 con 0 %. Los costes sin aprobaciones muestran guiones. Los indicadores y tamaños de muestra aparecen en ambos idiomas. |
| SPEC-007-NFR-001, SPEC-007-AC-007 | Una ejecución sobre estado previo conserva un solo turno medido al recibir un cierre duplicado, rotar 201 eventos y reiniciar. La prueba de control verifica la fase y las estadísticas anteriores. El agregado usa campos numéricos acotados, el ciclo añade un booleano y los cocientes se calculan al consultar. |

### Definition of Done

| Criterios | Comprobación |
| --- | --- |
| 1, 3 y 10 | Los siete requisitos y sus escenarios están contrastados arriba. La suite, la comprobación de sintaxis y el recorrido de navegador son reproducibles. |
| 2, 5 y 11 | T001, T002 y T003 tienen casilla verificada y aprobación vigente. Los hallazgos bloqueantes previos están corregidos. La implementación estaba guardada en los commits citados y el árbol estaba limpio al iniciar la auditoría. |
| 4 y 6 | El diff y las pruebas conservan la escucha en loopback, las validaciones de las acciones, el turno único por pasarela, el aislamiento Bubblewrap, las copias de QA y el control de resultados tardíos. El nuevo HTML recibe valores formateados y escapados. |
| 7 y 8 | La API y el estado añaden campos opcionales, con inicialización al primer cierre e invalidación de mediciones corruptas. Los contratos anteriores siguen operativos. La documentación técnica, los README y el changelog describen el cambio. |
| 9 y 12 | El veredicto independiente figura en esta ronda. Los límites de la validación se registran aquí y en el registro de validación. |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | Sin hallazgos nuevos | — |

### Limitaciones

Se usaron proyectos, relojes y respuestas sintéticos. Los ensayos verifican el cálculo y la presentación, con inferencia simulada. Los mensajes globales de carga y desconexión aparecen en español en ambos idiomas. Los nuevos indicadores y estados vacíos de productividad se comprobaron en español e inglés.

- Veredicto: APPROVED
