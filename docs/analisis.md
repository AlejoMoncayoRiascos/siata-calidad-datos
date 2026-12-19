# Parte 2 · Qué puede decidirse con estas observaciones

[Tablero](https://alejomoncayoriascos.github.io/siata-calidad-datos/tablero/salud.html) · [Cuaderno](../revision.ipynb) · [Perfiles](../resultados/perfil.csv) · [Pronósticos](../resultados/modelos.csv) · [Calibración](../resultados/calibracion.csv)

## A · Diagnóstico y prioridades

El periodo comprende 217 440 minutos esperados por serie. Los cuatro archivos están ordenados y tienen claves exactas únicas. En la 6004 dos instantes distintos ocupan el mismo minuto. Cuenta una presencia para I1 y se excluyen ambas lecturas del agregado. Los centinelas −999 en lluvia y meteorología y −9999 en radiación quedan como faltantes. No identifiqué centinela en nivel.

| Serie | Filas | Minutos con valor único | Huecos de valor | Mayor hueco | Horas completas |
| --- | ---: | ---: | ---: | ---: | ---: |
| 35 · p1 | 217 440 | 217 433 | 6 | 2 min | 3 620 |
| 367 · temperatura | 217 397 | 217 397 | 22 | 4 min | 3 606 |
| 803 · nivel | 217 318 | 217 318 | 20 | 35 min | 3 609 |
| 6004 · radiación | 214 824 | 214 822 | 207 | 1 752 min | 3 503 |

[Perfil de las doce variables](../resultados/perfil.csv) · [Distribuciones por código](../resultados/codigos.csv) · [Rachas según mes y hora de inicio](../resultados/huecos.csv) · [Controles físicos](../resultados/reglas.json). Un hueco que cruza horas cuenta una vez y mantiene su duración. La estadística angular del perfil describe la codificación. En la agregación se usa la media circular.

| Prioridad y hallazgo | Impacto | Primera acción |
| --- | --- | --- |
| 1 · [Lluvia](../resultados/lluvia_comun.csv). La 367 acumula 31,72 % de p1 en minutos comunes. | Sustituir un canal por otro altera el acumulado y el contexto de alerta. | Instrumentación debe comprobar unidades, factor de conversión y montaje antes de combinar. |
| 2 · [Nivel](../resultados/nivel_mensual.csv). En diciembre hay 1 662 minutos sobre 240 cm, corte descriptivo. | La media aparente queda dominada por datos cuestionados. | Hidrología debe contrastar la referencia y preservar los extremos. |
| 3 · [Radiación](../resultados/huecos.csv). Faltan 1 752 minutos seguidos. | Se pierde más de un ciclo diario. | Telemetría debe cotejar el registrador y recuperar el lote si existe. |
| 4 · [Viento](../resultados/contrastes.json). El 5 de marzo coexisten un pico y 27 minutos con cuatro ceros y código 1567. | Filtrar todo el episodio borraría una posible ráfaga. | Separar el pico de las rachas de ceros y solicitar diagnóstico del anemómetro. |

### A2–A4 · Distribuciones, faltantes y calendario

![Histogramas horarios de doce variables, con sectores de dirección y frecuencia de horas secas](figuras/distribuciones.png)

Las barras de precipitación describen las horas húmedas. El porcentaje de horas secas se calcula sobre todas las horas completas. En p1 el 91,2 % son secas, frente al 79,8 % en p de la 367. La diferencia puede reflejar distinta resolución o respuesta. Las agrupaciones de nivel por encima de 150 cm motivan el contraste por calidad de la sección siguiente. Las direcciones se agrupan por sectores de 45° con el norte centrado en 0°.

![Minutos sin observación por hora y mes para las cuatro variables objetivo](figuras/ausencias.png)

La 6004 pierde minutos en las 24 horas del reloj en abril. La 803 concentra diez ausencias de ese mes en la franja de las 12. La [tabla horaria](../resultados/horas.csv) asigna los minutos a la hora que los perdió. En cambio, el [inventario de rachas](../resultados/huecos.csv) localiza el inicio de cada interrupción.

![Perfil horario y resumen por día de semana con número de días completos](figuras/ciclos.png)

En la 367, la media de temperatura pasa de 16,37 °C a las 06 h a 24,21 °C a las 13 h. Para la semana exijo días completos. El acumulado medio de p1 varía de 2,55 mm el sábado a 8,87 mm el lunes, con 21 y 22 días, respectivamente. Unos pocos aguaceros pueden dominar esas medias. La 6004 solo aporta siete lunes completos. La diferencia descriptiva entre días y la correlación a 168 h no bastan para afirmar un patrón semanal estable.

[Generador de figuras](../src/figuras.py) · [Perfiles y conteos de días](../resultados/diagnostico.json) · [Cálculos horarios](../src/diagnostico.py).

### Nivel 803 · Cuánto cambia el resultado al filtrar

Cada celda es el promedio mensual de medianas horarias en cm. La cifra entre paréntesis es el número de horas incluidas. La última columna es un análisis de sensibilidad que admite desde un minuto con código 1 o 2.

| Mes | Serie recibida, 60/60 | Sin 151 ni 251, 60/60 | Solo 1 y 2, 60/60 | Solo 1 y 2, admite parciales |
| --- | ---: | ---: | ---: | ---: |
| Dic | 20,18 (741) | 2,66 (664) | 2,68 (231) | 2,69 (680) |
| Ene | 2,67 (741) | 2,66 (727) | 2,45 (333) | 2,57 (744) |
| Feb | 2,94 (671) | 2,95 (668) | 2,40 (231) | 2,81 (672) |
| Mar | 13,48 (737) | 3,07 (642) | 2,86 (317) | 3,14 (692) |
| Abr | 3,03 (719) | 3,03 (698) | 3,19 (326) | 3,06 (720) |

La caída aparente de diciembre a abril desaparece al retirar 151 y 251. Al exigir solo códigos 1 y 2 también se pierden muchas horas, posiblemente de forma selectiva. No infiero una tendencia hidrológica ni doy por falsos los picos. En diciembre, de 2 988 negativos, 2 987 tenían 1504 y uno tenía 151. Entre enero y abril hubo 7 325 negativos con código 1. [Desglose y posibles explicaciones](../parte1/negativos_803.md).

## B · Pronóstico a una hora

### B1 y B2 · Qué se predice

Se pronostica la siguiente hora de la **serie recibida**, agregada localmente, incluyendo valores cuestionados con su etiqueta separada. Es una simulación retrospectiva que supone que cada hora anterior ya llegó. La fuente carece de horas de recepción. Usar la validación final de SIATA como filtro en vivo podría incorporar información posterior.

[Agregación](../src/series.py). Exijo 60 minutos únicos, sin imputación. Sumo p1 por su intermitencia, uso mediana de nivel por el riesgo de picos aislados y medias de temperatura y radiación por sus ciclos diarios. La mediana puede ocultar una crecida corta, por lo que los controles de eventos usan minutos. La 6004 sigue UTC. Las demás conservan sus marcas originales.

Para explorar, resto una media centrada de 168 h con al menos 120 datos y luego la media del residuo por hora del día. Esta descomposición queda fuera del ajuste. Para cada objetivo aplico [ADF](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.adfuller.html) y [KPSS](https://doi.org/10.1016/0304-4076(92)90104-Y) con constante y 24 rezagos sobre el mayor tramo continuo de la serie original agregada. Así evito conectar observaciones separadas por huecos.

| Variable | Correlación a 24 h antes → residual | A 168 h antes → residual | Tramo (h) | p ADF | p KPSS |
| --- | --- | --- | ---: | ---: | ---: |
| Nivel | 0,420 → 0,271 | −0,015 → −0,053 | 693 | 0,015 | ≥0,10 |
| Lluvia | 0,029 → 0,002 | 0,009 → −0,005 | 1 826 | <0,001 | ≥0,10 |
| Temperatura | 0,825 → 0,158 | 0,718 → −0,015 | 868 | 0,052 | ≥0,10 |
| Radiación | 0,868 → 0,149 | 0,832 → −0,030 | 245 | 0,135 | ≥0,10 |

Al 5 %, ADF rechaza raíz unitaria en nivel y lluvia. KPSS no rechaza la hipótesis de media constante en los cuatro tramos. El 0,10 es el borde de su tabla. En temperatura y radiación el diagnóstico es inconcluso. La señal a una semana se debilita al eliminar tendencia y ciclo diario. Los tramos tienen duraciones diferentes y cinco meses no identifican un ciclo anual.

#### Otra comprobación de B2 · Descomposición STL y memoria de la señal

En el mismo tramo continuo de ADF y KPSS aplico [STL en statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.tsa.seasonal.STL.html) con periodo de 24 horas y suavizador estacional de 13. El ajuste robusto reduce el peso de extremos en tendencia y ciclo. En p1 lo desactivo para conservar los pulsos de una señal dominada por ceros. La componente diaria de lluvia es descriptiva y puede absorber parte de un aguacero. Los tramos no son contemporáneos y el de radiación cubre apenas diez días. STL usa vecinos futuros y queda fuera del pronóstico.

![Observación, tendencia, componente diaria y residuo en el mayor tramo continuo de cada estación](figuras/stl.png)

![ACF y PACF a 48 horas sobre las series y los residuos de STL](figuras/acf_pacf.png)

La [ACF](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.acf.html) mide la dependencia por rezago y la [PACF](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.pacf.html) la asociación lineal restante al controlar los rezagos intermedios. Uso autocovarianza con denominador fijo y Yule–Walker sin ajuste. A 24 h la ACF de temperatura pasa de 0,797 a 0,196 y la de radiación de 0,744 a 0,129. A una hora la PACF residual sigue en 0,696 y 0,604. Queda memoria de corto plazo. En lluvia la ACF diaria original apenas alcanza 0,052. Los coeficientes difieren de la tabla previa por el tramo, la descomposición y el estimador. [Resultados por rezago](../resultados/diagnostico.json).

### B3 y B4 · Cómo se evita mirar el futuro

[Implementación](../src/pronostico.py) · [Pruebas de causalidad temporal](../tests/test_series.py) · [Todos los resultados](../resultados/modelos.csv).

1. Se comparan persistencia, mismo valor del día anterior y media de la misma hora de los siete días previos con al menos cuatro antecedentes. Se añade cero para lluvia.
2. Ajusto una [autorregresión con variables externas (ARX)](https://www.statsmodels.org/stable/generated/statsmodels.tsa.ar_model.AutoReg.html) por mínimos cuadrados. En la parte autorregresiva equivale a un AR(24) restringido, con coeficientes 2 a 23 fijados a cero, sin diferencias ni medias móviles. Agrego una constante y dos términos de calendario conocidos de antemano. Es una regresión dinámica con estructura AR y no presupone haber ajustado un SARIMA estacional. Los [árboles con potenciación por gradiente](https://doi.org/10.1214/aos/1013203451) reciben los mismos predictores. Uso pérdida absoluta, 80 iteraciones, tasa 0,06, siete hojas como máximo, mínimo 15 registros por hoja y semilla 35. Son decisiones del ensayo, sin búsqueda de hiperparámetros en abril.
3. Para lluvia separo probabilidad de ocurrencia y cantidad positiva con clasificador y regresión gamma de árboles. Su producto estima la media, mientras que el MAE favorece la mediana. La estructura se inspira en [Sloughter et al. (2007)](https://doi.org/10.1175/MWR3441.1). Aquí se dispone de rezagos locales y se usan árboles en lugar del ensamble meteorológico del artículo.
4. Para medir cuánto aporta adaptar solo el nivel local incluyo [suavizado exponencial simple, ETS(A,N,N)](https://otexts.com/fpp3/ets.html). El pronóstico es el nivel anterior. Tras observar el valor, actualizo el nivel sumando α veces el error. Inicio con la primera observación disponible. Un faltante suspende la actualización y el pronóstico inmediatamente posterior. Cada mes elijo α por menor error cuadrático medio de un paso en los meses anteriores, entre 0,05, 0,10, 0,20, 0,40, 0,60, 0,80, 0,95 y 0,99. El modelo no incluye tendencia ni estacionalidad. Sirve de contraste también para lluvia, donde los ceros y las colas limitan el modelo aditivo. Las bandas se estiman empíricamente para todos.
5. [Origen móvil](https://doi.org/10.1016/S0169-2070%2800%2900065-0) cada hora. Reajusto al comenzar febrero, marzo y abril, usando solo meses anteriores desde diciembre. Selecciono por menor MAE de febrero, uso marzo para iniciar la calibración y evalúo abril en horas comunes. Los rezagos y la banda se actualizan al avanzar el reloj. El pronóstico de la hora t puede usar lo observado hasta t−1, condicionado a que ya se haya recibido. Marzo y abril nunca entran en la elección por MAE de febrero.

**Alcance de abril.** Ya se conocían resultados preliminares al ampliar el análisis. El ajuste del reloj respondió a una identidad trigonométrica y a la discrepancia entre plataformas. No se eligió para minimizar el error de abril. ETS se incorporó en la revisión posterior con el mismo calendario. Abril es una prueba retrospectiva, con posible sesgo de diseño. La confirmación independiente requiere un periodo nuevo.

**Comprobación de causalidad temporal.** En una copia de cada serie sumo 100 unidades a partir del 15 de abril a las 12 h, conservando los huecos. La [prueba de integración](../tests/test_originales.py) exige que la selección, el error de febrero y las predicciones e intervalos del ganador hasta esa hora, incluida, permanezcan iguales. También verifica las salidas de ARX, árboles y probabilidades. La [prueba de ETS](../tests/test_series.py) modifica todo abril y comprueba que sus parámetros permanecen iguales. Esto verifica dependencias del código, sin descartar el sesgo de decisiones humanas posteriores.

**El reloj como predictor.** A las 03:00 y a las 09:00 el seno del ciclo diario es el mismo. En la primera ejecución hubo 21 valores de seno en Windows y 22 en Linux. Un árbol puede separar horas por residuos numéricos. En un ensayo con el código de 2e5949b, igualar solo el seno de esas dos horas reprodujo en Linux los errores medios absolutos de Windows para nivel y lluvia a seis decimales. Para respetar todas las simetrías redondeo las dos coordenadas del reloj a 12 decimales antes del ajuste. La [prueba de simetría](../tests/test_series.py) exige 13 valores por eje y 24 pares horarios distintos. Los datos observados mantienen su precisión.

MAE es la media de errores absolutos. RMSE es la raíz del promedio de errores cuadrados. [MASE](https://doi.org/10.1016/j.ijforecast.2006.03.001) divide el MAE por el cambio absoluto medio entre horas contiguas de diciembre y enero. Queda indefinido si la escala es cero. La mejora contrasta el MAE con la persistencia **de abril** sobre las mismas horas.

| Serie y unidad | Selección de febrero | Horas | MAE | RMSE | MASE | Mejora |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Nivel, cm | Árboles | 717 | 0,591 | 0,858 | 0,250 | 5,3 % |
| Lluvia, mm | Cero | 720 | 0,276 | 2,183 | 0,798 | 35,5 % |
| Temperatura, °C | Árboles | 720 | 0,456 | 0,795 | 0,612 | 41,5 % |
| Radiación, W/m² | Árboles | 646 | 48,492 | 96,617 | 0,666 | 44,3 % |

**Comparación estadística.** El [MAE de abril](../resultados/modelos.csv) para ETS y ARX, respectivamente, fue 0,630 y 0,927 cm en nivel, 0,485 y 0,431 mm en lluvia, 0,785 y 0,583 °C en temperatura y 87,608 y 66,746 W/m² en radiación. En las dos últimas, ETS escogió α = 0,99 y siguió muy de cerca la última observación. Incorporarlo al conjunto de candidatos no cambió ningún ganador de febrero.

### B5 · ¿Cuándo deja de proteger la banda del 90 %?

Para cada modelo calculo el percentil 90 de errores absolutos previos en los últimos 28 días calendario, mínimo 100 errores. Sumo y resto ese radio. En lluvia y radiación limito a cero los pronósticos y extremos inferiores. En radiación separo 11–22 UTC de 23–10 UTC, aproximación horaria al día y la noche. El error actual entra solo en el origen siguiente. La ventana es una decisión local. Dependencia, cambios de régimen y empates impiden garantizar cobertura futura.

[Calibración por grupo](../resultados/calibracion.csv). La cobertura es la fracción de observaciones dentro de la banda cerrada. Para evitar premiar bandas excesivas evalúo también su ancho y la puntuación de intervalo IS90, igual al ancho más 20 veces la distancia del dato al extremo más próximo cuando queda fuera. Menor es mejor en la misma unidad. Véanse [Gneiting y Raftery (2007), ec. 43](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf#page=13) y [Gneiting, Balabdaoui y Raftery (2007)](https://doi.org/10.1111/j.1467-9868.2007.00587.x).

| Selección | Dentro / evaluadas | Cobertura | Ancho medio | IS90 | Condición de mayor interés |
| --- | ---: | ---: | ---: | ---: | --- |
| Nivel | 669/717 | 93,3 % | 6,48 cm | 7,66 | 14/19 tras cambios rápidos |
| Lluvia | 658/720 | 91,4 % | 0,017 mm | 5,51 | 35/64 si llovió la hora anterior |
| Temperatura | 652/720 | 90,6 % | 2,06 °C | 3,88 | 58/73 tras cambios rápidos |
| Radiación | 566/646 | 87,6 % | 219,27 W/m² | 296,49 | 289/320 en franja diurna y 277/326 en nocturna |

Cambio rápido significa que el último cambio absoluto ya conocido supera el percentil 90 de diciembre y enero, 2,725 cm o 1,796 °C. Una hora de nivel carece de contexto para ese desglose. En radiación el ancho medio es 442,63 W/m² de día y 0,029 de noche. La franja nocturna resulta demasiado estrecha. En nivel la persistencia obtiene IS90 de 4,58 con ancho 2,56 cm. La ganancia puntual de los árboles tiene un costo en la incertidumbre.

**La trampa de pronosticar cero.** En 673 horas la banda se reduce a un punto. Solo incluye 2 de 64 horas con lluvia observada. Esta partición retrospectiva describe fallos, sin usarla para escoger modelos, por el sesgo de condicionar al resultado que explican [Lerch et al. (2017)](https://doi.org/10.1214/16-STS588). Para ocurrencia, Brier promedia el cuadrado de la diferencia entre la probabilidad estimada y el indicador de lluvia en **todas** las horas. El modelo de dos partes obtiene 0,0630 frente a 0,0810 de la frecuencia histórica de entrenamiento. Su RMSE es 2,126 mm y su MAE 0,362 mm.

**Dos grupos de 64 horas.** Para p1, lluvia significa un acumulado horario mayor que cero. El [cruce del cuaderno, B5–B6](../revision.ipynb) usa la [serie horaria](../resultados/series.csv) y calcula el rezago antes de filtrar abril. Solo 31 horas pertenecen a ambos grupos.

| Hora anterior | Hora evaluada | Horas | Dentro de la banda | Fuera |
| --- | --- | ---: | ---: | ---: |
| Seca | Seca | 623 | 623 | 0 |
| Seca | Con lluvia | 33 | 0 | 33 |
| Con lluvia | Seca | 33 | 33 | 0 |
| Con lluvia | Con lluvia | 31 | 2 | 29 |

En las 64 horas **con lluvia observada**, 62 mediciones superan el límite superior (96,9 %). En las 64 **posteriores a lluvia**, el 54,7 % cubierto incluye 33 horas que ya eran secas y solo dos que seguían húmedas. Se evaluó la misma banda en grupos distintos. La intermitencia ayuda a explicar el resultado. Este cruce por sí solo no demuestra un cambio de régimen ni una mejora por recalibración.

Una [tabla de contingencia de avisos](https://confluence.ecmwf.int/spaces/FUG/pages/673551834/Section%2B12.A%2BStatistical%2BConcepts%2B-%2BDeterministic%2BData) exige declarar cuándo se pronostica el evento y cómo se confirma. Como ejercicio, si se predice lluvia solo cuando el pronóstico puntual supera 0 mm, la referencia de cero omite 64 de 64 horas lluviosas. Se desconoce cuántas tormentas o alertas reales hubo.

### B6 · Recomendación de operación

| Objetivo | Decisión para un piloto supervisado | Cuándo suspender o contrastar |
| --- | --- | --- |
| Nivel | Mantener persistencia como referencia de bajo costo. Probar árboles en paralelo por la pequeña mejora puntual y peor IS90. | Tras un cambio rápido, revisar señal por minuto y consultar la mira. No usar la banda para decidir evacuaciones. |
| Lluvia | Conservar el cero como referencia de MAE. Descartar su valor y su banda como disparadores de avisos. Evaluar en paralelo el modelo de dos partes ya ajustado. | Las 33 transiciones de hora seca a lluviosa quedaron fuera de la banda del cero. Contrastar por episodio, anticipación y coste de las omisiones. |
| Temperatura | Probar árboles con respaldo de persistencia cuando falte el dato de ayer y sí esté la última hora. | Revisar cobertura tras cambios rápidos y ante cambios de sensor. |
| Radiación | Probar árboles de día. Recalibrar noche y transiciones con posición solar. | Sin evidencia de nubosidad local, contrastar cambios abruptos. No anunciar cobertura uniforme. |

**Límite del ETS.** En temperatura y radiación, el [α de 0,99 en abril](../resultados/modelos.csv) da un 99 % de peso a la última observación y un 1 % al nivel anterior. Por eso el [suavizado simple](https://otexts.com/fpp3/ses.html) casi repite la última hora. Dado el [ciclo de 24 horas](figuras/acf_pacf.png), probaría un [ETS estacional](https://otexts.com/fpp3/holt-winters.html) o un SARIMA de periodo 24 frente a ARX y árboles en un periodo nuevo, con los mismos orígenes y horas de evaluación. Solo lo adoptaría si mejora el error y la calibración frente al modelo recomendado.

**Ensayo pendiente para lluvia.** Compararía el percentil móvil actual con una calibración separada por lluvia en la hora anterior, disponible solo si se recibió a tiempo. Exigiría suficientes casos previos por grupo y evaluaría en un periodo nuevo la cobertura, el ancho y la puntuación de intervalo. El 54,7 % es un diagnóstico de la referencia actual. Queda por probar la calibración estratificada. Para la corroboración operativa, véase [1.10](../parte1/06_alertas.md).

Si falta la última hora, suspender el pronóstico operativo propuesto. Antes de desplegar, reproducir con tiempos reales de recepción, evaluar otro periodo y comparar por régimen el error, la cobertura y el costo de fallar. Los resultados corresponden a la señal observada, sin adjudicación física independiente.

## C · Anomalías y decisiones

**C1–C3.** Las [reglas de rango, salto, persistencia y coherencia](../parte1/03_estandares.md) se contrastan con el [puntaje robusto basado en la mediana y la desviación absoluta mediana (MAD)](contraste_803.md). El puntaje usa los 60 minutos anteriores. [Comparación por variable](../resultados/metodos.csv). Cada fila restringe la comparación al soporte común de los tres criterios de esa variable. Un positivo es una objeción. Precisión y exhaustividad dividen las coincidencias positivas por las alertas del método y de la referencia, respectivamente. Una celda vacía indica denominador cero.

- En nivel, sobre 215 527 minutos, las reglas tienen precisión 0,810 y exhaustividad 0,061 respecto a SIATA. MAD obtiene 0,482 y 0,271. Hay 7 466 minutos que solo MAD cuestiona. El [contraste de la 803](contraste_803.md) incluye las tres matrices y explica por qué I2 tiene otro denominador.
- En viento medio, MAD coincide en 12 de 72 marcas del proveedor sobre 216 273 minutos comparables. En radiación la puntuación falta en 111 957 minutos con dato único. En lluvia apenas hay 611 comparables, por la abundancia de ventanas con MAD cero. En temperatura no hay positivos de referencia en el soporte común. No usaría el mismo detector como filtro automático en las cuatro redes.

**Límite de C2.** En la 6004, al sumar las marcas MAD por hora UTC en los cinco meses, las 11 h y las 12 h concentran 1 559 y 2 216 minutos, respectivamente ([conteos](../resultados/contrastes.json)). Al inicio del ciclo luminoso, el ascenso puede contrastar con una hora previa muy estable. También influye la disponibilidad de una MAD positiva. Una marca en esa transición pide comparar con el ciclo solar y el estado del cielo antes de atribuir una avería.

**C4.** El [clasificador por hora](../src/eventos.py) prioriza la ausencia, después los indicios específicos de la variable y finalmente alertas aisladas. La [tabla horaria](../resultados/series.csv) conserva la causa propuesta, evidencia, prioridad, códigos objetados y conteos separados de MAD, reglas y proveedor. La hipótesis orienta el primer contraste y puede cambiar. Las comparaciones con lluvia simultánea son retrospectivas.

| Evidencia | Hipótesis y prioridad | Acción para decidir |
| --- | --- | --- |
| 6004 sin lecturas durante horas completas | Posible comunicación, alta. Con cobertura parcial se investiga adquisición. | Comparar memoria del equipo con acuses. Una ausencia en el CSV admite ambas causas. |
| 803, 14 de marzo 06:47–11:41. 295 minutos entre 315,6 y 344,3 cm con 151. La 35 reporta cero en ambos canales todo el día. | Revisar configuración, escala o referencia, alta. Una tormenta fuera del punto de medición sigue siendo posible. | Cotejar mira, distancia original, sección, lluvia espacial y mantenimiento. Conservar el episodio. |
| 367, 5 de marzo 14:59. Viento medio de 13,47 m/s con código 1. En esa hora p y p1 suman 4,20 y 17,78 mm. | Evento físico potencial, alta. Se busca viento con código 1 sobre el percentil 99,9 de diciembre y enero y lluvia en la hora. | Corroborar con radar y estaciones vecinas. Eliminar el pico podría ocultar un temporal. |
| 367, mismo día. En 27 de 53 minutos con 1567, las cuatro variables de viento valen cero. Hay 46 coincidencias en cinco meses. | Posible falla del sensor. Alta a las 16 h con 31 minutos objetados por el proveedor y media a las 17 h con 18. | Contrastar alimentación y anemómetro con calma real. El pico y los ceros pueden coexistir en una hora. |

**Orden del turno.** Las 538 horas señaladas en nivel durante abril se conservan. La columna `prioridad` de [series.csv](../resultados/series.csv) separa 16 altas, 331 medias y 191 bajas. El orden inicial muestra primero el posible ascenso con lluvia del 3 de abril a las 16 h y la interrupción del 14 a las 12 h. Las señales de la misma hora pueden corresponder a minutos distintos.

| Prioridad | Criterio operativo provisional | Actuación |
| --- | --- | --- |
| Alta | Hora incompleta, posible evento físico, nivel fuera de rango o al menos 30 minutos objetados por un mismo criterio (SIATA o regla local). | Revisar en el turno. Primero los eventos físicos, luego interrupciones y rangos. Contrastar con otros instrumentos y registros de operación. |
| Media | Las demás horas marcadas, incluidas coincidencias entre métodos o indicios específicos. | Revisar por episodio y comprobar si se repite el patrón. |
| Baja | Solo MAD o una objeción genérica del proveedor, incluida oscilación, durante 1–5 minutos, sin control local u otro indicio específico. | Muestrear y escalar si aparece nueva evidencia. |

Los cortes representan media hora y menos de una décima de la hora. No se suman minutos de controles distintos porque pueden solaparse. La prioridad organiza la atención sin cambiar I2 ni descartar señales. Antes de adoptarla, mediría carga por episodio y omisiones tras revisar una muestra de cada grupo. [Reglas de prioridad](../src/eventos.py) y [pruebas de fronteras](../tests/test_eventos.py).

**C5.** [Diccionario de los códigos observados](diccionario.json) y [reglas locales](../parte1/02_indicadores.md). Se separan tiempo de entrega y confiabilidad por variable. Una objeción de viento no invalida la temperatura. MAD sin base queda vacío. Las señales aisladas sin sustento diagnóstico quedan como indeterminadas. Las prioridades pertenecen al control del dato y no son alertas a la población.

## D · Del mismo sitio a estaciones distintas

**D1.** En la 367, con código 1, Spearman es −0,906 para temperatura y humedad y 0,863 para viento medio y máximo, con 216 712 pares. La distancia angular mínima mediana entre direcciones es 12° cuando ambas velocidades son positivas. Entre [p1 y p2](../resultados/relacion_35.json) la correlación de 0,613 cae a 0,272 si al menos un canal registra lluvia. Influyen los ceros compartidos. En las dos redes univariadas comparo [distribuciones por categoría de calidad](../resultados/codigos.csv) y autocorrelación, sin tratar los códigos como cantidades.

![Dos matrices de correlaciones de la estación 367 con escala fija de menos uno a uno](figuras/spearman_367.png)

**D1 y D3 · ¿Cuánto comparten por la hora del día?** Aquí uso las 3 606 horas completas comunes a las seis variables lineales de la 367, sin filtrar la etiqueta de SIATA. Este soporte difiere del contraste por minuto anterior. En cada columna resto la media de esa hora del reloj en los cinco meses y vuelvo a ordenar los valores para obtener Spearman. Temperatura y viento medio pasan de 0,680 a 0,291. Temperatura y humedad mantienen gran parte de su asociación inversa, de −0,911 a −0,804. El primer par comparte más del ciclo diario. Los empates de precipitación y las observaciones dudosas afectan los coeficientes. Las direcciones se tratan por distancia angular porque 359° y 1° son vecinos. [Matriz y tamaño de muestra](../resultados/diagnostico.json).

**D2.** [Distancias y casos](../resultados/contrastes.json) calculados con [haversine](../src/contrastes.py), radio terrestre aproximado de 6 371 km. Los catálogos de [35](https://datos.siata.gov.co/api/access/datafile/86733?format=original) y [367](https://datos.siata.gov.co/api/access/datafile/81161?format=original) informan coordenadas idénticas. La [803](https://datos.siata.gov.co/api/access/datafile/86734?format=original) se ubica a 0,24 km de la 35 y la [6004](https://datos.siata.gov.co/api/access/datafile/81163?format=original) a 21,64 km de la 367. Se trata de distancias entre coordenadas declaradas. Hay que confirmar emplazamiento, sincronía y conexión hidráulica.

**Radiación y temperatura.** Comparé medias de horas completas a 21,64 km, sin rellenar huecos. La 6004 usa UTC. Si el reloj de la 367 fuese UTC−5, al sumar cinco horas a sus marcas, la mayor correlación de Spearman entre radiación y temperatura de cero a tres horas después sería 0,827 a dos horas. Al restar la media por hora del día de cada serie sobre los pares disponibles para cada rezago, el máximo pasa a 0,388 a una hora (3 484 pares). Si ambas marcas ya fueran UTC, el máximo ajustado sería 0,241 sin desfase (3 486 pares). El [contraste de relojes](../resultados/contrastes.json) muestra cuánto depende la interpretación del supuesto. No elegiría el reloj que maximiza la correlación ni inferiría un tiempo de transporte. Este contraste retrospectivo queda fuera de los modelos.

En [217 397 minutos comunes](../resultados/lluvia_comun.csv), p registra 268,60 mm y p1 registra 846,836 mm. Con código 1 en ambas redes quedan 213 670 pares y la razón pasa de 31,72 % a 31,91 %. La diferencia persiste en los cinco meses. Asumo incrementos en mm por minuto según las guías [108](https://datos.siata.gov.co/api/access/datafile/75416) y [107](https://datos.siata.gov.co/api/access/datafile/78214). Verificaría resolución, acumulación, reloj y calibración antes de inferir un factor de corrección.

**D3–D5.** La hipótesis exploratoria es que tras un bloque con lluvia en la 35 aumenta la frecuencia de ascensos en la 803. Comparo bloques consecutivos de cinco minutos completos y código 1 en los valores utilizados. Sumo p1 y calculo la mediana del nivel. La proporción con aumento de nivel al bloque siguiente, redondeando el cambio a 0,1 cm, es 484/1 053 (46,0 %) con lluvia y 12 151/28 536 (42,6 %) sin lluvia. El cambio mediano es cero en ambos grupos.

Uso Spearman por su sensibilidad a asociaciones monótonas y menor dependencia de la magnitud de extremos, con rangos medios en empates. Un [rezago positivo](../resultados/rezagos.csv) compara lluvia con nivel posterior. El máximo de 0 a 180 minutos es 0,192 a cinco minutos. Al restar a cada serie su media por hora del día, queda 0,096 a cero minutos. Al comparar lluvia con diferencia de nivel el máximo es 0,025 a cero. El pequeño contraste descriptivo admite confusión por el ciclo diario, datos excluidos y dependencia entre bloques. No fijaría un tiempo de respuesta ni un umbral de aviso con estos máximos.

## E y F · Uso y límites

[Reproducción](../README.md) · [Producción propuesta](produccion.md) · [Boceto previo](../tablero/boceto.md) · [Consumo opcional en Power BI](consumo_power_bi.md). Antes de operar, validaría episodios con bitácoras independientes y mediría latencia de recepción. Para el tablero ampliaría la consulta a eventos de varios días y al historial de decisiones de campo.
