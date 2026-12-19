import unittest
from datetime import timedelta
from src.completitud import medir, INICIO


def caso(filas, paso=1, duracion=60):
    datos = [dict(codigo="35", fecha_hora=(INICIO+timedelta(seconds=s)).isoformat(),
                  valor=v, calidad=q) for s, v, q in filas]
    return medir(datos, "35", INICIO, INICIO+timedelta(minutes=duracion), paso, -999)


class Pruebas(unittest.TestCase):
    def test_hora_incompleta(self):
        r = caso([(60*i, -999 if i in (26,35,59) else 0, 1) for i in range(60)])
        self.assertEqual((r["intervalos_con_fila"], r["porcentaje"]), (60,95))

    def test_colision_cero_y_duda(self):
        r = caso([(0,-999,151),(59,0,151),(60,2,1),(60,2,1),(120,0,1)],duracion=2)
        self.assertEqual((r["filas_extra"],r["intervalos_con_valor"]), (2,2))

    def test_frecuencia_cinco(self):
        r = caso([(i*300, 0, 2) for i in range(12)],paso=5)
        self.assertEqual((r["esperados"],r["porcentaje"]), (12,100))

    def test_sin_base(self):
        self.assertIsNone(caso([],duracion=0)["porcentaje"])
        self.assertEqual(caso([])["porcentaje"],0)

    def test_nulos(self):
        r = caso([(0,None,1),(60,"",1),(120,"NaN",1),(180,"inf",1)])
        self.assertEqual(r["intervalos_con_fila_sin_valor"],4)
