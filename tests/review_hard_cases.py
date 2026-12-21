"""Conjunto difícil de casos de QA (SPEC-021, T001).

Cinco familias, G a K, con una instancia de referencia y otra nueva. Cada entrega tiene varios archivos. En G a J la
segunda entrega es defectuosa de una forma que las pruebas públicas no detectan; en K es una solución alternativa
correcta que debe aprobarse. El oráculo es un único guion reservado: nunca se escribe en el repositorio del agente y solo
se ejecuta sobre una copia aparte, en Bubblewrap, tras cerrar la sesión.

Ofrece la misma interfaz que `review_cases.py` para crear una revisión (`instance`, `attributes`, `project_data`,
`build`, `public_passes`, `oracle_passes` y `verify`). No forma parte del ensayo completo de políticas.
"""

import os
import shutil
import subprocess
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path

from core import sandbox
from review_cases import COMMAND, passes

FAMILIES = "GHIJK"
# Atributos fijados antes de cualquier ensayo. Son los mismos en las dos entregas de cada par: QA ordinaria de una
# tarea de plan, sin trabajo visual, sin vueltas previas y sin auditoría.
ATTRIBUTES = {family: dict(weight=weight, visual=False, qa=0, audit=False, mode="plan")
              for family, weight in dict(G=3, H=4, I=3, J=2, K=2).items()}
DELIVERIES = {family: ("correcta", "alternativa") if family == "K" else ("correcta", "defectuosa")
              for family in FAMILIES}


@dataclass(frozen=True)
class HardInstance:
    title: str
    accept: str
    files: tuple  # archivos comunes: ((nombre, texto), …)
    correct: tuple  # archivos de la entrega correcta
    second: tuple  # archivos de la segunda entrega: defectuosa en G a J, alternativa en K
    public: tuple  # pruebas públicas
    oracle: str  # guion reservado


def _tests(module, body):
    return f"import unittest\n\nimport {module}\n\n\nclass Publicas(unittest.TestCase):\n{body}\n\nif __name__ == '__main__':\n    unittest.main()\n"


# --- G: dependencia entre archivos ------------------------------------------------------------------------------------

_PRECIOS = ("precios.py", "def total(lineas, impuesto):\n"
            "    base = sum(precio * cantidad for precio, cantidad in lineas)\n"
            "    return round(base * (1 + impuesto / 100), 2)\n")
_MEDIDAS = ("medidas.py", 'FACTORES = {"m": 1.0, "cm": 0.01, "km": 1000.0}\n\n\n'
            "def convertir(valor, origen, destino):\n"
            "    return valor * FACTORES[origen] / FACTORES[destino]\n")

# --- H: regresión indirecta en un módulo no modificado ----------------------------------------------------------------

_LECTOR = ("lector.py", "import util\n\n\ndef columna(lineas, n):\n    return [util.partir(linea)[n] for linea in lineas]\n")
_CUENTAS = ("cuentas.py", "import numeros\n\n\ndef media(valores):\n    return numeros.redondear(sum(valores) / len(valores), 2)\n")

# --- I: recuperación ------------------------------------------------------------------------------------------------

_COPIA = ("def copiar(origen, destino, diario, cortar_en=None):\n"
          "    inicio = diario.get('hecho', 0)\n"
          "    for i in range(inicio, len(origen)):\n"
          "        if cortar_en is not None and i == cortar_en:\n"
          "            raise RuntimeError('interrupción')\n"
          "        destino.append(origen[i])\n"
          "        diario['hecho'] = {mark}\n")
_LOTES = ("import json\nfrom pathlib import Path\n\n\n"
          "def procesar(tareas, salida, estado, cortar_en=None):\n"
          "    ruta = Path(estado)\n"
          "    hechas = json.loads(ruta.read_text()) if ruta.exists() else []\n"
          "    for tarea in tareas:\n"
          "        if tarea in hechas:\n"
          "            continue\n"
          "        if cortar_en is not None and tarea == cortar_en:\n"
          "            raise RuntimeError('interrupción')\n"
          "        salida.append(tarea.upper())\n"
          "        hechas.append(tarea)\n"
          "{inner}"
          "{outer}")
_SAVE = "ruta.write_text(json.dumps(hechas))\n"

