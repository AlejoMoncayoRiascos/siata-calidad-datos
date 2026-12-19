# 1.9 · Auditoría del Repositorio de Datos SIATA

**Prioridad.** Poder explicar por qué dos copias de una medición llegan con etiquetas distintas. El catálogo ofrece DOI, archivos originales y versiones. Para decidir si reutilizar un dato interesa conocer también qué cambió en la revisión.

**Alcance.** Recorrido del 17 de diciembre de 2026 en [AMVA–SIATA](https://datos.siata.gov.co/). Buscar en Geociencias por red y código, abrir Ficheros, Metadatos y Versiones y elegir formato original. Contrasté con apoyo de IA las publicaciones mensuales de diciembre a abril de [35 v6](https://doi.org/10.83041/UO0BXL), [367 v4](https://doi.org/10.83041/MWDZIZ), [803 v5](https://doi.org/10.83041/SXHWBW) y [6004 v4](https://doi.org/10.83041/JUHKI6). El alcance se limita a esos cortes públicos y a los cuatro CSV de la prueba.

## a · Qué cambiaría

| Usuario | Evidencia y acción | Principio |
| --- | --- | --- |
| Ciudadanía | En la [portada](https://datos.siata.gov.co/) conviven Publication Year y Subject con filtros en español. Traducir y separar fecha de publicación de periodo medido para encontrar un evento por fecha. | [FAIR F2](https://www.go-fair.org/fair-principles/) |
| Desarrollo | La ficha de 6004 v4 identifica el [archivo 521](https://datos.siata.gov.co/api/access/datafile/521) como text/csv, aunque la extensión y el contenido corresponden a PDF. Validar tipo, extensión y firma en la carga. | [FAIR I1](https://www.go-fair.org/fair-principles/) |
| Operación | El mismo informe menciona inactividad en septiembre de 2024 y el catálogo contiene observaciones posteriores. Fechar inicio y fin de vigencia del estado para evitar extrapolarlo. | [ISO 19115-1](https://www.iso.org/standard/53798.html) |

## b · Qué falta

**Trazabilidad entre cortes.** En [866 979 filas cotejadas](../resultados/portal.csv) por estación y fecha exacta, hay 73 diferencias de calidad. En la 367, 71 códigos 1511 de enero aparecen como 1 en el portal. En la 35, dos 1512 pasan a 1 en el contraste, uno en enero y otro en febrero. Al exigir código 1 se incluirían 0,71 mm adicionales de p y 0,508 mm de p2, respectivamente. Las mediciones coinciden con tolerancia absoluta de 10⁻¹⁰ en cada unidad. Los cortes no permiten inferir el orden de procesamiento ni la causa. Añadiría versión de regla, intervalo, responsable y motivo conforme al principio de procedencia de [W3C PROV](https://www.w3.org/TR/prov-dm/).

**Reloj para investigación.** La [guía 111](https://datos.siata.gov.co/api/access/datafile/78218) declara UTC. En las tablas de [meteorología](https://datos.siata.gov.co/api/access/datafile/75416), [nivel](https://datos.siata.gov.co/api/access/datafile/75421) y [lluvia](https://datos.siata.gov.co/api/access/datafile/78214) no identifiqué zona inequívoca. Publicaría un esquema por versión con zona, frecuencia, unidad y centinela, siguiendo [ISO 19115-1](https://www.iso.org/standard/53798.html).

## c · Qué sobra

Retiraría la duplicación ambigua en la tabla de nivel, previa confirmación del custodio. Conservaría los identificadores históricos y publicaría la diferencia entre criterios o su equivalencia explícita. Así se puede evaluar la consistencia temática de las etiquetas conforme a [ISO 19157-1](https://www.iso.org/standard/78900.html).

![Los códigos 1502 y 1504 tienen el mismo texto](figuras/codigos_nivel.png)

*Extracto literal de AMVA–SIATA, [guía 110, versión 01, tabla 2, p. 5](https://datos.siata.gov.co/api/access/datafile/75421#page=5).*

## d · Matriz de decisión

| Horizonte | Impacto | Esfuerzo | Responsable y prueba de aceptación |
| --- | --- | --- | --- |
| 30 días | Alto | Bajo | Catálogo corrige MIME y aclara 1502/1504. Verificar apertura automática y consulta por código. |
| 30 días | Medio | Bajo | Producto traduce filtros. Un ciudadano encuentra el mes medido sin confundir la publicación. |
| 90 días | Alto | Medio | Redes y metadatos añaden reloj y vigencia. Un investigador alinea dos series sin inferir zona. |
| 180 días | Alto | Alto | Calidad y desarrollo versionan las correcciones. Reconstruir una etiqueta de enero con motivo y responsable. |

**Reproducción opcional.** Con los originales locales, ejecutar [`python -m src.portal`](../src/portal.py) con internet, o añadir `--carpeta data/portal` con los 20 originales públicos guardados como `ID.csv`. El [inventario](../docs/cortes_portal.csv) fija DOI, versión, ID y SHA-256. El programa se detiene ante un corte distinto. La regeneración principal funciona sin este acceso.
