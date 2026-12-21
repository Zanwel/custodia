# SPEC-018 · Ensayo real del razonamiento adaptativo de tres niveles

- Identificador: SPEC-018
- Estado: IN_FINAL_REVIEW
- Tipo: Funcionalidad
- Creada: 2026-12-21
- Dependencias: SPEC-012, SPEC-013, SPEC-017
- Relacionadas: SPEC-001, SPEC-010, SPEC-016
- Incremento: MINOR
- Versión: 2.9.0

## Contexto

[SPEC-017](../017-adaptativo-tres-niveles/spec.md) adoptó en 2.7.0 la escala Bajo, Alto y Muy alto por intento como decisión de producto, sin una superioridad medida. También añadió el coste por nivel solicitado en `stats.adaptive_effort`. El [protocolo de rendimiento de SPEC-001](../001-razonamiento-adaptativo/spec/testing.md#ensayo-de-rendimiento) define cómo comparar políticas con copias independientes, pero nunca se ejecutó con inferencia real. El [registro de validación](../../docs/development/validation.md#razonamiento-adaptativo) lo indica como rendimiento pendiente de medición.

El banco de [SPEC-010](../010-ensayo-real-revision/spec.md) y [SPEC-016](../016-segunda-ronda-ensayo-qa/spec.md) compara solo el esfuerzo de la revisión de QA. No mide planes completos de desarrollo, corrección y QA con la política de tres niveles.

## Problema

No hay evidencia de que Adaptativo reduzca el tiempo o los tokens por unidad aprobada frente a un nivel fijo, ni de que conserve la calidad. Los agregados del panel son observacionales: mezclan proyectos, tareas y ajustes, y no tienen contrafactual. El responsable usa hoy Muy alto fijo y no puede decidir con datos si le conviene Adaptativo.

## Motivación

La política de 2.7.0 puede aumentar el coste en tareas complejas. Medirla ahora permite confirmarla, ajustarla o retirarla antes de que se consolide, y aprovechar la medición por nivel ya disponible.

## Objetivos

- O1. Un ejecutor reproducible que aplique los mismos planes en copias independientes con cada variante de razonamiento y el motor local real.
- O2. Agregados por variante y escenario de tiempo, tokens, calidad e intervención, con su cobertura.
- O3. Una regla de decisión fijada antes de medir, que produzca una recomendación o un cierre sin veredicto con su causa.
- O4. Una ejecución completa autorizada y su resultado en el registro de validación.

## Alcance

- Ejecutor del ensayo en `tests/`, con modo simulado para la suite y modo real con el motor autorizado.
- Planes sintéticos con pruebas de referencia ocultas a los agentes.
- Estado reanudable, agregados y regla de decisión.
- Documentación del ensayo y del resultado.

## Fuera de alcance

- Cambiar la política de producción, el modo predeterminado o la escala de SPEC-017. Una recomendación se aplicaría en otra especificación.
- El esfuerzo de la revisión de QA aislada, que estudia SPEC-016.
- Agentes de nube, acceso a Internet y proyectos gestionados reales.
- El trabajo visual, que exige pantalla virtual y un modelo con visión. La regla de SPEC-017 para tareas visuales queda sin medir.
- Predeterminado del motor como variante: su comportamiento depende del servidor y no se puede reproducir.
- Cambios en la CLI, la API, la configuración o el estado de Custodia.

## Comportamiento existente relevante

`core/reasoning.py` decide el nivel por intento al reservarlo, y `core/office.py` acumula `stats.evaluation` y `stats.adaptive_effort` al cerrar cada intento. `tests/live_review.py` ya ejecuta planes con el `Office` real, comprueba las condiciones de la entrada local de [SPEC-012](../012-disponibilidad-motor/spec.md) y reanuda un ensayo interrumpido. Esas garantías deben reutilizarse, no duplicarse.

## Historias de usuario

- HU1. Como responsable, quiero saber si Adaptativo cuesta menos que un nivel fijo sin perder calidad, para elegir la configuración de mi motor con datos.

## Requisitos funcionales

- **SPEC-018-FR-001** (MUST) Ejecutar cada plan del ensayo en copias independientes del mismo commit con cada variante, con el mismo modelo, servidor, contexto, límite de salida, red desactivada y presupuesto de tiempo. Alternar el orden de las variantes y repetir cada escenario al menos tres veces.
- **SPEC-018-FR-002** (MUST) Incluir escenarios separados que ejerciten tareas sencillas, tareas de peso alto, defectos que requieren varios intentos y una auditoría final, cada uno con pruebas de referencia que los agentes no ven.
- **SPEC-018-FR-003** (MUST) Registrar por variante y escenario el tiempo activo y los tokens generados por unidad aprobada con su cobertura, el peso aprobado dentro del plazo, los rechazos, los bloqueos, los relevos, el resultado de las pruebas de referencia y el coste por nivel solicitado: en Adaptativo, el desglose de `stats.adaptive_effort`; en las variantes fijas, todo el coste corresponde a su único nivel. Resumir con mediana y dispersión y conservar los casos sin completar.
- **SPEC-018-FR-004** (MUST) Aplicar la regla fijada antes de medir: recomendar Adaptativo frente a una variante fija solo si reduce el tiempo activo por unidad aprobada de forma consistente entre repeticiones, sin reducir el peso aprobado en plazo ni introducir regresiones en las pruebas de referencia. Los tokens por unidad se informan como contexto. Si las mediciones son insuficientes o no válidas, cerrar sin veredicto e indicar la causa. Una diferencia que no se repite en la mayoría de las repeticiones no es una ventaja.
- **SPEC-018-FR-005** (MUST) Comprobar las condiciones de la entrada local antes de reservar el motor y guardar el avance para reanudar sin repetir las ejecuciones completas.
- **SPEC-018-FR-006** (MUST) Publicar solo agregados en el registro de validación, sin sesiones, recibos, código generado ni rutas.
- **SPEC-018-FR-007** (SHOULD) Ofrecer un modo simulado con un motor falso que recorra el ensayo completo dentro de la suite.

## Requisitos no funcionales

- **SPEC-018-NFR-001** (MUST) Sin cambios en el producto ni dependencias nuevas. Los comandos de los planes se ejecutan en Bubblewrap con datos, raíz y `HOME` temporales, sin tocar `.local/` ni proyectos gestionados.
- **SPEC-018-NFR-002** (MUST) El modo real solo se ejecuta con la autorización expresa del responsable registrada en las aclaraciones.

## Invariantes

- La variante de cada intento se fija al reservarlo, como en producción.
- Una ejecución interrumpida no se mezcla con una completa.

## Casos límite

- Una variante no aprueba ningún peso en el plazo: se informa su consumo y el escenario sin completar, sin coste cero.
- El perfil del motor no admite un nivel de la escala: el ensayo se niega antes de reservar. Si aun así una decisión registra una degradación (`fallback`, `limited` o `unknown`), el ensayo se cierra sin veredicto.
- El plan `Exigente` no provoca ninguna subida de nivel en Adaptativo: se informa como límite del escenario, sin vetar ni invalidar el resto.

## Escenarios de error

- El motor se ocupa o se desconecta durante el ensayo: se detiene, se guarda el avance y se reanuda después sin contar la ejecución parcial.
- Las pruebas de referencia fallan con la entrega de referencia: el ensayo se cierra antes de medir.

## Criterios de aceptación

- **SPEC-018-AC-001** (SPEC-018-FR-001, SPEC-018-FR-002, SPEC-018-FR-007) Given el modo simulado, When se ejecuta el ensayo completo, Then cada variante recorre los mismos planes en copias independientes, en orden alterno y con tres repeticiones por escenario.
- **SPEC-018-AC-002** (SPEC-018-FR-003, SPEC-018-FR-004) Given resultados sintéticos de ventaja consistente, empate, ventaja en la mediana sin mayoría de repeticiones emparejadas, tiempo menor con tokens mayores, regresión, Adaptativo sin peso correcto en dos de tres ejecuciones terminadas, ejecuciones terminadas insuficientes y nivel degradado, When se aplica la regla, Then se obtienen respectivamente ventaja, sin ventaja, sin ventaja, ventaja, veto, veto, sin veredicto y sin veredicto, con su causa.
- **SPEC-018-AC-003** (SPEC-018-FR-005, SPEC-018-NFR-001) Given un motor ocupado o un entorno no temporal, When se pide el modo real, Then el ensayo se niega antes de reservar el motor. Given una interrupción, When se reanuda, Then no se repiten las ejecuciones completas.
- **SPEC-018-AC-004** (SPEC-018-FR-006, SPEC-018-NFR-002) Given la autorización registrada, When termina la ejecución real, Then el registro de validación contiene solo agregados, la recomendación o el cierre y sus límites.
- **SPEC-018-AC-005** (SPEC-018-FR-006) Given resultados simulados con rutas, identificadores de sesión, recibos y código en los datos de cada plan, When se genera el informe de agregados, Then no contiene ninguno de ellos.

## Compatibilidad

Sin cambios en la CLI, la API, la configuración, los archivos de estado ni `custodia-sdd/1`. Es una herramienta de pruebas.

## Aclaraciones

2026-12-21. El responsable pidió redactar esta especificación. La ejecución real requiere su autorización expresa, todavía pendiente, para usar el motor local durante varias horas.

2026-12-21. El responsable delegó en el coordinador las decisiones abiertas. Las variantes son Bajo fijo, Muy alto fijo, que es su configuración actual, y Adaptativo con la política de 2.7.0. Se excluye Predeterminado del motor, que no es reproducible, para no alargar el ensayo. La autorización para usar el motor sigue pendiente: la tarea de ejecución real queda bloqueada hasta que el responsable la conceda de forma expresa.

2026-12-21. El responsable autorizó expresamente los ensayos reales pendientes con el motor local, que dejó encendido, y delegó en el coordinador las decisiones mientras está fuera. Se ejecuta T003 con `--local --run`, datos temporales, un solo carril y sin Internet, con el servicio del responsable en pausa.

## Suposiciones

- Los planes del banco de SPEC-010, con pesos 3, 5 y 2, sirven de base, y un plan nuevo de criterios exigentes provoca defectos repetidos. El plan lo concreta.
- Tres repeticiones bastan para detectar diferencias grandes. La regla exige que la ventaja se repita en la mayoría de las repeticiones emparejadas, de modo que la dispersión lleva a sin ventaja en lugar de a una recomendación por ruido. No se aumentan las repeticiones sin autorización.

## Criterios de éxito

- Una recomendación o un cierre sin veredicto reproducible, con agregados publicados y sin datos privados.
