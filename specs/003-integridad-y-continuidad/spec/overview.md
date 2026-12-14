# Integridad y continuidad de las revisiones

**Estado · Implementada en Custodia**

Después de la [recuperación de QA](../../002-recuperacion-qa/spec/overview.md), Custodia debe poder vincular cada dictamen a la entrega que examinó, conservar evidencia de una prueba fallida y reducir el trabajo que se repite al cambiar de sesión o corregir un recibo.

- Verifica que la copia de QA preserve los archivos versionados.
- Conserva las trazas y el contexto de error de Playwright de cada comprobación fallida.
- Da a la siguiente sesión el checkpoint, el estado observado de los comandos y el trabajo pendiente.
- Permite corregir el formato de un recibo con la evidencia ya registrada en la misma sesión, entrega y fase.

[Requisitos](requirements.md) · [Decisiones](architecture.md) · [Pruebas](testing.md) · [Tareas](tasks.md) · [Manifiesto SDD](custodia.json)
