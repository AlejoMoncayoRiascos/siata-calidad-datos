"""Ensambla un HTML que funciona sin red ni acceso a los CSV originales."""
from pathlib import Path
import pandas as pd
from .concordancia import CORTES


def generar():
    m=pd.read_csv('resultados/indicadores.csv')
    h=pd.read_csv('resultados/horas.csv')
    nivel={'aceptable':0,'por verificar':1,'alerta':2,'crítico':3}
    for i,r in m.iterrows():
        j=h[(h.codigo==r.estacion)&(h.variable==r.variable)]
        if r.periodo!='Periodo':
            j=j[j.hora_archivo.str.startswith(r.periodo)]
        if j.observados.sum()!=r.presentes or len(j)*60!=r.esperados:
            raise ValueError('I1 requiere regenerar horas.csv e indicadores.csv')
        m.loc[i,'e1']=max(j.estado,key=nivel.get)
        m.loc[i,'criticas']=int((j.estado=='crítico').sum())
        m.loc[i,'horas']=len(j)
    html=Path('tablero/plantilla.html').read_text(encoding='utf8')
    for k,(alto,bajo) in CORTES.items():
        if f'desde {alto} %, alerta desde {bajo} %' not in html:
            raise ValueError(f'Actualizar umbrales de {k} en la ayuda')
    Path('tablero/salud.html').write_text(html.replace('__ROWS__',m.to_json(orient='records')),encoding='utf8')


if __name__=='__main__':
    generar()
