import unittest
import pandas as pd
import numpy as np
from src.concordancia import metricas, cruce, etiquetas, mad_previo, estado
from src.nivel import condiciones
from src.indicadores import prueba_minuto, APORTADA, resumen


class Concordancia(unittest.TestCase):
    def test_cifras_aportadas(self):
        x=metricas(*APORTADA)
        self.assertEqual(x['n'],217318)
        self.assertAlmostEqual(x['kappa'],.09780424,7)

    def test_acuerdo_perfecto_y_sin_variacion(self):
        self.assertEqual(metricas(10,0,0,10)['kappa'],1)
        self.assertIsNone(metricas(10,0,0,0)['kappa'])
        self.assertIsNone(metricas(0,0,0,0)['i2'])
        self.assertIsNone(metricas(7,0,2,0)['precision'])

    def test_index(self):
        with self.assertRaises(ValueError):
            cruce(pd.Series([False]),pd.Series([True],index=[3]))

    def test_direcciones(self):
        a=cruce(pd.Series([False,False,True,True,True]),
                pd.Series([False,True,False,False,True]))
        self.assertEqual([a[k] for k in ('ambos_sin','d_proveedor','d_propia','ambos_dudan')],[1,1,2,1])
        self.assertEqual(a['i2'],20)
        self.assertEqual(a['acuerdo'],40)

    def test_tiempo_y_validez(self):
        f,t=etiquetas(803,'nivel',pd.Series([1,2,1504,2502,777]))
        self.assertEqual(f.iloc[:4].tolist(),[False,False,True,True])
        self.assertEqual(t.iloc[:4].tolist(),[True,False,True,False])
        self.assertTrue(pd.isna(f.iloc[4]) and pd.isna(t.iloc[4]))

    def test_alcance(self):
        for v,duda in [('p1',True),('p2',False)]:
            self.assertEqual(etiquetas(35,v,pd.Series([1511]))[0].iloc[0],duda)
        self.assertFalse(etiquetas(367,'t',pd.Series([1567]))[0].iloc[0])

    def test_ausencias(self):
        m=pd.DataFrame(dict(presente=[True,True,False],siata=[False,pd.NA,pd.NA],
                            propia=[False,False,pd.NA],tiempo=[True,pd.NA,pd.NA]))
        x=resumen(m)
        self.assertEqual((x['n'],x['sin_par'],x['presentes'],x['base_i3']),(1,1,2,1))

    def test_umbral(self):
        d=pd.DataFrame({'nivel':[-2.1,-2.,0.]},index=pd.date_range('2026-01-01',periods=3,freq='min'))
        self.assertEqual(prueba_minuto(803,'nivel',d,condiciones(d.nivel,d.nivel*0)).tolist(),[True,False,False])
        self.assertEqual([estado(v,'I2') for v in (98,90,89,None)],
                         ['aceptable','alerta','crítico','sin base'])

    def test_mad_previo(self):
        x=pd.Series([0.,1.,2.,100.,np.nan,3.],index=pd.date_range('2026-01-01',periods=6,freq='min'))
        z=mad_previo(x,3)
        self.assertTrue(z.iloc[:3].isna().all() and pd.isna(z.iloc[5]))
        self.assertAlmostEqual(z.iloc[3],.67448975*99)
        x.iloc[4:]=100
        self.assertEqual(z.iloc[3],mad_previo(x,3).iloc[3])
        self.assertTrue(mad_previo(x*0,3).isna().all())
