# Plan · SPEC-009

## Resumen técnico

Proporcionar un destino temporal común y diagnosticar las altas y modificaciones de imágenes que llegan a un checkpoint de desarrollo o corrección.

## Contexto arquitectónico

`checkpoint` en core/office.py prepara con git add -A y verifica el índice. QA y gate trabajan en copias desechables. `isolated` en core/sandbox.py ya monta /tmp privado y `brief` pide usarlo en QA visual con visión.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. SDD | Implementar solo en el alcance aprobado tras READY y con dependencias verificadas |
| II. Simplicidad | Biblioteca estándar, módulos existentes y sin servicios nuevos |
| III. Seguridad | Directorio fijo privado sin rutas del usuario. Git con argumentos separados y entorno restringido. No seguir enlaces ni ejecutar código de proyecto en el anfitrión. |
| IV. Aislamiento | Bubblewrap y copias independientes. Datos sintéticos en desarrollo |
| V. Resiliencia | Un reinicio conserva el checkpoint. Si se corta antes del cierre puede faltar el evento. No repetir commits para recuperar métricas. Los resultados tardíos pasan por _finishing. |
| VI. Verificación | Cada tarea requiere QA independiente. Se mantienen los controles sobre la entrega gestionada |
| VII. Compatibilidad | Variable aditiva de entorno y texto de eventos git existentes. Sin cambios de API estructural, CLI, configuración, archivos de estado ni custodia-sdd/1. |
| VIII. Calidad | Suite completa y validaciones de cada tarea |
| IX. Trazabilidad | Cada criterio enlaza un requisito y una tarea con sus pruebas, commit e informe |
| X. Autonomía | Sin cambios en pausa inicial ni autorización de documentación |
| XI. Git | Commits locales revisados y permiso por envío remoto |

## Componentes afectados

- Proporcionar el destino efímero e instruir a los agentes en `core/sandbox.py`, `core/office.py`, `core/spec.py`, `tests/test_transport.py`, `tests/test_core.py`, `docs/architecture/sandbox-and-security.md`.
- Medir imágenes versionadas sin alterar el checkpoint en `core/common.py`, `core/office.py`, `tests/test_qa_copies.py`, `docs/architecture/orchestration.md`.
- Documentar y validar la adopción en repositorios existentes en `docs/architecture/orchestration.md`, `docs/development/testing.md`, `docs/development/validation.md`, `tests/test_qa_copies.py`.

## Diseño propuesto

### Prevención en origen

Añadir la constante de entorno al final de isolated, antes de emitir --setenv. Crear el directorio con --dir bajo el tmpfs de /tmp ya montado. No añadir enlaces, montajes ni permisos. Las instrucciones de brief y los recordatorios ordinarios de nudge orientan capturas de exploración y depuración al destino. No alterar receipt_prompt. Mantener la regla visual de observar las capturas cuando corresponda y las pruebas propias del proyecto. No redirigir automáticamente las salidas que forman parte de una prueba o un producto. La plantilla de documentación SDD de core/spec.py debe explicar la convención a autores de nuevas pruebas sin alterar el contrato.

### Inspección visual en la copia desechable

La herramienta read de OpenCode no puede leer /tmp. En la pauta visual de QA con pantalla y visión, incluida la auditoría, pedir generar la captura propia en el destino temporal y duplicar solo esa captura para leerla. Para ello crear con mktemp -d un directorio nuevo exclusivo directamente bajo /work en la copia de revisión, sin reutilizar rutas del producto. Escribir allí un archivo regular nuevo con los mismos bytes, sin enlaces ni sobrescritura, y abrirlo con read. No copiar carpetas ni archivos indicados por el proyecto. El archivo auxiliar desaparece al desechar review. No incluirlo en gate ni cambiar changed_review_files o el índice. En DEV, FIX y cualquier fase sobre el original se prohíbe esa copia auxiliar. El acceso desde shell al destino temporal sigue disponible en todas las fases. Si la inspección obligatoria falla, pedir al revisor comunicar la falta de evidencia, sin dar por verificada la parte visual. No cambiar el protocolo de recibos ni los permisos de external_directory.

### Atribución por commit

