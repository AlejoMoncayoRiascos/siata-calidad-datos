"""Esta prueba de integración solo se ejecuta donde estén los cuatro CSV."""
from hashlib import sha256
from pathlib import Path
import unittest

from src.reglas import HUELLAS, REDES, leer


class Entradas(unittest.TestCase):
    @unittest.skipUnless(Path("data/raw").is_dir(), "Los originales son privados")
    def test_integridad_antes_y_despues_de_leer(self):
        for codigo, huella in HUELLAS.items():
            with self.subTest(estacion=codigo):
                red, _, filas, _ = REDES[codigo]
                ruta = Path("data/raw") / f"Estacion_{red}_{codigo}_2025-12-01_2026-04-30.csv"
                self.assertEqual(sha256(ruta.read_bytes()).hexdigest(), huella)
                self.assertEqual(len(leer(codigo)), filas)
                self.assertEqual(sha256(ruta.read_bytes()).hexdigest(), huella)
