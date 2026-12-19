# 1.10 · Alertas tempranas para todos

La [iniciativa de Naciones Unidas y la OMM](https://wmo.int/es/site/frontline-of-climate-action/priorities/early-warnings-all) busca que todas las personas del planeta estén protegidas por sistemas de alerta temprana a finales de 2027. Así aplicaría sus [cuatro pilares](https://wmo.int/all-activities/build-resilience/early-warnings-all) al nivel de una quebrada.

| Pilar | Efecto de la calidad del dato |
| --- | --- |
| Conocimiento del riesgo | Los vacíos históricos durante crecientes pueden subestimar la exposición y sesgar los umbrales. |
| Detección, observación, vigilancia, análisis y pronóstico | La incidencia es directa. Revisar referencia, continuidad, cambio de nivel y tiempo de recepción antes de valorar el riesgo. |
| Difusión y comunicación | También es directa. El aviso debe indicar lugar, vigencia, evidencia y limitaciones para que un dato viejo no se lea como actual. |
| Preparación y respuesta | El tiempo útil de reacción depende de toda la cadena. Los simulacros permiten contrastar si el aviso se entendió y llegó a tiempo. |

**[Episodio observado en la 803](../resultados/contrastes.json).** El 14 de marzo, de 06:47 a 11:41, hubo 295 minutos por encima de 300 cm con código 151. Los dos canales de la estación 35 registraron cero lluvia ese día. Preservaría la señal y pediría contraste con la mira y lluvia espacial. No hay constancia de lo que hizo el centro de operación.

**Consecuencias posibles.** Una lectura artificialmente alta podría disparar una falsa alarma. Si se elimina una subida real por parecer un salto instrumental, puede omitirse la alerta. Si la confirmación llega después del pico, la población pierde tiempo de respuesta. La repetición de cualquiera de estos fallos erosiona la confianza. Conservaría el extremo y solicitaría corroboración en paralelo con el protocolo operativo.

**Decisión para la estación 35.** El [resultado de abril](../docs/analisis.md) descarta usar la referencia de cero como disparador. Propongo contrastar p1 y p2, su calidad y oportunidad con radar y estaciones vecinas disponibles. Para una creciente, incorporaría la evolución de niveles de la cuenca pertinente. Las fichas de [35](https://datos.siata.gov.co/api/access/datafile/86733?format=original) y [803](https://datos.siata.gov.co/api/access/datafile/86734?format=original) señalan la misma subcuenca, Santa Elena. Eso no establece que la 803 esté aguas abajo del área que representa la 35. La comprobación entre [redes de SIATA](https://siata.gov.co/newpage/web/nosotros/nosotros.php) se haría en paralelo, sin imponer unanimidad que pueda retrasar el protocolo vigente. Esta es una propuesta para el ejercicio.

**Dos indicadores de alerta, distintos de la calidad de una fila.** Para cada zona y tipo de amenaza acordaría de antemano ventana de asociación, plazo útil y catálogo independiente de eventos. Uniría avisos repetidos del mismo episodio.

- **Confiabilidad de los avisos.** Avisos confirmados por un evento asociado divididos por avisos adjudicados. Publicar también los casos sin resolver. Una caída obliga a revisar falsas alarmas y reglas con operación.
- **Oportunidad de la protección.** Eventos confirmados con aviso recibido antes del plazo útil divididos por todos los eventos confirmados que requerían aviso. Incluir omisiones en el denominador. Exigir constancia de recepción y distinguir ausencia de registro de un retraso comprobado. Investigar el tramo de mayor demora.

Sin denominador, reportar «sin base». Los CSV no incluyen bitácoras de avisos, recepción ni verificación independiente. No permiten calcular estos dos indicadores.

**Ejemplo de comunicación para el operador.** «Quebrada La Aguadita. Se observa un ascenso rápido pendiente de corroboración. La última lectura disponible corresponde a [hora y zona]. Verifique la fuente alterna y aplique el protocolo vigente. Próxima actualización a [hora]». Para la comunidad, la autoridad debe añadir la zona expuesta y la acción concreta autorizada.

# 1.11 · Qué adoptar de otras redes

Comparo el acceso y los límites de los productos públicos. El alcance de cada referencia se limita al recurso enlazado.

| Criterio | Colombia · SIATA | Colombia · IDEAM | Estados Unidos · USGS |
| --- | --- | --- | --- |
| Publicación y acceso | [Repositorio AMVA–SIATA](https://datos.siata.gov.co/) por red y estación. En la [6004 v4](https://doi.org/10.83041/JUHKI6), el DOI identifica el conjunto y cada archivo tiene ID. | [DHIME](https://www.ideam.gov.co/dhime) para consultar y descargar series. También hay conjuntos abiertos como [precipitación](https://www.datos.gov.co/Ambiente-y-Desarrollo-Sostenible/Precipitaci-n/s54a-sgyg). | [API de datos de agua](https://api.waterdata.usgs.gov/) y [descargas](https://api.waterdata.usgs.gov/download/). |
| Documentación y banderas | La [guía 107, tabla 4](https://datos.siata.gov.co/api/access/datafile/78214) distingue calidad y oportunidad. El código 2 conserva confiabilidad con entrega tardía. | El [manual de control](https://www.ideam.gov.co/sites/default/files/mapa-de-procesos/gdi-m005_manual_control_de_calidad_verificacion_v2.pdf) describe etapas de verificación. La ficha abierta de lluvia advierte sobre datos crudos. No atribuyo un código de aprobación individual que esa ficha no documente. | La [consulta de observaciones](https://api.waterdata.usgs.gov/ogcapi/v0/collections/latest-continuous/queryables?f=html) distingue estado de aprobación y calificador. |
| Metadatos | El [catálogo](https://datos.siata.gov.co/api/access/datafile/81163?format=original) ubica la 6004. Su [guía](https://datos.siata.gov.co/api/access/datafile/78218) declara UTC. | El [catálogo nacional](https://datos.gov.co/es/Ambiente-y-Desarrollo-Sostenible/Cat-logo-Nacional-de-Estaciones-del-IDEAM/hp9r-jxuu) identifica código, tipo, categoría y localización. | Identificadores de punto y serie, unidad e intervalo de hueco en la consulta anterior. |
| Incertidumbre | Las banderas orientan la revisión. En los cuatro CSV no consta incertidumbre por medición. | La advertencia de dato crudo orienta el uso provisional. No cuantifica incertidumbre instrumental por observación. | La [advertencia de provisionalidad](https://waterdata.usgs.gov/provisional-data-statement/) explica que una lectura puede revisarse. Es distinta de un intervalo de error. |
| Gobernanza y licencia | La [versión 4 de la 6004](https://doi.org/10.83041/JUHKI6) remite a condiciones de uso. Conservaría el texto vigente de cada corte antes de redistribuir. | IDEAM gestiona la consulta y remite a su [política de datos abiertos](https://www.ideam.gov.co/transparencia/datos-abiertos/seccion-de-datos-abiertos). Revisaría licencia, atribución y participación de terceros por conjunto. | La [política de licencias](https://www.usgs.gov/data-management/data-licensing) distingue las obras federales de dominio público en EE. UU. Verificar derechos de terceros antes de reutilizar. |

| Práctica propuesta | Beneficio | Esfuerzo | Riesgo y control |
| --- | --- | --- | --- |
| Vincular cada descarga con una versión del catálogo de estación | Permite interpretar cambios de ubicación o instrumento | Medio | Una ficha desactualizada induce error. Guardar vigencias. |
| Separar aprobación, oportunidad y motivo de duda en la API | Evita confundir tardanza con error físico | Medio | Los clientes antiguos podrían fallar. Conservar el código heredado. |
| Advertencia visible de provisionalidad con enlace a revisiones y licencia | Reduce el uso de un corte obsoleto | Bajo | Un aviso genérico se ignora. Mostrar el campo concreto que cambió. |

## Fuentes

- **SIATA.** [Repositorio](https://datos.siata.gov.co/), [estación 6004 v4](https://doi.org/10.83041/JUHKI6) y guías [107, tabla 4](https://datos.siata.gov.co/api/access/datafile/78214) y [111, tabla 1](https://datos.siata.gov.co/api/access/datafile/78218). Permiten comparar acceso, banderas y reloj.
- **IDEAM.** [DHIME](https://www.ideam.gov.co/dhime), [catálogo de estaciones](https://datos.gov.co/es/Ambiente-y-Desarrollo-Sostenible/Cat-logo-Nacional-de-Estaciones-del-IDEAM/hp9r-jxuu), [manual de control de calidad](https://www.ideam.gov.co/sites/default/files/mapa-de-procesos/gdi-m005_manual_control_de_calidad_verificacion_v2.pdf) y [política de datos abiertos](https://www.ideam.gov.co/transparencia/datos-abiertos/seccion-de-datos-abiertos).
- **USGS.** [Acceso a datos de agua](https://api.waterdata.usgs.gov/), [campos de observación](https://api.waterdata.usgs.gov/ogcapi/v0/collections/latest-continuous/queryables?f=html), [provisionalidad](https://waterdata.usgs.gov/provisional-data-statement/) y [licencias](https://www.usgs.gov/data-management/data-licensing).

# 1.12 · Cuatro riesgos adicionales

| Prioridad propuesta | Vacío que merece una prueba propia | Acción y evidencia |
| --- | --- | --- |
| 1 | Dos canales de comunicación supuestamente independientes comparten la misma alimentación o antena. | Operación debe mapear dependencias comunes y ensayar una falla simultánea. Registrar qué barrios quedan sin aviso. |
| 2 | El mensaje llega al dispositivo, pero personas con barreras de lenguaje, audición o conectividad no pueden actuar. | Validar comprensión con comunidades y formatos alternativos. Comprobar en simulacro quién identifica la acción y la zona. |
| 3 | El entorno de una estación cambia sin mover el sensor. Un edificio o la expansión de la copa de un árbol pueden sombrear un piranómetro. | La red debe mantener fotografías del horizonte por orientación y repetirlas tras obras o podas. Contrastar el perfil de sombras con el horario de atenuación en días despejados antes de interpretar una tendencia. |
| 4 | Los incidentes sin reclamación ciudadana quedan invisibles y sesgan el aprendizaje hacia sectores con mayor participación. | Contrastar reportes con muestreos independientes por territorio. Auditar la representación de zonas sin reportes. |

La prioridad considera daño potencial inmediato y capacidad de detección. Son riesgos propuestos para investigar. No se atribuyen fallas a SIATA sin evidencia.
