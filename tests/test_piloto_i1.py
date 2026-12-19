import unittest
import numpy as np
import pandas as pd
from src.piloto_i1 import semaforo, contexto, recuento, ensayo


class CasosI1(unittest.TestCase):
    def test_misma_cobertura(self):
        x = np.ones(120,bool)
        x[[0,20,40,70,71,72]] = False
        t = semaforo(x,np.zeros(120))
        self.assertEqual(t.I1a_pct.tolist(),[95,95])
        self.assertEqual(t.I1b_min.tolist(),[1,3])
        self.assertEqual(t.estado.tolist(),['alerta','crítico'])
        self.assertEqual(t.causa.tolist(),['I1a+I1b','I1b'])

    def test_cruce_horas(self):
        x = np.ones(120,bool)
        x[58:61] = False
        t = semaforo(x,np.zeros(120))
        self.assertEqual(t.I1b_min.tolist(),[2,3])
        self.assertTrue(t.I1c_pct.isna().all())

    def test_ventana_estricta(self):
        p = pd.Series([1.,0.,0.,0.,0.])
        q = pd.Series([1,1,1,1,1])
        self.assertEqual(contexto(p,q,3).tolist(),[-1,1,1,1,0])
        q[0] = 2
        self.assertEqual(contexto(p,q,3).tolist(),[-1,-1,-1,-1,0])

    def test_sin_contexto(self):
        x = np.ones(60,bool)
        t = semaforo(x,-np.ones(60))
        self.assertEqual(t.estado.iloc[0],'por verificar')
        self.assertTrue(t.I1c_pct.isna().all())

    def test_activacion_c_y_episodios(self):
        x = np.ones(120,bool)
        x[[10,80]] = False
        t = semaforo(x,np.ones(120))
        self.assertEqual(t.causa.tolist(),['I1c','I1c'])
        self.assertEqual(recuento(t)['episodios_criticos'],1)

    def test_comparar_sin_futuro(self):
        x = np.ones(120,bool)
        antes = semaforo(x,np.zeros(120))
        x[60:] = False
        despues = semaforo(x,np.zeros(120))
        pd.testing.assert_series_equal(antes.iloc[0],despues.iloc[0])

    def test_error_conocido(self):
        d = pd.DataFrame(dict(valor=np.ones(60),calidad=1,unica=True))
        for r in ensayo(d,'valor','suma'):
            self.assertEqual(r['p99'],r['faltantes'])
