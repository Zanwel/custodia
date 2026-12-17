# SPEC-007 · Productividad por trabajo aprobado

- Identificador: SPEC-007
- Estado: VERIFIED
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-006
- Relacionadas: SPEC-001
- Incremento: MINOR
- Versión: 2.4.0

## Contexto

La [observación de diciembre](../../docs/development/validation.md#observación-en-uso-real-2026-12-15) recoge una aprobación en 4 h 52 min y sesiones de QA de 19 a 40 min. Es una sola ejecución.

## Problema

Los totales mezclan trabajo con distinta dificultad. La duración de una revisión no identifica cuánto cuesta preparar copias, esperar respuestas o repetir pruebas.

## Motivación

Para elegir una optimización interesa cuánto trabajo verificado produce el tiempo invertido, con su coste y calidad.

## Objetivos

Mostrar peso aprobado por hora activa, coste por aprobación y distribución del tiempo sin perder los intentos fallidos.

## Alcance

Turnos cerrados de tareas ordinarias manuales y SDD desde la primera medición de cada proyecto. Vista de seguimiento en ambos idiomas.

## Fuera de alcance

Vigilancia, auditoría final, documentación, asistencia, tiempos en cola, facturación, clasificación entre proyectos y reconstrucción del pasado.

## Comportamiento existente relevante

`Office.finish` acumula sesiones en stats y aprobaciones en la rama QA. `Stream.stats` y `Activity.count` conocen el uso por petición. `statsCard` presenta totales.

## Historias de usuario

Como operador quiero distinguir una espera de inferencia de un segundo intento de comprobación para actuar sobre la causa.

## Requisitos funcionales

- **SPEC-007-FR-001** (MUST) Desglosar el tiempo activo por fase y operación, contando aparte la segunda comprobación.

- **SPEC-007-FR-002** (MUST) Medir dentro del tiempo del agente la espera hasta el primer fragmento, la generación posterior y el tiempo fuera de petición.

- **SPEC-007-FR-003** (MUST) Calcular productividad y costes acumulados de tiempo y tokens de entrada y salida por aprobación.

- **SPEC-007-FR-004** (MUST) Mostrar la proporción aprobada en la primera sesión QA y la media de vueltas a FIX de las aprobadas.

- **SPEC-007-FR-005** (MUST) Medir la proporción de generación QA descartada por modificaciones de la copia.

- **SPEC-007-FR-006** (MUST) Exponer indicadores, periodo, recuentos y cobertura en la API de estado y en Seguimiento en español e inglés.

## Requisitos no funcionales

- **SPEC-007-NFR-001** (MUST) Persistir únicamente agregados numéricos acotados, sin afectar a la ejecución ni contar resultados tardíos.

## Invariantes

Una aprobación exige la transición efectiva de QA a done. Los indicadores nunca influyen en las decisiones.

## Casos límite

Con tiempo positivo y sin aprobaciones la productividad vale cero y el coste por aprobación queda sin definir.

## Escenarios de error

Los datos ausentes se indican como tales. Una medición corrupta no debe bloquear ni duplicar el cierre.

## Criterios de aceptación

- **SPEC-007-AC-001** (SPEC-007-FR-001) Given un turno de QA de 100 s con 10 de copia, 60 de agente, 15 de comprobación y 5 de repetición, When cierra, Then se registran esos cuatro tiempos, 10 s restantes y dos intentos.

- **SPEC-007-AC-002** (SPEC-007-FR-002) Given 60 s de agente con una petición de 45 s con metadatos y contenido vacío antes del primer fragmento útil que llega a los 12 s, When se cierra, Then se muestran 12, 33 y 15 s respectivamente, sin sumarlos otra vez al turno.

- **SPEC-007-AC-003** (SPEC-007-FR-003) Given dos aprobaciones de pesos 2 y 4 en 90 min activos con 3000 tokens de entrada neta y 600 de salida, When se consulta el proyecto, Then aparecen 4 unidades/h, 45 min y 1500/300 tokens por aprobación.

- **SPEC-007-AC-004** (SPEC-007-FR-004) Given dos tareas nuevas, una aprobada directamente y otra tras FAIL y QA_GATE en revisiones distintas, When ambas terminan, Then se muestran 1/2 y una vuelta por aprobación en promedio.

- **SPEC-007-AC-005** (SPEC-007-FR-005) Given 100 tokens de salida QA con 30 en QA_DIRTY incluido un tercer descarte convertido a HALT y 20 en FAIL, When se agrega, Then el descarte es 30 % y los FAIL no lo incrementan.

- **SPEC-007-AC-006** (SPEC-007-FR-006) Given una petición DEV con salida y otra QA sin salida conocida y ninguna aprobación, When se abre el panel en escritorio y a 360 px, Then se ve cobertura de salida global 1/2 y QA 0/1 y guiones para descarte y costes, sin desbordamiento ni errores de consola. Given la misma pareja con salida desconocida en DEV y QA con 20 tokens y FAIL, When se consulta el estado y la vista, Then la cobertura global sigue en 1/2, QA muestra 1/1 y el descarte vale 0 %.

- **SPEC-007-AC-007** (SPEC-007-NFR-001) Given un estado antiguo, una sesión cerrada, un cierre duplicado y 201 eventos posteriores, When se reinicia, Then queda una sesión medida, sin texto ni identificadores nuevos, y las decisiones y estadísticas previas coinciden con las de control.

## Compatibilidad

Campos opcionales en stats y tareas. Se preservan API anterior, estimaciones, CLI, configuración y contrato SDD.

## Aclaraciones

2026-12-17. El coste representa la carga total por aprobación durante el periodo, incluido el trabajo pendiente. Se cuenta cada nueva transición legítima tras reapertura. La inferencia descartada se limita a descartes por cambios en la copia. No se precisa autorización adicional según X.2. Se conservan permisos y turno único y se excluyen operaciones destructivas y publicaciones.

## Suposiciones

Los pesos son comparables dentro de un mismo plan estable. Comparar solo ensayos con las mismas tareas y motor.

## Criterios de éxito

Reconciliar el tiempo de cada turno y reproducir los cocientes de AC-003 a AC-005 incluso tras rotar el historial.
