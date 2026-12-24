# Análisis · SPEC-035

## Cobertura

| Medida | Resultado |
| --- | --- |
| Requisitos | 15: 13 funcionales y 2 no funcionales |
| Requisitos con criterio de aceptación | 15 de 15 |
| Requisitos con tarea | 15 de 15 |
| Criterios con tarea | 11 de 11 |
| Ciclos de dependencias | 0 |

## Consistencia entre artefactos

- El umbral de 10 minutos de FR-004 es el `REUSE_MIN` que ya separa las comprobaciones largas.
- El límite de 1800 caracteres de la nota en una continuación no recorta la enumeración, que va aparte (punto 9 del plan).
- Los cortes por 15 minutos sin salida ni CPU quedan fuera de FR-004 y FR-005, porque indican un proceso detenido y no una suite demasiado larga. FR-008 avisa al agente de ese límite.

## Dependencias

SPEC-032 y SPEC-034 están verificadas y publicadas en la 3.3.0 y la 3.3.1.

## Hallazgos

| Id | Severidad | Hallazgo | Resolución |
| --- | --- | --- | --- |
| AN-01 | MEDIUM | No repetir ante un fallo claro podía convertir un fallo del entorno en una corrección vacía | Solo en comprobaciones de 10 minutos o más. `NOCHANGE` y las rondas lo acotan |
| AN-02 | MEDIUM | Pedir al agente las pruebas ajenas al comando podía hacerle ejecutar suites enteras | FR-008 lo limita al criterio y a lo que pueda romper el cambio, y el plan pide focalizarlas |
| AN-03 | LOW | La repetición del mismo fallo se detecta por los primeros 160 caracteres de la nota, que ahora empieza por el recuento | La detección ignora las cifras y el nombre de la primera prueba sigue dentro de ese tramo. No cambia |
| AN-04 | LOW | Una versión anterior recorta el historial ampliado | Declarado en Compatibilidad |

Ronda 1 de revisión, con cambios solicitados:

| Hallazgo | Corrección |
| --- | --- |
| R1-01 | FR-013 y AC-011 excluyen las pruebas inestables e interrumpidas con la lista final de Playwright. Punto 3 del plan |
| R1-02 | El encabezado de Vitest admite el proyecto con barras y sin ellas. AC-001 y CHK-007 exigen registros de `sandbox.check`, con sus colores |
| R1-03 | FR-003 y AC-002 conservan la enumeración en la nota durante los relevos. Punto 8 del plan |
| R1-04 | FR-007, AC-005 y T002 incluyen el encargo del agente que documenta |
| R1-05 | FR-008 cita los tres límites y pide un avance cada 5 minutos |
| R1-06 | FR-011 y AC-009 amplían Actividad. T004 lo comprueba en navegador |
| R1-07 | Los recortes solo se aplican si la enumeración completa no cabe, y conservan el final del nombre |
| R1-08 | Pruebas añadidas a T002 y T004 |
| R1-09 | Un corte por tiempo pasa a corrección en todas las fases y modos. FR-004, FR-005 y AC-003 |
| R1-10 | `setUpClass` definido en el punto 1 del plan y en los casos límite |
| R1-11 | Textos de los puntos 16 a 18 del plan |
| R1-12 | Defectos que no se ven sin leer cada prueba y serie de control con el código anterior. AC-007 |

Ronda 2, con cambios solicitados:

| Hallazgo | Corrección |
| --- | --- |
| R2-01 | El punto 3 del plan compara también los títulos que continúan con un paso. AC-011 incluye pruebas con pasos |
| R2-02, R2-03 | La enumeración va en una línea propia de todas las continuaciones y no se recorta. Punto 9 del plan y AC-002 |
| R2-04 | El punto 1 del plan prueba primero el encabezado sin proyecto. Caso límite añadido |
| R2-05 | Las dos series usan la misma configuración. `quickstart.md` |
| R2-06 | `recover` conserva la enumeración. FR-003 y punto 8 del plan |
| R2-07 | El espacio se reparte entre los archivos presentes. Punto 6 del plan |

Ronda 3, aprobada. R3-01 se corrige al pasar a `READY`: el punto 6 del plan precisa el reparto. No cambia requisitos ni criterios.

Cambio durante la implementación, tras la ronda 1 de la revisión de T003 y la ronda 4 de esta:

| Hallazgo | Corrección |
| --- | --- |
| R1-01 de T003 | FR-008, AC-006 y el punto 16 del plan añaden qué hacer con una prueba rota por el cambio y cómo usar la enumeración. El código 143 y las etiquetas tras el recibo figuran en las aclaraciones: no dependen de los encargos y siguen contando como fallos en AC-007 |
| R1-02 y R1-03 de T003 | No cambian artefactos. Son pruebas y el recuento del historial, que se toma del resumen |
| R4-01 | FR-008, AC-006 y el punto 16 distinguen la enumeración completa de la incompleta |
| R4-02 | La frase se limita a reproducir el fallo, nombra la línea y remite la verificación al resto del texto |
| R4-03 | AC-007 se decide con la suma de las series del texto definitivo |
| R4-04 | Las esperas del ensayo bajan de 20 a 10 segundos y el corte, de 400 a 300. Los archivos suben de 40 a 64. Reproducir y verificar ocupa 160 segundos, y la suite completa, 640. El corte de 300 segundos vale también para el desarrollo, cuyas sesiones tardan menos de un minuto con el modelo del ensayo. Se repite la serie de control |
| R4-05 | Riesgo, estrategia de pruebas y FR-008 completados |
| R4-06 | Aclaraciones, archivos de T003 y registros de las sesiones incorrectas en el ensayo |

Ronda 5, aprobada. Los apuntes R5-01, R5-03 y R5-04 se corrigen al pasar a `READY`: número de series fijado de antemano, causa probable del código 143 y corte del desarrollo. R5-02 precisa el punto 16 del plan. No cambian requisitos ni criterios.

Ronda 2 de la revisión de T003, con cambios solicitados: R2-01 añade a la enumeración el final `; y más pruebas sin leer`. Cumple FR-008 y AC-006 sin cambiarlos. Los puntos 6 y 16 del plan lo recogen.

T001, T002 y T004 no cambian: el texto solo lo compone `check_order`, que es de T003. La cobertura y las dependencias tampoco. La indicación sobre la prueba rota no contradice la de que el criterio prevalece: dice cómo cumplirla.
