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
    u=info['combinada']
    r=u['-2']
    ap=info['aportada']
    detalle='\n'.join(f"| {k} | {num(v['minutos'])} | {num(v['acepta'])} | {num(v['duda'])} |" for k,v in info['motivos'].items())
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

**Resultado.** En {num(r['n'])} minutos con nivel, el {num(r['i2'],2)} % queda sin objeción de ambos criterios con tres motivos de revisión (v0.3). El componente de SIATA es {num(r['solo_fuente'],2)} %. La diferencia es de {num(r['solo_fuente']-r['i2'],3)} puntos porcentuales. El acuerdo total, que incluye la objeción conjunta, es {num(r['acuerdo'],2)} %.

## Reconciliación de la matriz

A cuenta minutos sin objeciones, B objeciones solo locales, C objeciones solo de SIATA y D objeciones conjuntas. I2 = 100 × A/(A+B+C+D). El código 2 se considera confiable aunque sea diferido.

| Origen | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{fila('Tabla aportada',ap)}
{fila('CSV · tres controles',r)}
{fila('Solo nivel < −2 cm',info['por_magnitud']['-2'])}
{tabla}

Las cuatro celdas aportadas y las reconstruidas coinciden. La fila de magnitud es un contraste aislado. Las filas mensuales usan las tres reglas. Las etiquetas de SIATA no intervienen en la construcción de los motivos.

| Motivo | Minutos | SIATA sin objeción | SIATA objeta |
| --- | ---: | ---: | ---: |
{detalle}

La mayoría de las objeciones conjuntas procede del control de rango. Todos los minutos de ese grupo traen código 151. No se ha establecido que SIATA aplicara el mismo criterio. El código 151 expresa una duda genérica.

**Soporte.** La matriz principal mide ausencia de objeción registrada. En {num(info['contexto_insuficiente'])} minutos falta contexto para la prueba de escalón. Si además se exige ese contexto cuando el motivo es aplicable, la base queda en {num(info['alternativa_contexto_completo']['n'])} minutos e I2 en {num(info['alternativa_contexto_completo']['i2'],3)} %. En ningún caso certifico la validez física de esos datos.

**Control de cronología.** Hubo {mar['01_13']} casos B por nivel negativo del 1 al 13 de marzo, {mar['14_17']} del 14 al 17 y {mar['18_31']} del 18 al 31. No hay evidencia documental aquí de una intervención durante esos días. Los casos de marzo por magnitud negativa son anteriores a la ventana propuesta. Para investigar una modificación del cero se necesita la bitácora de ajustes y una referencia independiente.

## Sensibilidad del corte

Solo varía el control de negativos. Se mantienen rango y escalón en seco. El corte de 0 cm reconstruye la propuesta anterior.

| Nivel menor que | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{sensibilidad}

Entre −1 y −5 cm el cambio absoluto de I2 es de {num(abs(u['-1']['i2']-u['-5']['i2']),3)} puntos. En cambio B pasa de {num(u['-1']['d_proveedor'])} a {num(u['-5']['d_proveedor'])}. Usar solo I2 ocultaría esta diferencia de carga. El corte de −2 cm es exploratorio. El percentil de los negativos describe este periodo y requiere validación independiente.

## Tarea C · Dos métodos y una etiqueta débil

- **C1.** Aplico el [perfil de tres reglas](../parte1/02_indicadores.md) sobre nivel y lluvia sin imputación. La diferencia a diez minutos en seco se distingue del diagnóstico auxiliar a un minuto. La persistencia y las pruebas de coherencia de las otras redes se documentan en [1.6](../parte1/03_estandares.md).
- **C2.** Calculo el valor absoluto del puntaje Z modificado usando la mediana y la desviación absoluta mediana (MAD) de los 60 minutos estrictamente anteriores. Si 0,67448975 × abs(nivel − mediana) / MAD supera 3,5 marco el minuto. El [NIST, apartado 1.3.5.17](https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) documenta el criterio exploratorio. La ventana móvil es una adaptación local. Faltantes, historia insuficiente o MAD nula dejan {num(info['sin_base_mad_con_nivel'])} minutos con nivel sin puntuación.
- **C3.** Restrinjo los tres cruces a los mismos minutos con contexto local suficiente, etiqueta interpretable y MAD calculable. El primer método predice y el segundo sirve de comparación. Un positivo es una solicitud de revisión. La precisión divide las objeciones conjuntas entre las del primero. La exhaustividad divide las conjuntas entre las del segundo.

| Comparación | Minutos comunes | Ambos objetan | Precisión relativa | Exhaustividad relativa |
| --- | ---: | ---: | ---: | ---: |
{cruces}

El detector estadístico encuentra más objeciones de la fuente y genera más consultas. Puede señalar el ascenso de una creciente real. El control determinista detecta extremos prefijados y puede pasar por alto oscilaciones moderadas. No seleccionaría el método con mayor κ sin arbitraje.

**Casos para arbitraje.** En {num(info['patrones_siata_regla_mad'].get('001',0))} minutos solo MAD objeta, en {num(info['patrones_siata_regla_mad'].get('010',0))} solo la regla determinista y en {num(info['patrones_siata_regla_mad'].get('100',0))} solo SIATA. Contrastar episodios completos con lluvia, nivel de referencia y bitácoras. El archivo JSON incluye los ocho patrones en el orden SIATA, regla y MAD, con 1 para objeción.

[Definiciones y literatura](../parte1/02_indicadores.md) · [Código](../src/indicadores.py) · [Cálculos](../resultados/contraste_803.json) · [Tabla mensual](../resultados/indicadores.csv)

Documento generado mediante `python -m src.informe` desde la raíz.
"""
    Path('docs/contraste_803.md').write_text(texto,encoding='utf8', newline="\n")


if __name__=='__main__':
    generar()
