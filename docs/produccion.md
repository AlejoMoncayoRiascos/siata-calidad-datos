# E4 · Paso a producción

**Conservaría la decisión de alerta en el centro local.** Allí registraría cada mensaje, su hora de recepción y la versión de las reglas. Una cola replicada mantendría las lecturas durante un corte. Al volver el enlace, reenviaría los lotes pendientes a Azure Blob y verificaría secuencias y huellas. El histórico recuperado no generaría avisos retroactivos.

Empaquetaría los módulos Python de [reproducir.py](../reproducir.py) en una imagen versionada. Sustituiría las rutas y fechas fijas por manifiestos de entrada y ventanas de cálculo. Azure Container Apps Jobs procesaría solo las ventanas afectadas. Para la 803, leer dos horas previas y escribir solo el día solicitado [recuperó 11 marcas que se perdían al dividir por días](../resultados/particiones_803.json).

Antes de publicar Parquet para Power BI y agregados para la API, compararía claves, motivos por minuto y conteos contra una ejecución continua. Repetir el lote debe producir la misma versión. Usaría identidades de mínimo privilegio y conservaría la publicación anterior para revertir fallos.

Supervisaría demora, mensajes pendientes, huecos y costo de transferencia. Activaría el servicio tras ensayar desconexión, reenvío y restauración con operación. La [arquitectura 1.7](../parte1/04_arquitectura.md) detalla las metas. La prueba ejecutada es local.
