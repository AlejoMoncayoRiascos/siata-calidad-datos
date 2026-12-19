# 1.7 · Arquitectura híbrida para observaciones por minuto

**Si se pierde el enlace con Azure durante una creciente, el centro de operación debe poder seguir evaluando el nivel y comunicarse con el personal de turno.** Mantendría allí la captura, las reglas esenciales y la decisión operativa. Usaría la nube para el histórico, los reprocesos y la consulta pública. Esta es una propuesta para el escenario de la prueba. No presupone que SIATA emplee estos servicios.

```mermaid
flowchart TD
    E["Estaciones · registro por minuto"] --> B["Centro local · cola persistente replicada"]
    B --> L["Controles en línea y modelo vigente"]
    L --> O["Operación · validar y comunicar"]
    B --> C["Azure · lotes en crudo inmutable"]
    C --> J["Cálculo por ventanas en contenedores"]
    R["Reglas y catálogo de calidad"] --> J
    J --> V["Validado · Parquet y banderas"]
    V --> P["Producto · versión aprobada"]
    P --> A["API y datos abiertos"]
    P --> S["Power BI · control de calidad"]
```

*Diseño propio. El centro conserva una copia local de las reglas aprobadas. El tablero de calidad y el canal de emergencia tienen funciones distintas.*

## a · Elección del servicio y del despliegue

En **IaaS** administraría el sistema operativo y las aplicaciones sobre máquinas virtuales. Reservaría esa opción para controladores que lo exigieran. En **PaaS** desplegaría el código y configuraría el servicio mientras el proveedor gestiona la plataforma. Es mi opción para ejecutar contenedores bajo demanda. En **SaaS** usaría una aplicación ya operada, por ejemplo Power BI para consulta interna, sin hacer depender de ella una alerta.