Después de checkpoint en la rama ordinaria de execute y fuera de la medición física actual, comparar el HEAD de partida validado con el SHA devuelto solo si cambió. Usar git diff-tree -r --raw --no-abbrev --no-renames --no-commit-id -z entre esos dos identificadores internos. No pasar nombres como argumentos. Procesar registros NUL como bytes. Seleccionar A, M y T con destino regular 100644 o 100755 y sufijo ASCII sin distinguir mayúsculas de la lista PNG, JPG, JPEG, GIF, WEBP, AVIF. Contar A como alta y M/T como actualización. Un traslado cuenta como alta y borrado. Ignorar enlaces, gitlinks y borrados. Sumar una vez por identificador de destino el tamaño sin comprimir de blob consultado con git cat-file --batch-check por entrada estándar. No atribuir el tamaño a nuevos objetos ni inferir autoría.

Reutilizar la construcción del comando y entorno restringido de core/common.py para una lectura acotada en streaming sin shell, sin salida de errores sin filtrar y sin descargas diferidas. Deshabilitar reemplazos y diff externo. Validar formato, tipo y longitud de SHA según el HEAD ya disponible (40 o 64 dígitos hexadecimales). Límites conjuntos de 5 s monotónicos, 2 MiB de salida y 4096 registros. Leer con plazo también cuando no lleguen datos. Para el lote alimentar desde archivo temporal privado con solo SHA validados para evitar bloqueo entre canales. Al superar límites cancelar y recoger solo el subproceso propio. Ante error de Git, E/S, plazo o formato devolver estado incompleto sin totales parciales.

### Comunicación

Pasar el resultado efímero por out a finish junto al evento de checkpoint, sin persistir lista de objetos ni datos por ruta. Un evento adicional git solo si hay imágenes o consulta incompleta. Conservar growth_warned, el recuento físico y su deduplicación. La guía incluye un ejemplo de prueba que usa el destino solo para diagnósticos, otro que regenera un archivo seguido y la diferencia entre archivos de la copia, del árbol y de la historia.

## Flujo de datos

Bubblewrap → temporal privado → fin del proceso. Por separado, cambios de /work → checkpoint intacto → resumen Git de solo lectura → finish → historial existente.

## Interfaces y contratos

[Contrato del entorno y del evento](contracts/capturas.md).

## Archivos relevantes

`core/artifacts.py` conserva trace.zip y error-context.md de gate fallido. No moverlos ni añadir adjuntos. Conservar el filtrado de archivos de riesgo en office.

## Dependencias

SPEC-006. Sin dependencias externas nuevas.

## Alternativas consideradas

Filtrar por extensión perdería recursos. Ignorar una ruta seguida no resuelve el crecimiento. Bloquear tras preparar el índice dejaría un árbol sucio sin checkpoint. La prevención se aplica antes de generar la captura.

## Estrategia de implementación

T001 → T002 → T003. Integración secuencial para comprobar cada paso sobre el anterior.

## Estrategia de pruebas

Ejecutar pruebas aisladas de transporte, repositorios sintéticos con blobs compartidos y comparación con el flujo de control. Incluir pruebas que ignoran la variable.

## Seguridad

Directorio fijo privado sin rutas del usuario. Git con argumentos separados y entorno restringido. No seguir enlaces ni ejecutar código de proyecto en el anfitrión.

## Privacidad

No publicar nombres, identificadores, datos binarios ni texto de errores en el nuevo resumen. Usar solo cantidades y texto fijo.

## Rendimiento

Dos consultas por commit como máximo, ninguna si no cambia HEAD y solo la primera si no hay imágenes. Sin recorrer el historial completo. Verificar límites con reloj y procesos simulados.

## Concurrencia

Ejecutar bajo la reserva del repositorio y fuera del mutex global. Mantener el turno único por pasarela. Comprobar la parada durante la lectura y cancelar el diagnóstico.

## Persistencia

Solo eventos dentro del límite actual de 200. Las capturas son efímeras y no alimentan la memoria entre sesiones.

## Recuperación

Un reinicio conserva el checkpoint. Si se corta antes del cierre puede faltar el evento. No repetir commits para recuperar métricas. Los resultados tardíos pasan por _finishing.

## Compatibilidad

Variable aditiva de entorno y texto de eventos git existentes. Sin cambios de API estructural, CLI, configuración, archivos de estado ni custodia-sdd/1.

## Migraciones

No hay migración automática. Para proyectos existentes, distinguir imágenes de producto, referencias e imágenes de depuración antes de adaptar el generador con permiso aparte.

## Rollback

Volver a la versión previa. La guía debe incluir un destino temporal alternativo cuando la variable esté ausente. El historial permanece intacto.

## Riesgos

El agente puede ignorar la pauta y los scripts antiguos pueden seguir escribiendo en el árbol. AC-004 revela esas incorporaciones. Un directorio temporal no sustituye evidencias persistentes requeridas.
