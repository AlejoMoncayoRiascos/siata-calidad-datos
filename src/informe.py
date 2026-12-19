"""Crea el Markdown de contraste desde las salidas agregadas."""
import json
from pathlib import Path
import pandas as pd


def num(x, k=0):
    if pd.isna(x):
        return 'sin base'
    return f'{x:,.{k}f}'.replace(',',' ').replace('.',',')


def fila(nombre, r):
    conteos=[num(r[k]) for k in ['ambos_sin','d_proveedor','d_propia','ambos_dudan']]
    return '| '+' | '.join([nombre,*conteos,num(r['i2'],3),num(r['kappa'],5)])+' |'


def generar():
    info=json.loads(Path('resultados/contraste_803.json').read_text(encoding='utf8'))
    base=pd.read_csv('resultados/indicadores.csv')
    meses=base[(base.estacion==803) & (base.periodo!='Periodo')]
    u=info['por_magnitud']
    r=u['-2']
    ap=info['aportada_sin_mascaras']
    mar=info['marzo_2026']
    c3=info['c3_soporte_comun']
    tabla='\n'.join(fila(x.periodo,x) for _,x in meses.iterrows())
    sensibilidad='\n'.join(fila(k+' cm',v) for k,v in u.items())
    met=[]
    for key,label in [('regla_vs_siata','Regla frente a SIATA'),('mad_vs_siata','MAD frente a SIATA'),
                      ('mad_vs_regla','MAD frente a regla')]:
        x=c3[key]
        met.append(f"| {label} | {num(x['n'])} | {num(x['ambos_dudan'])} | {num(x['precision']*100,2)} % | {num(x['exhaustividad']*100,2)} % |")
    cruces='\n'.join(met)
    texto=f"""# Nivel 803 · Concordancia y contraste de anomalías

**Resultado.** En {num(r['n'])} minutos con nivel, el {num(r['i2'],2)} % queda sin objeción de ambos criterios cuando la regla local marca únicamente nivel < −2 cm. El componente de SIATA es {num(r['solo_fuente'],2)} %. La diferencia es de {num(r['solo_fuente']-r['i2'],3)} puntos porcentuales. El acuerdo total, que incluye la objeción conjunta, es {num(r['acuerdo'],2)} %.

## Reconciliación de la matriz

A cuenta minutos sin objeciones, B objeciones solo locales, C objeciones solo de SIATA y D objeciones conjuntas. I2 = 100 × A/(A+B+C+D). El código 2 se considera confiable aunque sea diferido.

| Origen | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{fila('Tabla aportada',ap)}
{fila('CSV · umbral −2 cm',r)}
{tabla}

Las celdas aportadas suman {num(ap['n'])}. La tabla recibida identifica {num(ap['d_proveedor']+ap['ambos_dudan'])} objeciones propias frente a {num(r['d_proveedor']+r['ambos_dudan'])} por magnitud, una diferencia neta de {num(ap['d_proveedor']+ap['ambos_dudan']-r['d_proveedor']-r['ambos_dudan'])}. La tabla aportada se registra como entrada declarada en APORTADA. Se reproduce su aritmética. Sin sus reglas completas y máscaras por minuto no se puede establecer qué observaciones cambiaron. Las filas mensuales corresponden al umbral aislado.

**Control de cronología.** Hubo {mar['01_13']} casos B del 1 al 13 de marzo, {mar['14_17']} del 14 al 17 y {mar['18_31']} del 18 al 31. No hay evidencia documental aquí de una intervención durante esos días. Los casos de marzo son anteriores a la ventana propuesta. Para investigar una modificación del cero se necesita la bitácora de ajustes y una referencia independiente.

## Sensibilidad del corte

| Nivel menor que | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{sensibilidad}

Entre −1 y −5 cm el cambio absoluto de I2 es de {num(abs(u['-1']['i2']-u['-5']['i2']),3)} puntos. En cambio B pasa de {num(u['-1']['d_proveedor'])} a {num(u['-5']['d_proveedor'])}. Usar solo I2 ocultaría esta diferencia de carga. El corte de −2 cm es exploratorio. El percentil de los negativos describe este periodo y requiere validación independiente.

## Tarea C · Dos métodos y una etiqueta débil

- **C1.** Para esta comparación añado a la regla de magnitud una diferencia absoluta mayor de 20 cm entre minutos consecutivos. No interpolo huecos. La persistencia y las pruebas de coherencia de las otras redes se documentan en [1.6](../parte1/03_estandares.md).
- **C2.** Calculo el valor absoluto del puntaje Z modificado usando la mediana y la desviación absoluta mediana (MAD) de los 60 minutos estrictamente anteriores. Si 0,67448975 × abs(nivel − mediana) / MAD supera 3,5 marco el minuto. El [NIST, apartado 1.3.5.17](https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) documenta el criterio exploratorio. La ventana móvil es una adaptación local. Faltantes, historia insuficiente o MAD nula dejan {num(info['sin_base_mad_con_nivel'])} minutos con nivel sin puntuación.
- **C3.** Restrinjo los tres cruces a los mismos minutos evaluables. El primer método predice y el segundo sirve de comparación. Un positivo es una solicitud de revisión. La precisión divide las objeciones conjuntas entre las del primero. La exhaustividad divide las conjuntas entre las del segundo.

| Comparación | Minutos comunes | Ambos objetan | Precisión relativa | Exhaustividad relativa |
| --- | ---: | ---: | ---: | ---: |
{cruces}

El detector estadístico encuentra más objeciones de la fuente y genera más consultas. Puede señalar el ascenso de una creciente real. El control determinista detecta extremos prefijados y puede pasar por alto oscilaciones moderadas. No seleccionaría el método con mayor κ sin arbitraje.

**Casos para arbitraje.** En {num(info['patrones_siata_regla_mad'].get('001',0))} minutos solo MAD objeta, en {num(info['patrones_siata_regla_mad'].get('010',0))} solo la regla determinista y en {num(info['patrones_siata_regla_mad'].get('100',0))} solo SIATA. Contrastar episodios completos con lluvia, nivel de referencia y bitácoras. El archivo JSON incluye los ocho patrones en el orden SIATA, regla y MAD, con 1 para objeción.

[Definiciones y literatura](../parte1/I2_I3.md) · [Código](../src/indicadores.py) · [Cálculos](../resultados/contraste_803.json) · [Tabla mensual](../resultados/indicadores.csv)

Documento generado mediante `python -m src.informe` desde la raíz.
"""
    Path('docs/contraste_803.md').write_text(texto,encoding='utf8')


if __name__=='__main__':
    generar()
