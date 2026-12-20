# Comprobación manual de la segunda ronda

Aplicar tras T004 y solo con autorización expresa, persona independiente disponible y motor local libre. Preparar el [entorno temporal de pruebas](../../docs/development/testing.md) con perfil local, raíz y datos aislados. Mantener el mismo entorno durante la reanudación. Ejecutar desde la raíz.

## T005

1. Comprobar las condiciones con `PYTHONPATH=. python3 tests/live_review.py --local`. Este diagnóstico termina sin recomendación.
2. Ejecutar `PYTHONPATH=. python3 tests/live_review.py --local --run </dev/null`. Con código 1 distinguir interrupción, cierre temprano por presupuesto o cobertura y espera de clasificación. Si falla un filtro, registrar la causa y terminar sin pedir respuestas.
3. En espera de clasificación, comprobar 360 revisiones y 24 planes fuera de los pilotos y el número de respuestas pendientes. Facilitar a la persona solo la vista ciega y sus copias limpias. Mantener privados el estado, la salida del operador y la asignación de variantes.

## T006

Contrastar cada rechazo en orden con `PYTHONPATH=. python3 tests/review_trial.py reproduce "$CUSTODIA_DATA/clasificacion" N 'PYTHONPATH=. python3 _referencia.py'`, sustituyendo N por su número. El comando usa Bubblewrap. Valorar si los pasos demuestran el defecto, sin inferirlo solo del resultado del oráculo.

Reanudar con `PYTHONPATH=. python3 tests/live_review.py --local --run`. Introducir una línea por rechazo con «reproducido», «sin fundamento» o «invalidar» y cerrar la entrada. Verificar que no se repiten mediciones. Si cambia la vista, descartar las respuestas anteriores y repetir la clasificación sobre el material actualizado. El código 0 indica decisión y el 1 cierre sin veredicto o pausa. Publicar únicamente agregados, proporciones, cobertura, límites y causa o decisión en el registro de validación.
