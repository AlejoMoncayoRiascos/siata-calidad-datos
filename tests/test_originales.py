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

    @unittest.skipUnless(Path("data/raw").is_dir(), "Los originales son privados")
    def test_perturbar_abril_no_cambia_el_pasado_de_las_cuatro_series(self):
        import pandas as pd
        from src.series import agregar, INDICE
        from src.pronostico import evaluar, ajustar

        for codigo, variable in ((35, "p1"), (803, "nivel"), (367, "t"), (6004, "radiacion")):
            with self.subTest(variable=variable):
                x = leer(codigo)[variable]
                x.index = x.index.floor("min")
                y = agregar(x[~x.index.duplicated(False)].reindex(INDICE), variable)
                corte = "2026-04-15 12:00"
                alterada = y.copy()
                alterada.loc[corte:] += 100.
                # Conservar el calendario y los faltantes. Alterar únicamente la copia en memoria.
                base, nueva = (evaluar(serie, variable) for serie in (y, alterada))
                pd.testing.assert_frame_equal(base[0].loc[:corte], nueva[0].loc[:corte])
                for a, b in zip(base[1], nueva[1], strict=True):
                    for campo in ("modelo", "elegido", "mae_febrero", "escala"):
                        self.assertEqual(a[campo], b[campo])
                for a, b in zip(ajustar(y, variable), ajustar(alterada, variable), strict=True):
                    pd.testing.assert_frame_equal(a.loc[:corte], b.loc[:corte])