Una nube **pública** ofrece servicios a distintos clientes. Una **privada** se dedica a una organización. Una nube **híbrida** integra nubes distintas con portabilidad de datos o aplicaciones. Uso «modelo híbrido» en el sentido del enunciado, infraestructura propia más Azure público. Instalar un servidor local por sí solo no constituye una nube privada según [NIST SP 800-145, sección 2, pp. 2–3](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf#page=6).

Elijo Azure por la posibilidad de reutilizar el código Python empaquetado y gestionar almacenamiento, ejecución e identidades sin administrar un clúster permanente. Esto exige sostener dos entornos y comprobar que los controles comunes coinciden para una misma versión.

## b · Qué se conserva y qué se transforma

| Capa | Contenido y formato | Organización |
| --- | --- | --- |
| Crudo | Paquete de telemetría original o CSV recibido, sin corregir. Manifiesto separado con origen, secuencia, hora de recepción y SHA-256. | Azure Blob por red y fecha de llegada, con [retención inmutable](https://learn.microsoft.com/es-es/azure/storage/blobs/immutable-storage-overview). Conservar la evidencia aunque falle el análisis. |
| Validado | [Parquet comprimido](https://learn.microsoft.com/es-es/azure/storage/blobs/data-lake-storage-best-practices) con valor, unidad, hora original, zona, instante UTC confirmado, `calidad_original`, bandera propia, motivo y versión. Conservar el centinela en crudo y representar el faltante como nulo aquí. | Por red y día del evento UTC. Ordenar por estación y tiempo. Mantener aparte los relojes ambiguos hasta confirmar la zona. |
| Producto | Indicadores con numeradores y denominadores, series para investigación y resúmenes de operación. Parquet para análisis, JSON para API y CSV con metadatos para descarga. | Por producto, periodo y versión de publicación. Incluir corte, cobertura, limitaciones y enlaces al linaje. |

El CSV de nivel 803 es crudo en la frontera de esta prueba, aunque la variable ya venga calculada. Conservaría el signo del nivel y distinguiría una revisión por cota negativa de la ausencia de lectura. Véase [1.2](01_calidad.md).

## c · Orquestación, reproceso y prueba de equivalencia

**Formato y frecuencia son decisiones distintas.** El [catálogo de datos abiertos del Área Metropolitana](https://datosabiertos.metropol.gov.co/node/393) describe una descarga de precipitación en JSON. La [estación 803 en Dataverse](https://doi.org/10.83041/SXHWBW) ofrece archivos por mes, según la versión 5.0 consultada. Una URL de descarga no demuestra que el proveedor envíe un evento por lectura. Son referencias de publicación, no fuentes adicionales para la Parte 2.

- **Flujo de eventos.** Si existe un canal de telemetría autorizado, el centro procesa cada mensaje al llegar, conserva el tiempo del evento y mide el retraso. Con una API de consulta, registraría cada descarga y buscaría cambios con solape. Si solo devuelve el último estado, un corte puede ocultar muestras intermedias. Pediría al proveedor un mecanismo de recuperación.
- **Lotes.** Los CSV de la prueba se procesan por ventanas repetibles. Para la operación futura enviaría al histórico pequeños lotes de mensajes. Incorporaría [Azure Event Hubs](https://learn.microsoft.com/azure/event-hubs/event-hubs-overview) únicamente si varios consumidores en la nube requieren eventos antes del siguiente lote y las pruebas de latencia y costo lo justifican.

El centro agrupa las tramas por intervalos breves, conserva sus límites y envía cada lote con su manifiesto. Un [trabajo programado de Azure Container Apps](https://learn.microsoft.com/es-es/azure/container-apps/jobs) consulta los lotes confirmados, reserva la ventana pendiente y ejecuta en orden validación, agregación y publicación. Un reintento usa el mismo identificador. Distribuiría por red y ventana, junto con las series de contexto necesarias. Ajustaría el paralelismo a la antigüedad de la cola y a pruebas de carga tras una desconexión.

1. **Identificar.** Distinguir un reenvío por origen, estación, reinicio del registrador y secuencia. Si falta una secuencia, usar objeto y fila para el linaje. Ante dos contenidos distintos para el mismo instante y canal, conservar ambos y resolver el conflicto antes de sumar. Redondear el reloj al minuto puede crear colisiones.
2. **Calcular.** La clave de ejecución combina ventana, huellas de entradas y contexto, código, diccionario y reglas. Si ya se publicó esa combinación, reutilizarla. Un dato tardío recalcula su ventana y aquellas que dependen de él. Por ejemplo, una corrección de lluvia en el minuto *t* puede cambiar `ESCALON_SECO` entre *t+1* y *t+120*.
3. **Publicar.** Escribir resultados en una ruta de versión, validar claves, cobertura y huellas. Actualizar solo el puntero del catálogo a la versión completa mediante [ETag e If-Match](https://learn.microsoft.com/es-es/azure/storage/blobs/concurrency-manage). Si otro proceso avanzó el puntero, releer y reconciliar. La API sigue sirviendo el corte anterior ante un fallo. Un reproceso histórico nunca genera una alerta nueva.

### Qué se perdería al cortar en medianoche

La [regla de escalón](../src/nivel.py) consulta diez minutos de historia de nivel y los 120 minutos anteriores de lluvia. Se compararon tres ejecuciones sobre la malla de la 803 y la 35, conservando los relojes de los archivos bajo el supuesto de sincronía de [I2](02_indicadores.md). Es una prueba de equivalencia de cálculo. La cercanía hidrológica y los husos de esas dos estaciones quedan por confirmar.

| Procesamiento | Minutos con escalón | Minutos candidatos sin contexto | Objeciones comunes con SIATA | I2 |
| --- | ---: | ---: | ---: | ---: |
| Serie continua | 189 | 611 | 1 593 | 87,76 % |
| Días aislados | 178 | 16 537 | 1 582 | 87,76 % |
| Días con 120 minutos previos | 189 | 611 | 1 593 | 87,76 % |

**I2 por sí solo no detectaría este fallo.** Los 11 minutos perdidos ya estaban objetados por SIATA. Pasan de objeción conjunta a objeción exclusiva del proveedor. La celda sin objeciones permanece igual. Al leer el contexto y escribir solo el día solicitado se recuperan todas las banderas, sin duplicar filas ni rellenar los 611 casos sin contexto original.

[Ensayo reproducible](../src/particiones.py) · [Conteos y matrices](../resultados/particiones_803.json) · [Pruebas de borde](../tests/test_particiones.py). Ejecutar `python -m src.particiones` desde la raíz. El ensayo cubre el perfil de nivel 0.3. Para otras reglas se debe calcular su propia ventana o conservar estado, como la duración de una racha que atraviesa la medianoche.

## d · Distribución y continuidad

| Componente | On-premise | Nube | Justificación |
| --- | --- | --- | --- |
| Adquisición y búfer | Registro en estación y cola persistente replicada en el centro. | Recibe lotes y confirma secuencias y huellas. | La adquisición puede seguir al perder el enlace externo. |
| Datos crudos históricos | Copia reciente y pendientes de confirmación. | Histórico inmutable y copia independiente. | Se puede reconstruir una versión sin saturar el almacenamiento de campo. |
| Validación y control | Reglas causales rápidas y estado reciente. | Controles completos, datos tardíos y auditoría. | La revisión histórica puede esperar a que se completen las ventanas. |
| Repositorio de calidad | Último paquete aprobado de reglas, diccionario y umbrales. | Catálogo, linaje, versiones e indicadores. | Permite explicar una decisión incluso durante el corte. |
| API y datos abiertos | Consola interna con hora de la última recepción. | Consultas y descargas del último corte aprobado. | El tráfico público queda aislado del centro de operación. |
| Modelos y alertas críticas | Inferencia aprobada, reglas de respaldo y comunicación de turno. | Entrenamiento, comparación y registro de candidatos. | La caída del proveedor no impide decidir con la información disponible. |

**Si cae Azure**, la consola y el canal local de contingencia continúan con energía, credenciales, reloj y comunicaciones independientes del proveedor. Confirmar al origen después de persistir en dos nodos. Dimensionar el búfer con la tasa pico en bytes por segundo multiplicada por la autonomía acordada, más margen para reintentos. Advertir antes de agotar disco o retención. Al reconectar, priorizar tráfico actual, reenviar pendientes desde la última secuencia confirmada, verificar huecos y liberar espacio después del acuse duradero. La cola solo protege el intervalo que pueda almacenar.

**Si se pierde el enlace de una estación**, el centro deja de observar esa variable en tiempo real. Marcarla sin actualización, activar el canal alternativo y consultar fuentes vecinas según el protocolo de turno. Un nivel antiguo o una lluvia ausente nunca son evidencia de normalidad. La continuidad local requiere ensayar también pérdida de energía y aislamiento del centro.

## e · Repositorio de calidad y recuperación

Mantendría un catálogo en Azure SQL con propietario, red, estación, sensor, vigencia de calibración, coordenadas, procedencia, licencia, frecuencia, unidad y zona horaria. El [diccionario inicial](../docs/diccionario.json) distingue códigos por red. Añadiría vigencia y estado de confirmación. Cada ejecución enlaza objetos de entrada y sus huellas, commit, imagen, parámetros, versión de reglas, incidentes, recuentos y manifiesto de salida. Así se puede reconstruir qué evidencia tenía el operador en un instante y qué se corrigió después.

**Publicación.** La API expondría por estación, variable y rango temporal el valor, unidad, fecha de observación, revisión, calidad y última actualización. Solicitudes paginadas y descargas masivas separadas. Para el público ofrecería archivos autorizados con licencia, diccionario y versión. Para calidad, [I1](02_indicadores.md), [I2 e I3](02_indicadores.md) con sus bases y motivos. [Power BI](../docs/consumo_power_bi.md) importaría agregados aprobados. El prototipo de la prueba es el [tablero HTML](../tablero/salud.html) y se puede abrir sin licencia de BI.

**Metas propuestas.** El [RPO](https://csrc.nist.gov/glossary/term/recovery_point_objective) acota la pérdida de datos en tiempo y el [RTO](https://csrc.nist.gov/glossary/term/recovery_time_objective) el tiempo de restablecimiento. Estos objetivos de diseño requieren aprobación y pruebas. No son compromisos de SIATA ni garantías del proveedor.

| Servicio y fallo considerado | RPO propuesto | RTO propuesto | Sustento y ensayo |
| --- | --- | --- | --- |
| Cola y evaluación local, falla de un nodo | Cero mensajes confirmados perdidos | Hasta 1 minuto | Réplica síncrona y suplente listo para operar. Retirar el primario y comprobar secuencias y ausencia de doble aviso dentro del siguiente ciclo de muestreo. |
| Crudo y catálogo ante pérdida de una región, con enlace operativo | Hasta 15 minutos | Hasta 4 horas | La copia local permite reenviar. Verificar antigüedad de copia regional y respaldos de catálogo, reconstruir en región alterna y cotejar manifiestos. La operación local permite dedicar horas a la reconstrucción. |
| API y productos ante fallo de despliegue | Hasta un corte horario | Hasta 1 hora | Conservar la última publicación consistente y servirla con fecha visible. Corresponde a la actualización analítica horaria propuesta. Probar reversión de puntero y consultas. |

Conservaría en línea los lotes pendientes hasta acuse. Pasaría originales confirmados antiguos a almacenamiento de archivo según la tabla de retención aprobada. Retendría reglas y linaje durante la vida de los productos reproducibles y depuraría bitácoras personales al cerrar su plazo autorizado. Mantendría respaldos aislados con credenciales distintas de la réplica operativa. Verificaría restauración, tiempos y conciliación antes de activar cada servicio. Una pérdida simultánea del centro y el enlace queda fuera de esas metas y exige acordar un sitio alterno.

## f · Seguridad y cumplimiento en Colombia

Usaría certificados individuales y revocables en las pasarelas, TLS en tránsito y cifrado en reposo. En Azure asignaría [identidades administradas](https://learn.microsoft.com/es-es/entra/identity/managed-identities-azure-resources/overview) por servicio y privilegios por contenedor. Ingesta solo crea objetos. Validación lee crudo y escribe derivados. Calidad propone reglas y un segundo responsable las aprueba. La API solo lee la publicación autorizada. El acceso administrativo exige autenticación multifactor, elevación temporal y registro de auditoría. Los secretos excepcionales irían a un almacén de claves con rotación.

Una lectura ambiental aislada no suele identificar personas. Sí pueden hacerlo las cuentas, bitácoras de acceso, contactos o imágenes asociadas. Separaría esos datos, documentaría finalidad, autorización o excepción aplicable, minimización y atención de derechos. Antes de procesarlos fuera del país distinguiría transferencia a otro responsable de transmisión a un encargado y revisaría país, contrato y salvaguardas con el área jurídica. Véanse [Ley 1581 de 2012, arts. 2–4, 9–10 y 26](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981) y [Decreto 1074 de 2015, arts. 2.2.2.25.5.1–2](https://normograma.invima.gov.co/normograma/compilacion/docs/decreto_1074_2015.htm).

Para cada entidad y conjunto verificaría primero si aplica el artículo 5 de la [Ley 1712 de 2014](https://www1.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=56882). Al publicar datos abiertos revisaría las excepciones y entregaría una versión parcial cuando proceda (arts. 11, 18, 19 y 21). En este ejercicio solo se incluyen resultados derivados y figuras, conforme al apartado 1.2 de la prueba.

## g · Cómo detectar una falla sin confundirla con una creciente

Seguiría las dimensiones de [monitoreo de la OMM](https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/wmo-integrated-global-observing-system-wigos/implementation-of-wmo-integrated-global-observing-system-wigos/wdqms-wigos-data-quality-monitoring-system). Separaría el aviso de dato faltante, el incidente técnico y la decisión hidrológica.

| Señal | Respuesta inicial | Responsable |
| --- | --- | --- |
| Vence una muestra esperada más la tolerancia de transporte | Marcar dato desactualizado, verificar reloj y señal de vida. Escalar de inmediato si afecta una estación crítica sin respaldo. | Turno de operación |
| Caen varias estaciones de una pasarela o crece la edad del mensaje más antiguo | Agrupar el incidente, comprobar red, energía, disco y reintentos antes de atribuirlo a sensores. | Telecomunicaciones |
| Llegan mensajes pero aumentan discrepancias, faltantes o desfase | Revisar reglas, lecturas vecinas y bitácora. Mantener visible el extremo, la duda y su hora. | Calidad e instrumentación |

Estimaría la tolerancia por estación a partir de la distribución de retardos en periodos sanos y la contrastaría con el tiempo disponible para actuar. Si lo supera, escalaría la limitación del canal. Conservaría hora del evento, primera recepción y publicación, supervisando deriva de reloj. El I3 actual usa códigos del proveedor. No permite medir esa latencia.

## h · Costo y tres decisiones de control

Presupuestaría un costo fijo de operación local y redundancia, almacenamiento creciente del histórico y copias, cómputo variable por reprocesos y licencias o capacidad para BI. En descargas masivas la [salida de datos](https://azure.microsoft.com/es-es/pricing/details/bandwidth/) y las transferencias entre regiones pueden pesar más que la consulta. Para cotizar faltan región, volumen real por mensaje, autonomía, frecuencia de descarga y licencias existentes.

1. Agrupar y comprimir Parquet, compactar archivos pequeños y archivar lo poco consultado considerando el costo de recuperación.
2. Ejecutar trabajos bajo demanda solo para las ventanas afectadas y su contexto. Limitar concurrencia y alertar por desviación del presupuesto.
3. Servir agregados en caché y descargas comprimidas por rango. Medir bytes de salida por producto para evitar transferir el histórico en cada actualización de BI.

## i · Despliegue continuo y reversión

Versionaría red, almacenamiento, permisos, trabajos y alarmas en [Bicep](https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/overview). Cada cambio ejecutaría pruebas de esquema, reglas, bordes temporales e idempotencia y mostraría el plan de infraestructura. Construiría una imagen identificada por su huella y desplegaría la misma en pruebas y luego en paralelo con la vigente. Compararía motivos por minuto, latencia y uso de recursos.

Automatizaría el despliegue de cambios aprobados. Para alertas críticas exigiría aceptación de operación antes de activar la versión local. Si falla un control, mantendría la versión vigente o restablecería imagen, reglas y puntero de datos compatibles. Registraría quién autorizó el cambio y qué periodos se recalcularon. La [propuesta E4](../docs/produccion.md) delimita qué se pudo probar localmente.

# 1.8 · Cómo trabajaría un equipo de cinco personas

En cada cambio rotaría cinco funciones. Una persona implementa, otra revisa el código, una tercera valida el criterio hidrometeorológico, otra mantiene las pruebas y la quinta coordina la puesta en operación. Las correcciones de texto necesitan solo revisión por un par. Una regla que pueda ocultar una creciente requiere además validación del especialista.

1. Abrir una incidencia con el dato afectado, el supuesto, el criterio de aceptación y una prueba mínima. Crear desde `main` una rama corta como `fix/contexto-803`. Usar mensajes como `fix(nivel): conserva lluvia previa al cambiar de día`. Reservar `feat`, `test` y `docs` para funcionalidad, pruebas y documentación.
2. En la solicitud de cambio mostrar diferencias por minuto y efectos en indicadores. Proteger `main` y exigir revisión independiente e integración continua. Ejecutar `python -m unittest` sin datos restringidos. En un entorno autorizado ejecutar además `python reproducir.py` y comparar huellas, contratos y salidas con la referencia. Bloquear la integración ante fallos.
3. Etiquetar cada entrega y registrar por separado la versión de reglas, el commit y los parámetros. Cambiar la versión mayor si se modifica el significado de una bandera, la menor al añadir controles compatibles y el parche al corregir la implementación. Guardar ejemplos y motivos en el historial. Si hay regresión, restaurar el paquete anterior y recalcular los cortes afectados sin borrar el original.
4. Guardar originales y archivos pesados en almacenamiento controlado, con un manifiesto de ubicación, versión y huella. Mantener en Git código, casos pequeños y agregados permitidos. Usar identidades de servicio y secretos externos, comprobar filtraciones antes de integrar y revocar cualquier credencial expuesta.
5. El README debe indicar objetivo, responsable, alcance, entorno, rutas, comandos de prueba y ejecución, salidas, licencias, límites y versión de las reglas.

**Aplicación individual.** El [flujo de pruebas](../.github/workflows/tests.yml) configura Python 3.12 y 3.13, ejecuta las pruebas públicas y el cuaderno con los agregados. Las pruebas con originales se omiten cuando falta la carpeta privada. La reconstrucción con originales se verifica aparte. Adopto [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/) en los ajustes de esta revisión y conservo el historial anterior. La revisión de pares y la protección de ramas corresponden a la propuesta para cinco personas.

**Cómo se fija una entrega.** Un cambio en `main` con el título exacto `chore(release): v1.0.0` solicita la primera etiqueta. El flujo comprueba el formato `vM.m.p` y espera a que pasen las dos versiones de Python. Solo ese paso tiene permiso de escritura. Verifica que la etiqueta apunte al commit comprobado y falla si ya identifica otro. Las solicitudes de cambio solo tienen lectura. La versión de la entrega y la del [perfil de concordancia 0.3](../src/concordancia.py) se registran por separado.
