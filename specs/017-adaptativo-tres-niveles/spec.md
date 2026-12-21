# SPEC-017 · Adaptativo de tres niveles

- Identificador: SPEC-017
- Estado: IN_FINAL_REVIEW
- Tipo: Funcionalidad
- Creada: 2026-12-21
- Dependencias: SPEC-007, SPEC-008, SPEC-010
- Relacionadas: SPEC-001, SPEC-004, SPEC-016
- Incremento: MINOR
- Versión: 2.7.0

## Contexto

El responsable pidió implementar una política de tres niveles tras estudiar la ejecución nocturna. SPEC-010 terminó sin veredicto. SPEC-004 sigue cancelada y SPEC-016 conserva su propio protocolo y bloqueo operativo.

## Problema

La decisión de [razonamiento](../../core/reasoning.py) pide Bajo incluso en QA compleja y no distingue peso ni trabajo visual. No hay costes desglosados por esfuerzo pedido.

## Motivación

Reservar más razonamiento para las tareas difíciles y observar el coste de cada nivel sin atribuir mejoras de rendimiento sin evidencia.

## Objetivos

- O1. Elegir Bajo, Alto o Muy alto por intento local adaptativo y explicar la decisión.
- O2. Medir tiempo, tokens, rechazos y productividad por nivel solicitado.

## Alcance

Decisión, contadores, compatibilidad del banco histórico, API aditiva, panel bilingüe, documentación y pruebas sintéticas.

## Fuera de alcance

Activación automática, cambio de modelo, permisos, proyectos gestionados, inferencia real, nueva ejecución del ensayo y publicación.

## Comportamiento existente relevante

Office reserva una decisión por intento. QA aprueba el peso de una tarea. La política manual, las sesiones en curso y la documentación local conservan su nivel.

## Historias de usuario

- HU1. Como operador quiero que el esfuerzo aumente según la dificultad y poder comparar el coste observado por nivel.

## Requisitos funcionales

- **SPEC-017-FR-001** (MUST) En DEV y FIX adaptativos con perfil completo, pedir Bajo con peso 1 o 2, Alto con 3 o 4 y Muy alto desde 5. Una tarea visual exige al menos Alto. El intento guiado de recuperación tiene prioridad y pide Bajo.
- **SPEC-017-FR-002** (MUST) Tras un fallo evaluable o un rechazo de QA pedir como mínimo Alto en DEV o FIX. Tras dos fallos o dos rechazos pedir Muy alto. Mantener contadores independientes por tarea, consumir la subida doble en el siguiente intento evaluable sin guía y reiniciar al aprobar.
- **SPEC-017-FR-003** (MUST) Solicitar Alto en QA ordinaria y Muy alto en QA de peso desde 5 y en toda auditoría final de SDD o vigilancia.
- **SPEC-017-FR-004** (MUST) Sin Bajo confirmado o tras rechazo explícito del parámetro delegar en el motor para trabajo adaptativo. En otro caso elegir el mayor nivel admitido de la escala que no supere el objetivo. Mantener manual, documentación y nube. Mantener el relevo único, con 8192 tokens en Bajo y 16384 en Alto y Muy alto.
- **SPEC-017-FR-005** (MUST) El panel en español e inglés describe la política y los niveles disponibles y muestra nivel y motivo de cada intento local en sesión e historial cuando haya evento de decisión.
- **SPEC-017-FR-006** (MUST) Persistir por proyecto y nivel solicitado de trabajo adaptativo local los intentos cerrados, tiempo activo, tokens generados con cobertura, rechazos de QA y peso aprobado en QA. Exponerlos en la API y mostrar en el detalle los totales y el peso aprobado por hora activa de ese nivel.
- **SPEC-017-FR-007** (MUST) Mantener las tres políticas históricas del ensayo de QA independientes del nuevo comportamiento, con la referencia de 2.6.0 y sus dos alternativas.

## Requisitos no funcionales

