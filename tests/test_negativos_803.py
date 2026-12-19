"""Casos sintéticos para bordes y soporte de la revisión."""
import unittest
import pandas as pd
import numpy as np
from src.negativos_803 import bandas, rachas, ventana, rho


def serie(xs):
    return pd.Series(xs, index=pd.date_range('2026-01-01',freq='min',periods=len(xs)))


class TestNegativos(unittest.TestCase):
    def test_limite(self):
        nota, rev = bandas(serie([-2.01,-2,-.1,0,1,np.nan]))
        self.assertEqual(nota.tolist(),[False,True,True,False,False,False])
        self.assertEqual(rev.tolist(),[True,False,False,False,False,False])

    def test_racha(self):
        s = serie([-1.]*360+[np.nan]+[-1.]*361)
        self.assertEqual(rachas(s.lt(0)).tolist(),[360,361])
        self.assertEqual(rachas(s.lt(0)).gt(360).sum(),1)
        with self.assertRaises(ValueError):
            rachas(s.dropna().lt(0))

    def test_incluir_actual(self):
        p=serie([0.,0.,1.])
        self.assertEqual(ventana(p,2).iloc[-1],0)
        self.assertEqual(ventana(p,2,True).iloc[-1],1)

    def test_no_convertir_a_seco(self):
        self.assertTrue(pd.isna(ventana(serie([np.nan,0.,0.]),2).iloc[-1]))

    def test_rangos(self):
        self.assertEqual(rho(pd.DataFrame({'n':[1,2,2],'t':[4,3,3]})),-1.)
        self.assertIsNone(rho(pd.DataFrame({'n':[1,1],'t':[3,4]})))
