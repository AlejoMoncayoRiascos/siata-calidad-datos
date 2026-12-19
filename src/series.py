"""Del minuto a tablas horarias de la Parte 2. No se exportan lecturas individuales."""
from pathlib import Path
import numpy as np
import json
import pandas as pd

from .eventos import clasificar, comparar
from .pronostico import evaluar, estacionariedad
from .reglas import INDICE, REDES, leer
from .indicadores import minutos
from .nivel import condiciones, motivo

OUT = Path('resultados')
OBJETIVOS = ('nivel', 'p1', 't', 'radiacion')
LLUVIA = ('p1', 'p2', 'p')
DIRECCION = ('dv', 'dv_max')
UNIDADES = dict(nivel='cm', p1='mm', p2='mm', p='mm', t='°C', h='%', pr='hPa',
                vv='m/s', vv_max='m/s', dv='°', dv_max='°', radiacion='W/m²')


def agregar(x, variable):
    """Hora completa. No convertir un hueco en lluvia cero ni promedios parciales."""
    horas = x.resample('h')
    if variable in LLUVIA:
        y = horas.sum(min_count=60)
    elif variable in DIRECCION:
        rad = np.deg2rad(x.where(x.between(0, 360)))
        sen, cos = [f(rad).resample('h').mean() for f in (np.sin, np.cos)]
        y = np.degrees(np.arctan2(sen, cos)) % 360
        y = y.where((np.hypot(sen, cos) > 1e-8) & (rad.resample('h').count() == 60))
    elif variable == 'vv_max':
        y = horas.max()
    elif variable == 'nivel':
        y = horas.median()
    else:
        y = horas.mean()
    return y.where(horas.count() == 60)


def picos_viento(x):
    """Mayor vv de minuto y su primera ocurrencia, solo en horas completas."""
    bloques = x.resample("h")
    maximo = bloques.max().where(bloques.count().eq(60))
    instantes = x.index.to_series().where(x.eq(bloques.transform("max")))
    primero = instantes.resample("h").min().where(maximo.notna())
    return pd.DataFrame({"pico_vv": maximo, "minuto_pico": primero.dt.strftime("%H:%M")})


def perfil(y):
    tendencia = y.rolling(168, center=True, min_periods=120).mean()
    residuo = y - tendencia
    ciclo = residuo.groupby(y.index.hour).transform('mean')
    resto = residuo - ciclo
    return dict(p90_cambio_base=y.loc[:'2026-01'].diff().abs().quantile(.9),
                acf168_residuo=resto.autocorr(168),
                media=y.mean(), desv=y.std(), acf1=y.autocorr(1), acf24=y.autocorr(24),
                acf168=y.autocorr(168), acf24_residuo=resto.autocorr(24),
                rango_ciclo=ciclo.max()-ciclo.min(), media_dic=y.loc['2025-12'].mean(),
                media_abr=y.loc['2026-04'].mean(), ceros=int(y.eq(0).sum()))


