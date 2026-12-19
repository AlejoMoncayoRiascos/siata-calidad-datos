"""Diagnóstico retrospectivo. Los originales permanecen en data/raw. Publica agregados."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
from src.reglas import leer, INDICE
from src.piloto_i1 import contexto


def rachas(mascara):
    """Entradas booleanas sobre malla de un minuto, hueco = False."""
    if not mascara.index.to_series().diff().dropna().eq(pd.Timedelta('1min')).all():
        raise ValueError("Primero reconstruir los minutos ausentes")
    return mascara.groupby((~mascara).cumsum()).sum().loc[lambda x: x.gt(0)]


def bandas(nivel, limite=-2.0):
    corta = nivel.ge(limite) & nivel.lt(0)
    profunda = nivel.lt(limite)
    return corta, profunda


def ventana(p, k, actual=False):
    """Exige k observaciones. Las incompletas se mantienen sin definir."""
    return p.shift(0 if actual else 1).rolling(k, min_periods=k).sum()


def rho(x):
    y = x.dropna()
    if y.n.nunique() < 2 or y.t.nunique() < 2:
        return None
    return round(float(y.n.rank().corr(y.t.rank())), 4)


def ciclo(n, b, p, minimo=60, filtrar=True):
    # Día y hora según reloj de los archivos. Estudio descriptivo sin imputación.
    pares = pd.DataFrame({'n':n.nivel, 't':b.t})
    ok = pares.notna().all(axis=1)
    if filtrar:
        ok &= n.calidad.eq(1) & b.calidad.eq(1)
    s = pares.where(ok).resample('h')
    horas = s.mean().where(s.count().ge(minimo))
    antes = ventana(p,1440).reindex(horas.index)
    elegible = antes.eq(0)
    z = horas[elegible].dropna()
    centro = z - z.groupby(z.index.normalize()).transform('mean')
    curva = z.groupby(z.index.hour).n.mean()
    # Diferenciar sobre malla completa evita emparejar filas separadas por huecos.
    completos = z.reindex(horas.index)
    dif = completos.diff().dropna()
    mismo_reloj = completos.diff(24).dropna()
    par = z.n.groupby([z.index.normalize(), z.index.hour]).mean().unstack().reindex(columns=[0,14])
    amplitud_pareada = (par[14]-par[0]).dropna()
    grupo = z.groupby(z.index.normalize()).n.transform('size')
    return dict(pares_00_14=len(amplitud_pareada),
        delta_14_00=round(float(amplitud_pareada.mean()),4) if len(amplitud_pareada) else None,
        rho_centrado_no_solitarios=rho(centro[grupo>1]),
        rho_niveles_soporte_24h=rho(z.loc[mismo_reloj.index]),
        horas=len(z), dias=z.index.normalize().nunique(),
        dias_una_hora=z.groupby(z.index.normalize()).size().eq(1).sum(),
        max_h=curva.idxmax(), min_h=curva.idxmin(), amplitud_cm=round(curva.max()-curva.min(),4),
        min_horas_por_franja=z.groupby(z.index.hour).size().min(),
        max_horas_por_franja=z.groupby(z.index.hour).size().max(),
        rho=rho(z), rho_centrado_dia=rho(centro), pares_1h=len(dif),rho_dif_1h=rho(dif),
        pares_24h=len(mismo_reloj),rho_dif_24h=rho(mismo_reloj))


def diagnostico():
    n, a, b = [leer(c).reindex(INDICE) for c in (803,35,367)]
    h, q = n.nivel, n.calidad
    p = a.p1
    neg = h.lt(0)
    bajo, grave = bandas(h)
    r = rachas(neg)
    mi = h.index.to_period('M')
    def codigos(mask):
        return {str(int(k)):int(v) for k,v in q[mask].value_counts().items()}
    mes = {}
    for m in mi.unique():
        mask = mi == m
        mes[str(m)] = dict(observados=h[mask].count(), negativos=(neg & mask).sum(),
            menores_de_menos2=(grave & mask).sum(), codigos=codigos(neg & mask),
            cerca_menos_01=codigos(mask & h.round(1).eq(-0.1)))
    pct = neg.groupby(h.index.hour).sum()*100/h.groupby(h.index.hour).count()
    claves = {'validos_numericos':h.count(),'negativos':neg.sum(),
        'p05_negativos':h[neg].quantile(.05),
        'modas_redondeadas':h[neg].round(1).value_counts().head(3).to_dict(),
        'porcentaje_negativo_por_hora':pct.round(3).to_dict(),
        'cambio_media_si_recorto_cm':round(h.clip(lower=0).mean()-h.mean(),6),
        'rachas_negativas':len(r),'max_min':r.max(),'mas_6h':r.gt(360).sum(),
        'nota':codigos(bajo),'revision':codigos(grave)}
    sensibilidad = {}
    for k in [1,2,3]:
        zona, fuera = bandas(h,-k)
        sensibilidad[k] = dict(dentro=zona.sum(),porcentaje=round(zona.sum()*100/neg.sum(),3),
            fuera=fuera.sum(),episodios_fuera=len(rachas(fuera)))
    lluvia = {}
    for nombre, canal, ahora in [('p1_incluye_t',p,True),('p1_previa',p,False),
                                 ('p1_previa_q1',p.where(a.calidad.eq(1)),False)]:
        v = ventana(canal,180,ahora)
        lluvia[nombre] = dict(positiva=(neg & v.gt(0)).sum(),cero=(neg & v.eq(0)).sum(),
            sin_base=(neg & v.isna()).sum())
    lluvia['p1_incluye_t_algun_positivo'] = int((neg & p.gt(0).rolling(180,min_periods=1).max().eq(1)).sum())
    ctx = contexto(p,a.calidad)
    lluvia['I1_previa_q1'] = dict(positiva=(neg & (ctx==1)).sum(),cero=(neg & (ctx==0)).sum(),
                                   sin_base=(neg & (ctx==-1)).sum())
    seco = p.resample('D').sum(min_count=1440).eq(0)
    mediana = h.resample('D').median().where(h.resample('D').count().eq(1440) & seco)
    dias = dict(secos_completos=mediana.count(),mediana_negativa=mediana.lt(0).sum(),
                pares_dias_negativos=(mediana.lt(0)&mediana.shift().lt(0)).sum())
    ambos = a[['p1','p2']].max(axis=1,skipna=False)
    ciclos = {'p1_60':ciclo(n,b,p), 'p1_p2_60':ciclo(n,b,ambos),
        'p1_q1_60':ciclo(n,b,p.where(a.calidad.eq(1))),
        'p1_30':ciclo(n,b,p,30),'p1_sin_filtro_60':ciclo(n,b,p,60,False)}
    return dict(version='0.1', resumen=claves, mensual=mes, sensibilidad=sensibilidad,
                lluvia=lluvia, dias=dias, ciclos=ciclos)


if __name__ == '__main__':
    out = Path('resultados/negativos_803.json')
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(diagnostico(),indent=2,default=int,allow_nan=False)+'\n',encoding='utf8', newline="\n")
    print(out)
