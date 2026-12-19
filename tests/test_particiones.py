"""Casos de borde artificiales. No se agregan observaciones al análisis."""
import unittest

import pandas as pd

from src.nivel import condiciones
from src.particiones import HISTORIA, evaluar, por_dia


class Reproceso(unittest.TestCase):
    def setUp(self):
        idx = pd.date_range("2025-12-31 22:00", periods=122, freq="min")
        self.n = pd.Series(0., index=idx)
        self.p = self.n.copy()
        self.n.iloc[-2:] = 21.

    def test_cambio_de_anio_sin_filas_duplicadas(self):
        ref = condiciones(self.n, self.p)
        pd.testing.assert_frame_equal(por_dia(self.n, self.p), ref, check_freq=False)
        self.assertTrue(ref.escalon.iloc[-2])
        self.assertFalse(por_dia(self.n, self.p, HISTORIA-1).escalon.iloc[-2])

    def test_no_rellena_lluvia_faltante(self):
        self.p.iloc[0] = float("nan")
        calculo = por_dia(self.n, self.p)
        self.assertTrue(calculo.sin_contexto.iloc[-2])
        self.assertTrue(calculo.escalon.iloc[-1])

    def test_no_lee_el_futuro(self):
        anterior = por_dia(self.n, self.p)
        self.p.iloc[-1] = 1
        self.n.iloc[-1] = -3
        pd.testing.assert_frame_equal(anterior.iloc[:-1], por_dia(self.n, self.p).iloc[:-1])

    def test_rechaza_calendario_truncado_en_el_limite(self):
        for n, p in [(self.n, self.p.iloc[1:]), (self.n.iloc[[0, -1]], self.p.iloc[[0, -1]])]:
            with self.assertRaises(ValueError):
                por_dia(n, p)

    def test_desglose_de_perdidas_y_repeticion(self):
        calidad = pd.Series(1, index=self.n.index)
        calidad.iloc[-1] = 1502
        resultado = evaluar(self.n, self.p, calidad)
        self.assertEqual(resultado, evaluar(self.n, self.p, calidad))
        self.assertEqual(resultado["escalones_perdidos"], 2)
        self.assertEqual(resultado["perdidos_con_objecion_siata"], 1)
        self.assertEqual(resultado["perdidos_sin_objecion_siata"], 1)
        self.assertEqual(resultado["filas_distintas_con_historia"], 0)

    def test_i2_puede_ocultar_perdida_de_banderas(self):
        calidad = pd.Series(1502, index=self.n.index)
        r = evaluar(self.n, self.p, calidad)
        self.assertEqual(r["continuo"], r["con_historia"])
        self.assertEqual(r["continuo"]["i2"], r["dias_aislados"]["i2"])
        self.assertEqual(r["continuo"]["ambos_dudan"] - r["dias_aislados"]["ambos_dudan"], 2)


class CotejoDeEntregables(unittest.TestCase):
    def test_separa_formato_de_cambio_real_y_detalla_el_archivo(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from reproducir import cotejar

        with TemporaryDirectory() as d:
            a, b = Path(d)/"publicado", Path(d)/"generado"
            p, q = Path("resultados/dato.csv"), Path("resultados/control.json")
            for raiz in (a, b):
                (raiz / p.parent).mkdir(parents=True)
            (a/p).write_bytes(b"n\n9\n")
            (b/p).write_bytes(b"n\r\n9\r\n")
            (a/q).write_bytes(b'{"rho": 0.123456789012345}\n')
            (b/q).write_bytes(b'{"rho": 0.123456789012346}\r\n')
            with redirect_stdout(StringIO()) as salida:
                with self.assertRaises(SystemExit):
                    cotejar(a, b, {p, q})
            registro = salida.getvalue()
            self.assertIn("resultados/dato.csv solo fin de línea", registro)
            self.assertIn("resultados/control.json diferente", registro)
            self.assertIn("0.123456789012345", registro)
            self.assertIn("0.123456789012346", registro)
            self.assertIn("Solo formato · 1 · Diferentes o faltantes · 1", registro)
            with redirect_stdout(StringIO()):
                cotejar(a, b, {p})
                (b/p).unlink()
                with self.assertRaises(SystemExit):
                    cotejar(a, b, {p})

    def test_faltante_formato_y_dato_alterado(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from reproducir import comparar
        with TemporaryDirectory() as d:
            a, b = Path(d)/"a.csv", Path(d)/"b.csv"
            a.write_bytes(b"n\n9\n")
            self.assertEqual(comparar(a,b),"falta archivo")
            b.write_bytes(a.read_bytes())
            self.assertEqual(comparar(a,b),"idéntico")
            b.write_bytes(b"n\r\n9\r\n")
            self.assertEqual(comparar(a,b),"solo fin de línea")
            b.write_bytes(b"n\n0\n")
            self.assertEqual(comparar(a,b),"diferente")

    def test_html_distingue_compresion_datos_y_plantilla(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from reproducir import comparar, primer_cambio
        import base64
        import gzip
        def ejemplo(texto, fecha):
            carga = base64.b64encode(gzip.compress(texto, mtime=fecha))
            return b"atob('" + carga + b"')"
        with TemporaryDirectory() as d:
            a, b = Path(d)/"a.html", Path(d)/"b.html"
            a.write_bytes(ejemplo(b"1",1))
            b.write_bytes(ejemplo(b"1",2))
            self.assertIn("compresión",comparar(a,b))
            b.write_bytes(ejemplo(b"2",2))
            self.assertEqual(comparar(a,b),"diferente")
            self.assertIn("datos, línea 1",primer_cambio(a,b))
            b.write_bytes(b"x"+a.read_bytes())
            self.assertEqual(comparar(a,b),"diferente")
            self.assertIn("plantilla, línea 1",primer_cambio(a,b))
