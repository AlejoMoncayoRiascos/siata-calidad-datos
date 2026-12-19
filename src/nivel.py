"""Perfil 803 v0.3. Reproducción contrastada contra los motivos suministrados.

RANGO y NEGATIVO tienen precedencia sobre ESCALON_SECO, también para
negativos de magnitud insuficiente para objetar. La evidencia es por minuto.
"""
from pathlib import Path
import pandas as pd
from .concordancia import etiquetas

NIVEL_CM=-2
LIM_INF, LIM_SUP=-10,300
PASO, SALTO=10,20
MINUTOS, LLUVIA=120,0.254


def condiciones(h,p,limite=NIVEL_CM):
    if not h.index.equals(p.index) or not h.index.to_series().diff().dropna().eq(pd.Timedelta(minutes=1)).all():
        raise ValueError('Nivel y p1 deben compartir un calendario continuo de un minuto')
    y=h.round(1)
    fuera=h.notna() & ~h.between(LIM_INF,LIM_SUP)
    previo=p.shift(1).rolling(MINUTOS,min_periods=MINUTOS).sum().round(3)
    completo=h.rolling(PASO+1).count().eq(PASO+1) & previo.notna()
    cambio=y.diff(PASO).abs().round(1)
    escalon=completo & previo.lt(LLUVIA) & cambio.gt(SALTO)
    candidato=h.ge(0) & ~fuera
    return pd.DataFrame({'rango':fuera,'escalon':candidato & escalon,
        'sin_contexto':candidato & ~completo,'negativo':h.lt(limite) & ~fuera},index=h.index)


def motivo(f):
    m=pd.Series('',index=f.index,dtype='string')
    for columna,nombre in [('escalon','ESCALON_SECO'),('negativo','NEGATIVO'),('rango','RANGO')]:
        m.loc[f[columna]]=nombre
    return m


def listado(n,f):
    """Salida privada para auditoría en memoria. No persistir en Git."""
    m=motivo(f)
    mask=m.ne('')
    duda,_=etiquetas(803,'nivel',n.calidad)
    return pd.DataFrame({'motivo':m,'bandera':1+f.rango.astype(int),
        'siata':duda.map({True:'SIATA duda',False:'SIATA acepta'}),
        'calidad':n.calidad,'nivel':n.nivel}).loc[mask].astype({'calidad':int})


def validar_listado(n,f,ruta):
    recibido=pd.read_csv(Path(ruta),parse_dates=['fecha_hora'],index_col='fecha_hora')
    if not recibido.index.is_unique:
        raise ValueError('Minutos duplicados en el contraste')
    esperado=listado(n,f)
    pd.testing.assert_frame_equal(recibido.sort_index(),esperado.sort_index(),
        check_names=False,check_dtype=False,check_exact=True,check_freq=False)
    return len(esperado)
