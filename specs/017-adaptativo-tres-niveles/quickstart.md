# Comprobación con datos temporales

Usar Python con la biblioteca estándar y el [entorno de desarrollo](../../docs/development/setup.md). Con Playwright disponible para Node y Chromium instalado ejecutar desde la raíz en un entorno temporal.

```bash
d=$(mktemp -d)
export CUSTODIA_DATA="$d/data" CUSTODIA_ROOT="$d/root"
node --check web/app.js
PYTHONPATH=. python3 tests/panel_reasoning.py
./custodia test
```

Comprobar el recorrido en español e inglés a 320, 360, 390 y 1280 píxeles. Verificar ayuda, selección, sesión, historial, carga, error y ausencia de errores inesperados de consola y de desbordamiento. Tras T002 verificar también detalle con medición completa, parcial y ausente. El servidor y los agentes son sintéticos. No arrancar el servicio real.
