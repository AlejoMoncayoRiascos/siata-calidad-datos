# Control de calidad de las cuatro redes de SIATA

**Preguntas 1.5 y 1.6 · Propuesta para revisión**  
Una prueba puede detectar una lectura que requiere revisión. Para declarar que un instrumento está fuera de tolerancia hace falta contrastarlo con una referencia y conocer la incertidumbre de la comparación. Para decidir si se publica un acumulado hay que evaluar la cobertura de su ventana.

## 1.5 · Una práctica por grupo de estándares

| Referente | Aplicación propuesta en SIATA |
| --- | --- |
| [DAMA-DMBOK 2](https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/) | Asignaría a un responsable por red la aprobación de cada regla de calidad y el registro de las excepciones que autorice. |
| [ISO 8000-61](https://www.iso.org/standard/63086.html), [ISO/IEC 25012](https://www.iso.org/standard/35736.html) y [25024](https://www.iso.org/standard/35749.html) | Para controlar la completitud, registraría por variable y hora los intervalos con medición, los esperados y el porcentaje resultante, con revisión de las pérdidas recurrentes. |
| [ISO 19115-1](https://www.iso.org/standard/53798.html) e [ISO 19157-1](https://www.iso.org/standard/78900.html) | Al reubicar una estación, versionaría las coordenadas, el sistema de referencia y la vigencia junto con la discrepancia de posición frente al levantamiento de campo. |
| [OMM 8](https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/instruments-and-methods-of-observation-programme-imop/guide-instruments-and-methods-of-observation-wmo-no-8-0) y [OMM 100, cap. 3](https://dgm-meteo.github.io/wmo-clino/Docs/WMO2018_100_en_Guide%20to%20Climatological%20Practices.pdf#page=61) | Ante un cambio de sensor, vincularía la verificación instrumental con las banderas del tramo afectado para estudiar discontinuidades en la serie climática. |
| [OMM 1131, circular oficial sobre las especificaciones de gestión de datos climáticos](https://extranet.wmo.int/edistrib_exped/grp_prs/_es/2011_2022_Archives/2014/2014_09/2014-09-08-PR-6792-OBS-WIS-DMA-CDMS_es.pdf#page=1) y [metadatos WIGOS](https://wmo.int/sites/default/files/2024-01/Klausen_Application_of_WIGOS_metadata_WHOS_Training_SAVA_2024.pdf#page=11) | Relacionaría cada observación con el identificador de la estación, el método, el instrumento vigente y su historial de control para reconstruir la decisión de calidad. |
| [FAIR, F1, A1 y R1](https://www.go-fair.org/fair-principles/) | Publicaría la ficha de cada versión autorizada con identificador persistente, procedencia, licencia, diccionario de banderas y condiciones de acceso. |

## 1.6 · Cadena propuesta para una estación meteorológica automática

Conservo el original y su código de calidad. Cada control tiene tres resultados posibles. Si pasa, sigo con las demás pruebas. Si activa una bandera, guardo la evidencia y aplico la acción de la tabla. Si falta una entrada necesaria, registro `NO_EVALUABLE` y el motivo. Una prueba sin datos de apoyo queda pendiente.

| Etapa | Prueba y umbral | Bandera y acción |
| --- | --- | --- |
| 1. Malla y disponibilidad | Por estación y minuto espero una marca y una medición por variable. Detecto cero marcas, más de una o el centinela documentado, por ejemplo −999 en la 367. | `SIN_FILA`, `COLISION` o `SIN_MEDICION`. Registro la diferencia, conservo los originales y evito sumar dos veces o imputar cero. |
| 2. Rango | Para la 367 marco humedad relativa fuera de 0–100 % o lluvia incremental menor que 0 mm después de separar centinelas. | `REV_HR` o `REV_PREC_NEG`. Verifico unidad, escala y funcionamiento antes de usar la variable. |
| 3. Cambio temporal | Si dos horas consecutivas tienen 60 temperaturas cada una, comparo sus medias y marco una diferencia absoluta de al menos 3 °C. | `REV_T_H`. Contrasto lluvia, humedad y comportamiento de estaciones comparables. |
| 4. Persistencia | Al completar 120 minutos consecutivos de temperatura idéntica a la precisión del CSV, emito un aviso por racha. Un hueco reinicia el conteo. | `REV_T_FIJA`. Compruebo resolución, registro y variabilidad de otras señales. |
| 5. Coherencia interna | Con igual ventana, unidad y conjunto de muestras, compruebo si la velocidad media supera la máxima en más de 0 m/s. | `REV_VIENTO`. Reviso la definición de los campos, redondeo y sincronización. |
| 6. Acumulación | Sumo diez incrementos de lluvia de un minuto en bloques fijos completos y reviso acumulados de al menos 30 mm. | `REV_P10`. Conservo el extremo, contrasto el pluviómetro de respaldo y, si están disponibles, el radar y las estaciones próximas. |

**Procedencia de los criterios.** La [guía SIATA 108, tablas 1–3](https://datos.siata.gov.co/api/access/datafile/75416) define las variables de la 367. La [OMM 8, vol. III, cap. 1, pp. 22–23, copia consultada de 2023](https://amc.namem.gov.mn/wp-content/uploads/WMO/1.%208_III-2023_en.pdf#page=39) distingue los controles internos de la estación de los aplicables a los registros por minuto. El [IDEAM, GDI-M005 v2, pp. 46 y 48–49](https://ideam.gov.co/sites/default/files/mapa-de-procesos/gdi-m005_manual_control_de_calidad_verificacion_v2.pdf#page=48) aporta el contraste entre variables y los criterios de cambio horario y lluvia en diez minutos para estaciones automáticas.

**Decisiones del piloto.** Adopto la igualdad en el corte de temperatura, las medias horarias, la exigencia de ventanas completas y los bloques que comienzan a los minutos 00, 10, 20, 30, 40 y 50. El manual del IDEAM trata ciertos resultados como errores en su procedimiento. Para trasladarlos a SIATA propongo revisión hasta validar la equivalencia del registro y del instrumento. Los 120 minutos concretan de manera provisional la indicación de revisar varias horas idénticas. No aplico esa prueba a lluvia cero ni a radiación nocturna. Los límites de humedad son una prueba de plausibilidad. La desigualdad del viento requiere confirmar que ambos campos se calcularon sobre las mismas muestras.

## Evidencia técnica · Qué cambia al aplicar las reglas

El programa `reglas.py` v0.1 verifica las huellas completas de las copias de trabajo y genera `resultados/reglas.json` a partir de los cuatro CSV entregados, diciembre de 2025 a abril de 2026. Los prefijos de las huellas corresponden al enunciado. Se conserva la columna `calidad` para contraste, incluidos sus desacuerdos con las reglas. Los recuentos representan activaciones y cobertura. Cada control tiene su propio denominador.

### 367 · La definición de hora cambia la decisión

Al comparar **los mismos 3 593 pares de horas completas**, el corte de 3 °C arroja resultados diferentes. Tomar la lectura que abre la hora es sensible a una variación puntual. Usar la media compara condiciones sostenidas y puede atenuar cambios breves. Para verificar el producto de medias horarias elegiría la media y conservaría el minuto para investigar los extremos.

| Decisión sobre el par de horas | Lectura inicial marcada | Lectura inicial sin marca |
| --- | ---: | ---: |
| Media marcada | 22 | 44 |
| Media sin marca | 60 | 3 467 |

La media activa 66 revisiones y el inicio de hora activa 82. Solo coinciden en 22 activaciones. Para evitar que la representación binaria cambie la comparación en el límite, redondeo la diferencia a ocho decimales antes del corte. No hubo activaciones de rango de humedad ni de viento en 217 397 registros evaluables, ni rachas de temperatura que alcanzaran 120 minutos. Esto deja abierta la posibilidad de sesgo de calibración.

### 35 · Control por canal y por ventana

La [guía SIATA 107, pp. 3–6](https://datos.siata.gov.co/api/access/datafile/78214) describe dos pluviómetros y distingue los códigos de cada canal. Evalúo cada uno sin sumarlos entre sí. Considero que cada valor es el incremento del minuto y asigno el registro al bloque de su marca temporal. Hay que confirmar el convenio de cierre de intervalo antes del uso operativo.

| Canal | Bloques de 10 min esperados | Completos | Máximo completo (mm) | ≥ 30 mm |
| --- | ---: | ---: | ---: | ---: |
| 35 · p1 | 21 744 | 21 738 | 14,986 | 0 |
| 35 · p2 | 21 744 | 21 738 | 15,494 | 0 |
| 367 · p | 21 744 | 21 721 | 3,320 | 0 |

En la 35, siete minutos con −999 en ambos canales afectan seis bloques por canal. En esos siete minutos tampoco hay fila en la 367 si se comparan los relojes tal como vienen. Los catálogos de [35](https://datos.siata.gov.co/api/access/datafile/86733?format=original) y [367](https://datos.siata.gov.co/api/access/datafile/81161?format=original) reportan las mismas coordenadas. Verificaría sincronización, energía y transmisión antes de concluir una causa común. La ausencia simultánea impide usar la 367 como respaldo en esos minutos. Los máximos de la tabla pueden ocurrir en momentos distintos.

**Decisión de producto.** Si un bloque tiene nueve minutos disponibles y uno faltante, registro el subtotal observado y marco el total como incompleto. Mantengo disponibles los nueve valores y el faltante explícito. El semáforo horario de I1 responde a una pregunta distinta. Sus cortes de 95 %, tres minutos y contexto previo de tres horas siguen en evaluación. La [ISO/IEC 25024, resumen](https://www.iso.org/standard/35749.html) deja los niveles de clasificación al contexto del sistema y sus usuarios.

### 803 · Referencia del nivel y saltos

La [guía SIATA 110, tabla 1 y nota, p. 3](https://datos.siata.gov.co/api/access/datafile/75421#page=3) define el nivel procesado como la diferencia entre la distancia de referencia al fondo y la distancia al agua. Marco `REV_NIVEL_NEG` si resulta menor que cero. Hay 11 680 negativos en 217 318 mediciones, incluidos 7 325 con código 1. Verificaría el plano de referencia, una lectura independiente de campo y la bitácora de cambios del lecho o del montaje. El signo, por sí solo, no identifica socavación ni avería.

El [diagnóstico de los negativos de la 803](negativos_803.md) desglosa `REV_NIVEL_NEG` en dos bandas de prioridad y añade controles de persistencia. El corte de −2 cm es estadístico y conserva las banderas del proveedor.

Para `REV_SALTO` pruebo provisionalmente diferencias absolutas mayores de 20 cm en pares separados exactamente 60 segundos. Se activan **57 de 217 297 pares**, siete con código 1 en la segunda lectura. No comparo filas separadas por huecos como si fueran consecutivas. Antes de adoptar el corte contrastaría crecientes confirmadas, lluvia, persistencia posterior y visitas técnicas. En tiempo real solo usaría la información ya disponible. La revisión retrospectiva puede incorporar datos posteriores.

### 6004 · Límite variable con la posición solar

Aplico los [controles BSRN V2, p. 1, onda corta global](https://bsrn.awi.de/fileadmin/user_upload/bsrn.awi.de/Publications/BSRN_recommended_QC_tests_V2.pdf#page=1) a cada marca original en UTC, según la [guía SIATA 111, tablas 1 y 2](https://datos.siata.gov.co/api/access/datafile/78218). Conservo para este cálculo las 214 824 marcas, incluidas 15 con segundos distintos de cero. Un minuto contiene dos marcas distintas. Para cobertura se cuenta una sola vez.

Uso la posición del [catálogo 81163](https://datos.siata.gov.co/api/access/datafile/81163?format=original), latitud 6,406612° y longitud −75,419344°. Estimo el ángulo cenital sin refracción con la [aproximación NOAA](https://gml.noaa.gov/grad/solcalc/solareqns.PDF). Defino μ como el mayor entre cero y el coseno del cenit solar, y Sₐ como la irradiancia extraterrestre normal ajustada por la distancia Tierra–Sol mediante [Spencer, implementación de referencia en pvlib](https://pvlib-python.readthedocs.io/en/v0.11.1/_modules/pvlib/irradiance.html#get_extra_radiation).

| Banda de revisión | Intervalo de referencia en W/m² | Marcas fuera |
| --- | --- | ---: |
| `REV_FIS` · físicamente posible según BSRN | −4 a 1,5 × Sₐ × μ^(1,2) + 100 | 0 |
| `REV_RARA` · extremadamente infrecuente según BSRN | −2 a 1,2 × Sₐ × μ^(1,2) + 50 | 3 |

Las tres lecturas también tienen código 1583. SIATA registra 754 con ese código, asociado a exceder la radiación teórica. Los criterios pueden diferir y el algoritmo interno no está documentado en la guía. Con S₀ de 1 366,1 W/m² se obtienen las tres marcas de la tabla. Al probar 1 361 W/m² se obtienen cinco. Registrar el parámetro evita confundir sensibilidad del método con una falla. Las bandas se superponen.

## Qué haría en laboratorio y en campo

La [ISO 2859-1:2026](https://www.iso.org/standard/2859-1) aborda el muestreo de aceptación de lotes por atributos. En una serie temporal puedo evaluar cada minuto disponible y conocer la ubicación de las pérdidas. La unidad de decisión depende del uso. Una prueba de verificación decide sobre un equipo, un control automático marca un registro y una regla de publicación decide sobre un producto concreto.

| Red | Referencia técnica y comprobación que solicitaría |
| --- | --- |
| Lluvia 35 | [ISO 23350:2021](https://www.iso.org/standard/75292.html) para captación de precipitación líquida. Confirmaría el tipo de instrumento, nivelación, limpieza, resolución y respuesta de cada canal frente a cantidades e intensidades conocidas. |
| Meteorología 367 | [IDEAM GDI-PC014 v3, pp. 1–3](https://www.ideam.gov.co/sites/default/files/mapa-de-procesos/gdi-pc014_protocolo_de_calibracion_de_sensores_automaticos_en_temperatura_y_humedad_v3.pdf) para temperatura y humedad. Revisaría el contraste en cámara, incertidumbre y certificado. Para viento, presión y lluvia exigiría evidencia específica de cada sensor y su intervalo de integración. |
| Nivel 803 | [ISO 4373:2022](https://www.iso.org/standard/77443.html) e [IDEAM GCI-VH-M028, referencias de nivel](https://www.ideam.gov.co/sites/default/files/mapa-de-procesos/gci-vh-m028_manual_de_validacion_de_la_informacion_hidrologica_1.pdf). Comprobaría la referencia local y el montaje frente a una mira o levantamiento independiente con el mismo origen vertical. |
| Radiación 6004 | [ISO 9060:2018](https://www.iso.org/standard/67464.html) para clasificación e [ISO 9847:2023](https://www.iso.org/standard/78800.html) para calibración por comparación. Verificaría clase, limpieza, nivelación, obstáculos, sensibilidad e incertidumbre del certificado. |

**Ejemplo de decisión metrológica propuesto.** Para una tolerancia simétrica ±T, un error medido e y una incertidumbre expandida U expresados en la misma unidad, aceptaría el punto de ensayo si abs(e) + U ≤ T. Lo declararía fuera de tolerancia si abs(e) − U > T. En la franja intermedia, pediría revisión. Es una opción conservadora que debe acordarse para el uso y el riesgo previstos, inspirada en [ILAC G8:09/2019, reglas de decisión](https://www.enac.es/documents/7020/6687b5b1-5dbd-4b7a-8f01-e9ccd71ca202#page=8). No se ha aplicado a los cuatro equipos. Faltan patrón, resultados de calibración, tolerancias aplicables y sus incertidumbres.

**Ejercicio hipotético de laboratorio.** Si T = 0,3 °C y U = 0,1 °C, un error de −0,2 °C queda dentro de la tolerancia incluida la incertidumbre. Con +0,4 °C el intervalo toca la frontera y la decisión queda en revisión. Con +0,41 °C queda íntegramente fuera. Estos valores ilustran la función `conformidad` de `reglas.py` y sus pruebas sintéticas. No son especificaciones de la 367.

**Alcance de la revisión.** Las aplicaciones son propuestas propias basadas en guías públicas, catálogos y resúmenes oficiales de las ISO. No se verificó el texto íntegro de pago de cada norma, una adopción NTC obligatoria para estas estaciones ni sus procedimientos internos. Para aprobar una regla guardaría fuente y versión, unidad, reloj, ventana, entradas mínimas, operador de comparación, umbral, acción, responsable y fecha de revisión. Su desempeño se revisaría con eventos confirmados, mantenimiento y costos de errores antes de usarla en operación.
