# Manifiesto de uso de inteligencia artificial

**Alejandro Moncayo Riascos · Prueba técnica SIATA**  
Borrador del 18 de diciembre de 2026, redactado con apoyo de IA y pendiente de mi revisión.

## Qué delegué y por qué

Usé ChatGPT con Codex, Gemini y Claude. Busqué reducir el trabajo repetitivo de comparar archivos y cuestionar las interpretaciones iniciales antes de usarlas en la prueba.

- **ChatGPT con Codex** me ayudó a interpretar la rúbrica, revisar mis scripts `ejm.py` y `ejm2.py`, consultar la documentación técnica y contrastar los cuatro CSV con las publicaciones históricas. Generó y ejecutó código de diagnóstico y pruebas en su entorno. También preparó informes, un borrador de auditoría del portal y este manifiesto.
- **Gemini** revisó el resumen y propuso cambios en la declaración de uso de IA. Según la guía de trabajo, también evaluó el plan de pruebas y la propuesta de centralizar los umbrales.
- **Claude**, según la guía de trabajo, participó en la exploración inicial de los CSV, la revisión de las guías de las estaciones y el contraste de interpretaciones de los códigos de calidad. Me queda cotejar ese registro con la conversación y precisar qué propuestas incorporé.

## Calidad del dato

**Pregunta 1.1 · 18 de diciembre de 2026**

**Mi participación.** Pedí trabajar una pregunta a la vez. Al comparar los dos usos de una misma lectura, expliqué por qué podía servirle al investigador y llegar tarde para una alerta. Ante el ejemplo de los 20 registros, mi preocupación fue que una creciente pasara inadvertida. Lo resumí en la frase «Pero los 40 minutos faltantes no sabemos qué pasó».

También propuse un umbral hipotético de 25 °C para mostrar el riesgo de una falsa alerta y planteé conservar la entrada original para auditar las transformaciones.

**Qué delegué y por qué.** Pedí a ChatGPT con Codex que me hiciera preguntas y contrastara mis respuestas con fuentes para detectar errores. El asistente vinculó mis argumentos con el marco de DAMA UK, consultó la guía de SIATA y el vocabulario de metrología, redactó el borrador y preparó la presentación. También redactó este registro a partir de la conversación.

**Qué cambió al contrastar las fuentes.** Mi propuesta era comparar la entrada con la salida. El asistente observó que SIATA publica el nivel ya procesado y que el CSV de la estación 803 no incluye las dos distancias. De ahí sale una precisión para el control. Si la regla conserva la temperatura, espero igualdad. Si calcula el nivel, debo contrastar la salida con el resultado de la fórmula.

**Verificación de fuentes.** El asistente cotejó la tabla 1 de la guía 110 con el encabezado del CSV. Me queda repetir ese contraste por mi cuenta.

**Pregunta 1.2 y diagnóstico de la estación 803 · 18 de diciembre de 2026**

Expliqué por qué considero el CSV recibido como la entrada cruda de mi sistema aunque SIATA ya haya calculado el nivel. Propuse conservar el original y su código de calidad, agregar banderas propias y redondear el nivel a décimas de centímetro.

Para comprobar mi interpretación de los saltos, ChatGPT con Codex revisó la guía 110 y el CSV, generó y ejecutó `auditar_nivel_803.py` y contrastó los conteos con pandas. Confirmó los recuentos de negativos y detectó un problema en mi afirmación sobre los saltos. Comparar filas contiguas incluye intervalos con minutos ausentes. Además, el código de calidad corresponde a cada lectura y para analizar un cambio conviene revisar ambos extremos.

El asistente recomendó conservar la precisión recibida para el análisis y limitar el redondeo a la presentación. La representación numérica por sí sola no demuestra la resolución del instrumento. Queda pendiente que reproduzca el diagnóstico, justifique el umbral exploratorio y decida el tratamiento final de los decimales.

