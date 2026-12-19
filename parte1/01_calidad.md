**SIATA** · Parte 1 / Marco conceptual · Alejandro Moncayo Riascos

# 1.1. Calidad del dato hidrometeorológico

[Aptitud para el uso](#a-aptitud-para-el-uso) · [Ruta del dato](#b-ruta-del-dato) · [Falsa alerta](#c-una-falsa-alerta) · [Fuentes de 1.1](#fuentes) · [1.2. Niveles de procesamiento](#12-del-dato-crudo-al-dato-para-consumo)

**¿Qué decisión se va a tomar con esta medición y cuándo se necesita?** Para mí, un dato tiene calidad cuando sirve para el uso previsto. Una misma lectura puede ser útil para reconstruir una creciente y llegar tarde para alertar a la comunidad.

![Ejemplo hipotético. El sensor registra el nivel de la quebrada a las 14:00 y el sistema recibe el dato a las 15:00. Transcurren 60 minutos.](figuras/oportunidad.png)

Si se conserva la hora de medición, un investigador puede incorporar esa lectura a la serie de las 14:00. Para quien necesitaba emitir la alerta en ese momento, recibirla a las 15:00 ya no resuelve el problema.

## A. Aptitud para el uso

Elijo tres características del modelo [ISO/IEC 25012:2008](https://www.iso.org/standard/35736.html). Las interpreto según la decisión que debe tomar una persona en el turno. Aplico el enfoque de gestión de [DAMA-DMBOK 2, capítulo de calidad de datos](https://dama.org/dama-dmbok-revision/) asignando a cada dimensión una comprobación, un responsable y una acción ante una desviación.

| Característica de ISO/IEC 25012 | Pregunta sobre la quebrada | Comprobación y decisión |
| --- | --- | --- |
| **Exactitud** (*accuracy*) | ¿El valor representa el nivel de agua en ese sitio e instante? | Hidrometría compara con una mira de referencia sincronizada, considerando la incertidumbre. Si discrepan, revisa el cero y la calibración. |
| **Actualidad** (*currentness*) | ¿La lectura sigue siendo suficientemente reciente al decidir? | Operación compara la edad de la última observación con el plazo de actuación. Si está vencida, consulta otra fuente y comunica la hora de la última lectura. |
| **Completitud** (*completeness*) | ¿Cuántos intervalos esperados tienen una medición? | Calidad cuenta minutos distintos con valor. Ante pérdidas, telemetría contrasta el registrador con la ingesta. |

**Relación con las fichas.** I1 mide la completitud. I2 mide validez frente a dos controles y no certifica exactitud. I3 aproxima la oportunidad de entrega mediante el código del proveedor. Para distinguir actualidad y demora necesitaría tres horas distintas. La edad se mide desde la observación hasta la decisión y el retraso de transmisión hasta la recepción.

> **Mi criterio ante los vacíos.** Si espero una lectura por minuto y en una hora recibo 20 de las 60, ¿qué pasó en los otros 40 minutos? Aunque las 20 lecturas sean exactas y lleguen a tiempo, la quebrada pudo crecer y volver a bajar durante un vacío. Con esa información no descartaría una creciente.

## B. Ruta del dato

Para localizar un error, seguiría la misma lectura desde el sensor hasta el tablero. La figura muestra las etapas que SIATA identifica en sus redes de monitoreo.

<p align="center">
  <img src="figuras/ruta_dato_siata.png" width="550" alt="Ruta del dato de SIATA. Una necesidad de monitoreo guía la elección del sensor. Los datos se almacenan, se verifica su calidad y se ponen a disposición de los usuarios.">
</p>

*Figura reproducida de AMVA–SIATA, [guía P-GAA-SIATA-110, figura 1, p. 2](https://datos.siata.gov.co/api/access/datafile/75421#page=2).*

- **Calidad del dato.** Verificaría que el valor, la unidad, la estación y la hora correspondan a la observación que necesita el usuario.
- **Calidad del instrumento.** Revisaría la exactitud requerida y los certificados de calibración del sensor. Según el [Vocabulario Internacional de Metrología, apartado 2.41](https://jcgm.bipm.org/vim/en/2.41.html), la trazabilidad metrológica permite relacionar el resultado con una referencia mediante una cadena documentada e ininterrumpida de calibraciones. Cada una aporta incertidumbre al resultado.
- **Calidad del proceso.** Conservaría la entrada original y la regla de cada transformación. Así podría comparar la salida con el resultado esperado y detectar en qué etapa apareció una diferencia.

<details>
<summary><strong>Ejemplo de SIATA · ¿Qué debería comparar cuando valido el nivel?</strong></summary>

**Cita textual.** SIATA describe la columna `nivel` como «Dato procesado de nivel del río o quebrada» en la [guía 110, tabla 1, p. 3](https://datos.siata.gov.co/api/access/datafile/75421#page=3).

**Paráfrasis.** Según la nota de esa tabla, el nivel se calcula a partir de dos distancias.

**Nivel = distancia del sensor al fondo del canal − distancia del sensor a la superficie del agua**

**Aplicación a la estación 803.** El encabezado del CSV entregado contiene `codigo`, `fecha_hora`, `nivel` y `calidad`. Con ese archivo puedo rastrear el nivel publicado en las transformaciones posteriores. Para verificar el cálculo de origen necesitaría las dos distancias, que no aparecen en el archivo.

</details>

## C. Una falsa alerta

Supongamos que el sensor mide y transmite **25 °C**. Por error, una transformación suma **4 °C** y el tablero muestra **29 °C**. Esa temperatura es físicamente posible y podría pasar un control de rango. Si la alerta se activa al superar los 25 °C, el tablero emitiría una falsa alerta.

**¿Qué comprobaría?** En este ejemplo la regla exige conservar la temperatura en grados Celsius. Automatizaría una prueba que compruebe que los 25 °C de entrada llegan al tablero como 25 °C. Si la prueba falla, revisaría las transformaciones antes de atribuir el error al sensor.

*La demora, los minutos faltantes y el umbral de temperatura son ejemplos hipotéticos. La línea de tiempo se elaboró con apoyo de IA para ilustrar el primer caso.*

**Contraste real.** Las estaciones 367 y 35 comparten coordenadas en el catálogo. En los mismos minutos la primera acumula apenas el 31,72 % de la lluvia de p1. Ambas series son plausibles. Antes de sustituir una por otra revisaría unidad, montaje, reloj y calibración. [Cálculo sobre pares y contraste con código 1](../resultados/lluvia_comun.csv).

## Fuentes

1. Gobierno del Reino Unido. [The Government Data Quality Framework](https://www.gov.uk/government/publications/the-government-data-quality-framework/the-government-data-quality-framework#core-data-quality-dimensions), sección «Core data quality dimensions». Uso el concepto de oportunidad de entrega como complemento al de actualidad.
2. Sistema de Alerta Temprana de Medellín y el Valle de Aburrá (SIATA), Área Metropolitana del Valle de Aburrá. [Información de la Red de Nivel](https://doi.org/10.83041/5ZOUUO), [guía P-GAA-SIATA-110](https://datos.siata.gov.co/api/access/datafile/75421), versión 01, figura 1 y tabla 1. [Repositorio de Datos SIATA](https://datos.siata.gov.co/).
3. JCGM. [Vocabulario Internacional de Metrología, apartado 2.41](https://jcgm.bipm.org/vim/en/2.41.html). La explicación de la trazabilidad metrológica es una paráfrasis.
4. SIATA. Archivo de nivel de la estación 803 entregado para la prueba, diciembre de 2025 a abril de 2026. Se usó el encabezado para identificar las variables disponibles.
5. ISO e IEC. [Ficha oficial de ISO/IEC 25012:2008](https://www.iso.org/standard/35736.html). Para la terminología usé las síntesis públicas de [exactitud y completitud](https://iso25000.com/index.php/normas-iso-25000/iso-25012) y [actualidad](https://iso25000.com/index.php/normas-iso-25000/iso-25012?start=5). Los controles son aplicaciones propuestas aquí.
6. DAMA International. [DAMA-DMBOK, segunda edición revisada](https://dama.org/dama-dmbok-revision/), notas públicas sobre el capítulo de calidad y sus dimensiones.

---

# 1.2. Del dato crudo al dato para consumo

Para este análisis, mi punto de partida es el archivo que recibí de SIATA. Lo conservo intacto aunque la variable `nivel` ya se haya calculado antes de la entrega, como explica la [guía 110, tabla 1, p. 3](https://datos.siata.gov.co/api/access/datafile/75421#page=3).

| Aspecto | Dato crudo | Dato validado con metadatos | Dato para consumo del usuario |
| --- | --- | --- | --- |
| **Definición** | Registro tal como lo recibí. | Lectura con controles documentados y una decisión sobre su uso. | Información que responde a una pregunta concreta del usuario. |
| **Unidades y resolución** | Conservo el valor y la hora originales. En la red de nivel, SIATA reporta cm cada minuto. | Verifico la unidad y la frecuencia esperada. Conservo los decimales recibidos y documento cualquier conversión. | Indico la unidad, el intervalo y, si resumo la serie, la operación aplicada. Distingo un máximo horario de una lectura puntual. |
| **Banderas de calidad** | Mantengo el código de SIATA. | Registro por separado la regla aplicada, su resultado y la decisión. Las lecturas pendientes siguen en revisión. | Explico si el valor es apto para ese uso, está en revisión o fue estimado. Permito consultar el motivo. |
| **Metadatos mínimos** | Fuente, archivo, huella, estación y hora registrada. | Añado ubicación, unidad, referencia del nivel, zona horaria y versión de las reglas. Identifico lo que falta confirmar. | Muestro estación, variable, unidad, periodo, última actualización, cobertura y limitaciones. |
| **Tratamiento de faltantes** | Conservo vacíos y códigos especiales tal como llegan. | Comparo con los instantes esperados. Distingo una fila ausente de una fila sin valor. Documento las estimaciones por separado. | Señalo los huecos y la cobertura. Evito presentar una ausencia como cero o una estimación como observación. |
| **Usuario típico** | Responsable de ingesta o auditoría. | Equipo de calidad y analistas de la red. | Investigador, operador o ciudadano. |
| **Riesgo de mal uso** | Dar por correcta una lectura porque llegó al sistema. | Confundir una prueba superada con una garantía de exactitud. | Interpretar una hora incompleta como una hora sin crecientes. |

**Qué cambia entre niveles.** Al pasar del archivo crudo al dato validado, conservo la evidencia de origen y documento qué comprobé, qué decisiones tomé y para qué usos acepté la lectura. Si hace falta investigar, mantengo el registro en revisión y lo separo de los valores aprobados. Al preparar el producto, elijo el detalle, la frecuencia y la explicación que necesita cada usuario. Puedo mostrar un resumen o advertir que falta confirmar una lectura, y en ambos casos debo poder volver al registro original.

## Una lectura en revisión para tres usuarios

En la estación 803 encontré **−2,5 cm** con `calidad = 1`. El archivo ya contiene ese valor. Según la [guía 110, tabla 2, p. 5](https://datos.siata.gov.co/api/access/datafile/75421#page=5), el código 1 indica que SIATA considera confiable la lectura en tiempo real. Registro el signo como contexto. En el [perfil I2 de la 803](02_indicadores.md), −2,5 cm activa `NEGATIVO` por estar bajo −2 cm. Entre −2 y 0 cm, sin incluir cero, conservo una nota descriptiva sin objeción por magnitud. Antes de aprobar su uso como profundidad, verificaría la referencia del fondo. El signo por sí solo no explica la causa.

- **Investigador.** Entregaría el valor original, la hora, ambas banderas y la regla que abrió la revisión. Así puede decidir si incluye la lectura en su análisis y documentar el motivo.
- **Operador.** Marcaría la lectura en revisión junto a la última observación aceptada y su hora. Mostraría la tasa de cambio solo entre lecturas comparables, con el tiempo transcurrido y los umbrales aplicables. Pediría contrastar otras señales antes de interpretar el valor.
- **Ciudadano.** Mostraría un mensaje breve junto a la estación y la hora de la lectura. «Estamos verificando esta medición. Con ella aún no podemos determinar el nivel del agua. Consulta los avisos oficiales de SIATA».

*Cómo comprobar el ejemplo.* Con el CSV original de la estación 803 en `data/raw/`, ejecutar desde la raíz `python -m src.auditar_nivel_803`. El bloque `contexto_retrospectivo` del [diagnóstico](../src/auditar_nivel_803.py) cuenta los registros con valor exacto de −2,5 cm y código 1. La bandera adicional y los mensajes son propuestas propias para esta prueba.

[Cómo construí estas respuestas con apoyo de IA](../MANIFIESTO_IA.md)
