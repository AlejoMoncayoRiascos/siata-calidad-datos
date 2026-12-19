"""Resultados agregados para 1.3, C y F2. Ejecutar python -m src.indicadores."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
from src.reglas import INDICE, REDES, leer, solar, racha
from .nivel import condiciones, motivo, NIVEL_CM
from .concordancia import VERSION, cruce, etiquetas, estado, metricas, mad_previo, dividir

DESTINO=Path('resultados')
# Aportación del candidato. Se audita por separado y jamás se usa para entrenar o fijar reglas.
APORTADA=(190712,372,24641,1593)


def prueba_minuto(c,v,d,control=None):
    x=d[v]
    if c==803:
        if control is None:
            raise ValueError("Falta el control de nivel con p1")
        return control[["rango","escalon","negativo"]].any(axis=1)
    if c==6004:
        return solar(d.index,x)[1]
    if v in ('p1','p2','p'):
        return x.lt(0) | x.ge(30)
    if v in ('dv','dv_max'):
        return ~x.between(0,360)
    if v in ('vv','vv_max'):
        return x.lt(0) | d.vv.gt(d.vv_max)
    if v=='h':
        return ~x.between(0,100)
    if v=='pr':
        return x.le(0) | racha(x)
    if v=='t':
        return x.le(-273.15) | racha(x)
    raise ValueError(v)


def minutos(c,v,d,control=None):
    obj,tiempo=etiquetas(c,v,d.calidad)
    disponible=d[v].notna() & np.isfinite(d[v])
    propia=prueba_minuto(c,v,d,control).astype('boolean').where(disponible)
    if v in ('vv','vv_max'):
        propia=propia.where(d.vv.notna() & d.vv_max.notna())
    m=pd.DataFrame({'presente':disponible, 'siata':obj.where(disponible),
                    'propia':propia, 'tiempo':tiempo.where(disponible)})
    m.index=m.index.floor('min')
    col=m.index.duplicated(keep=False)
    # Para dos marcas en el mismo minuto solo se contabiliza presencia.
    if col.any():
        m.loc[col,['siata','propia','tiempo']]=pd.NA
        m=m.groupby(level=0).max()
    m=m.reindex(INDICE)
    m['presente']=m.presente.astype('boolean').fillna(False)
    return m


def resumen(m):
    x=cruce(m.siata,m.propia)
    tr=int(m.tiempo.sum())
    leibles=int(m.tiempo.count())
    p=dividir(100*tr,leibles)
    presentes=int(m.presente.sum())
    return dict(esperados=len(m),presentes=presentes,i1a=dividir(100*presentes,len(m)),
                sin_par=presentes-x['n'], **x,estado_i2=estado(x['i2'],'I2'),
                tiempo_real=tr,base_i3=leibles,i3=p,estado_i3=estado(p,'I3'))


def diagnostico(n,m,control):
    h=n.nivel
    proveedor=m.siata
    regla=m.propia
    casos=(control.negativo & ~proveedor).fillna(False)
    marzo=casos.loc['2026-03']
    franjas=[('01','13'),('14','17'),('18','31')]
    periodo={f'{a}_{b}':int(marzo.loc[f'2026-03-{a}':f'2026-03-{b}'].sum()) for a,b in franjas}
    umbrales={str(k):cruce(proveedor,h.lt(k).where(h.notna())) for k in [0,-1,-2,-3,-4,-5]}
    # La matriz principal pregunta si alguna regla se activó. La alternativa
    # estricta excluye los minutos que no permiten evaluar el escalón.
    combinada={str(k):cruce(proveedor,control.rango | control.escalon | h.lt(k))
               for k in [0,-1,-2,-3,-4,-5]}
    r1=regla.mask(control.sin_contexto)
    desglose={}
    motivos=motivo(control)
    for nombre in ['RANGO','NEGATIVO','ESCALON_SECO']:
        elegidos=motivos.eq(nombre)
        desglose[nombre]=dict(minutos=int(elegidos.sum()),
          acepta=int((elegidos & ~proveedor).sum()),duda=int((elegidos & proveedor).sum()),
          codigos={str(int(k)):int(v) for k,v in n.calidad[elegidos].value_counts().items()})
    z=mad_previo(h)
    mad=z.abs().gt(3.5).astype('boolean').where(z.notna())
    ok=proveedor.notna() & r1.notna() & mad.notna()
    f,p,t=proveedor[ok],r1[ok],mad[ok]
    c3={'regla_vs_siata':cruce(f,p),'mad_vs_siata':cruce(f,t),'mad_vs_regla':cruce(p,t)}
    casos_cruce={}
    for clave,grupo in pd.DataFrame({'SIATA':f,'regla':p,'MAD':t}).groupby(['SIATA','regla','MAD']):
        casos_cruce[''.join(str(int(b)) for b in clave)]=len(grupo)
    return {'version':VERSION,'aportada':metricas(*APORTADA),'combinada':combinada,'motivos':desglose,
        'contexto_insuficiente':int(control.sin_contexto.sum()),
        'por_magnitud':umbrales,'marzo_2026':periodo,
        'alternativa_contexto_completo':cruce(proveedor,r1),
        'sin_base_mad_con_nivel':int((z.isna() & h.notna()).sum()),
        'c3_soporte_comun':c3, 'patrones_siata_regla_mad':casos_cruce}


def ejecutar():
    DESTINO.mkdir(exist_ok=True)
    filas=[]
    p1=leer(35).reindex(INDICE).p1
    for c in REDES:
        d=leer(c)
        if c!=6004:
            d=d.reindex(INDICE)
        for v in d.columns.drop('calidad'):
            control=condiciones(d.nivel,p1) if c==803 else None
            m=minutos(c,v,d,control)
            if c==803:
                info=diagnostico(d,m,control)
                (DESTINO/'contraste_803.json').write_text(json.dumps(info,ensure_ascii=False,
                    indent=2,allow_nan=False)+'\n',encoding='utf8', newline="\n")
            for fecha,g in [('Periodo',m),*m.groupby(m.index.to_period('M'))]:
                filas.append(dict(version=VERSION,estacion=c,variable=v,periodo=str(fecha),**resumen(g)))
    salida=pd.DataFrame(filas)
    salida.to_csv(DESTINO/'indicadores.csv',index=False,float_format='%.9f', lineterminator="\n")
    print(salida.loc[salida.estacion.eq(803),['periodo','n','ambos_sin','d_proveedor',
                        'd_propia','ambos_dudan','i2','kappa','i3']].to_string(index=False))


if __name__=='__main__':
    ejecutar()
