"""Minuto único, etiqueta débil y métricas de concordancia. Sin imputación."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

VERSION = '0.3'
CORTES = {'I2':(98,90), 'I3':(99,95)}
DICC = json.loads((Path(__file__).resolve().parents[1]/'docs/diccionario.json').read_text(encoding='utf8'))


def dividir(x,y):
    return x/y if y else None


def estado(p, clave):
    if p is None:
        return 'sin base'
    verde, ambar = CORTES[clave]
    return 'aceptable' if p>=verde else ('alerta' if p>=ambar else 'crítico')


def metricas(a,b,c,d):
    """Filas proveedor, columnas propias. Positivo significa 'revisar'."""
    a,b,c,d = map(int,(a,b,c,d))
    if min(a,b,c,d)<0:
        raise ValueError("Conteo negativo")
    n=a+b+c+d
    # Forma algebraica que también detecta n=0 y marginales degenerados.
    esperado=(a+b)*(a+c)+(c+d)*(b+d)
    return dict(n=n,ambos_sin=a,d_proveedor=b,d_propia=c,ambos_dudan=d,
                i2=dividir(100*a,n),solo_fuente=dividir(100*(a+b),n),
                acuerdo=dividir(100*(a+d),n),
                kappa=dividir(n*(a+d)-esperado,n*n-esperado),
                precision=dividir(d,b+d),exhaustividad=dividir(d,c+d))


def cruce(fuente, propia):
    if not fuente.index.equals(propia.index) or not fuente.index.is_unique:
        raise ValueError('Las máscaras requieren el mismo índice único')
    validas=fuente.notna() & propia.notna()
    f=fuente[validas].astype(bool)
    p=propia[validas].astype(bool)
    return metricas((~f & ~p).sum(), (~f & p).sum(), (f & ~p).sum(), (f & p).sum())


def etiquetas(codigo, variable, calidad):
    ficha=[r for r in DICC if int(r['estacion'])==codigo]
    obj={int(r['codigo']):r['confiabilidad']=='dudosa' and
         (r['alcance']=='fila' or variable in r['alcance'].split('/')) for r in ficha}
    tr={int(r['codigo']):r['tiempo_real']=='si' for r in ficha}
    return calidad.map(obj).astype('boolean'), calidad.map(tr).astype('boolean')


def mad_previo(x, k=60):
    """Z robusto sobre los k minutos anteriores. MAD cero o hueco implica falta de base."""
    if k<=0 or not x.index.to_series().diff().dropna().eq(pd.Timedelta(minutes=1)).all():
        raise ValueError('Se requiere una malla regular de un minuto')
    v=x.to_numpy(dtype=float)
    z=np.full(len(v),np.nan)
    if len(v)>k:
        prev=np.lib.stride_tricks.sliding_window_view(v[:-1],k)
        for inicio in range(0,len(prev),8192):
            h=prev[inicio:inicio+8192]
            m=np.median(h,axis=1)
            mad=np.median(np.abs(h-m[:,None]),axis=1)
            a=inicio+k
            num=.67448975*(v[a:a+len(h)]-m)
            np.divide(num,mad,where=mad>0,out=z[a:a+len(h)])
    return pd.Series(z,index=x.index)
