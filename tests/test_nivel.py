import unittest
import pandas as pd
import numpy as np
from src.nivel import condiciones, motivo


class Perfil(unittest.TestCase):
    def setUp(self):
        self.x=pd.Series(0.,index=pd.date_range('2026-03-01',periods=121,freq='min'))
        self.p=self.x.copy()
        self.x.iloc[-1]=21

    def ultimo(self):
        return motivo(condiciones(self.x,self.p)).iloc[-1]

    def test_precipitacion_excluye_actual(self):
        self.p.iloc[-1]=.254
        self.assertEqual(self.ultimo(),'ESCALON_SECO')
        self.p.iloc[0]=.254
        self.assertEqual(self.ultimo(),'')

    def test_precedencia(self):
        self.x.iloc[-11]=60
        for x,m in [(301,'RANGO'),(-11,'RANGO'),(-2.1,'NEGATIVO'),(-2,''),(-.1,''),(0,'ESCALON_SECO')]:
            self.x.iloc[-1]=x
            self.assertEqual(self.ultimo(),m)

    def test_huecos(self):
        self.x.iloc[-2]=np.nan
        self.assertEqual(self.ultimo(),'')
        self.assertTrue(condiciones(self.x,self.p).sin_contexto.iloc[-1])
        self.x.iloc[-2]=0
        self.p.iloc[-2]=np.nan
        self.assertEqual(self.ultimo(),'')
        self.x.iloc[-1]=-3
        self.assertEqual(self.ultimo(),'NEGATIVO')

    def test_salto_estricto(self):
        self.x.iloc[-1]=20.00001
        self.assertEqual(self.ultimo(),'')
