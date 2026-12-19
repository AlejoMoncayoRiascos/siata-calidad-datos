"""Ensayo retrospectivo del semáforo de calidad. No emite avisos de riesgo."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import pandas as pd

REDES = {
    35: ('pluviometrica','423eddaa1be6',217440,-999),
    803: ('nivel','2599ff306a22',217318,None),
    367: ('meteorologica','be842695ed19',217397,-999),
    6004: ('piranometro','f5ca2bdc6485',214824,-9999),
}
INDICE = pd.date_range('2025-12-01','2026-05-01',freq='min',inclusive='left')
SALIDA = Path('resultados')


def leer(c):
    red, prefijo, n, centinela = REDES[c]
    p = Path('data/raw') / f'Estacion_{red}_{c}_2025-12-01_2026-04-30.csv'
    h = sha256(p.read_bytes()).hexdigest()
    if not h.startswith(prefijo):
        raise ValueError(f'Revisar archivo de {c}')
    d = pd.read_csv(p,parse_dates=['fecha_hora'],index_col='fecha_hora')
    if len(d)!=n or not d.pop('codigo').eq(c).all() or not d.index.is_unique:
        raise ValueError('Revisar identidad, filas o tiempos')
    if not d.index.floor('min').isin(INDICE).all() or sha256(p.read_bytes()).hexdigest()!=h:
        raise ValueError('Revisar marcas o integridad')
    if centinela is not None:
        d = d.replace(centinela,np.nan)
    d = d.replace([np.inf,-np.inf],np.nan).sort_index()
    # Solo para presencia. Se excluyen los minutos con colisión del ensayo de error.
    d.index = d.index.floor('min')
    d['unica'] = ~d.index.duplicated(keep=False)
    return d.groupby(level=0).first().reindex(INDICE)


def contexto(p1, calidad, ventana=180):
    """1 lluvia previa, 0 sin registro positivo con cobertura plena, -1 incierto."""
    fiable = p1.where(calidad.eq(1)).shift(1)
    positivos = fiable.gt(0).rolling(ventana,min_periods=1).sum()
    completos = fiable.notna().rolling(ventana,min_periods=1).sum().eq(ventana)
    return np.where(positivos>0,1,np.where(completos,0,-1))


def semaforo(presentes,ctx,umbral=3):
    """Perfil de un minuto. Estados 0/1/2. -1 si el contexto pendiente impide verde."""
    ok = np.asarray(presentes,dtype=bool)
    ctx = np.asarray(ctx)
    if ok.size%60 or ok.shape!=ctx.shape or not len(ok):
        raise ValueError('Se requieren horas completas de calendario')
    i = np.arange(len(ok))
    # Racha acumulada al minuto t, incluso al cambiar la hora.
    racha = i - np.maximum.accumulate(np.where(ok,i,-1))
    def sumar(v):
        return v.reshape(-1,60).sum(axis=1)
    n = sumar(ok)
    g = racha.reshape(-1,60).max(axis=1)
    exp = sumar(ctx==1)
    disp = sumar(ok & (ctx==1))
    inc = sumar(ctx==-1)
    a = np.where(n==60,0,np.where(n>=57,1,2))
    b = np.where(g==0,0,np.where(g<umbral,1,2))
    c = np.where(disp<exp,2,0)
    peor = np.maximum.reduce([a,b,c])
    motivos = ['+'.join(k for k,v in zip(('I1a','I1b','I1c'),vs) if v==m)
               if m else '' for vs,m in zip(zip(a,b,c),peor)]
    estado = np.where((peor==0)&(inc>0),'por verificar',
                      np.array(['aceptable','alerta','crítico'])[peor])
    return pd.DataFrame(dict(observados=n,I1a_pct=100*n/60,I1b_min=g,
        con_lluvia_previa=exp,observados_con_lluvia=disp,
        I1c_pct=np.divide(100.*disp,exp,out=np.full(len(n),np.nan),where=exp>0),
        contexto_incierto=inc,estado=estado,causa=motivos))


def recuento(t):
    rojo = t.estado.eq('crítico')
    return dict(horas=len(t),aceptables=t.estado.eq('aceptable').sum(),
                en_alerta=t.estado.eq('alerta').sum(),criticas=rojo.sum(),
                por_verificar=t.estado.eq('por verificar').sum(),
                episodios_criticos=(rojo & ~rojo.shift(fill_value=False)).sum(),
                por_a=t.causa.str.contains('I1a').sum(),
                por_b=t.causa.str.contains('I1b').sum(),
                por_c=t.causa.str.contains('I1c').sum())


def ensayo(d,v,op):
    """Mismo grupo de horas en cada diseño. Se ocultan lecturas en memoria."""
    x = d[v].where(d.calidad.eq(1)&d.unica.eq(True)).to_numpy().reshape(-1,60)
    x = x[np.isfinite(x).all(axis=1)]
    if op=='suma':
        x = x[x.sum(axis=1)>0]
    fn = {'suma':np.sum,'max':np.max,'media':np.mean}[op]
    ref = fn(x,axis=1)
    for k in range(1,7):
        for forma in ['bloque','dispersos']:
            paso = 1 if forma=='bloque' else 60//k
            perdidas = []
            for j in range(60-paso*(k-1)):
                quitar = j+np.arange(k)*paso
                if op=='suma':
                    e = x[:,quitar].sum(axis=1)
                elif op=='media':
                    e = (x[:,quitar].sum(axis=1)-k*ref)/(60-k)
                else:
                    e = ref-np.max(np.delete(x,quitar,axis=1),axis=1)
                perdidas.append(np.abs(e))
            error = np.array(perdidas)
            yield dict(variable=v,agregado=op,horas=len(x),faltantes=k,forma=forma,
                       posiciones=len(perdidas),media=error.mean(),p95=np.quantile(error,.95),
                       p99=np.quantile(error,.99),maximo=error.max())


def rezagos(lluvia,nivel):
    # Acumulado y nivel mediano en 5 min completos. No saltar huecos al diferenciar.
    def bloques(d,v):
        return d[v].where(d.calidad.eq(1)).resample('5min')
    p = bloques(lluvia,'p1').sum(min_count=5)
    b = bloques(nivel,'nivel')
    y = b.median().where(b.count()==5)
    def anomalia(x):
        # Control retrospectivo. No alimentar pronósticos con estas medias.
        return x - x.groupby(x.index.hour).transform('mean')
    for nombre,s in [('nivel',y),('cambio',y.diff()),('sin_ciclo',anomalia(y))]:
        predictor = anomalia(p) if nombre == 'sin_ciclo' else p
        for lag in range(37):
            pares = pd.concat([predictor,s.shift(-lag)],axis=1,keys=['x','y']).dropna()
            for mes in [0,12,1,2,3,4]:
                sub = pares if mes==0 else pares[pares.index.month==mes]
                yield dict(serie=nombre,mes=mes,rezago_min=lag*5,pares=len(sub),
                           rho=sub.x.rank().corr(sub.y.rank()))


def ejecutar():
    SALIDA.mkdir(exist_ok=True)
    datos = {c:leer(c) for c in REDES}
    lluvia = datos[35]
    ctx = contexto(lluvia.p1,lluvia.calidad)
    filas, resumen = [], []
    for c,d in datos.items():
        for v in d.columns.drop(['calidad','unica']):
            contexto_v = ctx if c==803 else np.zeros(len(d),dtype=int)
            for corte in (2,3,5):
                t = semaforo(d[v].notna(),contexto_v,corte)
                resumen.append(dict(codigo=c,variable=v,corte_b=corte,**recuento(t)))
                if corte==3:
                    t.insert(0,'hora_archivo',INDICE[::60])
                    t['codigo'], t['variable'] = c, v
                    if c!=803:
                        t[['con_lluvia_previa','observados_con_lluvia','contexto_incierto']]=np.nan
                    filas.append(t)
    pd.concat(filas).to_csv(SALIDA/'horas.csv',index=False,float_format='%.6f', lineterminator="\n")
    pd.DataFrame(resumen).to_csv(SALIDA/'carga.csv',index=False, lineterminator="\n")
    errores = []
    for c,v,op in [(35,'p1','suma'),(35,'p2','suma'),(803,'nivel','max'),
                   (367,'t','media'),(6004,'radiacion','media')]:
        errores.extend(ensayo(datos[c],v,op))
    pd.DataFrame(errores).to_csv(SALIDA/'errores.csv',index=False,float_format='%.8f', lineterminator="\n")
    pd.DataFrame(rezagos(lluvia,datos[803])).to_csv(SALIDA/'rezagos.csv',index=False,float_format='%.8f', lineterminator="\n")


if __name__=='__main__':
    ejecutar()
