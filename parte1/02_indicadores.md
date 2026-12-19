# 1.3. Indicadores de calidad

La [OMM, mediante WDQMS](https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/wmo-integrated-global-observing-system-wigos/implementation-of-wmo-integrated-global-observing-system-wigos/wdqms-wigos-data-quality-monitoring-system), sigue la disponibilidad, la calidad y la oportunidad de las observaciones. Adopto esas tres perspectivas. I1 cuenta qué llegó. I2 evalúa cuántos minutos quedan sin objeción y I3 identifica cuáles se reportaron en tiempo real. Una observación tardía puede ser útil para investigación, aunque haya llegado después de una decisión operativa.

| Comparación | Indicador publicado | Qué activa la revisión |
| --- | --- | --- |
| ¿Hay observaciones? | I1 · % de intervalos con valor | Una pérdida, su duración y el contexto de lluvia |
| ¿Superan los controles? | I2 · % de pares sin objeción | Volumen de objeciones y desacuerdos |
| ¿Llegaron a tiempo según el proveedor? | I3 · % marcado en tiempo real | Registros diferidos |

## I1. Completitud de observaciones por variable

**Una sola cifra para comparar estaciones.** I1 es la cobertura del periodo. El tablero separa este porcentaje del estado de la peor hora. La duración y la lluvia previa ayudan a priorizar pérdidas y no cambian el porcentaje.

| Campo | Especificación |
| --- | --- |
| Nombre y dimensión de calidad | I1 · Cobertura de observaciones · Completitud. |
| Objetivo y pregunta que responde | Detectar vacíos. ¿Qué porcentaje de los intervalos esperados tiene una medición de esta variable? |
| Fórmula | **I1 = 100 × O / E** (campo `i1a`). E cuenta los intervalos programados y O los que tienen al menos un valor original finito distinto del centinela. Si E = 0, informar «sin base». |
| Unidad de medida y periodicidad de cálculo | Porcentaje horario. Para días o meses dividir la suma de O por la de E y multiplicar por 100. Mostrar también E − O. |
| Fuente de datos y nivel de agregación | CSV y calendario vigente por estación y variable. Conservar el reloj del archivo. |
| Umbrales de semáforo y justificación | En una hora de 60 minutos, aceptable con 60, alerta con 57–59 y crítico con menos de 57. El piloto tolera hasta tres pérdidas dispersas antes de escalar. Ver excepciones y ensayo abajo. |
| Responsable y acción correctiva asociada | Calidad localiza el intervalo. Telemetría revisa filas ausentes e instrumentación investiga centinelas. Recalcular tras recuperar datos. |
| Limitaciones y posibles sesgos | Una lectura dudosa cuenta como presente. Un calendario incorrecto sesga E. I1 no mide precisión ni latencia. |

El cero de lluvia cuenta como observación. Conservo el centinela en la fuente y lo trato como faltante en el cálculo. Excluyo valores imputados. Si hay varias lecturas en un intervalo, cuento como máximo una presencia y registro la coincidencia para revisión. Esta decisión sirve para medir cobertura y deja abierta la selección del valor para otros análisis.

### Medición y decisión

En el código I1a contiene el indicador. I1b e I1c son diagnósticos auxiliares del semáforo. Para cada intervalo programado, P vale 1 si hay observación y 0 si falta.

- **I1a · Cobertura.** O es la suma de P y E el número de intervalos esperados.
- **I1b · Continuidad.** Si hay observación, la racha R vuelve a cero. Si falta, R se incrementa en la duración del intervalo. I1b es el máximo de R alcanzado en la hora. Una pérdida que empieza en la hora anterior conserva su duración acumulada. La primera hora se mide desde el inicio del archivo.
- **I1c · Cobertura con lluvia previa.** En el piloto solo se aplica al nivel 803. Para cada minuto t marco H = 1 si en las tres horas anteriores, excluido t, hubo algún valor positivo de p1 de la estación 35 con código 1. H = 0 si todos los minutos previos tienen código 1 y valor observado, y ninguno registra lluvia. En los demás casos el contexto queda sin confirmar. I1c = 100 × suma de P sobre los minutos con H = 1 / cantidad de minutos con H = 1. Si no hay ninguno, queda sin base. Una lluvia registrada da contexto y por sí sola no confirma una amenaza. Esta regla es exploratoria.

