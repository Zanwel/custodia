# SPEC-015 · Detección de versiones omitidas y referencias legadas ausentes

- Identificador: SPEC-015
- Estado: IN_SPEC_REVIEW
- Tipo: Corrección
- Creada: 2026-12-18
- Dependencias: SPEC-011
- Relacionadas: SPEC-001, SPEC-002, SPEC-003
- Incremento: PATCH
- Versión: pendiente

## Contexto

[SPEC-011](../011-versionado/spec.md) vinculó la versión del producto con el [registro de cambios](../../CHANGELOG.md) y asignó versiones retroactivas. Las tres especificaciones legadas carecen de cabecera `Versión`.

## Problema

En `397baf2` se probaron por separado dos cambios en memoria sobre el registro. [check_versions](../../tests/test_docs.py) devolvió una lista vacía en ambos casos.

- Insertar antes de 2.5.1 un encabezado `## 2.6.0 · 2026-12-18` precedido por dos espacios. El encabezado se ve en Markdown, pero `parse_changelog` solo reconoce secciones desde la primera columna.
- Quitar SPEC-003 de la línea que comparte con SPEC-002 en 2.2.0 dejando el resto intacto. `check_release_specs` verifica la correspondencia inversa solo para especificaciones con cabecera numérica.

## Motivación

Impedir que una versión visible pase inadvertida o se pierda la trazabilidad de una entrega histórica al editar el registro.

## Objetivos

- O1. Detectar encabezados de versión visibles que incumplan el formato del flujo.
- O2. Comprobar la asignación histórica completa de las especificaciones legadas.

## Alcance

Validación documental de versiones y casos sintéticos en `tests/test_docs.py`. Documentar la cobertura y sus límites.

## Fuera de alcance

Cambiar la numeración, generar versiones, reformatear entregas pasadas, modificar revisiones o adoptar un intérprete Markdown general.

## Comportamiento existente relevante

El [flujo](../workflow.md#asignación-y-registro) exige el formato canónico y reconoce las referencias únicamente por su línea estructurada. El validador ya comprueba fechas, saltos SemVer, orden, cabeceras, configuración y constante.

## Historias de usuario

- HU1. Como integrador, quiero que la validación identifique la sección o la referencia perdida antes de publicar una versión incorrecta.

## Requisitos funcionales

- **SPEC-015-FR-001** (MUST) Detectar los encabezados de segundo nivel visibles con uno, dos o tres espacios iniciales o con tabulación en lugar del espacio tras `##`. Rechazar el formato no canónico con el nombre del archivo y el encabezado afectado, también antes de la primera sección y después de la base.
- **SPEC-015-FR-002** (MUST) Exigir exactamente una asignación de SPEC-001 a 2.1.0 y de SPEC-002 y SPEC-003 a 2.2.0 según la migración de SPEC-011. Detectar ausencia, duplicación y desplazamiento aunque subsista una referencia válida en la sección original. Identificar la especificación, la versión esperada y la encontrada o su ausencia.
- **SPEC-015-FR-003** (MUST) Distinguir metadatos de menciones narrativas, enlaces, ejemplos en bloques de código y comentarios ocultos. Conservar la base 2.0.0 sin metadatos y las reglas de las especificaciones con cabecera, incluidas las versiones pendientes.

## Requisitos no funcionales

- **SPEC-015-NFR-001** (MUST) Verificar los casos sin dependencias externas, sin ejecutar el módulo inspeccionado y sin modificar el registro, la constante ni las especificaciones históricas. Las regresiones usarán archivos sintéticos o lecturas sustituidas en memoria.

## Invariantes

El producto mantiene una sola fuente de versión. Las citas de texto libre no sustituyen las asignaciones. Los registros sintéticos que no contienen el conjunto histórico del proyecto podrán probar el analizador de secciones por separado.

## Casos límite

Una sección con dos identificadores sigue teniendo formato válido al perder uno. Una sección intermedia omitida puede dejar saltos aparentemente válidos. Un ejemplo dentro de una cerca de código puede reproducir un encabezado completo.

## Escenarios de error

Si se pierde una referencia y se añade otra sección mal formada, informar de ambos errores siempre que las secciones necesarias sigan siendo identificables. No reescribir los archivos durante la comprobación.

## Criterios de aceptación

- **SPEC-015-AC-001** (SPEC-015-FR-001) Given el registro de 2.5.1 con la sección 2.6.0 sangrada descrita arriba, When se valida, Then falla con el diagnóstico `encabezado de versión no canónico` que nombra `CHANGELOG.md` y 2.6.0, con el resto de la sección en primera columna. Si también se sangra el cuerpo, el diagnóstico sigue presente. Repetir con una y tres posiciones, tabulación tras `##` y una sección intermedia o posterior a la base.
- **SPEC-015-AC-002** (SPEC-015-FR-002) Given la línea de 2.2.0 con solo SPEC-002 y una mención narrativa de SPEC-003, When se valida, Then falla por ausencia de SPEC-003 en 2.2.0. Repetir retirando cada una de las otras dos referencias históricas.
- **SPEC-015-AC-003** (SPEC-015-FR-002, SPEC-015-FR-003) Given SPEC-003 desplazada a 2.1.0 o duplicada en ambas versiones, When se valida, Then se identifican SPEC-003 y las dos versiones. El registro íntegro con las tres asignaciones originales pasa.
- **SPEC-015-AC-004** (SPEC-015-FR-003, SPEC-015-NFR-001) Given un registro válido con ejemplos sangrados en cercas de código y comentarios, base sin metadatos y una especificación en borrador sin versión asignada, When se ejecuta la suite documental, Then no hay falsos positivos ni cambios en los archivos inspeccionados.

## Compatibilidad

Se mantiene el formato vigente. La comprobación será más estricta al aplicar las reglas existentes. Sin cambios en CLI, API, estado, configuración ni contratos de proyectos gestionados.

## Aclaraciones

2026-12-18. La corrección se limita a la asignación histórica explícita de SPEC-011 y a los encabezados descritos. Los ejemplos se ensayaron en memoria. No requiere acceso al motor ni autorizaciones adicionales para redactar el borrador.

2026-12-18. Decisiones de diseño. Un encabezado visible es una línea de `document_text` con uno a tres espacios antes de `##` y separación y texto después, o con tabulación entre `##` y el texto. Una tabulación inicial equivale a un bloque de código sangrado y no se considera encabezado, ni `##x` sin separación. La tabla histórica se exige siempre y es una constante que las pruebas sintéticas sustituyen, de modo que borrar una carpeta legada no desactiva la comprobación. No se requieren autorizaciones adicionales: es validación documental dentro de `tests/`.

## Suposiciones

- Los tres identificadores históricos son estables según el [índice](../index.md). Confirmar la correspondencia contra SPEC-011-FR-016 al preparar las regresiones.

## Criterios de éxito

Ambas mutaciones originales hacen fallar la suite documental con diagnósticos concretos y el repositorio íntegro sigue pasando.