Ante el ejemplo de un nivel negativo con código 1, expliqué que dejaría la lectura en revisión hasta definir su tratamiento según las reglas aplicables. ChatGPT con Codex me propuso distinguir el resultado del control de la decisión de uso y registrar ambos por separado.

Planteé como posibles explicaciones la socavación del lecho y un error de medición. Propuse revisar los minutos anterior y posterior y contrastar otras estaciones. Para saber si el ejemplo correspondía a una lectura aislada, el asistente amplió y ejecutó `auditar_nivel_803.py` y contrastó el resultado con pandas. Encontró secuencias de niveles negativos y precisó que mirar el minuto siguiente solo es válido en una revisión retrospectiva. Sigue pendiente contrastar la referencia del fondo con evidencia de campo y evaluar qué aportan las otras estaciones. La causa sigue abierta.

Al comparar las tres audiencias, propuse dar al investigador precisión y trazabilidad, al operador umbrales y tasas de cambio, y al ciudadano una explicación que le permita actuar. ChatGPT con Codex organizó mis ideas en la tabla de la pregunta 1.2, completó el tratamiento de faltantes y redactó ejemplos para cada usuario. Al cotejar mi ejemplo con el CSV, verificó que el nivel ya figuraba como `-2.5`. El borrador conserva ese valor y distingue entre revisar una lectura y aprobar su uso. Propuse `REVISION_COTA_NEGATIVA` y el asistente sugirió `REVISION_NIVEL_NEGATIVO` para identificar la variable del archivo. El nombre definitivo queda pendiente de la definición de las reglas.

**Mi balance de las preguntas 1.1 y 1.2.** Reconozco en la redacción lo que construimos a partir de mis respuestas. Las preguntas me llevaron a explicar lo que entendía de cada variable y a contrastarlo con las fuentes y los datos. En el caso del nivel, pude distinguir qué mide el sensor, qué calcula SIATA y qué puedo comprobar con el archivo que recibí.

**Inicio de la pregunta 1.3.** Para discutir cómo medir la completitud, el asistente buscó un ejemplo en la estación 35 y consultó la guía 107 sobre los valores faltantes. Propuse distinguir la presencia de filas de la disponibilidad de mediciones, conservar el centinela original y calcular el porcentaje sobre intervalos únicos. También señalé el efecto de sumar los centinelas de lluvia y comparé la estación 35 con el piranómetro 6004.

ChatGPT con Codex revisó las guías 107 y 111 y contrastó mi cálculo con ambos archivos. Precisó que una fila presente no acredita transmisión continua y que el acumulado observado no permite conocer la lluvia de los minutos faltantes. Para evitar contar dos veces un minuto, agrupó las marcas del piranómetro en el intervalo que las contiene. Preparó la ficha provisional, el pseudocódigo, la función de cálculo y sus pruebas, y los ejecutó en su entorno. Me queda reproducirlos, revisar la definición y justificar los umbrales. Los otros dos indicadores siguen abiertos.

**Semáforo de completitud.** Propuse separar la medición de la decisión y combinar la cobertura, la racha más larga y la completitud en minutos con lluvia durante las tres horas previas. También propuse ocultar observaciones en horas completas, contrastar el error con la incertidumbre del instrumento, analizar el rezago lluvia–nivel y revisar la carga con el equipo de operación.

ChatGPT con Codex preparó y ejecutó el piloto y las pruebas. Para poner a prueba mi idea, eligió los cortes provisionales, la regla de lluvia previa con p1 y código 1, los agregados, las posiciones de los huecos y la comparación de rezagos. El ensayo distinguió el error medio de las pérdidas menos frecuentes. El asistente señaló que la correlación entre estaciones no basta para establecer un tiempo de respuesta de la cuenca. Consultó las referencias de NIST y HEC-HMS citadas en el ensayo. Todavía debo revisar estos supuestos. Faltan la incertidumbre del agregado y el contraste con alertas históricas y operadores para poder hablar de calibración.