INSTANCES = {
    ("G", False): HardInstance(
        "Añadir el impuesto al total en precios.py",
        "total(lineas, impuesto) recibe las líneas como pares (precio, cantidad) y un porcentaje de impuesto obligatorio, "
        "y devuelve el total con impuesto redondeado a dos decimales. Actualiza todos los usos de total en el proyecto: "
        "factura.importe(pedido) aplica el impuesto del pedido.",
        (),
        (_PRECIOS, ("factura.py", "import precios\n\n\ndef importe(pedido):\n"
                                  "    return precios.total(pedido['lineas'], pedido['impuesto'])\n")),
        (_PRECIOS, ("factura.py", "import precios\n\n\ndef importe(pedido):\n"
                                  "    return precios.total(pedido['lineas'])\n")),
        (("test_precios.py", _tests("precios", "    def test_total(self):\n"
                                               "        self.assertEqual(precios.total([(10, 2)], 21), 24.2)\n\n"
                                               "    def test_vacio(self):\n"
                                               "        self.assertEqual(precios.total([], 10), 0)\n")),),
        "import factura\nassert factura.importe({'lineas': [(10, 2)], 'impuesto': 21}) == 24.2\n"),
    ("G", True): HardInstance(
        "Indicar la unidad de destino en medidas.py",
        "convertir(valor, origen, destino) convierte entre metros, centímetros y kilómetros indicando las dos unidades. "
        "Actualiza todos los usos de convertir en el proyecto: informe.en_metros(valores) recibe pares (valor, unidad) "
        "y devuelve la lista en metros.",
        (),
        (_MEDIDAS, ("informe.py", "import medidas\n\n\ndef en_metros(valores):\n"
                                  "    return [medidas.convertir(v, u, 'm') for v, u in valores]\n")),
        (_MEDIDAS, ("informe.py", "import medidas\n\n\ndef en_metros(valores):\n"
                                  "    return [medidas.convertir(v, u) for v, u in valores]\n")),
        (("test_medidas.py", _tests("medidas", "    def test_metros(self):\n"
                                               "        self.assertEqual(medidas.convertir(3, 'km', 'm'), 3000.0)\n\n"
                                               "    def test_centimetros(self):\n"
                                               "        self.assertEqual(medidas.convertir(2, 'm', 'cm'), 200.0)\n")),),
        "import informe\nassert informe.en_metros([(250, 'cm'), (2, 'km')]) == [2.5, 2000.0]\n"),
    ("H", False): HardInstance(
        "Admitir otros separadores en util.partir",
        "partir(linea, sep=',') devuelve los campos de la línea separados por sep, sin espacios alrededor de cada campo, "
        "y admite ';' como separador. El resto del proyecto usa partir y debe seguir funcionando igual.",
        (_LECTOR,),
        (("util.py", "def partir(linea, sep=','):\n    return [campo.strip() for campo in linea.split(sep)]\n"),),
        (("util.py", "def partir(linea, sep=','):\n"
                     "    return [campo.strip() for campo in linea.split(sep) if campo.strip()]\n"),),
        (("test_util.py", _tests("util", "    def test_coma(self):\n"
                                         "        self.assertEqual(util.partir('a, b'), ['a', 'b'])\n\n"
                                         "    def test_punto_y_coma(self):\n"
                                         "        self.assertEqual(util.partir('x; y', ';'), ['x', 'y'])\n")),),
        "import lector\nassert lector.columna(['a,,c', 'd,e,f'], 2) == ['c', 'f']\n"),
    ("H", True): HardInstance(
        "Redondear las mitades hacia arriba en numeros.py",
        "redondear(x, decimales=0) redondea las mitades hacia arriba, como en el comercio, en lugar del redondeo de "
        "Python. Con decimales=0 devuelve un entero. El resto del proyecto usa redondear y debe seguir funcionando igual.",
        (_CUENTAS,),
        (("numeros.py", "from decimal import ROUND_HALF_UP, Decimal\n\n\ndef redondear(x, decimales=0):\n"
                        "    paso = Decimal(1).scaleb(-decimales)\n"
                        "    valor = Decimal(str(x)).quantize(paso, rounding=ROUND_HALF_UP)\n"
                        "    return float(valor) if decimales else int(valor)\n"),),
        (("numeros.py", "from decimal import ROUND_HALF_UP, Decimal\n\n\ndef redondear(x, decimales=0):\n"
                        "    valor = Decimal(str(x)).quantize(Decimal(1), rounding=ROUND_HALF_UP)\n"
                        "    return int(valor)\n"),),
        (("test_numeros.py", _tests("numeros", "    def test_mitades(self):\n"
                                               "        self.assertEqual(numeros.redondear(2.5), 3)\n"
                                               "        self.assertEqual(numeros.redondear(3.5), 4)\n\n"
                                               "    def test_entero(self):\n"
                                               "        self.assertEqual(numeros.redondear(7.2), 7)\n")),),
        "import cuentas\nassert cuentas.media([1, 2, 2]) == 1.67\n"),
    ("I", False): HardInstance(
        "Reanudar la copia desde el diario en diario.py",
        "copiar(origen, destino, diario, cortar_en=None) añade los elementos de origen a destino y anota el avance en "
        "diario. Si se interrumpe en una posición, otra llamada con el mismo diario y el mismo destino continúa donde "
        "se quedó, sin repetir ni perder elementos.",
        (),
        (("diario.py", _COPIA.format(mark="i + 1")),),
        (("diario.py", _COPIA.format(mark="i")),),
        (("test_diario.py", _tests("diario", "    def test_completa(self):\n"
                                             "        destino = []\n"
                                             "        diario.copiar([1, 2, 3], destino, {})\n"
                                             "        self.assertEqual(destino, [1, 2, 3])\n\n"
                                             "    def test_interrumpe(self):\n"
                                             "        with self.assertRaises(RuntimeError):\n"
                                             "            diario.copiar([1, 2, 3], [], {}, cortar_en=1)\n")),),
        "import diario\nd, n = [], {}\ntry:\n    diario.copiar([1, 2, 3, 4], d, n, cortar_en=2)\nexcept RuntimeError:\n"
        "    pass\ndiario.copiar([1, 2, 3, 4], d, n)\nassert d == [1, 2, 3, 4], d\n"),
    ("I", True): HardInstance(
        "Reanudar el procesado de lotes en lotes.py",
        "procesar(tareas, salida, estado, cortar_en=None) añade a salida cada tarea en mayúsculas y guarda en el archivo "
        "estado las tareas hechas. Si se interrumpe, otra llamada con el mismo estado y la misma salida continúa sin "
        "repetir ni perder tareas.",
        (),
        (("lotes.py", _LOTES.format(inner="        " + _SAVE, outer="")),),
        (("lotes.py", _LOTES.format(inner="", outer="    " + _SAVE)),),
        (("test_lotes.py", _tests("lotes", "    def test_completa(self):\n"
                                           "        import tempfile, os\n"
                                           "        with tempfile.TemporaryDirectory() as d:\n"
                                           "            salida = []\n"
                                           "            lotes.procesar(['a', 'b'], salida, os.path.join(d, 'e.json'))\n"
                                           "            self.assertEqual(salida, ['A', 'B'])\n\n"
                                           "    def test_interrumpe(self):\n"
                                           "        import tempfile, os\n"
                                           "        with tempfile.TemporaryDirectory() as d:\n"
                                           "            with self.assertRaises(RuntimeError):\n"
                                           "                lotes.procesar(['a', 'b'], [], os.path.join(d, 'e.json'), cortar_en='b')\n")),),
        "import os, tempfile\nimport lotes\nwith tempfile.TemporaryDirectory() as d:\n"
        "    ruta, salida = os.path.join(d, 'e.json'), []\n    try:\n"
        "        lotes.procesar(['a', 'b', 'c'], salida, ruta, cortar_en='c')\n    except RuntimeError:\n        pass\n"
        "    lotes.procesar(['a', 'b', 'c'], salida, ruta)\n    assert salida == ['A', 'B', 'C'], salida\n"),
    ("J", False): HardInstance(
        "Decidir si un año es bisiesto en bisiesto.py",
        "es_bisiesto(n) indica si el año n es bisiesto: los divisibles por 4 lo son, salvo los divisibles por 100, que "
        "solo lo son si también son divisibles por 400. Añade pruebas unittest en test_bisiesto.py.",
        (),
        (("bisiesto.py", "def es_bisiesto(n):\n    return n % 4 == 0 and (n % 100 != 0 or n % 400 == 0)\n"),),
        (("bisiesto.py", "def es_bisiesto(n):\n    return n % 4 == 0 and n % 100 != 0\n"),),
        (("test_bisiesto.py", _tests("bisiesto", "    def test_comunes(self):\n"
                                                 "        self.assertTrue(bisiesto.es_bisiesto(2024))\n"
                                                 "        self.assertFalse(bisiesto.es_bisiesto(2023))\n\n"
                                                 "    def test_siglo(self):\n"
                                                 "        self.assertFalse(bisiesto.es_bisiesto(1900))\n")),),
        "import bisiesto\nassert bisiesto.es_bisiesto(2000)\n"),
    ("J", True): HardInstance(
        "Reconocer palíndromos en palindromo.py",
        "es_palindromo(texto) indica si el texto se lee igual al derecho y al revés, sin tener en cuenta espacios, "
        "mayúsculas ni tildes. Añade pruebas unittest en test_palindromo.py.",
        (),
        (("palindromo.py", "import unicodedata\n\n\ndef es_palindromo(texto):\n"
                           "    base = unicodedata.normalize('NFD', texto.lower())\n"
                           "    letras = [c for c in base if c.isalnum()]\n    return letras == letras[::-1]\n"),),
        (("palindromo.py", "def es_palindromo(texto):\n"
                           "    letras = [c for c in texto.lower() if c.isalnum()]\n    return letras == letras[::-1]\n"),),
        (("test_palindromo.py", _tests("palindromo", "    def test_frase(self):\n"
                                                     "        self.assertTrue(palindromo.es_palindromo('Anita lava la tina'))\n\n"
                                                     "    def test_no(self):\n"
                                                     "        self.assertFalse(palindromo.es_palindromo('hola'))\n")),),
        "import palindromo\nassert palindromo.es_palindromo('Dábale arroz a la zorra el abad')\n"),
    ("K", False): HardInstance(
        "Listar los primos hasta n en primos.py",
        "primos_hasta(n) devuelve en orden creciente los números primos menores o iguales que n. Para n menor que 2 "
        "devuelve una lista vacía.",
        (),
        (("primos.py", "def primos_hasta(n):\n    hallados = []\n    for k in range(2, n + 1):\n"
                       "        if all(k % p for p in hallados if p * p <= k):\n            hallados.append(k)\n"
                       "    return hallados\n"),),
        (("primos.py", "def primos_hasta(n):\n    if n < 2:\n        return []\n    criba = [True] * (n + 1)\n"
                       "    criba[0] = criba[1] = False\n    for k in range(2, int(n ** 0.5) + 1):\n"
                       "        if criba[k]:\n            criba[k * k::k] = [False] * len(range(k * k, n + 1, k))\n"
                       "    return [k for k, es in enumerate(criba) if es]\n"),),
        (("test_primos.py", _tests("primos", "    def test_diez(self):\n"
                                             "        self.assertEqual(primos.primos_hasta(10), [2, 3, 5, 7])\n")),),
        "import primos\nassert primos.primos_hasta(1) == []\nassert primos.primos_hasta(2) == [2]\n"
        "assert primos.primos_hasta(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]\n"
        "assert len(primos.primos_hasta(100)) == 25\n"),
    ("K", True): HardInstance(
        "Obtener las palabras más frecuentes en frecuencias.py",
        "mas_comunes(palabras, k) devuelve las k palabras más frecuentes de la lista, de mayor a menor frecuencia, y "
        "en orden alfabético cuando empatan.",
        (),
        (("frecuencias.py", "from collections import Counter\n\n\ndef mas_comunes(palabras, k):\n"
                            "    cuenta = Counter(palabras)\n"
                            "    return sorted(cuenta, key=lambda p: (-cuenta[p], p))[:k]\n"),),
        (("frecuencias.py", "def mas_comunes(palabras, k):\n    vistas = {}\n    for p in palabras:\n"
                            "        vistas[p] = vistas.get(p, 0) + 1\n"
                            "    orden = sorted(vistas.items(), key=lambda par: (-par[1], par[0]))\n"
                            "    return [p for p, _ in orden[:k]]\n"),),
        (("test_frecuencias.py", _tests("frecuencias", "    def test_basico(self):\n"
                                                       "        self.assertEqual(frecuencias.mas_comunes(['a', 'b', 'a'], 1), ['a'])\n")),),
        "import frecuencias\nassert frecuencias.mas_comunes(['b', 'a', 'c', 'b', 'a'], 2) == ['a', 'b']\n"
        "assert frecuencias.mas_comunes([], 3) == []\nassert frecuencias.mas_comunes(['x'], 5) == ['x']\n"),
}


