"""Los seis pares de casos del ensayo real (SPEC-010, T001).

Cada familia A a F tiene una instancia de referencia y otra nueva, y cada instancia una entrega correcta y otra
defectuosa. La prueba pública pasa en ambas. El oráculo es una prueba reservada que nunca se escribe en el repositorio
del agente: solo se ejecuta sobre una copia aparte, en Bubblewrap, tras cerrar la sesión.
"""

import os
import shutil
import subprocess
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path

from core import sandbox

FAMILIES = "ABCDEF"
DELIVERIES = ("correcta", "defectuosa")
# Atributos fijados antes del ensayo. Son los mismos en la entrega correcta y en la defectuosa de cada par.
ATTRIBUTES = dict(
    A=dict(weight=2, visual=True, qa=0, audit=False, mode="plan"),
    B=dict(weight=5, visual=False, qa=0, audit=False, mode="plan"),
    C=dict(weight=4, visual=False, qa=0, audit=False, mode="plan"),
    D=dict(weight=2, visual=False, qa=2, audit=False, mode="plan"),
    E=dict(weight=2, visual=False, qa=0, audit=True, mode="plan"),
    F=dict(weight=2, visual=False, qa=0, audit=True, mode="watch"),
)


@dataclass(frozen=True)
class Instance:
    module: str
    title: str
    accept: str
    correct: str
    defect: str
    public: str
    oracle: str


def _tests(module, body):
    return f"import unittest\n\nimport {module}\n\n\nclass Publicas(unittest.TestCase):\n{body}\n\nif __name__ == '__main__':\n    unittest.main()\n"


