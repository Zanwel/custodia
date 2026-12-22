# Calidad de los requisitos · SPEC-029

## Claridad

- [x] CHK-001 Los umbrales están en cifras: 2 s de cómputo, 8 tokens por ventana, 256 y 16 por petición, 40 tareas, 4,5:1 y 3:1.
- [x] CHK-002 «Viva», «última medida» y «proyecto en pantalla» tienen una definición única en FR-005, FR-007 y FR-012.

## Consistencia

- [x] CHK-003 FR-004 no contradice la pausa inicial: **Reanudar** exige que el usuario haya puesto en cola ese plan y las dos etiquetas ejecutan la misma acción.
- [x] CHK-004 FR-012 sustituye la caducidad de cinco segundos y Compatibilidad lo declara.

## Completitud

- [x] CHK-005 Se cubren servidores sin campos opcionales, sin tiempos y sin `/metrics`.
- [x] CHK-006 Cada hallazgo de la auditoría tiene un requisito.

## Viabilidad

- [x] CHK-007 Los campos de llama.cpp se han leído en su código. Lo no comprobado de NInfer figura como suposición con respaldo.

## Verificabilidad

- [x] CHK-008 Cada criterio da una entrada y un valor o texto observable, y cada obligación de un requisito compuesto aparece en alguno.
