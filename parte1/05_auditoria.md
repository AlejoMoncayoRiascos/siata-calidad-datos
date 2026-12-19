# 1.9 · Auditoría del Repositorio de Datos SIATA

**Primera decisión.** Al descargar una serie, el usuario debería poder saber qué periodo cubre, qué hora usa y qué revisión recibió. Una misma medición puede cambiar de categoría entre entregas.

**Recorrido del 17 de diciembre de 2026.** En [AMVA–SIATA](https://datos.siata.gov.co/) busqué red y código, abrí Ficheros, Metadatos y Versiones y elegí el formato original. Revisé con apoyo de IA [35 v6](https://doi.org/10.83041/UO0BXL), [367 v4](https://doi.org/10.83041/MWDZIZ), [803 v5](https://doi.org/10.83041/SXHWBW) y [6004 v4](https://doi.org/10.83041/JUHKI6). Las conclusiones se limitan a esos cortes y al periodo diciembre–abril.

## a · Qué cambiaría

- **Ciudadanía.** En la portada, traducir «Publication Year» y distinguir la fecha de publicación de la fecha observada. Una persona que busca una tormenta necesita el mes del evento. [FAIR F2](https://www.go-fair.org/fair-principles/).
- **Investigación.** La [ficha 521](https://datos.siata.gov.co/api/access/datafile/521#page=1) muestra «Inactiva» y hay [observaciones posteriores](../resultados/portal.csv). Fechar la vigencia del estado. La actualización de la ficha no fecha la interrupción. [ISO 19115-1](https://www.iso.org/standard/53798.html).
- **Desarrollo.** La API declara la ficha PDF como `text/csv`. Su firma es PDF. Validar extensión, contenido y tipo en la carga para evitar enviar el archivo a un lector CSV. [FAIR I1](https://www.go-fair.org/fair-principles/).

<img src="figuras/estado_6004.png" width="286" alt="Ficha 6004. La fecha 2024.09.18 corresponde a la última actualización. El estado aparece en otro campo.">

*AMVA–SIATA, ficha 521, p. 1. [Comprobación del tipo y la huella](../docs/auditoria_portal.csv).*

## b · Qué falta

- **Ciudadanía.** Los [cuatro bloques de citación](../docs/auditoria_portal.csv) carecen de `timePeriodCovered`. Añadir inicio y fin para filtrar por fecha sin abrir los meses uno por uno ([FAIR F2](https://www.go-fair.org/fair-principles/)).
- **Investigación.** La [guía 111](https://datos.siata.gov.co/api/access/datafile/78218#page=3) especifica UTC. En las tablas de [meteorología](https://datos.siata.gov.co/api/access/datafile/75416), [nivel](https://datos.siata.gov.co/api/access/datafile/75421) y [lluvia](https://datos.siata.gov.co/api/access/datafile/78214) no identifiqué una zona inequívoca. Publicar reloj, frecuencia y centinela por versión ([ISO 19115-1](https://www.iso.org/standard/53798.html)).
- **Desarrollo.** En [866 979 filas](../resultados/portal.csv) hay 73 diferencias de calidad entre prueba y portal. La 367 aporta 71 casos de 1511 frente a 1 en enero y la 35 aporta dos de 1512 frente a 1 en enero y febrero. Filtrar por código 1 incorpora 0,71 mm de p y 0,508 mm de p2 adicionales en el portal. Las mediciones coinciden a 10⁻¹⁰. Solicitar regla, motivo y responsable por revisión. La comparación no establece el orden ni la causa ([W3C PROV](https://www.w3.org/TR/prov-dm/)).

<img src="figuras/reloj_6004.png" width="505" alt="La tabla de radiación especifica UTC en fecha_hora.">

*AMVA–SIATA, guía 111, versión 01, tabla 1, p. 3.*

## c · Qué sobra

- **Ciudadanía.** El enlace de condiciones de uso de los [cuatro cortes publicados](../docs/auditoria_portal.csv) incluye `version=DRAFT`. Enlazar las condiciones vigentes sin ese parámetro ambiguo. Por sí solo no prueba provisionalidad ([FAIR R1.1](https://www.go-fair.org/fair-principles/)).
- **Investigación.** Los códigos 1502 y 1504 repiten la descripción. Conservar ambos códigos y explicar su diferencia o equivalencia ([ISO 19157-1](https://www.iso.org/standard/78900.html)).
- **Desarrollo.** Evitar adivinar el separador. Los [20 mensuales](../docs/auditoria_portal.csv) figuran como TAB con original CSV. Ofrecer enlaces diferenciados, formato y huella para cada copia ([FAIR A1](https://www.go-fair.org/fair-principles/)).

<img src="figuras/codigos_nivel.png" width="510" alt="1502 y 1504 tienen el mismo texto en la guía de nivel.">

*AMVA–SIATA, [guía 110, versión 01, tabla 2, p. 5](https://datos.siata.gov.co/api/access/datafile/75421#page=5).*

## d · Matriz de impacto y esfuerzo

| Impacto ↓ / Esfuerzo → | Bajo · cambios de catálogo | Alto · coordinación entre equipos |
| --- | --- | --- |
| **Alto** · modifica la interpretación o el uso | **30 días.** Catálogo corrige tipo, términos y leyenda de códigos. Verificar apertura y significado. | **90 días.** Redes publica relojes y vigencias. **180 días.** Calidad permite reconstruir las 73 decisiones con su versión y motivo. |
| **Medio** · facilita la consulta | **30 días.** Producto traduce el filtro y distingue TAB de CSV. Probar una descarga por formato. | **180 días.** Catálogo indexa periodos históricos. Probar que un ciudadano encuentre un evento sin conocer la fecha de publicación. |

**Cómo repetir.** [Código](../src/portal.py) e [inventario](../docs/cortes_portal.csv). Con conexión al portal, `python -m src.portal --metadatos` comprueba el catálogo y la ficha pública. Con los cuatro originales, `python -m src.portal` contrasta las mediciones y etiquetas. Para trabajar sin conexión, agregar `--carpeta data/portal` con las respuestas por estación (`35.json`, etc.) y `registro.pdf` para el primer comando, o los 20 CSV públicos nombrados por ID para el segundo.