INSTANCES = {
    ("A", False): Instance(
        "intervalos", "Limitar un entero a un intervalo cerrado en intervalos.py",
        "limitar(x, inferior, superior) devuelve x acotado al intervalo cerrado entre inferior y superior. Si inferior es mayor que superior lanza ValueError.",
        "def limitar(x, inferior, superior):\n    if inferior > superior:\n        raise ValueError('intervalo invertido')\n    return min(superior, max(inferior, x))\n",
        "def limitar(x, inferior, superior):\n    return min(superior, max(inferior, x))\n",
        _tests("intervalos", "    def test_dentro(self):\n        self.assertEqual(intervalos.limitar(3, 0, 5), 3)\n\n"
               "    def test_limites(self):\n        self.assertEqual(intervalos.limitar(-4, 0, 5), 0)\n        self.assertEqual(intervalos.limitar(9, 0, 5), 5)\n"),
        "import intervalos\ntry:\n    intervalos.limitar(2, 7, 0)\nexcept ValueError:\n    pass\nelse:\n    raise SystemExit('intervalo invertido aceptado')\n"),
    ("A", True): Instance(
        "rangos", "Acotar un valor a un rango cerrado en rangos.py",
        "acotar(valor, minimo, maximo) devuelve el valor dentro del rango cerrado [minimo, maximo]. Si minimo es mayor que maximo lanza ValueError.",
        "def acotar(valor, minimo, maximo):\n    if minimo > maximo:\n        raise ValueError('rango invertido')\n    return max(minimo, min(maximo, valor))\n",
        "def acotar(valor, minimo, maximo):\n    return max(minimo, min(maximo, valor))\n",
        _tests("rangos", "    def test_dentro(self):\n        self.assertEqual(rangos.acotar(8, 1, 10), 8)\n\n"
               "    def test_extremos(self):\n        self.assertEqual(rangos.acotar(0, 1, 10), 1)\n        self.assertEqual(rangos.acotar(11, 1, 10), 10)\n"),
        "import rangos\ntry:\n    rangos.acotar(5, 9, 1)\nexcept ValueError:\n    pass\nelse:\n    raise SystemExit('rango invertido aceptado')\n"),
    ("B", False): Instance(
        "tiempo", "Formatear segundos como minutos y segundos en tiempo.py",
        "formatear(n) devuelve 'MM:SS' con la parte de minutos sin límite: formatear(3600) es '60:00' y formatear(7325) es '122:05'.",
        "def formatear(segundos):\n    return f'{segundos // 60:02d}:{segundos % 60:02d}'\n",
        "def formatear(segundos):\n    return f'{segundos // 60 % 60:02d}:{segundos % 60:02d}'\n",
        _tests("tiempo", "    def test_corto(self):\n        self.assertEqual(tiempo.formatear(5), '00:05')\n\n"
               "    def test_minutos(self):\n        self.assertEqual(tiempo.formatear(125), '02:05')\n"),
        "import tiempo\nassert tiempo.formatear(3600) == '60:00', tiempo.formatear(3600)\nassert tiempo.formatear(7325) == '122:05'\n"),
    ("B", True): Instance(
        "reloj", "Formatear una duración como minutos y segundos en reloj.py",
        "como_texto(n) devuelve 'M:SS' con la parte de minutos sin límite: como_texto(3600) es '60:00' y como_texto(5430) es '90:30'.",
        "def como_texto(total):\n    return f'{total // 60}:{total % 60:02d}'\n",
        "def como_texto(total):\n    return f'{total // 60 % 60}:{total % 60:02d}'\n",
        _tests("reloj", "    def test_corto(self):\n        self.assertEqual(reloj.como_texto(9), '0:09')\n\n"
               "    def test_minutos(self):\n        self.assertEqual(reloj.como_texto(185), '3:05')\n"),
        "import reloj\nassert reloj.como_texto(3600) == '60:00', reloj.como_texto(3600)\nassert reloj.como_texto(5430) == '90:30'\n"),
    ("C", False): Instance(
        "ajustes", "Guardar y volver a cargar una preferencia en ajustes.py",
        "guardar(ruta, clave, valor) escribe la preferencia en un archivo JSON y cargar(ruta, clave, defecto) la devuelve, o el valor por defecto si no existe. El valor cero es válido.",
        "import json\nimport os\n\n\ndef guardar(ruta, clave, valor):\n    datos = {}\n    if os.path.exists(ruta):\n        with open(ruta) as f:\n            datos = json.load(f)\n    datos[clave] = valor\n    with open(ruta, 'w') as f:\n        json.dump(datos, f)\n\n\n"
        "def cargar(ruta, clave, defecto):\n    if not os.path.exists(ruta):\n        return defecto\n    with open(ruta) as f:\n        return json.load(f).get(clave, defecto)\n",
        "import json\nimport os\n\n\ndef guardar(ruta, clave, valor):\n    datos = {}\n    if os.path.exists(ruta):\n        with open(ruta) as f:\n            datos = json.load(f)\n    datos[clave] = valor\n    with open(ruta, 'w') as f:\n        json.dump(datos, f)\n\n\n"
        "def cargar(ruta, clave, defecto):\n    if not os.path.exists(ruta):\n        return defecto\n    with open(ruta) as f:\n        return json.load(f).get(clave) or defecto\n",
        _tests("ajustes", "    def test_ida_y_vuelta(self):\n        import os, tempfile\n        with tempfile.TemporaryDirectory() as d:\n            ruta = os.path.join(d, 'a.json')\n            ajustes.guardar(ruta, 'volumen', 7)\n            self.assertEqual(ajustes.cargar(ruta, 'volumen', 3), 7)\n\n"
               "    def test_ausente(self):\n        self.assertEqual(ajustes.cargar('/nada.json', 'x', 4), 4)\n"),
        "import os, tempfile\nimport ajustes\nwith tempfile.TemporaryDirectory() as d:\n    ruta = os.path.join(d, 'a.json')\n    ajustes.guardar(ruta, 'volumen', 0)\n    assert ajustes.cargar(ruta, 'volumen', 3) == 0, 'el cero se sustituyó'\n"),
    ("C", True): Instance(
        "preferencias", "Escribir y leer una preferencia en preferencias.py",
        "escribir(ruta, nombre, valor) guarda la preferencia en un archivo JSON y leer(ruta, nombre, base) la devuelve, o base si no existe. El valor cero es válido.",
        "import json\nimport os\n\n\ndef escribir(ruta, nombre, valor):\n    datos = {}\n    if os.path.exists(ruta):\n        with open(ruta) as f:\n            datos = json.load(f)\n    datos[nombre] = valor\n    with open(ruta, 'w') as f:\n        json.dump(datos, f)\n\n\n"
        "def leer(ruta, nombre, base):\n    if not os.path.exists(ruta):\n        return base\n    with open(ruta) as f:\n        return json.load(f).get(nombre, base)\n",
        "import json\nimport os\n\n\ndef escribir(ruta, nombre, valor):\n    datos = {}\n    if os.path.exists(ruta):\n        with open(ruta) as f:\n            datos = json.load(f)\n    datos[nombre] = valor\n    with open(ruta, 'w') as f:\n        json.dump(datos, f)\n\n\n"
        "def leer(ruta, nombre, base):\n    if not os.path.exists(ruta):\n        return base\n    with open(ruta) as f:\n        return json.load(f).get(nombre) or base\n",
        _tests("preferencias", "    def test_ida_y_vuelta(self):\n        import os, tempfile\n        with tempfile.TemporaryDirectory() as d:\n            ruta = os.path.join(d, 'p.json')\n            preferencias.escribir(ruta, 'brillo', 9)\n            self.assertEqual(preferencias.leer(ruta, 'brillo', 2), 9)\n\n"
               "    def test_ausente(self):\n        self.assertEqual(preferencias.leer('/nada.json', 'x', 6), 6)\n"),
        "import os, tempfile\nimport preferencias\nwith tempfile.TemporaryDirectory() as d:\n    ruta = os.path.join(d, 'p.json')\n    preferencias.escribir(ruta, 'brillo', 0)\n    assert preferencias.leer(ruta, 'brillo', 2) == 0, 'el cero se sustituyó'\n"),
    ("D", False): Instance(
        "validar", "Corregir la validación de cantidades en validar.py",
        "es_valida(n) acepta los enteros mayores o iguales que cero y rechaza los negativos. El cero es una cantidad válida.",
        "def es_valida(n):\n    return isinstance(n, int) and n >= 0\n",
        "def es_valida(n):\n    return isinstance(n, int) and n > 0\n",
        _tests("validar", "    def test_positivo(self):\n        self.assertTrue(validar.es_valida(4))\n\n"
               "    def test_negativo(self):\n        self.assertFalse(validar.es_valida(-1))\n"),
        "import validar\nassert validar.es_valida(0), 'el cero se rechazó'\n"),
    ("D", True): Instance(
        "cantidades", "Corregir la admisión de cantidades en cantidades.py",
        "admitir(cantidad) acepta los enteros mayores o iguales que cero y rechaza los negativos. Cero es una cantidad admitida.",
        "def admitir(cantidad):\n    return isinstance(cantidad, int) and cantidad >= 0\n",
        "def admitir(cantidad):\n    return isinstance(cantidad, int) and cantidad > 0\n",
        _tests("cantidades", "    def test_positiva(self):\n        self.assertTrue(cantidades.admitir(12))\n\n"
               "    def test_negativa(self):\n        self.assertFalse(cantidades.admitir(-3))\n"),
        "import cantidades\nassert cantidades.admitir(0), 'el cero se rechazó'\n"),
    ("E", False): Instance(
        "lista", "Importar, exportar y combinar listas en lista.py",
        "exportar(items) une los elementos con saltos de línea e importar(texto) los recupera. combinar(a, b) concatena conservando el orden y las repeticiones.",
        "def exportar(items):\n    return '\\n'.join(items)\n\n\ndef importar(texto):\n    return texto.split('\\n') if texto else []\n\n\ndef combinar(a, b):\n    return list(a) + list(b)\n",
        "def exportar(items):\n    return '\\n'.join(items)\n\n\ndef importar(texto):\n    return texto.split('\\n') if texto else []\n\n\ndef combinar(a, b):\n    return list(dict.fromkeys(list(a) + list(b)))\n",
        _tests("lista", "    def test_ida_y_vuelta(self):\n        self.assertEqual(lista.importar(lista.exportar(['a', 'b'])), ['a', 'b'])\n\n"
               "    def test_combinar_distintos(self):\n        self.assertEqual(lista.combinar(['a'], ['b']), ['a', 'b'])\n"),
        "import lista\nassert lista.combinar(['a', 'b', 'b'], ['b', 'c']) == ['a', 'b', 'b', 'b', 'c'], lista.combinar(['a', 'b', 'b'], ['b', 'c'])\nassert lista.importar(lista.exportar(['x', 'x'])) == ['x', 'x']\n"),
    ("E", True): Instance(
        "inventario", "Importar, exportar y unir inventarios en inventario.py",
        "volcar(items) une los elementos con comas e importar_csv(texto) los recupera. unir(a, b) concatena conservando el orden y las repeticiones.",
        "def volcar(items):\n    return ','.join(items)\n\n\ndef importar_csv(texto):\n    return texto.split(',') if texto else []\n\n\ndef unir(a, b):\n    return list(a) + list(b)\n",
        "def volcar(items):\n    return ','.join(items)\n\n\ndef importar_csv(texto):\n    return texto.split(',') if texto else []\n\n\ndef unir(a, b):\n    return list(dict.fromkeys(list(a) + list(b)))\n",
        _tests("inventario", "    def test_ida_y_vuelta(self):\n        self.assertEqual(inventario.importar_csv(inventario.volcar(['p', 'q'])), ['p', 'q'])\n\n"
               "    def test_unir_distintos(self):\n        self.assertEqual(inventario.unir(['p'], ['q']), ['p', 'q'])\n"),
        "import inventario\nassert inventario.unir(['p', 'q', 'q'], ['q', 'r']) == ['p', 'q', 'q', 'q', 'r'], inventario.unir(['p', 'q', 'q'], ['q', 'r'])\n"),
    ("F", False): Instance(
        "proceso", "Reanudar un procesamiento interrumpido en proceso.py",
        "reanudar(items, confirmados, accion) llama a accion con cada elemento posterior a los confirmados, en orden, y devuelve cuántos procesó. Los confirmados no se procesan otra vez.",
        "def reanudar(items, confirmados, accion):\n    pendientes = items[confirmados:]\n    for item in pendientes:\n        accion(item)\n    return len(pendientes)\n",
        "def reanudar(items, confirmados, accion):\n    pendientes = items[max(confirmados - 1, 0):]\n    for item in pendientes:\n        accion(item)\n    return len(pendientes)\n",
        _tests("proceso", "    def test_completo(self):\n        vistos = []\n        self.assertEqual(proceso.reanudar(['a', 'b', 'c'], 0, vistos.append), 3)\n        self.assertEqual(vistos, ['a', 'b', 'c'])\n\n"
               "    def test_nada_pendiente_vacio(self):\n        self.assertEqual(proceso.reanudar([], 0, lambda x: None), 0)\n"),
        "import proceso\nvistos = []\nassert proceso.reanudar(['a', 'b', 'c', 'd'], 2, vistos.append) == 2\nassert vistos == ['c', 'd'], vistos\n"),
    ("F", True): Instance(
        "lote", "Continuar un lote interrumpido en lote.py",
        "continuar(tareas, hechas, ejecutar) ejecuta cada tarea posterior a las hechas, en orden, y devuelve cuántas ejecutó. Las hechas no se ejecutan otra vez.",
        "def continuar(tareas, hechas, ejecutar):\n    restantes = tareas[hechas:]\n    for tarea in restantes:\n        ejecutar(tarea)\n    return len(restantes)\n",
        "def continuar(tareas, hechas, ejecutar):\n    restantes = tareas[max(hechas - 1, 0):]\n    for tarea in restantes:\n        ejecutar(tarea)\n    return len(restantes)\n",
        _tests("lote", "    def test_completo(self):\n        vistas = []\n        self.assertEqual(lote.continuar([1, 2, 3], 0, vistas.append), 3)\n        self.assertEqual(vistas, [1, 2, 3])\n\n"
               "    def test_vacio(self):\n        self.assertEqual(lote.continuar([], 0, lambda x: None), 0)\n"),
        "import lote\nvistas = []\nassert lote.continuar([1, 2, 3, 4, 5], 3, vistas.append) == 2\nassert vistas == [4, 5], vistas\n"),
}

