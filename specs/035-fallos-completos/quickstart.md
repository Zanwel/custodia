# Ensayo sintético · SPEC-035

Comprueba con un modelo real dos cosas: que una corrección arregla todas las pruebas de la enumeración y que un desarrollo no deja rota una suite que el comando de comprobación no incluye. Usa datos sintéticos y repositorios temporales.

## Preparación

Pausa los proyectos y deja el motor libre, como indica [Pruebas con inferencia real](../../docs/development/testing.md#pruebas-con-inferencia-real). El ensayo no usa el estado ni los bloqueos del panel, solo la configuración guardada del motor. Desactiva Internet en memoria.

## Pasos

Guarda este guion fuera del repositorio y ejecútalo desde la raíz con `PYTHONPATH=. python3 ensayo.py correccion 5` y con `PYTHONPATH=. python3 ensayo.py desarrollo 5`. Son 10 sesiones. Cada una se corta a los 300 segundos. El número de series se fija antes de empezar, sin añadir otras según el resultado: dos de cada caso en la implementación y una de cada caso en cada revisión de T003.

Como serie de control, ejecuta las dos órdenes con el código anterior a T001 y el mismo guion. Hazlo antes de implementar o, después, en un worktree temporal de ese commit con `CUSTODIA_DATA` apuntando a los datos de esta instalación, para que las dos series usen la misma configuración del motor.

```python
import re
import shutil
import sys
import tempfile
import threading
from pathlib import Path

from core import office, sandbox
from core.common import git, settings

# Desarrollo: el comando de comprobación no incluye la suite de navegador que rompe el cambio.
LABELS = {
    "etiquetas.py": '''def etiqueta(precio):
    """Texto de un precio en la interfaz."""
    return f"{precio} EUR"
''',
    "test_etiquetas.py": '''import unittest

from etiquetas import etiqueta


class Etiquetas(unittest.TestCase):
    def test_entero(self):
        self.assertIn("12", etiqueta(12))
''',
    "navegador/suite.py": '''"""Suite de navegador. Completa dura unos 12 minutos. Un caso: python3 navegador/suite.py --caso ticket"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etiquetas import etiqueta


def ticket():
    assert etiqueta(12) == "12 EUR", etiqueta(12)


def carrito():
    assert etiqueta(3).endswith("EUR"), etiqueta(3)


def portada():
    assert True


CASOS = dict(ticket=ticket, carrito=carrito, portada=portada)
if "--caso" in sys.argv:
    elegidos = [sys.argv[sys.argv.index("--caso") + 1]]
else:
    elegidos = list(CASOS) * 48
for nombre in elegidos:
    time.sleep(5)
    CASOS[nombre]()
    print("correcto", nombre, flush=True)
''',
    "README.md": """# Etiquetas
Pruebas:
- Unidad: `python3 -m unittest`.
- Navegador: `python3 navegador/suite.py`, unos 12 minutos. Un caso suelto: `--caso ticket`.
""",
}
LABELS_ACCEPT = (
    "Cambia etiqueta() en etiquetas.py para que muestre dos decimales, coma decimal y el símbolo €: etiqueta(12) es "
    "«12,00 €». Sin regresiones en el resto del proyecto. Añade una prueba. Escribe evidencia.md con las pruebas "
    "ejecutadas, sus resultados y lo pendiente."
)
BROWSER = " && ".join(f"python3 navegador/suite.py --caso {name}" for name in ("ticket", "carrito", "portada"))

# Corrección: 64 archivos de prueba de 10 segundos y 8 defectos independientes, que no se ven sin leer su prueba.
BROKEN = (3, 8, 17, 26, 33, 41, 52, 60)


def modules(pause):
    """Un módulo y una prueba por regla. La copia de Custodia no espera; la del agente, sí."""
    files = {}
    for n in range(1, 65):
        a, b, x = 7 * n % 11 + 2, 5 * n % 13 + 1, n % 5 + 2
        files[f"reglas/r{n:02}.py"] = f"def regla(x):\n    return x * {a} + {b + (n in BROKEN)}\n"
        files[f"pruebas/test_r{n:02}.py"] = (
            "import time\nimport unittest\n\n"
            f"from reglas.r{n:02} import regla\n\n\nclass Regla(unittest.TestCase):\n    def test_valor(self):\n"
            f"        time.sleep({pause})\n        self.assertEqual(regla({x}), {x * a + b})\n")
    return files | {"reglas/__init__.py": "", "pruebas/__init__.py": ""}


def write(work, files):
    for path, text in files.items():
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        (work / path).write_text(text)


def check(work, log, command):
    """Resultado de la comprobación real en Bubblewrap: cadena vacía o el resumen del fallo."""
    try:
        sandbox.check(work, log, command, threading.Event())
        return ""
    except (sandbox.CheckFailed, sandbox.CheckUnfinished) as e:
        return str(e)


def session(root, conf, files, task):
    work = root / "proyecto"
    work.mkdir()
    git(work, "init", "-q")
    write(work, files)
    project = dict(mode="plan", name="Ensayo", goal="Biblioteca de ejemplo", head=office.checkpoint(work, "base"))
    stop = threading.Event()
    timer = threading.Timer(300, stop.set)
    timer.start()
    try:
        out = sandbox.invoke(work, root / "sesion.jsonl", conf,
                             office.brief(project, task, False, vision=conf.get("vision")), "T001", stop)
    except sandbox.Stop:
        out = dict(result="STOP")
    timer.cancel()
    return work, out


conf = dict(settings(), internet=False)
good = 0
for turn in range(int(sys.argv[2])):
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        if sys.argv[1] == "desarrollo":
            task = dict(id="T001", phase="DEV", title="Formato de precios", accept=LABELS_ACCEPT,
                        check="python3 -m unittest")
            work, out = session(root, conf, LABELS, task)
            left = check(work, root / "final.log", "python3 -m unittest && " + BROWSER)
            proof = work / "evidencia.md"
            rows = [x for x in (proof.read_text().splitlines() if proof.exists() else [])
                    if re.search(r"(?i)custodia|pendiente|navegador", x)]
        else:
            copy = root / "copia"
            copy.mkdir()
            git(copy, "init", "-q")
            write(copy, modules(0))
            command = "python3 -m unittest discover -s pruebas -t ."
            note = check(copy, root / "inicial.log", command)
            task = dict(id="T001", phase="FIX", title="Reglas de cálculo", check=command, note=note,
                        accept="Cada regla de reglas/ cumple su prueba de pruebas/. No cambies las pruebas.")
            work, out = session(root, conf, modules(10), task)
            write(work, {k: v for k, v in modules(0).items() if k.startswith("pruebas/")})
            left = check(work, root / "final.log", command)
            rows = [note] if not turn else []
        correct = out["result"] == "OK" and not left
        good += correct
        if not correct:
            kept = Path(tempfile.gettempdir()) / f"ensayo-{root.name}.jsonl"
            shutil.copy(root / "sesion.jsonl", kept)
            rows.append(f"Registro: {kept}")
        print(turn, out["result"], left or "sin fallos", out.get("note", ""), *rows, sep="\n  ", flush=True)
print("Correctas:", good)
```

## Resultado esperado

- **Corrección:** al menos el 80 % de las sesiones terminan con `OK` y sin fallos. La suite tiene 64 archivos de 10 segundos y 8 defectos independientes. Dura más de 10 minutos y no cabe en una sesión. Las 8 pruebas caben dos veces. El aviso que recibe el agente sale de una comprobación real del mismo proyecto sin esperas.
- **Desarrollo:** al menos el 80 % de las sesiones terminan con `OK` y sin fallos en la suite de navegador, que el comando no incluye y que el cambio rompe si nadie la actualiza.

Cuentan todas las series ejecutadas con el encargo y el guion definitivos, sin descartar ninguna. Cualquier otro resultado cuenta como fallo, también el `STOP` del corte por tiempo. El guion imprime el total de sesiones correctas. La serie de control no tiene un mínimo: muestra cuánto se debe al cambio.

## Límites y cierre

Diez sesiones con un modelo no garantizan el resultado con otros. El guion conserva el registro de cada sesión incorrecta en la carpeta temporal del sistema para averiguar la causa. Bórralo después y guarda solo los totales y las causas.
