# SPEC-009 · Capturas temporales y crecimiento de Git

- Identificador: SPEC-009
- Estado: VERIFIED
- Tipo: Funcionalidad
- Creada: 2026-12-17
- Dependencias: SPEC-006
- Relacionadas: SPEC-008
- Incremento: MINOR
- Versión: 2.3.0

## Contexto

La [investigación de SPEC-006](../006-estabilidad-qa/research.md#recursos) atribuyó entre 217 y 282 MiB por checkpoint a unas 130 imágenes regeneradas en un proyecto. La [observación posterior](../../docs/development/validation.md#observación-en-uso-real-2026-12-15) aún registra unos 300 MiB. Son precedentes agregados. El origen de cada imagen en otros casos debe comprobarse.

## Problema

Una captura desechable escrita en el árbol puede entrar en Git. Un archivo ya seguido seguirá versionándose aunque se añada después una regla de exclusión. Las copias ligeras reducen el coste temporal y dejan intacto el historial acumulado.

## Motivación

Separar la evidencia efímera de los recursos que el producto necesita y localizar cuándo se incorporan imágenes al historial.

## Objetivos

Proporcionar un destino temporal común y diagnosticar las altas y modificaciones de imágenes que llegan a un checkpoint de desarrollo o corrección.

## Alcance

Instrucciones a agentes, variable en el entorno aislado, diagnóstico de nuevos commits de DEV/FIX ordinarios y guía para proyectos existentes.

## Fuera de alcance

Modificar aplicaciones, borrar capturas, excluir extensiones globalmente, desversionar archivos, modificar .gitignore, reescribir historial, compactar Git o ampliar permisos. Quedan fuera del diagnóstico inicializaciones, relevos REFOCUS, documentación y supervisor.

## Comportamiento existente relevante

`checkpoint` en core/office.py prepara con git add -A y verifica el índice. QA y gate trabajan en copias desechables. `isolated` en core/sandbox.py ya monta /tmp privado y `brief` pide usarlo en QA visual con visión.

## Historias de usuario

Como operador quiero saber si el último commit añadió imágenes o actualizó archivos ya seguidos y cómo evitar que las pruebas vuelvan a generarlos dentro del árbol.

## Requisitos funcionales

- **SPEC-009-FR-001** (MUST) Exponer CUSTODIA_SCREENSHOTS_DIR en cada invocación aislada como directorio efímero fuera de /work.

- **SPEC-009-FR-002** (MUST) Indicar a los agentes dónde guardar capturas de diagnóstico y cómo respetar las referencias versionadas.

- **SPEC-009-FR-003** (MUST) Medir las rutas de imágenes añadidas y modificadas y el tamaño lógico de sus blobs de destino en cada checkpoint ordinario nuevo de DEV o FIX.

- **SPEC-009-FR-004** (MUST) Emitir un diagnóstico agregado local cuando se versionan imágenes, diferenciándolo del aumento físico del almacén.

- **SPEC-009-FR-005** (MUST) Documentar la comprobación del origen y la adopción voluntaria del destino para proyectos nuevos y existentes.

## Requisitos no funcionales

- **SPEC-009-NFR-001** (MUST) Acotar el diagnóstico y preservar el resultado de Git, aislamiento y privacidad incluso si falla.

## Invariantes

Conservar todas las entradas legítimas del checkpoint y los controles de archivos privados. Nunca inferir que una imagen es desechable por su nombre, extensión o tamaño.

## Casos límite

Una referencia visual de prueba y un icono de producto son entregables válidos. Una misma imagen en dos rutas cuenta dos rutas y un solo objeto en la suma de tamaños.

## Escenarios de error

Si la medición no está disponible, informar del límite sin cambiar el resultado del checkpoint ni los avisos de crecimiento de SPEC-006.

## Criterios de aceptación

- **SPEC-009-AC-001** (SPEC-009-FR-001) Given un agente y una comprobación independiente, When ambos escriben una captura con el mismo nombre en ese destino, Then cada uno puede leer la suya desde shell y ninguno ve la del otro ni deja la captura en el repositorio.

- **SPEC-009-AC-002** (SPEC-009-FR-002) Given encargos DEV, FIX, vigilancia, QA ordinaria y auditoría con y sin visión, When se preparan las instrucciones, Then se reserva la variable para diagnósticos y se preservan recursos y referencias exigidos por el criterio. Given QA visual en Bubblewrap con OpenCode, pantalla y visión y un modelo simulado, When se lee la copia auxiliar exclusiva de QA, Then el modelo recibe la imagen esperada, el original y su índice quedan intactos, la copia de comprobación no hereda la imagen y no cambian los permisos.

- **SPEC-009-AC-003** (SPEC-009-FR-003) Given un commit con un PNG nuevo y un JPG actualizado de contenido idéntico entre sí de 1024 bytes, una imagen borrada y un cambio de código, When se calcula el resumen, Then se cuentan una alta, una actualización y 1024 bytes, excluyendo borrado y código.

- **SPEC-009-AC-004** (SPEC-009-FR-004) Given dos commits sucesivos que actualizan imágenes y un turno sin commit, When se consulta el historial, Then hay un resumen por commit con imágenes, ninguno por el turno vacío y se mantienen los avisos físicos con sus umbrales y frecuencia propios.

- **SPEC-009-AC-005** (SPEC-009-FR-005) Given el ejemplo sintético con captura temporal, imagen nueva y referencia seguida regenerada, When se sigue la guía, Then se distingue cada caso en Git y se explica por qué cambiar solo las exclusiones no frena la actualización de la referencia ni reduce el historial.

- **SPEC-009-AC-006** (SPEC-009-NFR-001) Given un árbol con nombres adversos, enlaces, exceso de datos o fallo de consulta en pruebas separadas, When se completa el turno, Then el commit y veredicto coinciden con el control, no se leen destinos de enlaces ni se exponen nombres y se indica medición incompleta al superar límites o fallar.

## Compatibilidad

Variable aditiva de entorno y texto de eventos git existentes. Sin cambios de API estructural, CLI, configuración, archivos de estado ni custodia-sdd/1.

## Aclaraciones

2026-12-17. La recepción visual requiere una copia auxiliar exclusiva de la revisión desechable por la restricción de lectura externa de OpenCode. La escritura temporal de diagnóstico se mantiene fuera de /work.

2026-12-17. El alcance es genérico. El proyecto decide si adopta el destino y qué imágenes debe versionar. Cualquier migración de un proyecto real necesita una intervención aparte de su responsable. No se precisa autorización adicional según X.2. Se conservan permisos y turno único y se excluyen operaciones destructivas y publicaciones.

## Suposiciones

Las pruebas que admitan un directorio de salida pueden usar la variable. Se comprobarán también pruebas que la ignoran para hacer visible el riesgo residual.

## Criterios de éxito

En tres ejecuciones sintéticas que respetan el destino, cero blobs de capturas añadidos. En el control que escribe en el árbol, diagnóstico verificable contra el commit sin perder imágenes legítimas.