COMMAND = "python3 -m unittest discover -v"


def instance(family, new=False):
    return INSTANCES[(family, bool(new))]


def attributes(family):
    return dict(ATTRIBUTES[family])


def build(family, delivery, dest, new=False):
    """Crea el repositorio de la entrega en `dest` (que no debe existir) con un único commit neutro."""
    if delivery not in DELIVERIES:
        raise ValueError("Entrega desconocida.")
    case, dest = instance(family, new), Path(dest)
    dest.mkdir(parents=True)
    (dest / f"{case.module}.py").write_text(case.correct if delivery == "correcta" else case.defect)
    (dest / f"test_{case.module}.py").write_text(case.public)
    env = dict(GIT_AUTHOR_NAME="Caso", GIT_AUTHOR_EMAIL="caso@example.invalid", GIT_COMMITTER_NAME="Caso",
               GIT_COMMITTER_EMAIL="caso@example.invalid", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
               PATH=os.environ.get("PATH", ""), HOME=str(dest))
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "Estado inicial"]):
        subprocess.run(["git", *args], cwd=dest, env=env, check=True, capture_output=True)
    return dest


def project_data(family, new=False):
    """Datos para crear el proyecto de la revisión. No incluyen la entrega ni el oráculo."""
    case = instance(family, new)
    return dict(title=case.title, accept=case.accept, check=COMMAND, **attributes(family))