def ejecutar():
    calibracion, contraste = [], []
    fichas, tablas, modelos, codigos, huecos = [], [], [], [], []
    p1 = leer(35).p1.reindex(INDICE)
    lluvia = leer(35)
    par = lluvia.loc[lluvia.calidad.eq(1), ['p1', 'p2']].dropna()
    mojado = par.loc[par.max(axis=1).gt(0)]
    resumen = dict(pares=len(par), rho=par.p1.rank().corr(par.p2.rank()),
                   pares_con_lluvia=len(mojado), rho_con_lluvia=mojado.p1.rank().corr(mojado.p2.rank()))
    (OUT/'relacion_35.json').write_text(json.dumps(resumen, indent=2)+'\n', encoding='utf8', newline="\n")
    for c in REDES:
        d = leer(c)
        original = pd.read_csv(next(Path('data/raw').glob(f'*_{c}_*.csv')),
                               parse_dates=['fecha_hora'])
        tiempos = original.fecha_hora
        irregulares = int(tiempos.diff().dropna().ne(pd.Timedelta(minutes=1)).sum())
        # Se conserva la marca con segundos para los controles solares.
        control = condiciones(d.nivel.reindex(INDICE), p1) if c == 803 else None
        for v in d.columns.drop('calidad'):
            base = d if c == 6004 else d.reindex(INDICE)
            m = minutos(c, v, base, control)
            for q, xq in d.groupby('calidad')[v]:
                codigos.append(dict(estacion=c, variable=v, calidad=q, filas=len(xq),
                    faltantes=xq.isna().sum(), minimo=xq.min(), mediana=xq.median(), maximo=xq.max()))
            x = d[v].copy()
            x.index = x.index.floor('min')
            x = x[~x.index.duplicated(keep=False)].reindex(INDICE)
            # I1 mide ausencia de valor. Las colisiones con lectura cuentan como presencia.
            falta = ~m.presente
            grupos = falta.ne(falta.shift()).cumsum()
            for _, tramo in falta[falta].groupby(grupos[falta]):
                t = tramo.index[0]
                huecos.append(dict(estacion=c,variable=v,mes=t.strftime('%Y-%m'),
                                   hora_inicio=t.hour,duracion_min=len(tramo)))
            y = agregar(x, v)
            tabla = pd.DataFrame(dict(estacion=c, variable=v, valor=y,
                minutos=x.notna().resample('h').sum(),
                siata=m.siata.resample('h').sum(), propia=m.propia.resample('h').sum(),
                pares=(m.siata.notna() & m.propia.notna()).resample('h').sum()))
            regla = {'radiacion':'Banda solar', 'vv':'Velocidad o coherencia',
                     'vv_max':'Velocidad o coherencia', 'pr':'Presión o racha',
                     't':'Temperatura o racha'}.get(v, 'Rango de '+v)
            tabla['regla'] = np.where(tabla.propia.gt(0), regla, '')
            if c == 803:
                causas = motivo(control)
                tabla['regla'] = causas[causas.ne('')].groupby(
                    lambda t: t.floor('h')).agg(lambda z: ' + '.join(sorted(set(z)))).reindex(y.index).fillna('')
            q = d.calidad.copy()
            q.index = q.index.floor('min')
            q = q[~q.index.duplicated(keep=False)].reindex(INDICE)
            q = q[m.siata.fillna(False)]
            horas_q = q.groupby(q.index.floor('h')).agg(
                lambda g: '/'.join(str(int(k)) for k in sorted(g.unique())))
            tabla['codigos'] = horas_q.reindex(y.index, fill_value='')
            tabla['mad'] = pd.Series(pd.NA, index=y.index, dtype='Int64')
            if v in (*OBJETIVOS, 'vv'):
                mad, comparaciones = comparar(x,m,control)
                tabla['mad'] = mad.astype('Int64')
                contraste.extend(dict(variable=v,**r) for r in comparaciones)
            clasificar(tabla, v, base, p1)
            if v in OBJETIVOS:
                pred, metricas, cortes = evaluar(y, v)
                calibracion.extend(cortes)
                modelos.extend(metricas)
                tabla = tabla.join(pred)
            if v == 'vv':
                tabla = tabla.join(picos_viento(x))
            tablas.append(tabla)
            fichas.append(dict(estacion=c, variable=v, unidad=UNIDADES[v], tipo=str(original[v].dtype),
                filas=len(tiempos), orden=tiempos.is_monotonic_increasing, duplicados=tiempos.duplicated().sum(),
                nulos=original[v].isna().sum(), centinelas=original[v].eq(REDES[c][-1]).sum(),
                pasos_irregulares=irregulares, minutos_presentes=m.presente.sum(),
                minutos_utiles=x.count(), min=x.min(), p05=x.quantile(.05), mediana=x.median(),
                p95=x.quantile(.95), max=x.max(), horas=y.count(),
                **(estacionariedad(y) if v in OBJETIVOS else {}),
                **(perfil(y) if v not in DIRECCION else {})))
    segmentos = pd.DataFrame(huecos)
    segmentos.groupby(['estacion','variable','mes','hora_inicio','duracion_min']).size().rename(
        'episodios').to_csv(OUT/'huecos.csv', lineterminator="\n")
    series = pd.concat(tablas).rename_axis('hora').reset_index()
    for nombre, datos in [('series', series), ('perfil', fichas), ('modelos', modelos),
                          ('calibracion', calibracion),
                          ('metodos', contraste), ('codigos', codigos)]:
        pd.DataFrame(datos).to_csv(OUT / (nombre+'.csv'), index=False, float_format='%.6f', lineterminator="\n")


if __name__ == '__main__':
    ejecutar()
