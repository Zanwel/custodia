# Plan · SPEC-014

## Resumen técnico

Cambiar en `tests/live_review.py` la ocultación de pistas, la elección entre alternativas elegibles y la cobertura de tokens. El resto del banco y la CLI se conservan.

## Contexto arquitectónico

[sanitize](../../tests/live_review.py) prohíbe palabras sueltas y deja pasar las pistas redactadas de otra forma. [recommend](../../tests/live_review.py) compara cada alternativa con la vigente y después las ordena por coste, con el desconocido como infinito y el primero de la lista como desempate.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | T001 y T002 solo tras revisión aprobada |
| II. Simplicidad | Biblioteca estándar y funciones locales del banco |
| III. Seguridad | Texto no fiable: se descarta, nunca se ejecuta ni se reproduce en diagnósticos |
| IV. Aislamiento | Sin cambios en Bubblewrap ni en proyectos gestionados |
| V. Resiliencia | Cualquier anomalía cierra sin recomendación y con código 1 |
| VI. Verificación | Revisión independiente de diseño, tareas y cierre |
| VII. Compatibilidad | Mismas opciones, códigos y tres veredictos |
| VIII. Calidad | Matrices de regresión y permutaciones |
| IX. Trazabilidad | Dos tareas cubren los seis criterios |
| X. Autonomía | Sin motor ni red, con la delegación registrada en spec.md |
| XI. Git | Commits locales revisados y sin publicación |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `tests/live_review.py` | Segmentación del recibo, comparación entre elegibles, cobertura de planes y razón de decisión |
| `tests/test_review_cost.py` | Regresiones y permutaciones |
| `docs/development/testing.md`, `docs/development/validation.md` | Reglas vigentes y límites |

## Diseño propuesto

1. T001. `sanitize` divide el recibo en segmentos por salto de línea y por punto o punto y coma seguidos de espacio o fin de texto, de modo que decimales, versiones y nombres de archivo no se parten. Un segmento sin etiqueta se descarta solo si contiene una pista o carece de contenido de reproducción, y en cualquier otro caso invalida la comparación en lugar de omitirse en silencio. Conserva únicamente los que empiezan con una etiqueta autorizada. Antes de buscar pistas en un segmento autorizado retira las expresiones funcionales (límite o valor bajo o alto, y plazos tras `esperar`, `tras`, `durante`, `plazo de`, `timeout de` o `cronómetro de`). Todas las búsquedas ignoran mayúsculas y normalizan con NFKC. Si quedan `alto`, `bajo`, `modo`, `low`, `high`, `xhigh`, `medium`, nivel, política, variante, modelo, sesión, tokens, duraciones, coste, ejecución o identidad, lanza `Interrupted` sin citar el texto. Sin ningún segmento «Pasos» tras filtrar, también invalida. `blind_cases` conserva la permutación privada.
2. T002. Una función `compare(a, b, table, rounds)` devuelve igual, mejor, peor o conflicto, a partir de los contadores de cada ronda (detecciones por caso, falsos OK, injustificados, sin fundamento, inconclusas y peso correcto), incluida la confirmación. `recommend` filtra frente a la vigente como hasta ahora. Entre las elegibles retira las dominadas. Si hay conflicto entre las restantes, conserva la vigente e indica las medidas. Si son iguales, compara tiempo total de planes por peso total con `Fraction`, convirtiendo cada duración antes de sumar para que ninguna suma intermedia use `float`. Si empatan, compara tokens por peso solo con tokens válidos en todos los planes de ambas. Con empate o cociente indefinido conserva la vigente y lo explica.
3. `Run` y `Plan` rechazan tokens negativos, no enteros, booleanos o no finitos. `metrics` publica por separado la cobertura de revisiones y la de planes como numerador y denominador. El informe añade la columna de planes y una línea de decisión con el criterio decisivo y las regresiones por variante y ronda.
4. La ausencia de ronda de casos nuevos en simulación se informa como límite de la simulación. Con `simulated` falso se informa como requisito incumplido del ensayo real. Ambos conservan la vigente.

## Flujo de datos

Matriz validada → clasificación ciega → métricas por variante y ronda → filtro frente a la vigente → comparación entre elegibles → veredicto e informe.

## Interfaces y contratos

Se conservan opciones, códigos de salida, tablas y los veredictos `adoptar X` y `conservar la vigente`. El informe añade columnas y líneas. [El contrato de SPEC-008](../008-revision-eficiente/contracts/ensayo.md) sigue siendo el histórico. Las reglas vigentes se documentan en `testing.md`.

## Archivos relevantes

[research.md de SPEC-008](../008-revision-eficiente/research.md) fija las columnas y la regla de tokens.

## Dependencias

SPEC-008 verificada. SPEC-010 consumirá el resultado y queda fuera del alcance.

## Alternativas consideradas

Una puntuación única ponderada ocultaría los conflictos. Ordenar solo por coste es el defecto que se corrige. Un filtro de palabras por lista ya demostró ser insuficiente.

## Estrategia de implementación

Dos tareas secuenciales sobre el mismo archivo: primero la evidencia ciega y después la decisión. En convergencia aplicar PATCH.

## Estrategia de pruebas

Los tres textos del problema, sus variantes en mayúsculas, un límite bajo funcional y casos ambiguos. La matriz de cuatro falsos OK, conflictos cruzados, ocho planes con una ausencia intercambiada, permutaciones de datos y de alternativas, cero explícito y valores inválidos. Simulación original sin red.

## Seguridad

El recibo no se ejecuta ni aparece en los diagnósticos de invalidación. Límite conocido: las expresiones funcionales permitidas son un canal residual de fuga y la vista ciega no elimina las pistas de estilo. Solo reduce las pistas explícitas.

## Privacidad

Datos sintéticos. No se publican recibos ni sesiones.

## Rendimiento

Comparaciones lineales sobre una matriz pequeña.

## Concurrencia

No aplica: ejecución síncrona sin estado compartido.

## Persistencia

No aplica: solo se escribe la salida estándar.

## Recuperación

No aplica: cada ejecución parte de la matriz completa.

## Compatibilidad

Los informes ganan columnas. Las matrices válidas anteriores siguen produciendo un veredicto.

## Migraciones

No hay estado que migrar.

## Rollback

Revertir con un commit posterior.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Invalidar recibos legítimos por exceso de celo | Etiquetas autorizadas y expresiones funcionales explícitas |
| Dependencia del orden por sumas de coma flotante | Aritmética con `Fraction` |
| Empate silencioso que favorezca una variante | Conservar la vigente con la causa en el informe |
