"""C2–C4 y F4. Una hipótesis prioritaria por hora, conservando señales simultáneas."""
import numpy as np
import pandas as pd
from .concordancia import mad_previo, cruce
from .contrastes import viento_nulo
from .nivel import PASO, SALTO
from .reglas import INDICE

VIENTO = ('vv','vv_max','dv','dv_max')


def comparar(x, m, control):
    z = mad_previo(x)
    mad = z.abs().gt(3.5).astype('boolean').where(z.notna())
    local = m.propia if control is None else m.propia.mask(control.sin_contexto)
    ok = mad.notna() & m.siata.notna() & local.notna()
    pares = {'regla':local[ok], 'mad':mad[ok], 'siata':m.siata[ok]}
    filas = []
    for a,b in [('regla','siata'),('mad','siata'),('mad','regla')]:
        filas.append(dict(metodo=a,referencia=b,sin_mad_con_valor=(x.notna() & z.isna()).sum(),
                          **cruce(pares[b],pares[a])))
    return mad.resample('h').sum(min_count=1), filas


def clasificar(tabla, v, datos, p1):
    """La primera condición aplicable domina. La lluvia concurrente es retrospectiva."""
    t = tabla
    faltan = t.minutos.lt(60)
    causas, tipos, pruebas, prioridades = [], [], [], []

    def regla(mascara, tipo, evidencia, prioridad='Media'):
        causas.append(mascara.fillna(False).to_numpy(dtype=bool))
        tipos.append(tipo)
        pruebas.append(evidencia)
        prioridades.append(prioridad)

    regla(t.minutos.eq(0), 'Comunicación', 'Sin lecturas utilizables', 'Alta')
    regla(faltan, 'Adquisición', 'Hora incompleta o colisión', 'Alta')
    regla(t.valor.isna(), 'Indeterminado', 'Agregado no definido')
    if v == 'nivel':
        h = datos.nivel.reindex(INDICE).round(1)
        ascenso = h.diff(PASO).round(1).gt(SALTO) & h.rolling(PASO+1).count().eq(PASO+1)
        lluvia = p1.shift().rolling(120).sum().gt(0)
        regla(t.regla.str.contains('RANGO'), 'Configuración', 'Escala o referencia por contrastar', 'Alta')
        regla((ascenso & lluvia).resample('h').max(), 'Evento físico', 'Ascenso con lluvia previa', 'Alta')
        regla(t.regla.str.contains('ESCALON'), 'Sensor', 'Cambio sin lluvia local')
        regla(t.regla.str.contains('NEGATIVO'), 'Configuración', 'Revisar cero y lecho')
    if v in VIENTO:
        rapido = datos.vv.gt(datos.vv.loc[:'2026-01'].quantile(.999)) & datos.calidad.eq(1)
        fuerte = rapido.resample('h').max() & datos.p.resample('h').sum(min_count=60).gt(0)
        ceros = viento_nulo(datos).resample('h').max()
        regla(fuerte & ceros, 'Evento físico', 'Viento alto con lluvia + ceros 1567', 'Alta')
        regla(fuerte, 'Evento físico', 'Viento > P99,9 y lluvia en la hora', 'Alta')
        regla(ceros, 'Sensor', 'Cuatro ceros y 1567')
    if v == 'radiacion':
        regla(t.codigos.str.contains('1582'), 'Configuración', 'Comprobar reloj y cero nocturno')
    regla(t.propia.gt(0), 'Sensor', 'Control local activado')
    if v == 'nivel':
        regla(t.codigos.str.contains('1502|2502'), 'Sensor', 'Oscilación por verificar')
    regla(t.mad.gt(0), 'Indeterminado', 'Desviación estadística')
    regla(t.siata.gt(0), 'Indeterminado', 'Revisión del proveedor')
    for nombre, opciones in [('tipo',tipos), ('evidencia',pruebas), ('prioridad',prioridades)]:
        t[nombre] = np.select(causas, opciones, default='')
