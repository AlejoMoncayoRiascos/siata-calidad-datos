# 1.9 · Auditoría del Repositorio de Datos SIATA

**Corte del 17 de diciembre de 2026.** Recorrido de [AMVA–SIATA](https://datos.siata.gov.co/) por Geociencias, red y código de estación. Revisión de Ficheros, Metadatos y Versiones, más descarga de originales públicos mediante Dataverse. El alcance comprende cuatro estaciones, sus redes y veinte archivos de diciembre de 2025 a abril de 2026. Las observaciones se limitan a las pantallas, documentos y versiones revisados.

## Qué conservar y qué cambiar

El catálogo ofrece DOI, versiones, exportación de metadatos, acceso a los formatos originales y archivos de apoyo por red. Es posible rastrear la publicación de cada mes. El mayor riesgo para el usuario está en interpretar los datos sin conocer la versión del diccionario, el reloj o el estado vigente del equipo.

| Usuario y evidencia reproducible | Cambio propuesto | Fundamento |
|---|---|---|
| Ciudadanía. En la [portada](https://datos.siata.gov.co/) aparecen filtros como Publication Year y Subject junto a etiquetas en español. El año de publicación puede diferir del de observación. | Traducir los términos y diferenciar periodo medido y fecha de publicación. Retirar la mezcla de idiomas y conservar la búsqueda avanzada. | [FAIR F2 y R1](https://www.go-fair.org/fair-principles/) |
| Investigación. La [guía 111, tabla 1](https://datos.siata.gov.co/api/access/datafile/78218) especifica UTC. Las tablas de [meteorología](https://datos.siata.gov.co/api/access/datafile/75416), [nivel](https://datos.siata.gov.co/api/access/datafile/75421) y [lluvia](https://datos.siata.gov.co/api/access/datafile/78214) revisadas no explicitan la zona. | Enlazar desde cada serie un esquema legible por máquina que declare zona, frecuencia, unidades, centinelas y vigencia. | [ISO 19115-1](https://www.iso.org/standard/53798.html) |
| Desarrollo. En [6004 v4](https://datos.siata.gov.co/dataset.xhtml?persistentId=doi:10.83041/JUHKI6) el [archivo 521](https://datos.siata.gov.co/api/access/datafile/521) tiene extensión PDF, tipo declarado text/csv y contenido PDF legible. | Corregir el tipo declarado y validar extensión, firma de archivo y MIME al publicar. | [FAIR I1 y R1](https://www.go-fair.org/fair-principles/) |
| Operación. La misma ficha indica estado inactivo en septiembre de 2024. El catálogo presenta series hasta agosto de 2026. La [tabla 2 de nivel](https://datos.siata.gov.co/api/access/datafile/75421) repite la descripción de 1502 y 1504. | Identificar fechas de vigencia del estado y publicar definiciones diferenciadas o una equivalencia expresa. Conservar el historial. | [ISO 19157-1](https://www.iso.org/standard/78900.html) |

**Qué falta y qué retiraría.** Incorporaría una ficha de lectura junto a cada descarga con vigencia y reloj. Retiraría las descripciones duplicadas una vez que el custodio aclare su significado, sin eliminar códigos ni datos históricos. El control de versiones se apoya en [W3C PROV](https://www.w3.org/TR/prov-dm/).

## Matriz de impacto y esfuerzo

| Horizonte | Prioridad | Impacto | Esfuerzo | Acción y comprobación |
|---|---|---|---|---|
| 30 días | Alta | Alto | Bajo | Corregir el MIME del 521 y aclarar los códigos de nivel. Probar la apertura por tipo y validar las definiciones con el responsable de la red. |
| 30 días | Media | Medio | Bajo | Unificar idioma y etiquetas de tiempo. Comprobar con un ciudadano que distingue publicación y observación. |
| 90 días | Alta | Alto | Medio | Publicar metadatos de zona, vigencia, unidades y diccionario por red. Probar la unión de dos series en la misma escala temporal. |
| 180 días | Alta | Alto | Alto | Versionar reglas y cortes. Demostrar la reconstrucción de una etiqueta anterior y el motivo documentado del cambio. |

Los horizontes son propuestas de implementación. La revisión pública no permite certificar ni descartar controles internos.
