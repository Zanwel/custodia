# Comprobación manual · SPEC-NNN

<!--
Solo si una comprobación manual aporta evidencia que las pruebas automáticas no cubren.
Sustituye los marcadores y los ejemplos. Elimina este comentario.
-->

## Preparación

Indica dependencias, condiciones iniciales y recursos necesarios. Usa una terminal nueva y datos sintéticos.

```bash
ensayo=$(mktemp -d) || exit 1
export CUSTODIA_DATA="$ensayo/datos" CUSTODIA_ROOT="$ensayo/proyectos"
mkdir "$CUSTODIA_DATA" "$CUSTODIA_ROOT"
```

## Pasos

1. Acción y orden reproducible.
2. Observación que distingue el resultado correcto de un fallo.

## Resultado esperado

Indica el criterio de aceptación y la evidencia que se puede publicar.

## Límites y cierre

Registra los entornos y casos sin comprobar. Detén solo los procesos del ensayo, comprueba la ubicación de los recursos temporales y cierra la terminal.
