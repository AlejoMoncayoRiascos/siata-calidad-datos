"""B2–B6. Una hora adelante. Ajuste mensual y evaluación en origen móvil."""
import os
import warnings

# Una CPU evita depender de la detección del hardware en contenedores.
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from statsmodels.regression.linear_model import OLS
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tools.sm_exceptions import InterpolationWarning
from threadpoolctl import threadpool_limits

MESES = ('2026-02', '2026-03', '2026-04')
ALFA = .10
VENTANA = 28 * 24


def estacionariedad(y):
    """Tramo horario continuo más largo. Evita comprimir el tiempo al quitar NaN."""
    datos = y.dropna()
    bloques = datos.groupby(y.isna().cumsum().loc[datos.index])
    z = max((b for _, b in bloques), key=len)
    # 24 rezagos para el ciclo diario. KPSS puede limitar el p-valor a la tabla.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', InterpolationWarning)
        with threadpool_limits(limits=1):
            adf, pa = adfuller(z, maxlag=24, autolag=None, regression='c')[:2]
            kp, pk = kpss(z, regression='c', nlags=24)[:2]
    return dict(inicio_tramo=z.index[0], fin_tramo=z.index[-1], n_tramo=len(z),
                adf=adf, p_adf=pa, kpss=kp, p_kpss=pk)


def referencias(y, variable):
    dias = pd.concat([y.shift(24 * k) for k in range(1, 8)], axis=1)
    semanal = dias.mean(axis=1).where(dias.count(axis=1) >= 4)
    modelos = pd.DataFrame({'persistencia': y.shift(1), 'ayer': y.shift(24),
                            'media_semanal': semanal})
    if variable == 'p1':
        modelos['sin_lluvia'] = 0.
    return modelos


def ciclo_horario(indice):
    """Mantener los empates del reloj antes de que los árboles elijan sus cortes."""
    fase = 2 * np.pi * indice.hour.to_numpy() / 24
    # Hay 13 niveles de seno y 13 de coseno para 24 horas. Evitar residuos
    # que separan horas simétricas. La suma convierte -0.0 en +0.0.
    return np.sin(fase).round(12) + 0., np.cos(fase).round(12) + 0.


def ajustar(y, variable):
    """Solo y(t-1), y(t-24) y reloj. No usa calidad futura ni relleno de huecos."""
    seno, coseno = ciclo_horario(y.index)
    x = pd.DataFrame(dict(uno=1., anterior=y.shift(1), ayer=y.shift(24),
                          seno=seno, coseno=coseno), index=y.index)
    apto = x.notna().all(axis=1)
    modelo = 'dos_partes' if variable == 'p1' else 'arboles'
    sal = pd.DataFrame(index=y.index, columns=['arx', modelo], dtype=float)
    prob = pd.DataFrame(index=y.index, columns=['frecuencia', 'dos_partes'], dtype=float)
    opciones = dict(max_iter=80, learning_rate=.06, max_leaf_nodes=7,
                    min_samples_leaf=15, early_stopping=False, random_state=35)
    with threadpool_limits(limits=1):
        for mes in MESES:
            inicio = pd.Timestamp(mes)
            entrena = (x.index < inicio) & apto & y.notna()
            predice = (x.index.to_period('M') == mes) & apto
            a, b, futuro = x.loc[entrena], y.loc[entrena], x.loc[predice]
            sal.loc[predice, 'arx'] = OLS(b, a).fit().predict(futuro)
            if variable == 'p1':
                llueve = b.gt(0)
                clas = HistGradientBoostingClassifier(**opciones).fit(a, llueve)
                cantidad = HistGradientBoostingRegressor(loss='gamma', **opciones)
                cantidad.fit(a.loc[llueve], b.loc[llueve])
                p = clas.predict_proba(futuro)[:, 1]
                prob.loc[predice, 'frecuencia'] = llueve.mean()
                prob.loc[predice, modelo] = p
                sal.loc[predice, modelo] = p * cantidad.predict(futuro)
            else:
                regresor = HistGradientBoostingRegressor(loss='absolute_error', **opciones)
                sal.loc[predice, modelo] = regresor.fit(a, b).predict(futuro)
    if variable in ('p1', 'radiacion'):
        sal = sal.clip(lower=0)
    return sal, prob


def ets_ann(y):
    """ETS(A,N,N). Un nivel, sin tendencia ni estacionalidad, con error aditivo.

    Para cada alfa, la primera observación inicializa el estado. El pronóstico
    de t es el estado previo a observar y[t]. Un hueco deja intacto el estado
    y suspende la emisión inmediata. Se vuelve a estimar alfa cada mes.
    """
    candidatos = (.05, .10, .20, .40, .60, .80, .95, .99)
    # adjust=False aplica nivel[t] = nivel[t-1] + alfa * error[t].
    # ignore_na=True omite la actualización cuando falta y[t].
    pred = pd.DataFrame({
        a: y.ewm(alpha=a, adjust=False, ignore_na=True).mean().shift(1)
        for a in candidatos
    }).where(y.shift(1).notna(), axis=0)
    salida = pd.Series(np.nan, index=y.index, name="ets_ann")
    parametros = {}
    for mes in MESES:
        pasado = y.index < pd.Timestamp(mes)
        error = pred.loc[pasado].sub(y.loc[pasado], axis=0)
        mse = error.pow(2).mean().dropna()
        if mse.empty:
            continue
        alfa = mse.idxmin()
        parametros[mes] = float(alfa)
        ahora = y.index.to_period("M") == mes
        salida.loc[ahora] = pred.loc[ahora, alfa]
    return salida, parametros


