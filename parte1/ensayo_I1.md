# I1 · ¿Cuánto se pierde cuando faltan tres minutos?

**Resultado del piloto.** Con 95 % de completitud, el patrón de los huecos importa para los errores grandes. La media de la lluvia omitida fue parecida en los dos diseños. Para evaluar el riesgo de perder un pico hay que mirar también los errores menos frecuentes.

## 1. Ocultar observaciones conocidas

Partí de horas con 60 mediciones, una por minuto, todas con código 1. Para lluvia elegí horas con acumulado positivo. En cada hora oculté de uno a seis minutos, sin alterar los originales, y recalculé el agregado con los valores restantes. El error absoluto es la diferencia en valor absoluto entre el agregado de la hora original y el de la hora recortada.

Con tres minutos ausentes probé todas las posiciones posibles de un bloque de tres (58 por hora) y de tres minutos separados por 20 minutos (20 por hora). Cada diseño da el mismo peso a cada hora. El percentil 99 (P99) indica el error que no se superó en aproximadamente 99 de cada 100 combinaciones de hora y posición del hueco. Las posiciones de una misma hora se solapan.

| Variable y agregado | Horas | P99 dispersos | P99 seguidos |
| --- | ---: | ---: | ---: |
| 35 · suma de p1 (mm) | 270 | 1,524 | 2,540 |
| 35 · suma de p2 (mm) | 263 | 1,524 | 2,540 |
| 803 · máximo de nivel (cm) | 1 431 | 0,200 | 0,300 |
| 367 · media de temperatura (°C) | 3 453 | 0,024 | 0,073 |
| 6004 · media de radiación (W/m²) | 3 137 | 9,062 | 18,749 |

En p1 el error medio fue 0,1521 mm con minutos dispersos y 0,1525 mm en bloque. El P95 fue 0,762 mm en ambos diseños. El P99 sí cambió. Esto justifica observar la continuidad además del porcentaje. El experimento compara dos patrones específicos. No estima la probabilidad de una falla real. Las horas completas con código 1 podrían ser distintas de aquellas donde falla la estación.

[Resultados por variable y cantidad de minutos](../resultados/errores.csv) · [Código del ensayo](../src/piloto_i1.py)

## 2. Límites de la calibración

**Incertidumbre.** La referencia del ensayo es el agregado observado completo, que también puede tener error. Para contrastar la pérdida con la incertidumbre del mismo agregado, solicitaría certificados, modelo del instrumento y trazabilidad de los errores. En sumas y medias consideraría las covarianzas que correspondan, siguiendo [NIST TN 1297, § 5.1](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-5-combined-standard-uncertainty). Para máximos evaluaría el efecto de la selección del pico. Acordaría el nivel de cobertura y la tolerancia admisible antes de comparar. No consta aquí una incertidumbre específica suficiente para derivar los cortes.

**Rezago.** Como exploración, supuse que 35 y 803 comparten reloj. Tomé bloques completos de cinco minutos con código 1, sumé p1 y calculé la mediana del nivel. Comparé mediante Spearman la lluvia de cada bloque con el nivel de 0 a 180 minutos después, cada cinco minutos. Repetí con el cambio de la mediana respecto al bloque inmediatamente anterior. Excluí pares incompletos. El mes corresponde al bloque de lluvia. El valor 0 de la columna mes representa todo el período.

El máximo para nivel fue 0,192 a cinco minutos (33 202 pares), muy cerca del 0,188 simultáneo. Los máximos mensuales estuvieron entre cero y diez minutos. Para el cambio de nivel, el máximo global fue 0,025 a cero minutos. Hay muchos empates en lluvia y persistencia del nivel. Los pares disponibles cambian con el rezago. Estos resultados no establecen un tiempo seguro de espera.

En el [modelo de Snyder de HEC-HMS](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/transform/snyder-unit-hydrograph-model), el rezago vincula el centro temporal de la precipitación efectiva con el pico del hidrograma unitario. Aquí comparé lluvia puntual con nivel. Antes de fijar una tolerancia operativa habría que confirmar los relojes, la representatividad espacial, los tiempos de llegada y los eventos. El margen de actuación debe contemplar además el procesamiento y la comunicación.

[Curvas de rezago en formato tabular](../resultados/rezagos.csv)

## 3. Carga que habría generado el piloto

En 3 624 horas de nivel 803 se obtuvieron 3 349 aceptables, 4 en alerta, 11 críticas y 260 por verificar. Agrupando horas críticas contiguas hubo 10 episodios de revisión. I1c fue la única causa de escalamiento a crítico en dos horas. La ausencia de contexto suficiente se muestra separadamente.

| Corte crítico de I1b | Horas críticas de nivel | Episodios críticos |
| --- | ---: | ---: |
| 2 minutos | 12 | 11 |
| 3 minutos | 11 | 10 |
| 5 minutos | 10 | 9 |

Para este contraste solo cambié I1b. Las tres alternativas mantienen I1a e I1c fijos. La diferencia de carga no demuestra cuál protege mejor a la comunidad. Para escoger el corte, contrastaría los episodios con el historial de alertas y fallas, mediría omisiones, falsas alarmas y tiempo de anticipación, y validaría en eventos posteriores separados de los usados para definir los cortes. Faltan el historial operativo, los registros de llegada y la revisión con el equipo. Los conteos son de estados de calidad reconstruidos a posteriori.

[Estados y causas por hora](../resultados/horas.csv) · [Sensibilidad por estación y variable](../resultados/carga.csv). Las causas empatadas se conservan y sus conteos pueden solaparse.
