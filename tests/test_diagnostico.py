"""Casos mínimos independientes de los archivos restringidos."""
import unittest
import numpy as np
import pandas as pd
from src.diagnostico import ciclos, diagnosticar, LINEALES, matriz_367, tramo_continuo


class Diagnostico(unittest.TestCase):
    def test_no_comprime_hueco_del_reloj(self):
        horas = pd.date_range("2026-01-01", periods=8, freq="h").delete(3)
        y = pd.Series(np.arange(len(horas)), index=horas)
        self.assertEqual(tramo_continuo(y).tolist(), [3, 4, 5, 6])
        with self.assertRaises(ValueError):
            diagnosticar(y, "t")

    def test_stl_reconstruye_y_rezagos(self):
        t = pd.date_range("2026-01-01", periods=240, freq="h")
        y = pd.Series(np.sin(t.hour/4) + np.arange(len(t))*.001 +
                      np.random.default_rng(3).normal(0, .05, len(t)), index=t)
        c, r = diagnosticar(y, "t")
        np.testing.assert_allclose(c.tendencia + c.diaria + c.resto, y, atol=1e-10)
        self.assertEqual(len(r), 48)
        self.assertAlmostEqual(r.acf_serie[1], r.pacf_serie[1])

    def test_semana_no_trata_un_dia_incompleto_como_seco(self):
        t = pd.date_range("2026-01-05", periods=24*8, freq="h")
        y = pd.Series(1., index=t)
        y.iloc[2] = np.nan
        hora, semana = ciclos(y, "p1")
        self.assertEqual(hora.n[2], 7)
        self.assertEqual(semana.n[0], 1)
        self.assertEqual(semana.valor[0], 24.)

    def test_matriz_sin_angulos_y_con_soporte_comun(self):
        t = pd.date_range("2026-01-01", periods=24*8, freq="h")
        x = pd.DataFrame({v: np.arange(len(t)) for v in LINEALES}, index=t)
        x["dv"] = 359.
        x.loc[t[5], "h"] = np.nan
        r = matriz_367(x)
        self.assertEqual(r["n"], len(x)-1)
        self.assertNotIn("dv", r["columnas"])
        for key in ("original", "sin_ciclo"):
            np.testing.assert_allclose(r[key], np.ones((6,6)))
