import unittest
import numpy as np
import pandas as pd
from src.series import agregar, picos_viento
from src.contrastes import relacion_solar
from src.pronostico import referencias
from src.nivel import condiciones


class Series(unittest.TestCase):
    def test_hueco_lluvia(self):
        x = pd.Series(0., index=pd.date_range('2026-01-01',periods=120,freq='min'))
        x.iloc[0] = np.nan
        self.assertTrue(pd.isna(agregar(x,'p1').iloc[0]))
        self.assertEqual(agregar(x,'p1').iloc[1],0)

    def test_media_pico_y_hora_incompleta(self):
        x = pd.Series(1., index=pd.date_range('2026-01-01',periods=120,freq='min'))
        x.iloc[[5,59,77]] = 13.47
        x.iloc[90] = np.nan
        p = picos_viento(x)
        self.assertEqual(p.iloc[0].minuto_pico,'00:05')
        self.assertEqual(p.iloc[0].pico_vv,13.47)
        self.assertGreater(p.iloc[0].pico_vv,agregar(x,'vv').iloc[0])
        self.assertTrue(p.iloc[1].isna().all())

    def test_reloj_y_rezago_no_saltan_huecos(self):
        horas = pd.date_range('2026-01-02',periods=96,freq='h')
        x = pd.Series(np.random.default_rng(7).normal(size=96),index=horas)
        t = x.shift(freq='-4h').drop(horas[18])
        tabla = pd.concat([x.rename('radiacion'),t.rename('t')],axis=1)
        datos = tabla.rename_axis('hora').reset_index().melt('hora',var_name='variable',value_name='valor')
        filas = list(relacion_solar(datos))
        self.assertEqual(len(filas),8)
        hallazgo = max(filas,key=lambda fila:fila['rho'])
        self.assertEqual((hallazgo['sumar_h_a_reloj_367'],hallazgo['rezago_h']),(5,1))
        self.assertEqual(hallazgo['n'],95)
        self.assertAlmostEqual(hallazgo['rho_sin_ciclo'],1.)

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
    def test_ciclo_preserva_simetrias_sin_confundir_horas(self):
        from src.pronostico import ciclo_horario
        reloj = pd.date_range('2025-12-31', periods=48, freq='h')
        seno, coseno = ciclo_horario(reloj)
        horas = np.arange(24)
        np.testing.assert_array_equal(seno[:24], seno[(12 - horas) % 24])
        np.testing.assert_array_equal(coseno[:24], coseno[(-horas) % 24])
        for eje in (seno, coseno):
            self.assertEqual(len(np.unique(eje)), 13)
            np.testing.assert_array_equal(eje[:24], eje[24:])
        self.assertEqual(len(set(zip(seno, coseno))), 24)
        np.testing.assert_array_equal(seno[:24:6], [0., 1., 0., -1.])
        np.testing.assert_array_equal(coseno[:24:6], [1., 0., -1., 0.])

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


class Suavizado(unittest.TestCase):
    def test_ets_usa_nivel_previo_y_reanuda_sin_imputar(self):
        from src.pronostico import ets_ann
        i = pd.date_range("2026-01-31 20:00", periods=9, freq="h")
        y = pd.Series([2., 2., 2., 2., 4., np.nan, 6., 8., 10.], index=i)
        pred, alfas = ets_ann(y)
        a = alfas["2026-02"]
        self.assertAlmostEqual(pred.iloc[4], 2.)
        self.assertAlmostEqual(pred.iloc[5], 2. + 2.*a)
        self.assertTrue(pd.isna(pred.iloc[6]))
        self.assertAlmostEqual(pred.iloc[7], (1-a)*(2+2*a) + a*6.)

    def test_abril_no_decide_alfa_ni_eleccion(self):
        from src.pronostico import ets_ann, evaluar
        i = pd.date_range("2025-12-01", "2026-04-04", freq="h")
        x = pd.Series(np.cos(np.arange(len(i)) / 3) + 2., index=i)
        otra = x.copy()
        otra.loc['2026-04'] = 44.
        a, b = (ets_ann(y) for y in (x, otra))
        self.assertEqual(a[1], b[1])
        pd.testing.assert_series_equal(a[0].loc[:'2026-04-01 00:00'],
                                       b[0].loc[:'2026-04-01 00:00'])
        def seleccion(y):
            return [(m['modelo'], m['mae_febrero'], m['elegido']) for m in evaluar(y,'t')[1]]
        self.assertEqual(seleccion(x), seleccion(otra))
