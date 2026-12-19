# Parte 2 · De la observación a la decisión

[Abrir cuaderno](../revision.ipynb) · [Código del análisis horario](../src/series.py) · [Tablero](../tablero/salud.html)

## A · ¿Qué recibimos?

[Perfil por variable](../resultados/perfil.csv) · [Códigos y distribución de valores](../resultados/codigos.csv) · [Huecos por mes y hora de inicio](../resultados/huecos.csv) · [Controles físicos](../resultados/reglas.json)

El código y la marca original identifican cada fila. Los archivos están ordenados y sin marcas exactas duplicadas. La 6004 presenta dos lecturas en un minuto. Para I1 basta constatar presencia. Para agregar se excluyen ambas hasta resolver la colisión. Los huecos cuentan minutos sin valor sobre la malla, conservando la duración completa si cruzan de hora. Su agrupación corresponde al inicio. Se excluye −999 en lluvia y meteorología, y −9999 en radiación. El nivel no tiene centinela identificado. La hora de radiación es UTC. En los demás casos se conserva el reloj del archivo.

| Prioridad | Hallazgo | Impacto y acción |
| --- | --- | --- |
| Alta · 803 | 20 huecos de nivel, máximo de 35 minutos | Una creciente puede quedar sin seguimiento. Contrastar con bitácora y referencia de campo. |
| Alta · 6004 | 207 huecos, máximo de 1 752 minutos | Se pierde más de un ciclo diario. Revisar telemetría y separar indisponibilidad de noche real. |
| Media · 35 | Seis huecos en p1, siete minutos en total | Evitar sumas negativas y publicar cobertura del acumulado. |
| Media · 367 | Temperatura con 22 huecos, máximo de cuatro minutos | Marcar horas incompletas antes de estimar el ciclo. |

Las [reglas de rango, persistencia, coherencia y salto](../parte1/03_estandares.md) se aplican antes de interpretar la distribución. Los códigos tienen alcance por red y variable según el [diccionario](diccionario.json). En el perfil, los cuantiles de dirección son solo descriptivos de la codificación angular. En el tablero se usa media circular no ponderada y puntos separados para no unir 359° con 1° a través del sur.

## B · ¿Qué se puede anticipar con una hora de antelación?

Se eligió nivel por el riesgo operativo, p1 por la intermitencia, temperatura por su ciclo diario y radiación por la alternancia día y noche. Se exige una malla completa de 60 mediciones por hora. Se suma lluvia, se usa mediana de nivel y media de temperatura y radiación. La mediana atenúa picos y nunca sustituye la revisión a resolución de minuto. No se imputan huecos. Se mantienen valores cuestionados con sus banderas para evaluar la señal publicada. Los errores pueden reflejar anomalías instrumentales.

**Exploración retrospectiva.** Se separa tendencia con media centrada de siete días, con al menos 120 horas disponibles. Sobre el residuo se estima la media por hora del día y se resta para obtener el componente irregular. Esta descomposición no entra al pronóstico. El [perfil](../resultados/perfil.csv) informa autocorrelaciones a 1, 24 y 168 horas, cambio en el ciclo y medias por extremo del periodo. La autocorrelación diaria de temperatura baja de 0,825 a 0,158 y la de radiación de 0,868 a 0,149 tras retirar tendencia y ciclo. La correlación semanal de temperatura, 0,718, también recoge el ciclo de 24 horas. En nivel la media pasa de 20,18 cm en diciembre a 3,03 en abril. No asumiría estacionariedad ni inferiría una tendencia climática con cinco meses. Los ceros de la lluvia dominan su distribución.

**Validación.** A cada origen se predice la siguiente hora con persistencia, el mismo dato de ayer y la media de esa hora en los siete días previos, con cuatro antecedentes como mínimo. Se añade cero para lluvia. Se elige por MAE entre horas comunes de febrero y se mantiene la elección en abril. Marzo aporta historia de calibración. Son referencias simples de operación, sin ajuste con observaciones futuras. MAE y RMSE usan la unidad física. MASE divide el MAE entre el cambio absoluto medio de horas consecutivas de diciembre y enero.

