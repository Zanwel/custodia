# Revisión · SPEC-014

## Ronda 1 · 2026-12-18

- Especificación: SPEC-014
- Alcance: T001 (aislar la evidencia que recibe la persona clasificadora)
- Fecha: 2026-12-18
- Revisor: Claude Code, agente revisor con contexto nuevo
- Modelo: Claude Sonnet 5.5
- Documentos evaluados: `specs/014-decision-ensayo-qa/spec.md`, `plan.md`, `tasks.md`, `reviews/spec-review.md`, diff del commit de la tarea (`tests/live_review.py`, `tests/test_review_cost.py`, `docs/development/testing.md`)
- Commit revisado: d1ab1b995f26

HEAD (815f083) solo difiere del commit revisado en `tasks.md` (estado y commit de T001); se comprobó con `git diff d1ab1b995f26 HEAD`. El árbol de trabajo estaba limpio.

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_review_cost.py` (HOME, CUSTODIA_ROOT y CUSTODIA_DATA temporales) | 49 pruebas, OK |
| `./custodia test` (mismos directorios temporales) | 384 pruebas, OK |
| `python3 tests/live_review.py --simulate` | Código de salida 0 |
| `git status --short` tras las ejecuciones | Limpio |
| `sanitize` con 33 recibos sintéticos propios: pistas «QA en modo alto/bajo», «Modelo demo, 164 s, 8200 tokens, sesión», sus variantes en mayúsculas y minúsculas, nivel «Alto», `xhigh`, «política uniforme», «Candidata», «Coste», «Sesión», caracteres de anchura cero y espacios no separables, segmentos con etiqueta y pista, segmentos ambiguos sin etiqueta, recibo sin pasos, «límite bajo/alto», cronómetro, plazos, versiones y decimales (`v1.2`, `3.5`) | Las pistas en segmentos sin etiqueta se descartan. Las pistas en segmentos etiquetados, los ambiguos y la falta de pasos invalidan sin reproducir el recibo. Los límites funcionales, los plazos y los decimales se conservan. Dos huecos (R1-01, R1-02) |
| `blind_cases` con un recibo defectuoso con pistas | La vista mostrada no contiene las pistas, conserva «límite bajo» y la permutación privada (`fails`) coincide al repetir con la misma semilla |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `tests/live_review.py:173-190` (`HINTS`, `sanitize`) | SPEC-014-FR-001 | La detección de pistas solo reconoce la palabra «modelo» y los términos enumerados. Dentro de un segmento con etiqueta autorizada pasan sin invalidar nombres concretos de modelo («Observado: Opus falló», «Observado: GPT-5 falló») y sinónimos de nivel («Observado: respuesta con QA mínimo»), que se muestran al clasificador. FR-001 exige omitir pistas sobre modelo y nivel, y la invalidación cuando no se puedan eliminar. Los tres textos del problema y sus variantes sí se tratan bien, pero la lista es estrecha frente al requisito general. | Ampliar `HINTS` con familias de modelo habituales y sinónimos de nivel (mínimo, máximo, medio, ligero, pesado), o invertir el criterio y admitir solo contenido sin nombres propios de motor. Añadir pruebas con esos casos. |
| R1-02 | LOW | `tests/live_review.py:174-177` (`FUNCTIONAL`) | SPEC-014-FR-001, SPEC-014-AC-001 | Un plazo con verbo de espera se conserva aunque coincida con el tiempo de ejecución real: «Pasos: llamar y esperar 164 s» o «Observado: respuesta tras 164 s» se muestran íntegros. Es el canal residual que `docs/development/testing.md` declara, de modo que no es una discrepancia, pero la excepción «tras N s» es amplia y permite codificar la duración de la ejecución en un segmento etiquetado. | Aceptable como deuda declarada. Si se quiere reducir el canal, restringir `tras` y `durante` a segmentos con etiqueta «Pasos» o contrastar el plazo con el tiempo de ejecución registrado y invalidar si coincide. |

### Limitaciones

- No se ejecutó inferencia ni el ensayo real, fuera de alcance de T001.
- Los hallazgos se obtuvieron con recibos sintéticos propios. Una lista de pistas siempre puede dejar variantes sin cubrir. R1-01 recoge las que se demostraron.
- La parte de decisión entre alternativas (T002) no se evaluó.

- Veredicto: CHANGES_REQUESTED
