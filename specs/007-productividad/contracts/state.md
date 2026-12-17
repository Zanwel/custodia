# Lectura de productividad · SPEC-007

GET /api/state añade en stats el agregado opcional del [modelo](../data-model.md) y dentro de su copia pública un objeto ratios. Derivar en snapshot, sin guardar ratios. Sea A la suma de active_ms y N approved.

| Clave | Valor |
| --- | --- |
| weight_hour | weight × 3600000 / A |
| minutes | A / 60000 / N |
| input, output | suma de cada contador / N |
| first_pct | 100 × first / eligible_first |
| fixes | fixes / eligible_first |
| dirty_pct | 100 × dirty_out / output de QA |

Divisor cero da null. Cada cociente de tokens requiere todas las peticiones medidas en las fases correspondientes y al menos una petición. Mostrar cobertura de entrada y salida global y de QA por separado como conocidos/solicitudes. Solo la cobertura de salida QA condiciona dirty_pct. Mostrar los tiempos internos solo si split_turns coincide con turns del bloque y hay peticiones. El panel calcula los totales y conserva la precisión hasta presentar, con dos decimales como máximo. Mostrar el inicio del periodo y el total de aprobaciones. Si falta el agregado, indicar «Sin mediciones».