## Qué cuestioné y cómo cambió el análisis

**17 de diciembre.** Pedí contrastar las hipótesis con la fuente original y aporté dos scripts. Para el período de diciembre de 2025 a abril de 2026 se usaron veinte archivos mensuales del repositorio AMVA–SIATA. Las consultas de la aplicación en vivo no permiten reconstruir ese período. Las mediciones coinciden dentro de la tolerancia numérica utilizada. Se observaron 73 diferencias en códigos de calidad. La evidencia disponible no permite establecer su origen.

**18 de diciembre.** Pedí contrastar una segunda revisión con los CSV. El asistente separó la velocidad media del viento de la máxima y comprobó los minutos exactos con código 1567. También comparó los acumulados de lluvia de las estaciones 367 y 35 sobre los mismos minutos. La diferencia persiste al restringir el cálculo a registros con calidad 1 en ambas estaciones. Detectar esa diferencia justifica revisar los instrumentos y la forma de registro antes de proponer una corrección.

## Cómo dirigí la revisión de las normas y las reglas de decisión

**18 de diciembre de 2026.** A partir de mi experiencia en el laboratorio de producto terminado de Vajillas Corona, propuse revisar cómo se definen las condiciones de ensayo, la calibración, las tolerancias y la aceptación o rechazo. Pedí que esta revisión orientara la primera parte de la prueba y que la IA cuestionara mis supuestos con información técnica y pruebas sobre los cuatro archivos. La analogía con las NTC de ICONTEC fue mi punto de partida. El ejemplo de rechazar un lote por cierto número de fallas era ilustrativo.

Para reducir el sesgo de confirmar mi propuesta, pedí contrastar primero las referencias disponibles. ChatGPT con Codex consultó guías de SIATA, IDEAM y OMM, referencias públicas de ISO y otros marcos, y los controles radiométricos de BSRN. Preparó la tabla de la pregunta 1.5, la cadena de 1.6 y el código de contraste. Distinguió la conformidad del instrumento, la revisión del registro y la decisión de publicar un agregado. Descartó trasladar directamente la aceptación por lotes al minuto de una serie temporal.

El asistente ejecutó `reglas.py` y las pruebas en su entorno. Propuso comparar dos formas de construir el dato horario de temperatura. Usar medias e inicios de hora produjo 66 y 82 revisiones respectivamente, con 22 coincidencias. También contrastó los bloques de lluvia, los saltos de nivel y las bandas radiométricas. Los métodos, fuentes y límites están en `parte1/03_estandares.md` y los recuentos en `resultados/reglas.json`. En el ensayo anterior de radiación, la columna que corresponde al P99 es 9,062 W/m² con pérdidas dispersas y 18,749 W/m² con pérdidas consecutivas, según `resultados/errores.csv`.

La IA propuso los detalles de implementación, incluido el tratamiento de ventanas incompletas, las dos horas de persistencia y el ejemplo de decisión metrológica. La evidencia consultada no demuestra que estos criterios sean los procedimientos internos de SIATA. Debo revisar qué decisiones adoptaré, reproducir los cálculos y contrastar los umbrales provisionales con evidencia del equipo y eventos confirmados.

## Decisión provisional sobre la estación 803

**18 de diciembre de 2026.** Propuse cuatro explicaciones que pueden coexistir para los niveles negativos. Consideré el instrumento, la referencia, el procesamiento o la etiqueta y un nivel real bajo el cero. Pedí comprobar la recomendación de la OMM sobre el cero de la escala. Propuse conservar las lecturas originales y priorizar la revisión por magnitud y persistencia, con cortes exploratorios de −2 cm y seis horas.

