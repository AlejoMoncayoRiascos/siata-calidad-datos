"""Contratos entre detección, clasificación y evidencia presentada."""
import unittest
import numpy as np
import pandas as pd
from src.eventos import clasificar
from src.contrastes import km, viento_nulo


class Eventos(unittest.TestCase):
    def test_distancias(self):
        self.assertEqual(km(35,367),0)
        self.assertAlmostEqual(km(803,35),km(35,803))
        self.assertAlmostEqual(km(803,35),.24,places=2)

    def test_viento_requiere_cuatro_ceros_y_marca(self):
        m = pd.DataFrame(dict(vv=[0,0,0], vv_max=[0,0,1], dv=[0,0,0],
                              dv_max=[0,0,0], calidad=[1,1567,1567]))
        self.assertEqual(viento_nulo(m).tolist(), [False,True,False])

    def test_prioridad_y_abstencion(self):
        t = pd.DataFrame(dict(minutos=[0,53,60,60,60,60],
                              valor=[np.nan,np.nan,1,3,2,4],
                              codigos=['','','1582','','',''], propia=[0,0,0,1,0,0],
                              siata=[0,0,1,0,0,0],mad=[0,2,0,0,1,0]))
        clasificar(t,'radiacion',None,None)
        self.assertEqual(t.tipo.tolist(),['Comunicación','Adquisición','Configuración',
                                          'Sensor','Indeterminado',''])
        self.assertEqual(t.prioridad.tolist(),['Alta','Alta','Media','Media','Baja',''])

    def test_prioridad_sin_sumar_minutos_que_pueden_solaparse(self):
        from src.eventos import priorizar
        t = pd.DataFrame(dict(
            prioridad=["Media"]*7 + ["Alta", ""],
            evidencia=["Desviación estadística"]*9,
            propia=[0,0,0,0,0,30,15,0,0],
            siata=[0,0,2,29,30,0,15,0,0],
            mad=[5,6,2,0,0,0,0,1,0]))
        priorizar(t)
        self.assertEqual(t.prioridad.tolist(),
                         ["Baja","Media","Media","Media","Alta","Alta","Media","Alta",""])
        self.assertIn("aislada", t.evidencia[0])
        self.assertIn("≥30", t.evidencia[4])

    def test_sin_base_mad_y_ceros_con_indicio_especifico(self):
        from src.eventos import priorizar
        t = pd.DataFrame(dict(prioridad=["Media","Media"],
                              evidencia=["Cuatro ceros y 1567","Revisión del proveedor"],
                              propia=[0,0], siata=[1,1], mad=[np.nan,np.nan]))
        priorizar(t)
        self.assertEqual(t.prioridad.tolist(), ["Media","Baja"])
