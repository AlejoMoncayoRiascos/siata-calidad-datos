"""Ejemplos sintéticos con límites y huecos conocidos."""
import unittest
import numpy as np
import pandas as pd
from src.reglas import conformidad, lluvia, temperatura, salto, racha, solar


def serie(valores):
    return pd.Series(valores, index=pd.date_range('2026-01-01', periods=len(valores),freq='min'))


class Pruebas(unittest.TestCase):
    def test_conformidad_ejemplo(self):
        self.assertEqual(conformidad(-0.2,0.1,0.3),'CONFORME')
        self.assertEqual(conformidad(0.4,0.1,0.3),'REVISION')
        self.assertEqual(conformidad(0.41,0.1,0.3),'FUERA_DE_TOLERANCIA')
        self.assertEqual(conformidad(np.nan,0.1,0.3),'NO_EVALUABLE')
        with self.assertRaises(ValueError):
            conformidad(0.2,-0.1,0.3)

    def test_p10_incluye_igualdad(self):
        p = lluvia(serie([3.]*10+[0.]*10))
        self.assertEqual(p.ge(30).tolist(), [True,False])
        self.assertEqual(p.iloc[1],0)

    def test_p10_incompleta(self):
        self.assertTrue(lluvia(serie([4.]*9+[np.nan]+[4.]*9+[-999.])).isna().all())

    def test_cambio_de_tres(self):
        x = serie([20.1]*60+[23.1]*60)
        self.assertEqual(temperatura(x).iloc[-1],3)
        self.assertEqual(temperatura(x,False).iloc[-1],3)

    def test_sin_puentes(self):
        x = serie([20.]*60+[24.]*60+[28.]*60)
        x.iloc[92] = np.nan
        for media in [True,False]:
            self.assertTrue(temperatura(x,media).isna().all())

    def test_distinta_definicion(self):
        x = serie([20.]*60+[25.]+[20.]*59)
        self.assertLess(temperatura(x).iloc[-1],3)
        self.assertGreater(temperatura(x,False).iloc[-1],3)

    def test_racha(self):
        x = serie([20.]*121+[np.nan]+[20.]*119)
        self.assertEqual(np.flatnonzero(racha(x)).tolist(),[119])
        self.assertFalse(racha(x.dropna().drop(x.index[50])).any())

    def test_salto_separado(self):
        x = serie([-2.,18.,-4.,2.,80.]).drop(serie(range(5)).index[3])
        self.assertEqual(salto(x).gt(20).tolist(), [False,False,True,False])
        self.assertTrue(pd.isna(salto(x).iloc[-1]))

    def test_bsrn_noche(self):
        x = serie([-5.,-4.,-2.,50.,100.,101.])
        fis, rar = solar(x.index,x)
        self.assertEqual(fis.tolist(),[True,False,False,False,False,True])
        self.assertEqual(rar.tolist(),[True,True,False,False,True,True])

    def test_bsrn_mediodia(self):
        t = pd.DatetimeIndex(['2026-03-20 17:00:00'])
        self.assertFalse(any(a[0] for a in solar(t,np.array([1000.]))))
