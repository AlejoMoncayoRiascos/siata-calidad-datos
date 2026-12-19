import unittest
import numpy as np
import pandas as pd
from src.series import agregar
from src.pronostico import referencias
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
        a = referencias(y,'t')
        y.iloc[210:] = 10000.
        pd.testing.assert_frame_equal(a.iloc[:211],referencias(y,'t').iloc[:211])

    def test_sensibilidad(self):
        x = pd.Series([-2.5,-2.],index=pd.date_range('2026-01-01',periods=2,freq='min'))
        self.assertEqual(condiciones(x,x,limite=-2).negativo.sum(),1)
        self.assertEqual(condiciones(x,x,limite=-3).negativo.sum(),0)


class Pronostico(unittest.TestCase):
    def test_error_de_intervalo(self):
        from src.pronostico import puntuacion
        y = pd.Series([-1., 0., 1., 3.])
        self.assertEqual(puntuacion(y, y*0, y*0+2).tolist(), [22., 2., 2., 22.])

    def test_banda_sin_hora_actual(self):
        from src.pronostico import banda
        y = pd.Series(1., index=pd.date_range('2026-03-01', periods=105, freq='h'))
        y.iloc[-1] = 1000.
        b = banda(y, y*0, 'p1')
        self.assertTrue(b.superior.iloc[:100].isna().all())
        self.assertEqual(b.iloc[-1].tolist(), [0., 0., 1.])

    def test_noche_no_hereda_error_diurno(self):
        from src.pronostico import banda
        i = pd.date_range('2026-03-01', periods=400, freq='h')
        y = pd.Series(np.where((i.hour>=11)&(i.hour<=22), 120., 0.), index=i)
        b = banda(y, y*0, 'radiacion').tail(24)
        np.testing.assert_array_equal(b.superior, y.tail(24))
        self.assertTrue(b.inferior.eq(0).all())

    def test_no_fuga_ajuste_seleccion_y_calibracion(self):
        from src.pronostico import ajustar, evaluar
        i = pd.date_range('2025-12-01','2026-04-03',freq='h')
        y = pd.Series(np.sin(np.arange(len(i))/4.), index=i)
        corte = '2026-04-02 03:00'
        alterada = y.copy()
        alterada.loc[corte:] = 999.
        a, b = (ajustar(x,'t')[0] for x in (y,alterada))
        pd.testing.assert_frame_equal(a.loc[:corte], b.loc[:corte])
        f, g = (evaluar(x,'t')[0] for x in (y,alterada))
        pd.testing.assert_frame_equal(f.loc[:corte], g.loc[:corte])
        self.assertTrue(f.loc[:'2026-03'].isna().all().all())

    def test_hueco_no_se_salta_en_rezagos(self):
        from src.pronostico import ajustar
        i = pd.date_range('2025-12-01','2026-04-04',freq='h')
        y = pd.Series(np.where(np.arange(len(i)) % 10, 0., 1.), index=i)
        y.loc['2026-04-01 00:00'] = np.nan
        pred, prob = ajustar(y,'p1')
        for t in ['2026-04-01 01:00','2026-04-02 00:00']:
            self.assertTrue(pred.loc[t].isna().all())
        self.assertTrue(prob.dos_partes.dropna().between(0,1).all())
        self.assertTrue(pred.dos_partes.dropna().ge(0).all())
