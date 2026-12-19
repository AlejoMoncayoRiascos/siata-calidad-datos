"""Evidencia de campo por verificar. Solo produce estadísticas derivadas."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .reglas import leer, INDICE

# Catálogos AMVA–SIATA. Identificadores de archivo y vínculos en docs/analisis.md.
COORD = {35:(6.255245,-75.542478), 367:(6.255245,-75.542478),
         803:(6.25375,-75.544067), 6004:(6.406612,-75.419344)}


def km(a,b):
    f,g = np.radians(COORD[a])
    p,q = np.radians(COORD[b])
    h = np.sin((p-f)/2)**2 + np.cos(f)*np.cos(p)*np.sin((q-g)/2)**2
    return 2*6371*np.arcsin(np.sqrt(h))


def rangos(x,y):
    par = pd.concat([x,y], axis=1).dropna()
    return dict(n=len(par), rho=par.iloc[:,0].rank().corr(par.iloc[:,1].rank()))


def lluvia_comun(l,m):
    z = l[['p1','p2','calidad']].join(m[['p','calidad']],rsuffix='_367').dropna()
    buenas = z.calidad.eq(1) & z.calidad_367.eq(1)
    for grupo, base in [('pares',z),('ambas_1',z[buenas])]:
        for mes, r in [('total',base),*base.groupby(base.index.to_period('M'))]:
            yield dict(grupo=grupo,mes=str(mes),n=len(r),mm_367=r.p.sum(),
                       mm_35_p1=r.p1.sum(),mm_35_p2=r.p2.sum(),razon=r.p.sum()/r.p1.sum())


def nivel_mensual(n):
    for mes,d in n.groupby(n.index.to_period('M')):
        for caso, ok in [('todos',d.nivel.notna()),('sin_151_251',~d.calidad.isin([151,251])),
                         ('codigos_1_2',d.calidad.isin([1,2]))]:
            x = d.nivel.where(ok)
            horas = x.resample('h')
            h = horas.median().where(horas.count()==60)
            yield dict(mes=str(mes),grupo=caso,minutos=x.count(),media_minuto=x.mean(),
                       horas_completas=h.count(),media_medianas=h.mean(),
                       horas_con_dato=horas.median().count(),media_permitiendo_parciales=horas.median().mean(),
                       negativos=x.lt(0).sum(),altos=x.gt(240).sum())


def cambios(l,n):
    # Diferencia entre dos bloques completos contiguos de nivel, tras la lluvia.
    p = l.p1.where(l.calidad.eq(1)).resample('5min').sum(min_count=5)
    b = n.nivel.where(n.calidad.eq(1)).resample('5min')
    x = b.median().where(b.count().eq(5))
    delta = (x.shift(-1)-x).round(1)
    def grupo(ok):
        z = delta[ok].dropna()
        return dict(n=len(z), suben=z.gt(0).sum(), proporcion=z.gt(0).mean(),
                    mediana_cm=z.median())
    return {'con_lluvia':grupo(p.gt(0)), 'sin_lluvia':grupo(p.eq(0))}


def viento_nulo(m):
    return m.calidad.eq(1567) & m[['vv','vv_max','dv','dv_max']].eq(0).all(axis=1)


def relacion_solar(series):
    """Supuestos alternativos del reloj de t. Rezago positivo = t posterior."""
    x = series[series.variable.isin(["t", "radiacion"])].pivot(
        index="hora", columns="variable", values="valor").sort_index()
    s = x.radiacion
    for ajuste in [5, 0]:
        t = x.t.shift(freq=pd.Timedelta(hours=ajuste))
        for lag in range(4):
            par = pd.concat([s, t.shift(freq=pd.Timedelta(hours=-lag))], axis=1).dropna()
            anomalia = par - par.groupby(par.index.hour).transform("mean")
            yield dict(sumar_h_a_reloj_367=ajuste, rezago_h=lag, n=len(par),
                       rho=par.radiacion.corr(par.t, method="spearman"),
                       rho_sin_ciclo=anomalia.radiacion.corr(anomalia.t, method="spearman"))


def ejecutar():
    l,m,n = [leer(c).reindex(INDICE) for c in (35,367,803)]
    out = Path('resultados')
    for nom, filas in [('lluvia_comun',lluvia_comun(l,m)),('nivel_mensual',nivel_mensual(n))]:
        pd.DataFrame(filas).to_csv(out/(nom+'.csv'),index=False,float_format='%.6f', lineterminator="\n")
    dia = m.loc['2026-03-05']
    hora = dia.loc['2026-03-05 14']
    r = n.loc['2026-03-14']
    alto = r.loc[r.nivel.gt(300)]
    lluvias = l.loc['2026-03-14']
    confiable = m[m.calidad.eq(1)]
    ang = confiable.loc[confiable.vv.gt(0) & confiable.vv_max.gt(0)]
    separado = ((ang.dv-ang.dv_max+180)%360-180).abs()
    series = pd.read_csv(out/'series.csv', parse_dates=['hora'],
                         usecols=['hora','variable','valor','mad'])
    sol = series[series.variable.eq('radiacion')]
    datos = dict(
        radiacion_temperatura=list(relacion_solar(series)),
        minutos_mad_radiacion_por_hora_utc=sol.groupby(sol.hora.dt.hour)['mad'].sum().astype(int).to_dict(),
        distancia_km={f'{a}_{b}':km(a,b) for a,b in [(35,367),(35,803),(367,6004)]},
        meteo=dict(t_h=rangos(confiable.t,confiable.h),
                   vv_max=rangos(confiable.vv,confiable.vv_max),
                   direcciones_con_viento=len(ang),mediana_separacion_grados=separado.median()),
        nivel_posterior=cambios(l,n),
        viento=dict(ceros_1567_periodo=viento_nulo(m).sum(), ceros_1567_marzo5=viento_nulo(dia).sum(),
                    marcados_marzo5=dia.calidad.eq(1567).sum(),
                    p999_base=m.vv.loc[:'2026-01'].quantile(.999),
                    pico_vv=dia.vv.max(), hora_pico=str(dia.vv.idxmax()),
                    calidad_pico=dia.loc[dia.vv.idxmax(),'calidad'],
                    lluvia_367_hora=hora.p.sum(min_count=60),
                    lluvia_35_hora=l.loc['2026-03-05 14'].p1.sum(min_count=60)),
        marzo14=dict(inicio=str(alto.index.min()),fin=str(alto.index.max()),
                     minutos=len(alto),minimo=alto.nivel.min(),maximo=alto.nivel.max(),
                     codigo151=alto.calidad.eq(151).sum(),
                     mm_p1_dia=lluvias.p1.sum(min_count=1440),mm_p2_dia=lluvias.p2.sum(min_count=1440),
                     minutos_codigo1=lluvias.calidad.eq(1).sum()))
    (out/'contrastes.json').write_text(json.dumps(datos,default=lambda x:x.item(),indent=2,
                                                 allow_nan=False)+'\n',encoding='utf8', newline="\n")


if __name__=='__main__':
    ejecutar()
