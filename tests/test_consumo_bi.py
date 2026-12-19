"""Contrato del agregado de BI, con casos artificiales sin datos de la red."""
import unittest

import pandas as pd

from src.consumo_bi import conciliar


def ejemplo():
    filas = []
    for mes, n, aptos in [("2026-01", 2, 1), ("2026-02", 8, 8), ("Periodo", 10, 9)]:
        filas.append(dict(version="0.3", estacion="803", variable="nivel", periodo=mes,
                          esperados=n, presentes=n, n=n, ambos_sin=aptos, sin_par=0,
                          d_propia=0, d_proveedor=n-aptos, ambos_dudan=0,
                          tiempo_real=0, base_i3=0, i1a=100., i2=100*aptos/n, i3=float("nan")))
    return pd.DataFrame(filas)


class ConsumoBI(unittest.TestCase):
    def test_recalcula_por_base_y_excluye_total(self):
        mensual, total = conciliar(ejemplo())
        self.assertEqual(len(mensual), 2)
        self.assertEqual(total.n.iloc[0], 10)
        self.assertEqual(mensual.i2.mean(), 75)
        self.assertEqual(100 * total.ambos_sin.iloc[0] / total.n.iloc[0], 90)

    def test_rechaza_duplicados(self):
        df = ejemplo()
        with self.assertRaises(ValueError):
            conciliar(pd.concat([df, df.iloc[[0]]]))

    def test_detecta_total_inconsistente(self):
        df = ejemplo()
        df.loc[2, "i2"] = 75.
        with self.assertRaises(AssertionError):
            conciliar(df)