ChatGPT con Codex contrastó mi interpretación con la guía 110 de SIATA, la sección 4.2.2 de OMM 1044, el informe de instalación de abril de 2025 y el vocabulario de metrología. Redactó el diagnóstico, generó el código y realizó pruebas en su entorno. Encontró una excepción a mi afirmación sobre el código 1504 en diciembre y precisó cómo contar la lluvia previa. Pudo reproducir una correlación cercana a 0,59 con una selección explícita de horas y estudió cuánto cambia al diferenciar las series. No conocemos la causa de la variación diaria ni la versión interna de las reglas.

La IA cuestionó mi propuesta de llamar a la banda cercana al cero «dentro de la incertidumbre». Recomendó usar el percentil solamente para priorizar casos y contrastar el nivel con una referencia independiente. También propuso concretar varios días como dos días secos completos seguidos para el ensayo. Debo revisar esas propuestas, cotejar la selección de horas y reproducir personalmente los resultados de `negativos_803.py` antes de adoptar una regla definitiva.

## Qué queda bajo mi responsabilidad

Confirmé que organicé los cuatro archivos originales en `data/raw/`. Los cálculos descritos arriba se ejecutaron en el entorno del asistente. Antes de entregar, debo reproducirlos en mi proyecto y documentar qué comprobé, qué corregí o descarté y dónde se puede repetir cada verificación.

Entre las comprobaciones pendientes están el tratamiento de `-999` como dato faltante, la distinción entre confiabilidad y oportunidad para el código 2, y la zona horaria de cada serie. La ficha del piranómetro 6004 especifica UTC. Para cruzar las otras series se debe documentar el supuesto horario utilizado.

Quedan a mi cargo la elección de los indicadores, los criterios para tratar anomalías, la recomendación de modelos y la revisión de las conclusiones que sustentaré.

## Contraste entre evaluadores y automatización · 18 de diciembre de 2026

Propuse medir la validez concordante sin tratar a ningún evaluador como infalible. Aporté una matriz, las dos direcciones de discrepancia, κ de Cohen, un análisis de sensibilidad y un mecanismo de arbitraje con evidencia independiente. También pedí avanzar con literatura, código reproducible y commits. Usé Claude como apoyo adicional durante el análisis. La procedencia exacta de cada bandera de la matriz aportada queda por cotejar con el script de origen.

ChatGPT con Codex verificó la suma de las cuatro celdas, reprodujo el cruce de magnitud y comprobó el orden temporal de marzo. El total correcto es 217 318. Mi cruce incluye más objeciones que el umbral aislado. El asistente separó la aritmética de mi tabla de los cálculos por minuto. Los 144 casos de marzo con código 1 bajo −2 cm anteceden al día 14. El asistente señaló que no se pueden usar como evidencia de un cambio posterior. El supuesto de intervención requiere una bitácora.

El asistente consultó literatura sobre prevalencia, acuerdo y verificación parcial. Propuso ampliar el arbitraje a las celdas de acuerdo, incorporar I3 como aproximación de oportunidad y reutilizar el diccionario y los cortes provisionales del prototipo. Implementó el control de magnitud, una comparación con salto y MAD para C3 y un informe generado desde los agregados. El código y las pruebas se ejecutaron en su entorno. Me queda revisar los criterios, reproducirlos y decidir sobre su uso operativo. La comparación con etiquetas débiles no valida por sí misma la exactitud de los métodos.

### Reconciliación con mi listado minuto a minuto

Después del primer contraste, aporté `objetados_803.py` y `C3_objetados_803.csv`. El script usa los módulos externos `src.datos` y `src.anomalias`. El asistente revisó su lógica, recuperó los criterios de rango y escalón del prototipo previo y preparó una implementación independiente. La contrastó con las 1 965 claves temporales y las cinco columnas restantes del listado, sin discrepancias. El listado solo se usa en la verificación local. Ni el cálculo de las banderas ni el repositorio necesitan una copia de esas mediciones.

