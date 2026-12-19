"""Del minuto a tablas horarias de la Parte 2. No se exportan lecturas individuales."""
from pathlib import Path
import numpy as np
import json
import pandas as pd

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


def pronosticos(y, variable):
    """Para la hora t solo se permite observar hasta t-1."""
    dias = pd.concat([y.shift(24 * k) for k in range(1, 8)], axis=1)
    semanal = dias.mean(axis=1).where(dias.count(axis=1) >= 4)
    modelos = pd.DataFrame({'persistencia': y.shift(1), 'ayer': y.shift(24),
                            'media_semanal': semanal})
    if variable == 'p1':
        modelos['sin_lluvia'] = 0.
    return modelos


def evaluar(y, variable):
    candidatos = pronosticos(y, variable)
    # Comparación en las mismas horas. Selección en febrero, prueba intacta en abril.
    errores = candidatos.sub(y, axis=0)
    comunes = errores.dropna()
    eleccion = comunes.loc['2026-02'].abs().mean().idxmin()
    escala = y.loc[:'2026-01'].diff().abs().mean()
    metricas = []
    elegido = pd.DataFrame(index=y.index)
    for nombre in candidatos:
        pred = candidatos[nombre]
        radio = errores[nombre].abs().shift(1).rolling(28 * 24, min_periods=100).quantile(.90)
        inferior = pred - radio
        if variable == 'p1':
            inferior = inferior.clip(lower=0)
        superior = pred + radio
        if nombre == eleccion:
            elegido = pd.DataFrame(dict(pronostico=pred, inferior=inferior, superior=superior))
            elegido.loc[elegido.index < '2026-04-01'] = np.nan
        abril = comunes.loc['2026-04', nombre]
        idx = abril.index
        observado = y.loc[idx]
        cubre = observado.between(inferior.loc[idx], superior.loc[idx]).where(radio.loc[idx].notna())
        metricas.append(dict(variable=variable, modelo=nombre, elegido=nombre == eleccion,
            mae_febrero=comunes.loc['2026-02', nombre].abs().mean(), horas_abril=len(idx),
            mae=abril.abs().mean(), rmse=np.sqrt((abril ** 2).mean()),
            mase=abril.abs().mean() / escala if escala else np.nan,
            cobertura90=cubre.mean(), ancho=(superior-inferior).loc[idx].mean(),
            mae_lluvia=abril[observado > 0].abs().mean() if variable == 'p1' else np.nan,
            horas_lluvia=(observado > 0).sum() if variable == 'p1' else np.nan))
    return elegido, metricas


def perfil(y):
    tendencia = y.rolling(168, center=True, min_periods=120).mean()
    residuo = y - tendencia
    ciclo = residuo.groupby(y.index.hour).transform('mean')
    resto = residuo - ciclo
    return dict(media=y.mean(), desv=y.std(), acf1=y.autocorr(1), acf24=y.autocorr(24),
                acf168=y.autocorr(168), acf24_residuo=resto.autocorr(24),
                rango_ciclo=ciclo.max()-ciclo.min(), media_dic=y.loc['2025-12'].mean(),
                media_abr=y.loc['2026-04'].mean(), ceros=int(y.eq(0).sum()))


def ejecutar():
    fichas, tablas, modelos, codigos, huecos = [], [], [], [], []
    p1 = leer(35).p1.reindex(INDICE)
    lluvia = leer(35)
    par = lluvia.loc[lluvia.calidad.eq(1), ['p1', 'p2']].dropna()
    mojado = par.loc[par.max(axis=1).gt(0)]
    resumen = dict(pares=len(par), rho=par.p1.rank().corr(par.p2.rank()),
                   pares_con_lluvia=len(mojado), rho_con_lluvia=mojado.p1.rank().corr(mojado.p2.rank()))
    (OUT/'relacion_35.json').write_text(json.dumps(resumen, indent=2)+'\n', encoding='utf8')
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
            if v in OBJETIVOS:
                pred, metricas = evaluar(y, v)
                modelos.extend(metricas)
                tabla = tabla.join(pred)
            tablas.append(tabla)
            fichas.append(dict(estacion=c, variable=v, unidad=UNIDADES[v], tipo=str(original[v].dtype),
                filas=len(tiempos), orden=tiempos.is_monotonic_increasing, duplicados=tiempos.duplicated().sum(),
                nulos=original[v].isna().sum(), centinelas=original[v].eq(REDES[c][-1]).sum(),
                pasos_irregulares=irregulares, minutos_presentes=m.presente.sum(),
                minutos_utiles=x.count(), min=x.min(), p05=x.quantile(.05), mediana=x.median(),
                p95=x.quantile(.95), max=x.max(), horas=y.count(),
                **(perfil(y) if v not in DIRECCION else {})))
    segmentos = pd.DataFrame(huecos)
    segmentos.groupby(['estacion','variable','mes','hora_inicio','duracion_min']).size().rename(
        'episodios').to_csv(OUT/'huecos.csv')
    series = pd.concat(tablas).rename_axis('hora').reset_index()
    for nombre, datos in [('series', series), ('perfil', fichas), ('modelos', modelos), ('codigos', codigos)]:
        pd.DataFrame(datos).to_csv(OUT / (nombre+'.csv'), index=False, float_format='%.6f')


if __name__ == '__main__':
    ejecutar()