def banda(y, pred, variable):
    # Conservar 28 días calendario aun cuando se estima por franja solar.
    errores = (y - pred).abs().shift(1)
    def radio(e):
        return e.rolling(VENTANA, min_periods=100).quantile(1-ALFA)
    if variable == 'radiacion':
        dia = pd.Series(y.index.hour, index=y.index).between(11, 22)
        antes = dia.shift(1, fill_value=False)
        q = radio(errores.where(antes)).where(dia, radio(errores.where(~antes)))
    else:
        q = radio(errores)
    bajo = pred - q
    if variable in ('p1', 'radiacion'):
        bajo = bajo.clip(lower=0)
    return pd.DataFrame(dict(pronostico=pred, inferior=bajo, superior=pred + q))


def puntuacion(y, l, u):
    """Puntuación de intervalo de Gneiting y Raftery (2007), ec. 43."""
    return u - l + (2 / ALFA) * ((l-y).clip(lower=0) + (y-u).clip(lower=0))


def grupos(y, variable):
    todos = pd.Series(True, index=y.index)
    yield 'total', todos
    if variable == 'p1':
        yield 'lluvia observada', y.gt(0)
        yield 'seca observada', y.eq(0)
        yield 'previa húmeda', y.shift().gt(0)
        yield 'previa seca', y.shift().eq(0)
    elif variable == 'radiacion':
        dia = pd.Series(y.index.hour, index=y.index).between(11, 22)
        yield '11–22 UTC', dia
        yield '23–10 UTC', ~dia
    else:
        cambio = y.diff().abs().shift()
        limite = y.loc[:'2026-01'].diff().abs().quantile(.90)
        yield 'cambio previo > P90', cambio.gt(limite)
        yield 'cambio previo ≤ P90', cambio.le(limite)
        yield 'sin cambio calculable', cambio.isna()


def resumir(y, b):
    l, u = b.inferior, b.superior
    return dict(n_banda=len(y), cubiertas=int(y.between(l, u).sum()),
                por_debajo=int(y.lt(l).sum()), por_encima=int(y.gt(u).sum()),
                cobertura90=y.between(l, u).mean(), ancho=(u-l).mean(),
                ancho_cero=int(u.eq(l).sum()), is90=puntuacion(y,l,u).mean())


def evaluar(y, variable):
    """El modelo se selecciona en febrero. Abril evalúa, sin volver a escoger."""
    ajustados, prob = ajustar(y, variable)
    modelos = referencias(y, variable).join(ajustados)
    modelos["ets_ann"], alfas = ets_ann(y)
    comunes = modelos.sub(y, axis=0).dropna()
    seleccion = comunes.loc['2026-02'].abs().mean()
    ganador = seleccion.idxmin()
    escala = y.loc[:'2026-01'].diff().abs().mean()
    abril = comunes.loc['2026-04']
    idx = abril.index
    observado = y.loc[idx]
    base = abril.persistencia.abs().mean()
    bandas = {k:banda(y, modelos[k], variable) for k in modelos}
    valido = pd.DataFrame({k:b.inferior.notna() for k,b in bandas.items()}).all(axis=1)
    soporte = idx[valido.loc[idx]]
    metricas, cortes = [], []
    for nombre, b in bandas.items():
        error = abril[nombre]
        mae = error.abs().mean()
        fila = dict(variable=variable, modelo=nombre, elegido=nombre == ganador,
                    mae_febrero=seleccion[nombre], horas_abril=len(idx),
                    mae=mae, rmse=np.sqrt((error**2).mean()),
                    mase=mae/escala if escala else np.nan, escala=escala,
                    mejora_pct=100*(1-mae/base) if base else np.nan,
                    **resumir(y.loc[soporte], b.loc[soporte]))
        if variable == 'p1':
            mojado = observado.gt(0)
            fila.update(horas_lluvia=mojado.sum(), mae_lluvia=error[mojado].abs().mean())
            if nombre == 'dos_partes':
                for col in prob:
                    fila['brier_'+col] = ((prob.loc[idx,col]-mojado.astype(float))**2).mean()
        if nombre == "ets_ann":
            fila.update({"alfa_" + m.replace("-", "_"): a for m, a in alfas.items()})
        metricas.append(fila)
    elegido = bandas[ganador].copy()
    elegido.loc[elegido.index < '2026-04-01'] = np.nan
    for grupo, mascara in grupos(y, variable):
        j = soporte[mascara.loc[soporte]]
        if len(j):
            cortes.append(dict(variable=variable, modelo=ganador, grupo=grupo,
                               mae=abril.loc[j, ganador].abs().mean(),
                               **resumir(y.loc[j], elegido.loc[j])))
    return elegido, metricas, cortes