| Componente · ventana de una hora, paso de un minuto | Aceptable | Alerta | Crítico |
| --- | --- | --- | --- |
| I1a | 100 % | Desde 95 % hasta menos de 100 % | Menos de 95 % |
| I1b | 0 min | 1 o 2 min seguidos | 3 min o más |
| I1c cuando aplica | 100 % | Se conserva la alerta de los otros componentes | Cualquier pérdida con lluvia previa observada |

**Cómo usaría el semáforo.** Comparo estados de severidad, nunca porcentajes con minutos. I1c solo puede elevar a crítico. Si falta contexto para algún minuto y el resto es aceptable, muestro «por verificar». Si ya hay alerta o estado crítico lo conservo y muestro cuántos minutos carecen de contexto. Cuando I1c no aplica a la variable, uso I1a e I1b. El estado crítico pide revisar la disponibilidad y contrastar otras fuentes. No equivale a una alerta de creciente.

**Justificación provisional.** Para probar la regla tomé como presupuesto de revisión tres pérdidas dispersas de 60 (95 %). Cualquier pérdida amerita revisar. Si las tres se concentran, el piloto escala antes porque el ensayo mostró mayor error en la cola de la distribución. En el nivel con lluvia reciente, propongo revisar de inmediato incluso una pérdida aislada. Son decisiones conservadoras de prueba. El [ensayo de sensibilidad](ensayo_I1.md) cuantifica su impacto y explica qué falta para calibrar los valores. Los cortes en minutos se limitan a esta cadencia.

**Dos horas reales con 95 %.** El 8 de enero de 2026 a las 11 h, p1 de la 35 tuvo una racha máxima de un minuto y quedó en alerta. El 11 de marzo a las 11 h, la 803 alcanzó tres minutos seguidos y quedó crítica por I1b. No se infiere que ocurriera una creciente. El 22 de marzo a las 00 h, la 803 tuvo 59 de 60 minutos presentes y el faltante coincidió con lluvia previa, por lo que escaló únicamente por I1c.

La [revisión de normas y controles](03_estandares.md) distingue estos cortes de cobertura de los criterios para revisar una medición o publicar un acumulado completo. Por ejemplo, una hora con 95 % de lecturas puede contener un bloque de diez minutos que queda sin evaluar por falta de datos.

<details>
<summary>Comprobar I1 con los archivos de lluvia y radiación</summary>

### Contraste con los archivos entregados

El 8 de enero de 2026, entre las 11:00 y las 11:59 según el reloj de la estación 35, encontré las 60 marcas esperadas. En cada pluviómetro había 57 ceros y tres centinelas. La cobertura de registros fue 100 % y la completitud de cada variable fue **95 %**. El archivo por sí solo no demuestra continuidad de las comunicaciones. Los tres minutos sin medición impiden asegurar que toda la hora estuvo seca.

| Estación y variable · diciembre de 2025 a abril de 2026 | Intervalos esperados | Sin fila | Con fila sin valor | Con valor | Completitud |
| --- | ---: | ---: | ---: | ---: | ---: |
| 35 · p1 | 217 440 | 0 | 7 | 217 433 | 99,9968 % |
| 35 · p2 | 217 440 | 0 | 7 | 217 433 | 99,9968 % |
| 6004 · radiación | 217 440 | 2 617 | 0 | 214 823 | 98,7964 % |

**Efecto de sumar un centinela.** Interpreto p1 y p2 como láminas de lluvia por intervalo, medidas por instrumentos redundantes. Al sumar p1 con los siete códigos −999 obtengo −6 144,894 mm. Al excluirlos obtengo 848,106 mm para p1 y 858,266 mm para p2. Son acumulados de los valores disponibles sin filtro de confiabilidad. Falta conocer la precipitación de los intervalos ausentes. Los instrumentos se analizan por separado.

**Decisión temporal.** En la estación 6004 hay 214 824 filas. Quince marcas incluyen segundos distintos de cero. Asigno cada marca al minuto que la contiene, conservando la hora original. Dos lecturas comparten minuto, de modo que hay 214 823 minutos distintos con valor.

### Fuentes y reproducción

