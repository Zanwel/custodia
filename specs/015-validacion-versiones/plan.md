# Plan · SPEC-015

## Resumen técnico

Endurecer en `tests/test_docs.py` la lectura del registro de cambios: detectar encabezados `##` no canónicos y exigir la asignación histórica exacta de SPEC-001, SPEC-002 y SPEC-003.

## Contexto arquitectónico

[parse_changelog](../../tests/test_docs.py) divide el registro por `## ` en primera columna y [check_release_specs](../../tests/test_docs.py) compara cada sección con las cabeceras. Las especificaciones legadas no tienen cabecera y escapan a la comprobación inversa.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | T001 solo tras revisión aprobada |
| II. Simplicidad | Dos comprobaciones en la biblioteca estándar, sin analizador Markdown |
| III. Seguridad | Solo lectura de archivos versionados, sin ejecutar el módulo inspeccionado |
| IV. Aislamiento | Sin cambios en proyectos gestionados ni en Bubblewrap |
| V. Resiliencia | Los diagnósticos se acumulan sin abortar ni reescribir archivos |
| VI. Verificación | Revisión independiente de diseño, tarea y cierre |
| VII. Compatibilidad | Mismo formato del registro, validación más estricta |
| VIII. Calidad | Regresiones sintéticas y suite completa |
| IX. Trazabilidad | Una tarea cubre los cuatro criterios |
| X. Autonomía | Sin motor ni acciones externas |
| XI. Git | Commits locales revisados y sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/test_docs.py` | Detección de encabezados no canónicos, tabla histórica y regresiones |
| `docs/development/testing.md` | Cobertura y límites de la validación de versiones |

## Diseño propuesto

1. En `parse_changelog`, recorrer las líneas de `document_text(text)` y rechazar con `CHANGELOG.md: encabezado de versión no canónico {línea!r}` las que cumplan `^ {1,3}##[ \t]+\S` o `^##\t[ \t]*\S`. `[ \t]` impide cruzar saltos de línea y se exige separación, por lo que `  ##x` no cuenta como encabezado. El diagnóstico incluye el texto de la línea y, por tanto, la versión. Esto cubre líneas antes de la primera sección y tras la base.
2. Definir `HISTORY = {"SPEC-001": "2.1.0", "SPEC-002": "2.2.0", "SPEC-003": "2.2.0"}`. En `check_release_specs`, para cada identificador de la tabla, de forma independiente y sin depender de que exista su carpeta, contar las secciones que lo citan en su línea estructurada. Exigir exactamente una, en la versión esperada. Informar de ausencia, duplicación y desplazamiento con la especificación, la versión esperada y la encontrada. Borrar una carpeta no desactiva la comprobación.
3. Las menciones narrativas, enlaces, cercas y comentarios quedan fuera porque `refs` procede solo de la línea estructurada ya filtrada por `document_text`.
4. Regresiones: la tabla es una constante del módulo. Las pruebas de `Detection` existentes la sustituyen por una tabla vacía con `unittest.mock.patch.object` en `setUp`, porque su fixture sintética cita SPEC-002 en 2.1.0. Las pruebas nuevas usan una fixture derivada aparte, con un registro que contiene las asignaciones históricas reales, y mutan sus cadenas. Esa fixture lleva `VERSION` y Configuración en 2.2.0, las carpetas 001, 002 y 003 sin cabecera numerada (SPEC-001 sin cabecera `Versión` o con 2.1.0) y secciones 2.2.0 y 2.1.0 con las referencias reales. Una prueba del repositorio íntegro comprueba que la tabla real pasa. Los casos negativos (`  ##x`, cuatro espacios, tabulación inicial, `###` y ejemplos en cercas o comentarios) se cubren en las regresiones de T001 y en AC-004.
5. Documentar en una sección nueva «Validación de versiones» de `docs/development/testing.md` qué cubre la comprobación y sus límites.

## Flujo de datos

Texto del registro → `document_text` → encabezados y líneas estructuradas → lista de problemas. Sin escritura.

## Interfaces y contratos

Sin cambios de CLI, API ni formato. Las funciones conservan sus firmas.

## Archivos relevantes

[workflow.md](../workflow.md#asignación-y-registro) define el formato. [SPEC-011](../011-versionado/spec.md) fija la asignación retroactiva.

## Dependencias

SPEC-011 verificada. Sin paquetes adicionales.

## Alternativas consideradas

Un analizador Markdown completo contradice la sencillez. Exigir la tabla sin poder sustituirla rompería las fixtures sintéticas existentes. Condicionarla a la presencia de las carpetas la desactivaría en silencio al borrarlas.

## Estrategia de implementación

Una tarea integrada: código, regresiones y documentación comparten la decisión. En convergencia aplicar PATCH según el flujo.

## Estrategia de pruebas

Mutaciones de cadenas sobre la fixture, con aserciones sobre el diagnóstico. Una prueba de integridad con el repositorio real y comprobación de que no cambian los archivos. `./custodia test` completo.

## Seguridad

Lectura de archivos versionados. Sin ejecución del código inspeccionado.

## Privacidad

Datos sintéticos en las regresiones.

## Rendimiento

Un recorrido lineal adicional del registro.

## Concurrencia

No aplica: validación síncrona sin estado.

## Persistencia

No aplica: no se escribe ningún archivo.

## Recuperación

No aplica: cada ejecución parte del estado versionado.

## Compatibilidad

Formato vigente. Un registro que ya cumplía el flujo sigue pasando.

## Migraciones

No hay estado que migrar.

## Rollback

Revertir con un commit posterior.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Falsos positivos con ejemplos en cercas o comentarios | Filtrar con `document_text` y probarlos en AC-004 |
| Rechazar registros sintéticos legítimos | Constante sustituible en las pruebas existentes y fixture derivada para las nuevas |
| Un identificador legado citado en dos secciones | Contar ocurrencias y no solo comparar la última |
