"""HTML autónomo. Las únicas entradas son tablas derivadas de la prueba."""
import base64
import gzip
from io import BytesIO
import json
from pathlib import Path
import pandas as pd
from .concordancia import CORTES, DICC
from .diagnostico import matriz_367
from .eventos import MEDIA_HORA, AVISO_BREVE


def generar():
    base = Path("resultados")
    m = pd.read_csv(base/"indicadores.csv")
    h = pd.read_csv(base/"horas.csv")
    s = pd.read_csv(base/"series.csv", dtype={"minuto_pico": str})
    # Ausencias de I1 por hora del reloj. Un hueco puede cruzar varias horas.
    h['mes'] = h.hora_archivo.str[:7]
    h['hora'] = h.hora_archivo.str[11:13]
    h['ausentes'] = 60 - h.observados
    faltas = h.groupby(['variable','mes','hora']).ausentes.sum().unstack()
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
        peor = j[j.estado == m.loc[i,'e1']]
        m.loc[i,'motivos'] = ', '.join(sorted(set(
            k for x in peor.causa.dropna() for k in x.split('+'))))
        m.loc[i,'racha'] = j.I1b_min.max()
        m.loc[i,'sin_contexto'] = j.contexto_incierto.sum()
    series = {}
    campos = ['valor','minutos','siata','propia','regla','pronostico','inferior','superior','pares',
              'mad','codigos','tipo','evidencia','prioridad']
    calendario = pd.date_range('2025-12-01','2026-05-01',freq='h',inclusive='left')
    for v, g in s.groupby('variable'):
        if not pd.DatetimeIndex(g.hora).equals(calendario):
            raise ValueError('Revisar calendario de '+v)
        extras = ['pico_vv', 'minuto_pico'] if v == 'vv' else []
        series[v] = json.loads(g[campos + extras].to_json(orient='values',double_precision=6))
    def filas(nombre):
        return json.loads(pd.read_csv(base/nombre).to_json(orient='records'))
    mapa = {v: faltas.loc[v].to_numpy().tolist() for v in series}
    horarias = s.pivot(index="hora", columns="variable", values="valor")
    horarias.index = pd.to_datetime(horarias.index)
    matriz = matriz_367(horarias)
    if matriz != json.loads((base / "diagnostico.json").read_text(encoding="utf8"))["matriz_367"]:
        raise ValueError("La matriz no coincide con las series. Ejecutar python -m src.diagnostico")
    datos = dict(matriz=matriz, carga_alta=MEDIA_HORA, aviso_breve=AVISO_BREVE,
                 faltas=mapa, series=series, indicadores=json.loads(m.to_json(orient='records')),
                 rezagos=filas('rezagos.csv'), modelos=filas('modelos.csv'),
                 limites=CORTES, codigos=DICC, calibracion=filas('calibracion.csv'))
    raw = json.dumps(datos,ensure_ascii=False,separators=(',',':')).encode()
    buffer = BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode='wb', mtime=0, compresslevel=9) as gz:
        gz.write(raw)
    carga = base64.b64encode(buffer.getvalue()).decode()
    html = Path('tablero/plantilla.html').read_text(encoding='utf8')
    Path('tablero/salud.html').write_text(html.replace('__DATOS__', carga),encoding='utf8', newline="\n")


if __name__ == '__main__':
    from .consumo_bi import exportar
    exportar()
    generar()
