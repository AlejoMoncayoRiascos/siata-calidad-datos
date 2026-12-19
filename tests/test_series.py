import unittest
import numpy as np
import pandas as pd
from src.series import agregar, pronosticos
from src.nivel import condiciones


class Series(unittest.TestCase):
    def test_hueco_lluvia(self):
        x = pd.Series(0., index=pd.date_range('2026-01-01',periods=120,freq='min'))
        x.iloc[0] = np.nan
        self.assertTrue(pd.isna(agregar(x,'p1').iloc[0]))
        self.assertEqual(agregar(x,'p1').iloc[1],0)

    def test_norte(self):
        x = pd.Series([359.,1.]*30,index=pd.date_range('2026-01-01',periods=60,freq='min'))
        self.assertAlmostEqual(agregar(x,'dv').iloc[0] % 360,0)

    def test_sin_futuro(self):
        y = pd.Series(np.arange(240.))
        a = pronosticos(y,'t')
        y.iloc[210:] = 10000.
        pd.testing.assert_frame_equal(a.iloc[:211],pronosticos(y,'t').iloc[:211])

    def test_sensibilidad(self):
        x = pd.Series([-2.5,-2.],index=pd.date_range('2026-01-01',periods=2,freq='min'))
        self.assertEqual(condiciones(x,x,limite=-2).negativo.sum(),1)
        self.assertEqual(condiciones(x,x,limite=-3).negativo.sum(),0)
