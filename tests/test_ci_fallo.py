"""Prueba que falla a propósito para validar SPEC-019-AC-002. Se revierte antes de cerrar."""
import unittest


class FalloIntencionado(unittest.TestCase):
    def test_falla_a_proposito(self):
        self.fail("Fallo intencionado de SPEC-019-AC-002")
