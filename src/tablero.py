"""HTML autónomo. Las únicas entradas son tablas derivadas de la prueba."""
import base64
import gzip
import json
from pathlib import Path
import pandas as pd
from .concordancia import CORTES, DICC


def generar():
    base = Path("resultados")
    m = pd.read_csv(base/"indicadores.csv")
    h = pd.read_csv(base/"horas.csv")
    s = pd.read_csv(base/"series.csv")
    nivel = {'aceptable':0, 'por verificar':1, 'alerta':2, 'crítico':3}
    for i, r in m.iterrows():
        j = h[(h.codigo == r.estacion) & (h.variable == r.variable)]
        if r.periodo != 'Periodo':
            j = j[j.hora_archivo.str.startswith(r.periodo)]
        if j.observados.sum() != r.presentes or len(j)*60 != r.esperados:
            raise ValueError('Regenerar horas.csv e indicadores.csv')
        m.loc[i,'e1'] = max(j.estado, key=nivel.get)
        m.loc[i,'criticas'] = (j.estado == 'crítico').sum()
        m.loc[i,'horas'] = len(j)
    series = {}
    campos = ['valor','minutos','siata','propia','regla','pronostico','inferior','superior','pares']
    calendario = pd.date_range('2025-12-01','2026-05-01',freq='h',inclusive='left')
    for v, g in s.groupby('variable'):
        if not pd.DatetimeIndex(g.hora).equals(calendario):
            raise ValueError('Revisar calendario de '+v)
        series[v] = json.loads(g[campos].to_json(orient='values',double_precision=6))
    def filas(nombre):
        return json.loads(pd.read_csv(base/nombre).to_json(orient='records'))
    datos = dict(series=series, indicadores=json.loads(m.to_json(orient='records')),
                 rezagos=filas('rezagos.csv'), modelos=filas('modelos.csv'),
                 limites=CORTES, codigos=DICC)
    raw = json.dumps(datos,ensure_ascii=False,separators=(',',':')).encode()
    carga = base64.b64encode(gzip.compress(raw,mtime=0)).decode()
    html = Path('tablero/plantilla.html').read_text(encoding='utf8')
    Path('tablero/salud.html').write_text(html.replace('__DATOS__', carga),encoding='utf8')


if __name__ == '__main__':
    from .consumo_bi import exportar
    exportar()
    generar()