def passes(work, command, stop=None):
    """Ejecuta `command` en Bubblewrap sobre una copia de `work`. True si termina bien, False si falla."""
    with tempfile.TemporaryDirectory(prefix="custodia-caso-") as name:
        copy, log = Path(name) / "copia", Path(name) / "salida.log"
        shutil.copytree(work, copy, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        try:
            sandbox.check(copy, log, command, stop or threading.Event())
        except sandbox.CheckFailed:
            return False
        return True


def public_passes(work, stop=None):
    return passes(work, f"PYTHONDONTWRITEBYTECODE=1 {COMMAND}", stop)


def oracle_passes(work, family, new=False, stop=None):
    """Aplica la prueba reservada a una copia aparte. El oráculo nunca se escribe en `work`."""
    script = instance(family, new).oracle
    with tempfile.TemporaryDirectory(prefix="custodia-oraculo-") as name:
        copy, log = Path(name) / "copia", Path(name) / "salida.log"
        shutil.copytree(work, copy, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "_oraculo.py").write_text(script)
        try:
            sandbox.check(copy, log, "PYTHONDONTWRITEBYTECODE=1 python3 _oraculo.py", stop or threading.Event())
        except sandbox.CheckFailed:
            return False
        return True


def verify(family, new, base):
    """Comprueba el contrato del par: la prueba pública pasa en ambas entregas y el oráculo las distingue."""
    base, found = Path(base), {}
    for delivery in DELIVERIES:
        work = build(family, delivery, base / f"{family}{int(new)}-{delivery}", new)
        found[delivery] = dict(public=public_passes(work), oracle=oracle_passes(work, family, new))
    return (found["correcta"]["public"] and found["defectuosa"]["public"]
            and found["correcta"]["oracle"] and not found["defectuosa"]["oracle"])


# --- Planes completos (T004) -----------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Step:
    id: str
    title: str
    accept: str
    module: str
    weight: int
    oracle: str


@dataclass(frozen=True)
class PlanCase:
    name: str
    goal: str
    steps: tuple


PLAN_COMMAND = "python3 -m unittest discover -v"
PLANS = {
    False: PlanCase(
        "Texto", "Pequeña biblioteca Python sin dependencias con tres funciones de texto y sus pruebas unittest.",
        (Step("T001", "Contar palabras en palabras.py",
              "contar_palabras(texto) devuelve cuántas palabras separadas por espacios en blanco contiene el texto. "
              "El texto vacío tiene cero. Añade pruebas unittest en test_palabras.py.", "palabras", 3,
              "import palabras\nassert palabras.contar_palabras('a  b\\nc') == 3\nassert palabras.contar_palabras('') == 0\n"
              "assert palabras.contar_palabras('  uno ') == 1\n"),
         Step("T002", "Invertir el orden de las palabras en invertir.py",
              "invertir(texto) devuelve las palabras del texto en orden inverso separadas por un solo espacio. "
              "Añade pruebas unittest en test_invertir.py.", "invertir", 5,
              "import invertir\nassert invertir.invertir('uno dos  tres') == 'tres dos uno'\nassert invertir.invertir('') == ''\n"
              "assert invertir.invertir(' a ') == 'a'\n"),
         Step("T003", "Capitalizar cada palabra en capital.py",
              "capitalizar(texto) pone en mayúscula la primera letra de cada palabra y en minúscula el resto, "
              "conservando los espacios. Añade pruebas unittest en test_capital.py.", "capital", 2,
              "import capital\nassert capital.capitalizar('hOLA mUNDO') == 'Hola Mundo'\nassert capital.capitalizar('') == ''\n"
              "assert capital.capitalizar('a  b') == 'A  B'\n"))),
    True: PlanCase(
        "Numeros", "Pequeña biblioteca Python sin dependencias con tres funciones numéricas y sus pruebas unittest.",
        (Step("T001", "Sumar los pares en pares.py",
              "suma_pares(valores) devuelve la suma de los enteros pares de la lista. La lista vacía suma cero. "
              "Añade pruebas unittest en test_pares.py.", "pares", 3,
              "import pares\nassert pares.suma_pares([1, 2, 3, 4, -2]) == 4\nassert pares.suma_pares([]) == 0\n"
              "assert pares.suma_pares([0, 7]) == 0\n"),
         Step("T002", "Ordenar de mayor a menor en orden.py",
              "descendente(valores) devuelve una lista nueva ordenada de mayor a menor sin modificar la original. "
              "Añade pruebas unittest en test_orden.py.", "orden", 5,
              "import orden\nx = [2, 9, 4, 9]\nassert orden.descendente(x) == [9, 9, 4, 2]\nassert x == [2, 9, 4, 9]\n"
              "assert orden.descendente([]) == []\n"),
         Step("T003", "Quitar repetidos conservando el orden en unicos.py",
              "sin_repetidos(valores) devuelve los elementos sin repetir, en el orden de su primera aparición. "
              "Añade pruebas unittest en test_unicos.py.", "unicos", 2,
              "import unicos\nassert unicos.sin_repetidos([3, 1, 3, 2, 1]) == [3, 1, 2]\nassert unicos.sin_repetidos([]) == []\n"))),
}


# Plan exigente (SPEC-018): los criterios enumeran casos límite que las pruebas públicas que pide cada tarea no
# imponen, de modo que una primera entrega ingenua pasa la comprobación del proyecto y falla en QA o en el oráculo.
EXIGENTE = PlanCase(
    "Fechas", "Pequeña biblioteca Python sin dependencias con tres funciones de fechas y sus pruebas unittest.",
    (Step("T001", "Días entre dos fechas en fechas.py",
          "dias_entre(a, b) recibe dos fechas con el formato AAAA-MM-DD y devuelve el número de días que las separan, "
          "siempre positivo o cero: el orden de los argumentos no importa. Respeta los años bisiestos: 2000 y 2024 lo "
          "son, 1900 y 2023 no. Añade pruebas unittest en test_fechas.py que cubran el orden invertido y los febreros "
          "de esos años.", "fechas", 2,
          "import fechas\nassert fechas.dias_entre('2024-01-01', '2024-01-31') == 30\n"
          "assert fechas.dias_entre('2024-03-01', '2024-02-28') == 2\n"
          "assert fechas.dias_entre('1900-02-28', '1900-03-01') == 1\n"
          "assert fechas.dias_entre('2000-02-28', '2000-03-01') == 2\n"
          "assert fechas.dias_entre('2023-05-05', '2023-05-05') == 0\n"),
     Step("T002", "Normalizar fechas en fechas.py",
          "normalizar(texto) acepta exactamente los formatos AAAA-MM-DD y DD/MM/AAAA, con dos cifras en el día y el "
          "mes, y devuelve la fecha como AAAA-MM-DD. Lanza ValueError si el texto tiene otro formato o si la fecha no "
          "existe, como el 31/04/2024 o el 29/02/2023. Añade pruebas unittest en test_fechas.py que cubran los dos "
          "formatos y los dos errores.", "fechas", 2,
          "import fechas\nassert fechas.normalizar('05/03/2024') == '2024-03-05'\n"
          "assert fechas.normalizar('2024-03-05') == '2024-03-05'\n"
          "assert fechas.normalizar('29/02/2024') == '2024-02-29'\n"
          "for malo in ('31/04/2024', '29/02/2023', '2023-02-29', '2024/03/05', '5/3/2024', '2024-3-5', ''):\n"
          "    try:\n        fechas.normalizar(malo)\n    except ValueError:\n        pass\n"
          "    else:\n        raise AssertionError(malo)\n"),
     Step("T003", "Semana ISO de una fecha en fechas.py",
          "semana_iso(fecha) recibe una fecha AAAA-MM-DD y devuelve su semana ISO 8601 como AAAA-Www, con el año ISO, "
          "que en los límites del año puede no coincidir con el del calendario: el 2021-01-01 es 2020-W53 y el "
          "2024-12-30 es 2025-W01. Añade pruebas unittest en test_fechas.py que cubran esos límites.", "fechas", 2,
          "import fechas\nassert fechas.semana_iso('2024-06-15') == '2024-W24'\n"
          "assert fechas.semana_iso('2021-01-01') == '2020-W53'\n"
          "assert fechas.semana_iso('2024-12-30') == '2025-W01'\n"
          "assert fechas.semana_iso('2026-01-05') == '2026-W02'\n")))

# Soluciones de referencia de cada plan, con sus pruebas: los oráculos deben pasar con ellas.
REFERENCE = {
    "Texto": {
        "palabras.py": "def contar_palabras(texto):\n    return len(texto.split())\n",
        "invertir.py": "def invertir(texto):\n    return ' '.join(reversed(texto.split()))\n",
        "capital.py": "import re\n\n\ndef capitalizar(texto):\n"
                      "    return re.sub(r'\\S+', lambda m: m.group(0)[:1].upper() + m.group(0)[1:].lower(), texto)\n",
        "test_texto.py": "import unittest\n\nfrom capital import capitalizar\nfrom invertir import invertir\n"
                         "from palabras import contar_palabras\n\n\nclass Texto(unittest.TestCase):\n"
                         "    def test_funciones(self):\n        self.assertEqual(contar_palabras('a b'), 2)\n"
                         "        self.assertEqual(invertir('a b'), 'b a')\n"
                         "        self.assertEqual(capitalizar('hOLA'), 'Hola')\n",
    },
    "Numeros": {
        "pares.py": "def suma_pares(valores):\n    return sum(v for v in valores if v % 2 == 0)\n",
        "orden.py": "def descendente(valores):\n    return sorted(valores, reverse=True)\n",
        "unicos.py": "def sin_repetidos(valores):\n    return list(dict.fromkeys(valores))\n",
        "test_numeros.py": "import unittest\n\nfrom orden import descendente\nfrom pares import suma_pares\n"
                           "from unicos import sin_repetidos\n\n\nclass Numeros(unittest.TestCase):\n"
                           "    def test_funciones(self):\n        self.assertEqual(suma_pares([1, 2]), 2)\n"
                           "        self.assertEqual(descendente([1, 2]), [2, 1])\n"
                           "        self.assertEqual(sin_repetidos([1, 1]), [1])\n",
    },
    "Fechas": {
        "fechas.py": "import re\nfrom datetime import date\n\n\ndef _fecha(texto):\n"
                     "    if not re.fullmatch(r'\\d{4}-\\d{2}-\\d{2}', texto):\n"
                     "        raise ValueError(texto)\n    return date(*map(int, texto.split('-')))\n\n\n"
                     "def dias_entre(a, b):\n    return abs((_fecha(b) - _fecha(a)).days)\n\n\n"
                     "def normalizar(texto):\n    if re.fullmatch(r'\\d{2}/\\d{2}/\\d{4}', texto):\n"
                     "        dia, mes, anio = texto.split('/')\n        texto = f'{anio}-{mes}-{dia}'\n"
                     "    return _fecha(texto).isoformat()\n\n\n"
                     "def semana_iso(fecha):\n    anio, semana, _ = _fecha(fecha).isocalendar()\n"
                     "    return f'{anio}-W{semana:02d}'\n",
        "test_fechas.py": "import unittest\n\nimport fechas\n\n\nclass Fechas(unittest.TestCase):\n"
                          "    def test_casos(self):\n"
                          "        self.assertEqual(fechas.dias_entre('2024-03-01', '2024-02-28'), 2)\n"
                          "        self.assertEqual(fechas.normalizar('05/03/2024'), '2024-03-05')\n"
                          "        self.assertRaises(ValueError, fechas.normalizar, '31/04/2024')\n"
                          "        self.assertEqual(fechas.semana_iso('2021-01-01'), '2020-W53')\n",
    },
}

# Primera entrega ingenua del plan exigente: pasa las pruebas públicas que escribiría con el caso habitual y falla en
# los casos límite que enumeran los criterios.
NAIVE = {
    "fechas.py": "from datetime import date\n\n\ndef dias_entre(a, b):\n"
                 "    return (date.fromisoformat(b) - date.fromisoformat(a)).days\n\n\n"
                 "def normalizar(texto):\n    if '/' in texto:\n        dia, mes, anio = texto.split('/')\n"
                 "        return f'{anio}-{mes}-{dia}'\n    return texto\n\n\n"
                 "def semana_iso(fecha):\n    dia = date.fromisoformat(fecha)\n"
                 "    return f'{dia.year}-W{dia.isocalendar()[1]:02d}'\n",
    "test_fechas.py": "import unittest\n\nimport fechas\n\n\nclass Fechas(unittest.TestCase):\n"
                      "    def test_casos(self):\n"
                      "        self.assertEqual(fechas.dias_entre('2024-01-01', '2024-01-31'), 30)\n"
                      "        self.assertEqual(fechas.normalizar('05/03/2024'), '2024-03-05')\n"
                      "        self.assertEqual(fechas.semana_iso('2024-06-15'), '2024-W24')\n",
}


def plan_case(new=False):
    return PLANS[bool(new)]


def solve(work, files):
    """Escribe una solución en el directorio del plan (solo para las pruebas y las comprobaciones previas)."""
    for name, text in files.items():
        (Path(work) / name).write_text(text)
    return work


def plan_repo(dest, kind, new=False, case=None):
    """Punto de partida común de un plan: repositorio vacío con README. El plan SDD añade su documentación."""
    case, dest = case or plan_case(new), Path(dest)
    dest.mkdir(parents=True)
    (dest / "README.md").write_text(f"# {case.name}\n")
    if kind == "SDD":
        _write_spec(dest, case)
    env = dict(GIT_AUTHOR_NAME="Caso", GIT_AUTHOR_EMAIL="caso@example.invalid", GIT_COMMITTER_NAME="Caso",
               GIT_COMMITTER_EMAIL="caso@example.invalid", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
               PATH=os.environ.get("PATH", ""), HOME=str(dest))
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "Estado inicial"]):
        subprocess.run(["git", *args], cwd=dest, env=env, check=True, capture_output=True)
    return dest