- **SPEC-017-NFR-001** (MUST) Conservar aislamiento, turno único, verificación, persistencia atómica y compatibilidad con configuraciones y proyectos previos. Sin dependencias nuevas en el producto ni datos de sesión en los agregados.

## Invariantes

Una decisión se fija al reservar el intento. Ningún ajuste cambia el esfuerzo de una sesión activa. Los datos no prueban causalidad ni confirman el nivel interno del motor.

## Casos límite

Con Bajo y Muy alto sin Alto, un objetivo Alto usa Bajo y uno Muy alto usa Muy alto. Se mantienen los fallos durante una pausa o un reintento técnico. Los proyectos sin datos carecen de serie histórica.

## Escenarios de error

Una negativa explícita al parámetro activa la delegación existente. Los datos agregados inválidos se omiten sin afectar al trabajo ni a las métricas anteriores.

## Criterios de aceptación

- **SPEC-017-AC-001** (SPEC-017-FR-001, SPEC-017-FR-002, SPEC-017-FR-003) Given pesos 1 a 5 y 8, trabajo visual, QA y auditorías, When se reserva cada fase y se simulan fallos y rechazos, Then se verifica la tabla, la subida progresiva, el relevo en Bajo, la conservación al reiniciar y el reinicio por tarea.
- **SPEC-017-AC-002** (SPEC-017-FR-004, SPEC-017-NFR-001) Given perfiles parciales, manual, documentación y rechazo del servidor, When se decide y se inspeccionan peticiones sintéticas, Then solo se envían niveles compatibles en Adaptativo, se conservan las preferencias y se comprueba el límite en Muy alto sin cortar QA.
- **SPEC-017-AC-003** (SPEC-017-FR-005) Given el panel en ambos idiomas, When se elige Adaptativo y se consulta un intento, Then la ayuda refleja la escala del perfil y se ven motivo y nivel sin desbordamientos ni errores inesperados en escritorio y móvil.
- **SPEC-017-AC-004** (SPEC-017-FR-006, SPEC-017-NFR-001) Given intentos de varios niveles y fases, When se cierran y se reinicia, Then los agregados coinciden con los intentos cerrados una sola vez, omiten trabajo manual y documentación, distinguen cobertura parcial y cero, y se muestran en ambos idiomas y anchos incluso sin datos o con tiempo cero.
- **SPEC-017-AC-005** (SPEC-017-FR-007) Given el banco histórico, When se aplican sus políticas a QA simple, compleja y auditoría con los tres niveles, Then se conservan las decisiones de 2.6.0 y la política nueva vuelve al salir del ensayo.

## Compatibilidad

Los datos nuevos son opcionales. Se conserva la selección del usuario y la forma de configurar el motor. La nueva política se aplica al siguiente intento de quienes ya eligieron Adaptativo.

## Aclaraciones

2026-12-21. El responsable autorizó la política propuesta y la medición por nivel. Esta decisión de producto no se basa en una superioridad medida. No se requiere autorización adicional para desarrollar y probar con datos sintéticos. Se mantiene la configuración manual y no se reinicia el servicio como parte de la implementación.

2026-12-21. El responsable decidió integrar en `main` esta rama junto con los commits de [SPEC-016](../016-segunda-ronda-ensayo-qa/spec.md) que contiene, en lugar de separarlos (R1-04 de la auditoría final). SPEC-016 entra en `BLOCKED`, con versión pendiente y sin asignación en 2.7.0: sus tareas verificadas solo cambian las herramientas de prueba del ensayo de QA, no el producto. Su piloto real y su auditoría final siguen pendientes. La integración se hace por avance rápido o commit de merge, después de la aprobación de la auditoría final de SPEC-017. Cada push requiere una autorización aparte.

## Suposiciones

Se toma el primer fallo como peldaño intermedio y se conserva el umbral de protección de Alto también en Muy alto. Los rechazos no se suman a los fallos de entrega.

## Criterios de éxito

Matriz de decisiones y agregados reproducibles, navegador y suite completa aprobados, sin acceso a proyectos reales.