| Serie | Elección en febrero | Horas comunes de abril | MAE | RMSE | MASE | Cobertura nominal del 90 % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Nivel | Persistencia | 717 | 0,62 cm | 0,93 cm | 0,26 | 88,6 % |
| Lluvia | Cero | 720 | 0,28 mm | 2,18 mm | 0,80 | 91,4 % |
| Temperatura | Persistencia | 720 | 0,78 °C | 1,15 °C | 1,05 | 89,9 % |
| Radiación | Media semanal por hora | 646 | 63,47 W/m² | 124,73 W/m² | 0,87 | 92,0 % |

[Todos los modelos y anchos de intervalo](../resultados/modelos.csv). La banda empírica usa el percentil 90 de los errores absolutos anteriores de cada modelo en 28 días, con al menos 100 errores. Se trunca a cero el límite inferior de lluvia. La cobertura global cerca del objetivo puede ocultar la falta de protección durante tormentas. El error de pronosticar cero sube a 3,11 mm en las 64 horas con lluvia. Un intervalo puede colapsar por exceso de ceros.

Usaría persistencia de temperatura y nivel solo como referencia de corto plazo en condiciones estables. La persistencia falla ante cambios bruscos. Para radiación evaluaría por separado horas diurnas y nubosidad. Para lluvia ensayaría modelos separados para ocurrencia y cantidad y validaría por episodio antes de tomar decisiones. Ninguno está habilitado para alertas.

## C · Qué hacer con una señal

[Comparación entre reglas y MAD](contraste_803.md) · [Diagnóstico de negativos](../parte1/negativos_803.md). Con soporte común en la 803, la regla alcanza precisión 0,810 y exhaustividad 0,061 frente a etiquetas débiles. MAD obtiene 0,482 y 0,271. La regla concentra la revisión y MAD amplía la búsqueda. No miden exactitud física.

| Evidencia | Hipótesis | Verificación necesaria |
| --- | --- | --- |
| Falta una secuencia de marcas | Comunicación o adquisición | Acuses y registro local del equipo |
| Un salto aislado retorna de inmediato | Falla de sensor o ruido | Señal instrumental y segunda medida |
| Desplazamiento persistente del cero | Configuración o referencia | Nivelación, historial de firmware y mira |
| Ascenso sostenido y evidencia independiente | Evento físico potencial | Operación, precipitación, cámaras y estaciones relacionadas |

Las banderas locales son de revisión. El tablero identifica horas candidatas, sin asignar una causa definitiva por hora. Conservar el extremo permite investigar una creciente que un descarte automático podría ocultar. La comparación estadística se concentra en la 803.

## D · ¿La lluvia de la 35 anticipa cambios de nivel en la 803?

En la misma estación, la [correlación de rangos de p1 y p2](../resultados/relacion_35.json) es 0,613 entre pares con calidad 1 y baja a 0,272 cuando al menos uno reporta lluvia. Los ceros compartidos influyen. Spearman permite estudiar relación monótona sin suponer linealidad y usa rangos medios para empates.

Entre estaciones se contrasta la hipótesis de que un incremento de lluvia precede a un ascenso. Se usan bloques completos de cinco minutos con calidad 1, lluvia acumulada y nivel mediano. Un rezago positivo compara lluvia con nivel posterior. La mayor correlación de 0 a 180 minutos es 0,192 a cinco minutos. Al restar de cada serie la media de su hora del día, el máximo es 0,096 a cero minutos. Con cambio de nivel, el máximo se reduce a 0,025 también a cero. [Resultados y soporte por rezago](../resultados/rezagos.csv), donde mes 0 significa periodo completo.

El máximo exploratorio no demuestra una respuesta de cuenca. Las observaciones tienen dependencia temporal y los relojes, la distancia y la conexión hidrológica requieren confirmación. No adoptaría cinco minutos como umbral de alerta.

## E y F · Qué se puede usar

[Producción propuesta](produccion.md) · [Boceto](../tablero/boceto.md) · [Consumo en Power BI](consumo_power_bi.md). El tablero usa agregados horarios de doce variables. El pronóstico es retrospectivo en abril para una variable por archivo. En una siguiente versión validaría episodios con bitácoras independientes, añadiría seguimiento de recepción y ensayaría el modelo conectado a Power BI Desktop.