- AMVA–SIATA, [guía 107, pp. 3–6](https://datos.siata.gov.co/api/access/datafile/78214#page=3). La red pluviométrica mide en milímetros. La tabla 3 distingue p1 y p2. La p. 5 documenta −999 como faltante. La tabla 4 describe las banderas de calidad.
- AMVA–SIATA, [guía 111, pp. 3–4](https://datos.siata.gov.co/api/access/datafile/78218#page=3). El piranómetro registra la hora en UTC y utiliza −9999 para faltantes. No se presupone que las demás redes compartan ese reloj.
- AMVA–SIATA, [guía 108](https://datos.siata.gov.co/api/access/datafile/75416) y [guía 110](https://datos.siata.gov.co/api/access/datafile/75421). Para 367 uso −999 como faltante. En 803 reviso ausencias y valores no numéricos sin considerar todo nivel negativo como faltante.
- Prueba técnica SIATA v1.1, §§ 3.1 y 3.2. Archivos originales de la estación 35 y del piranómetro 6004. [Código](../src/completitud.py) · [Resultados agregados](../resultados/completitud.json) · [Pruebas](../tests/test_completitud.py).

</details>

## I2 · Validez concordante

| Campo | Especificación |
| --- | --- |
| Nombre y dimensión de calidad | I2 · Validez concordante · Validez según los controles aplicados. |
| Objetivo y pregunta que responde | Priorizar revisiones. ¿Qué porcentaje de los minutos comparables queda sin objeción de SIATA y de las reglas locales? |
| Fórmula | **I2 = 100 × A / N**. N = A + B + C + D, los minutos con dos dictámenes de la tabla siguiente. Si N = 0, informar «sin base». |
| Unidad de medida y periodicidad de cálculo | Porcentaje mensual. Para varios meses sumar conteos antes de dividir. Recalcular al versionar reglas. |
| Fuente de datos y nivel de agregación | Minutos del CSV por estación y variable, [diccionario](../docs/diccionario.json) y controles v0.3. Excluir ausencias, centinelas, colisiones sin resolver y dictámenes desconocidos. Mostrar también los presentes sin par. |
| Umbrales de semáforo y justificación | Aceptable ≥98 %, alerta de 90 % a menos de 98 %, crítico <90 %. Revisión rutinaria hasta dos minutos objetados por cien. Más de diez ameritan investigar recurrencia. |
| Responsable y acción correctiva asociada | Calidad muestrea episodios de control y revisa desacuerdos en ambos sentidos. En crítico coordina con operación e instrumentación. |
| Limitaciones y posibles sesgos | Ambos evaluadores pueden equivocarse juntos. Comparar versiones y coberturas de controles equivalentes. El acuerdo no garantiza exactitud. |

| Decisión por minuto | Regla local sin objeción | Regla local objeta |
| --- | --- | --- |
| SIATA sin objeción aplicable | A · sin objeción conjunta | B · D-proveedor |
| SIATA objeta | C · D-propia | D · objeción conjunta |

D-proveedor y D-propia nombran la dirección de la consulta. Ninguna celda adjudica la responsabilidad. Conservar junto a I2 el componente histórico de la fuente, 100 × (A+B)/N. La diferencia frente a I2 es exactamente 100 × B/N puntos porcentuales. Así se ve por qué un porcentaje global estable puede ocultar una carga de revisión muy distinta.

<details>
<summary>Ver reglas por variable, evidencia de acuerdo y protocolo de arbitraje</summary>

**Reglas por minuto en esta versión.** Para nivel 803 uso las tres reglas reconstruidas y cotejadas contra el listado del candidato. El método estadístico se contrasta por separado en C3.

| Prioridad | Condición del perfil 803 | Resultado |
| --- | --- | --- |
| 1 | Nivel fuera del intervalo exploratorio [−10, 300] cm | RANGO, bandera 2. Verificar escala, configuración y referencia física antes de excluir. |
| 2 | Dentro del intervalo y nivel < −2 cm | NEGATIVO, bandera 1. Guardar y revisar. Los demás negativos se conservan con nota sin objeción de magnitud. |
| 3 | Nivel entre 0 y 300 cm, diferencia absoluta >20 cm respecto a diez minutos atrás con once observaciones seguidas y p1 de la 35 <0,254 mm acumulados en los 120 minutos anteriores | ESCALON_SECO, bandera 1. Contrastar con telemetría, lluvia y visitas. |

El cálculo del escalón redondea los extremos y la diferencia a décimas de cm y el acumulado previo a milésimas de mm. Usa los relojes de los archivos bajo el supuesto de sincronía y exige 120 mediciones de p1, sin filtrar su calidad. Los límites son parámetros del proyecto. La bandera 2 identifica prioridad de verificación y no demuestra imposibilidad física. Los negativos conservan su motivo antes de aplicar el filtro de −2 cm. No se reclasifican como escalones.

El dictamen local de I2 indica si se registró alguna objeción. Una prueba auxiliar sin contexto permanece sin evaluar. Se informa por separado la sensibilidad al excluir esos minutos en el [informe de la 803](../docs/contraste_803.md). Se conservan como diagnósticos adicionales el salto a un minuto y la revisión de referencia por persistencia.

Para p1, p2 y p marco valores negativos o ≥30 mm en el propio minuto. Este último filtro detecta un incremento que por sí solo alcanzaría el umbral de diez minutos si los demás incrementos fueran no negativos. El control completo en bloques se mantiene en [1.6](03_estandares.md). Para la 367 reviso humedad fuera de 0–100 %, direcciones fuera de 0–360°, velocidades negativas o media superior a máxima, presión no positiva, temperatura ≤−273,15 °C y el primer aviso de cada racha constante de 120 minutos en presión o temperatura. Para radiación aplico la banda de valores extremadamente infrecuentes de BSRN descrita en 1.6, usando cada marca UTC. Las pruebas marcan candidatos. Antes de excluir una lectura se verifican unidades, referencia y condiciones de medición.

**Alcance del código.** Distingo «sin objeción aplicable» de una certificación individual. Una duda exclusiva de p1 deja p2 sin objeción por ese código. En la 367 interpreto 1567 como combinación para viento, pendiente de confirmación. El [diccionario](../docs/diccionario.json) cubre los códigos observados. Fuentes por red en las guías de SIATA [107, tabla 4](https://datos.siata.gov.co/api/access/datafile/78214), [108, figura 2 y tabla 3](https://datos.siata.gov.co/api/access/datafile/75416), [110, tabla 2](https://datos.siata.gov.co/api/access/datafile/75421) y [111, figura 2 y tabla 2](https://datos.siata.gov.co/api/access/datafile/78218).

### Acuerdo y arbitraje

El acuerdo observado es Po = (A+D)/N. El esperado según marginales es Pe = ((A+B)(A+C)+(C+D)(B+D))/N². Reporto κ = (Po−Pe)/(1−Pe), sin valor si Pe = 1 o falta base. [Cohen (1960)](https://doi.org/10.1177/001316446002000104) fundamenta la corrección por azar. [Byrt, Bishop y Carlin (1993)](https://pubmed.ncbi.nlm.nih.gov/8501467/) explican su sensibilidad a prevalencias y diferencias entre evaluadores. Por ello presento la matriz y sus marginales junto a κ y evito interpretarlo como exactitud.

Para investigar casos priorizo B y C por igual. Para estimar errores de ambos métodos también necesito revisar A y D, pues los dos pueden equivocarse juntos. Propongo seleccionar aleatoriamente episodios de las cuatro celdas cada mes, guardar probabilidades de inclusión y ponderar por su inversa al estimar tasas por minuto. Si se toman episodios completos, cada minuto hereda la probabilidad de su episodio. Para intervalos de confianza se debe conservar la agrupación por episodio y estrato. Treinta minutos contiguos pueden corresponder a un solo suceso.

El árbitro revisaría evidencia independiente contemporánea, idealmente una mira referenciada para el nivel, sin conocer el dictamen inicial. Un registro vecino da contexto. Una visita posterior puede verificar el montaje, pero rara vez reconstruye el valor de un minuto pasado. Documentar casos indeterminados y el efecto de su exclusión. Este diseño adapta la advertencia sobre verificación parcial de [Kohn (2022)](https://pubmed.ncbi.nlm.nih.gov/35124189/) y la [guía estadística de la FDA sobre comparación sin patrón](https://www.fda.gov/files/medical%20devices/published/Guidance-for-Industry-and-FDA-Staff---Statistical-Guidance-on-Reporting-Results-from-Studies-Evaluating-Diagnostic-Tests-%28PDF-Version%29.pdf#page=18) al control de observaciones ambientales.

Abriría una no conformidad formal únicamente con persistencia en más de un periodo, concentración frente a una base comparable y evidencia independiente de incumplimiento de una especificación acordada. Con una sola estación de nivel faltan pares de comparación espacial. Si falla una regla local, registrar la corrección, versionarla y recalcular el histórico. Comunicar también los errores propios al proveedor.

</details>

## I3 · Oportunidad declarada

| Campo | Especificación |
| --- | --- |
| Nombre y dimensión de calidad | I3 · Oportunidad declarada · Oportunidad. |
| Objetivo y pregunta que responde | Identificar retrasos. ¿Qué porcentaje de los minutos interpretables reporta el proveedor en tiempo real? |
| Fórmula | **I3 = 100 × T / L**. T cuenta los minutos marcados en tiempo real. L cuenta minutos únicos con valor y clasificación temporal interpretable, incluidos los diferidos. Si L = 0, informar «sin base». |
| Unidad de medida y periodicidad de cálculo | Porcentaje mensual. Para varios meses sumar T y L antes de dividir. |
| Fuente de datos y nivel de agregación | CSV y [diccionario por red](../docs/diccionario.json) por estación y variable. Excluir colisiones sin resolver. En la 803, los códigos 1 y 2 indican confiabilidad, solo 1 corresponde a tiempo real. |
| Umbrales de semáforo y justificación | Aceptable ≥99 %, alerta de 95 % a menos de 99 %, crítico <95 %. Revisar más de un diferido por cien y escalar si superan uno de cada veinte, por riesgo de decidir con información antigua. |
| Responsable y acción correctiva asociada | Telemetría verifica retrasos y retransmisiones. En crítico, avisa a operación y revisa rutas alternativas. |
| Limitaciones y posibles sesgos | Un dato dudoso puede ser oportuno. Para auditar latencia real faltan las horas de recepción y publicación. El indicador depende del significado del código. |

Los cortes de I2 e I3 son propuestas de gestión provisionales. [ISO/IEC 25024, resumen](https://www.iso.org/standard/35749.html) deja los niveles de clasificación al contexto y al usuario. Para validarlos contrastaría costo de revisión, omisiones confirmadas e incidentes con el equipo operativo.

[Ver el cruce reproducible de la 803 y la tarea C3](../docs/contraste_803.md) · [Resultados mensuales](../resultados/indicadores.csv) · [Implementación](../src/indicadores.py)

## 1.4. Cálculo propuesto para I1

La función `medir` recibe una tabla de una variable con `codigo`, `fecha_hora`, `valor` y `calidad`. Para cada estación uso el intervalo de muestreo vigente. Divido la ventana en tramos si cambia la frecuencia y alineo cada tramo con su calendario. Uso intervalos cerrados al inicio y abiertos al final. En una hora completa espero 60 intervalos si el paso es de un minuto y 12 si es de cinco. Sumo los numeradores y denominadores de los tramos. Si faltan todos los registros de un tramo programado, su numerador es cero.

```text
Para cada estación, variable y tramo con frecuencia fija:
    E = duración del tramo / duración del intervalo
    presentes = conjunto vacío
    Para cada fila de la estación dentro del tramo:
        Si valor es finito y no es centinela ni imputado:
            k = parte entera de ((fecha_hora − inicio del tramo) / duración del intervalo)
            agregar k a presentes
    O = tamaño de presentes
    informar O, E y el porcentaje si E es positivo
```

El código trabaja sobre originales sin imputación. El argumento de frecuencia se expresa en minutos y se exigen ventanas completas. Las pruebas incluyen intervalos de uno y cinco minutos. La función anterior reproduce I1a para una frecuencia por tramo. Para el perfil de un minuto, [el piloto](../src/piloto_i1.py) extiende el cálculo a las cuatro estaciones.

```text
Para cada serie, iniciar R en cero y recorrer sus minutos en orden:
    P = presencia en el minuto actual
    R = 0 si P vale 1, en otro caso R + 1
    actualizar el máximo de R dentro de la hora
    para nivel 803, consultar solo la lluvia previa y actualizar los contadores de H
Al cerrar cada hora:
    calcular I1a, I1b y, si hay base, I1c
    aplicar la tabla del semáforo y registrar las causas
    reiniciar los contadores horarios y mantener R y el historial de lluvia
```