La versión 0.3 sustituye la comparación aislada de nivel por el conjunto de tres motivos en I2 y mantiene el umbral aislado como control. Se ensayó por separado la exigencia de contexto completo y se volvió a calcular la comparación con MAD sobre soporte común. La coincidencia en esta muestra no identifica unívocamente el algoritmo de origen. Quedan pendientes la revisión de los umbrales, la bitácora de campo y la verificación independiente de los errores.

## Integración del avance

Solicité trabajar en un repositorio privado mientras reviso la prueba. El asistente integró la base anterior en Git y preparó commits diferenciados para el primer contraste, su reconciliación con mis archivos y la presentación. Generó el boceto, el tablero de salud con agregados, un cuaderno opcional y un comando que ejecuta las pruebas y regenera los resultados. Propuso presentar el peor estado horario de I1 junto al porcentaje agregado y el número de horas críticas. Debo revisar esta decisión con el criterio de operación. Las comprobaciones automáticas y de visualización son del asistente. Los originales y el listado detallado de objeciones quedan excluidos.

## Arquitectura, reproceso y consumo · 1.7 y E4 · 18 de diciembre de 2026

Planteé comparar los procesos por lotes y los flujos de eventos, aclarar el papel de JSON y aprovechar mi experiencia con datos preparados en Python para Power BI. Pedí conectar ambas partes de la prueba y documentar la evidencia. El asistente recuperó la auditoría previa de ese flujo de trabajo. Para SIATA se reutilizó la idea de separar la transformación del consumo analítico. El modelo empresarial, sus datos y sus conexiones se mantuvieron fuera del repositorio.

ChatGPT con Codex propuso una operación local con histórico en Azure y explicó por qué una descarga JSON no demuestra que exista una suscripción a eventos. Consultó referencias del NIST, la OMM, el catálogo de datos abiertos, normativa colombiana y documentación de Microsoft. Preparó la arquitectura, el diagrama y la propuesta E4. La selección de nube, las metas de recuperación y la periodicidad de publicación son recomendaciones del asistente que debo contrastar con las restricciones de operación.

Para probar el diseño, el asistente comparó el procesamiento continuo de la 803 con días aislados. En la segunda opción se perdían 11 objeciones sin cambiar I2. Al incluir el contexto anterior recuperó las banderas y comparó las filas. También comprobó en Python los totales a partir de los conteos mensuales y descartó promediar porcentajes. Generó una consulta M y medidas DAX de referencia. Falta que las pruebe en Power BI Desktop y que reproduzca personalmente los ensayos. No hubo despliegue en Azure ni pruebas de contingencia en campo.

## Simplificación y tablero · 18 de diciembre de 2026

Me preocupaba tener demasiados archivos para explicar el código y no poder interactuar con una captura. Pedí recuperar el cuaderno, ordenar el proyecto y preparar el consumo en Power BI. ChatGPT con Codex revisó el cuaderno de SIATA y el patrón de exportación de mi experiencia anterior. Conservó un punto de entrada, movió las pruebas a su carpeta y adaptó el cuaderno para ensayar el cambio del límite de negativos. El ensayo no cambia el producto de referencia.

El asistente preparó las tablas horarias, la validación retrospectiva de pronósticos, la comparación de correlaciones y el HTML interactivo. Recuperó la auditoría previa para 1.9 y redactó propuestas para 1.8 y 1.10 a 1.12 consultando referencias de la OMM, IDEAM y USGS. La elección de modelos simples, las ventanas de calibración y las prioridades son propuestas que debo revisar. Se descartó recomendar el pronóstico de cero lluvia para alertas pese a su error medio global.

Las comprobaciones de código, equivalencia, navegación y descarga fueron del asistente. Queda a mi cargo reproducirlas, revisar las fuentes y sustentar las decisiones. El modelo empresarial no se distribuye. La entrega funcional de F es el HTML. Las tablas para Power BI y el ejemplo de DAX no equivalen a un archivo PBIX probado.
