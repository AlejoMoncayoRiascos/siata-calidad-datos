"""Controles de revisión v0.1. Solo se publican recuentos, sin muestras originales."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
import pandas as pd
from src.piloto_i1 import INDICE, REDES

VERSION = "0.1"
SALTO_CM = 20
RACHA_MIN = 120
S0 = 1366.1
HUELLAS = {
    35: '423eddaa1be63ba3bfa6c5c557c39d6c38cd5f13c39960bbe40cbf247db16c5d',
    367: 'be842695ed19b2c3a95f76ad85b9e712ee423b9a43bb67d8c4a4d6fde535e0f5',
    803: '2599ff306a223aecd5c28e86614c6fec0d780a665d77c7483c861c0eb6f32ef3',
    6004: 'f5ca2bdc648573c5e314f18e36c0bc20b14c2f830f6593d2145e9fcccd0b1c46',
}


def leer(c):
    red, _, n, falta = REDES[c]
    ruta = Path('data/raw') / f'Estacion_{red}_{c}_2025-12-01_2026-04-30.csv'
    if sha256(ruta.read_bytes()).hexdigest() != HUELLAS[c]:
        raise ValueError(f'Revisar integridad de {c}')
    d = pd.read_csv(ruta, parse_dates=['fecha_hora'], index_col='fecha_hora').sort_index()
    if len(d) != n or not d.pop('codigo').eq(c).all() or not d.index.is_unique:
        raise ValueError(f'Revisar identidad y duplicados exactos de {c}')
    minutos = d.index.floor('min')
    if not minutos.isin(INDICE).all() or (c != 6004 and not d.index.equals(minutos)):
        raise ValueError(f'Revisar malla de {c}')
    valores = d.columns.drop('calidad')
    if falta is not None:
        d[valores] = d[valores].replace(falta, np.nan)
    if sha256(ruta.read_bytes()).hexdigest() != HUELLAS[c]:
        raise ValueError('Archivo modificado durante la lectura')
    return d


def lluvia(s):
    """Bloques fijos [00,10), [10,20)..., serie sobre malla completa de minutos."""
    return s.where(s >= 0).resample('10min').sum(min_count=10).round(6)


def temperatura(s, media=True):
    """Media o lectura al inicio. Misma exigencia de 60/60 para comparar métodos."""
    r = s.resample('h')
    x = r.mean() if media else r.first()
    return x.where(r.count() == 60).diff().abs().round(8)


def racha(s, k=RACHA_MIN):
    """Un aviso al llegar a k lecturas consecutivas idénticas. Cada hueco reinicia."""
    reinicio = s.isna() | s.ne(s.shift()) | s.index.to_series().diff().ne(pd.Timedelta('1min'))
    return (s.groupby(reinicio.cumsum()).cumcount()+1).eq(k) & s.notna()


def salto(s):
    return s.diff().abs().where(s.index.to_series().diff().eq(pd.Timedelta('1min')))


def solar(utc, x, s0=S0):
    """Aproximación NOAA sin refracción, Spencer y límites BSRN V2, catálogo 81163."""
    lat, lon = np.deg2rad(6.406612), -75.419344
    h = np.asarray(utc.hour + utc.minute/60 + utc.second/3600)
    dia = np.asarray(utc.dayofyear)
    g = 2*np.pi / np.where(utc.is_leap_year, 366, 365) * (dia-1+(h-12)/24)
    C, S = np.cos, np.sin
    e = 229.18*(.000075+.001868*C(g)-.032077*S(g)-.014615*C(2*g)-.040849*S(2*g))
    d = .006918-.399912*C(g)+.070257*S(g)-.006758*C(2*g)+.000907*S(2*g)-.002697*C(3*g)+.00148*S(3*g)
    ang = np.deg2rad((60*h+e+4*lon)/4-180)
    mu = np.maximum(S(lat)*S(d)+C(lat)*C(d)*C(ang), 0)
    b = 2*np.pi*(dia-1)/365
    sa = s0*(1.00011+.034221*C(b)+.00128*S(b)+.000719*C(2*b)+.000077*S(2*b))
    return ((x < -4) | (x > sa*1.5*mu**1.2+100),
            (x < -2) | (x > sa*1.2*mu**1.2+50))


def conformidad(error, incertidumbre, tolerancia):
    """Ejemplo didáctico con tolerancia simétrica y banda de guarda."""
    if not np.isfinite([error, incertidumbre, tolerancia]).all():
        return 'NO_EVALUABLE'
    if incertidumbre < 0 or tolerancia < 0:
        raise ValueError('La incertidumbre y la tolerancia no pueden ser negativas')
    # Decimal evita decidir por residuos de representación en la frontera.
    from decimal import Decimal
    e, u, t = (Decimal(str(x)) for x in (abs(error), incertidumbre, tolerancia))
    if e+u <= t:
        return 'CONFORME'
    if e-u > t:
        return 'FUERA_DE_TOLERANCIA'
    return 'REVISION'


def informe():
    resumen = dict(version=VERSION, huellas=HUELLAS, malla={})
    datos, tiene_fila = {}, {}
    for c in REDES:
        z = leer(c)
        m = z.index.floor('min')
        resumen['malla'][c] = dict(filas=len(z), ausentes=len(INDICE)-m.nunique(),
            minutos_multiples=(m.value_counts()>1).sum(), fuera_de_segundo_cero=(m != z.index).sum())
        tiene_fila[c] = INDICE.isin(m)
        datos[c] = z if c == 6004 else z.reindex(INDICE)
    a, b, n, r = [datos[i] for i in (35, 367, 803, 6004)]
    ambos = a.p1.isna() & a.p2.isna()
    resumen['faltantes_35'] = dict(ambos=ambos.sum(),
        sin_fila_367=(ambos & ~tiene_fila[367]).sum())
    resumen['lluvia'] = {}
    for nombre, s in [('35_p1',a.p1), ('35_p2',a.p2), ('367_p',b.p)]:
        acum = lluvia(s)
        resumen['lluvia'][nombre] = dict(bloques=len(acum), completos=acum.count(),
            max_mm=acum.max(), REV_P10=acum.ge(30).sum(), REV_PREC_NEG=s.lt(0).sum())
    v = b.vv.notna() & b.vv_max.notna()
    resumen['367'] = dict(viento_evaluable=v.sum(), REV_VIENTO=(v & b.vv.gt(b.vv_max)).sum(),
        REV_HR=(b.h.lt(0) | b.h.gt(100)).sum(), hr_evaluable=b.h.count(),
        REV_T_FIJA=racha(b.t).sum())
    for metodo in ['media', 'inicio']:
        t = temperatura(b.t, metodo=='media')
        resumen['367'][metodo] = dict(pares=t.count(), REV_T_H=t.ge(3).sum(),
            igual_3=t.eq(3).sum(), max_delta=t.max())
    medias = temperatura(b.t)
    inicios = temperatura(b.t, False)
    elegible = medias.notna() & inicios.notna()
    marca_m = medias.ge(3)
    marca_i = inicios.ge(3)
    resumen['367']['comparacion'] = dict(evaluables=elegible.sum(),
        ambas=(marca_m & marca_i).sum(), solo_media=(marca_m & ~marca_i & elegible).sum(),
        solo_inicio=(marca_i & ~marca_m & elegible).sum(),
        ninguna=(~marca_i & ~marca_m & elegible).sum())
    delta = salto(n.nivel)
    resumen['803'] = dict(nivel_evaluable=n.nivel.count(), REV_NIVEL_NEG=n.nivel.lt(0).sum(),
        negativos_codigo1=(n.nivel.lt(0) & n.calidad.eq(1)).sum(), pares=delta.count(),
        REV_SALTO=delta.gt(SALTO_CM).sum(), saltos_codigo1=(delta.gt(SALTO_CM) & n.calidad.eq(1)).sum())
    fis, rar = solar(r.index, r.radiacion)
    resumen['6004'] = dict(evaluables=r.radiacion.count(), REV_FIS=fis.sum(),
        REV_RARA=rar.sum(), codigo1583=r.calidad.eq(1583).sum(),
        interseccion=(rar & r.calidad.eq(1583)).sum(),
        raras_s0_1361=solar(r.index, r.radiacion,1361)[1].sum())
    return resumen


if __name__ == '__main__':
    out = Path('resultados/reglas.json')
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(informe(), default=int, indent=2, allow_nan=False)+'\n', encoding='utf-8', newline="\n")
    print(out)