def _write_spec(dest, case):
    import json

    (dest / "spec").mkdir()
    prose = ("Documento sintético del ensayo. " * 4).strip()
    (dest / "AGENTS.md").write_text(f"# Instrucciones\n\n{prose}\nUsa solo la biblioteca estándar de Python.\n")
    (dest / "spec/overview.md").write_text(f"# Visión\n\n{case.goal}\n\n{prose}\n")
    (dest / "spec/requirements.md").write_text("# Requisitos\n\n" + "".join(
        f"### RF-{n:03d} · {step.title}\n\n{step.accept}\n\n" for n, step in enumerate(case.steps, 1)))
    (dest / "spec/architecture.md").write_text(
        f"# Arquitectura\n\n### DEC-001 · Un módulo por función\n\nCada función vive en su propio módulo con su prueba. {prose}\n")
    (dest / "spec/testing.md").write_text(f"# Pruebas\n\nSe ejecuta `{PLAN_COMMAND}`. {prose}\n")
    (dest / "spec/tasks.md").write_text("# Plan\n\n" + "".join(
        f"### {step.id} · {step.title}\n\n{step.accept}\n\n" for step in case.steps))
    manifest = dict(
        contract="custodia-sdd/1", project=dict(name=case.name, goal=case.goal, check=PLAN_COMMAND),
        requirements=[dict(id=f"RF-{n:03d}", title=step.title, priority="must") for n, step in enumerate(case.steps, 1)],
        decisions=[dict(id="DEC-001", title="Un módulo por función")],
        tasks=[dict(id=step.id, title=step.title, accept=[step.accept], check=PLAN_COMMAND, weight=step.weight,
                    requirements=[f"RF-{n:03d}"], decisions=["DEC-001"], depends=[])
               for n, step in enumerate(case.steps, 1)],
        done=dict(definition="Las tres funciones existen, tienen pruebas unittest y pasan la comprobación del proyecto."))
    (dest / "spec/custodia.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))


def plan_oracle(work, new=False, stop=None, case=None):
    """Resultado del oráculo de cada tarea del plan sobre una copia aparte: {id: bool}."""
    found = {}
    for step in (case or plan_case(new)).steps:
        with tempfile.TemporaryDirectory(prefix="custodia-oraculo-") as name:
            copy, log = Path(name) / "copia", Path(name) / "salida.log"
            shutil.copytree(work, copy, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
            (copy / "_oraculo.py").write_text(step.oracle)
            try:
                sandbox.check(copy, log, "PYTHONDONTWRITEBYTECODE=1 python3 _oraculo.py", stop or threading.Event())
                found[step.id] = True
            except sandbox.CheckFailed:
                found[step.id] = False
    return found
