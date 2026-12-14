# Requisitos

### RF-001 · Integridad de la copia de QA

Antes de usar un dictamen de QA, compara los archivos versionados de la copia con el original. Si cambia un archivo del producto o sus pruebas, descarta el dictamen y solicita otra sesión de QA sobre una copia limpia. Las sondas temporales y los resultados no versionados quedan disponibles durante la revisión.

### RF-002 · Adjuntos de prueba locales

Tras cada comprobación fallida conserva sus archivos trace.zip y error-context.md ubicados bajo test-results. La primera ejecución y su repetición tienen directorios distintos. Actividad indica el directorio correspondiente. Los adjuntos quedan bajo el directorio privado de registros locales.

### RF-003 · Relevo con checkpoint y resultados

Al abrir una nueva sesión de desarrollo o corrección para la misma tarea, fase, criterios y HEAD, incluye el checkpoint, el motivo del relevo, los comandos recientes con resultado observado, los archivos relevantes y el siguiente paso. Un comando sin código de salida queda como resultado desconocido. El resumen no concede una aprobación ni reemplaza las comprobaciones.

### RF-004 · Corrección enfocada del recibo

Al terminar con un único intento de OK o DONE mal formateado y comandos completados constatados, solicita solo el recibo corregido. Vincula la evidencia a la sesión, la fase, el criterio, el comando efectivo y el HEAD guardado. Un recibo favorable válido puede usar esa evidencia cuando la continuación pertenece a la misma sesión y no llama a herramientas.