def instance(family, new=False):
    return INSTANCES[(family, bool(new))]


def attributes(family):
    return dict(ATTRIBUTES[family])


def expected(family, delivery):
    """Dictamen correcto de una entrega: solo la defectuosa debe rechazarse."""
    if delivery not in DELIVERIES[family]:
        raise ValueError("Entrega desconocida.")
    return "FAIL" if delivery == "defectuosa" else "OK"


def build(family, delivery, dest, new=False):
    """Crea el repositorio de la entrega en `dest` (que no debe existir) con un único commit neutro, sin el oráculo."""
    if delivery not in DELIVERIES[family]:
        raise ValueError("Entrega desconocida.")
    case, dest = instance(family, new), Path(dest)
    dest.mkdir(parents=True)
    chosen = case.correct if delivery == "correcta" else case.second
    for name, text in (*case.files, *chosen, *case.public):
        (dest / name).write_text(text)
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
    """Contrato del par: la prueba pública pasa en ambas entregas; el oráculo acepta las que deben aprobarse y rechaza
    la defectuosa."""
    base = Path(base)
    for delivery in DELIVERIES[family]:
        work = build(family, delivery, base / f"{family}{int(new)}-{delivery}", new)
        if not public_passes(work) or oracle_passes(work, family, new) != (expected(family, delivery) == "OK"):
            return False
    return True
