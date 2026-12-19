# Consumo opcional en Power BI

El [tablero HTML](https://alejomoncayoriascos.github.io/siata-calidad-datos/tablero/salud.html) funciona con los agregados incluidos. Power BI es una opción para el seguimiento interno de calidad. En modo [Importación](https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-data), el informe consulta una copia que debe actualizarse. Mantendría la alerta hidrológica en el centro local.

## Atajo para la demostración

Abrir Power BI Desktop y usar **Obtener datos → Texto/CSV** para cada tabla de la carpeta `PowerBI`. Separador coma, codificación UTF-8 y punto decimal. Si la configuración regional usa coma decimal, aplicar *Cambiar tipo → Usar configuración regional → Inglés (Estados Unidos)* en los campos numéricos. Conservar `version` como texto.

| Tabla preparada | Visual sugerido |
| --- | --- |
| `CalidadMes.csv` | Matriz de indicadores por estación, variable y mes. Las filas de total ya se excluyeron. Usar las medidas DAX de abajo. |
| `SerieHora.csv` | Líneas de valor y pronóstico, con límites inferior y superior. Filtrar una variable y usar fecha y hora continuas. En vv, mostrar valor (media) y pico_vv (máximo de vv por hora). minuto_pico da la hora del primer máximo. La serie vv_max mide otra magnitud. Para lluvia usar columnas. |
| `Pronosticos.csv` | Tabla de MAE, RMSE y cobertura por variable y modelo. La columna `elegido` identifica la alternativa seleccionada. |
| `Rezagos.csv` | Línea de rho por rezago. Seleccionar mes 0 para el total y una sola transformación. |

Usar filtros locales de cada visual o dimensiones únicas de serie y calendario. Evitar relaciones muchos a muchos entre tablas de hechos. Para revisar eventos, filtrar `tipo` no vacío por `prioridad`. `evidencia` explica la hipótesis. `regla`, `codigos` y `mad` conservan el control local, los códigos cuestionados del proveedor y los minutos señalados por el método estadístico. Un MAD vacío carece de base o no aplica.

El cuaderno y `python reproducir.py` preparan esta carpeta. Si importaste `CalidadMes.csv` directamente, salta a las medidas. La consulta M siguiente sirve para partir de la salida completa de indicadores.

## Grano de la tabla

Una fila corresponde a una versión de reglas, estación, variable y mes. El [CSV de indicadores](../resultados/indicadores.csv) también incluye una fila `Periodo` por serie. Esa fila sirve para verificar los resultados y debe excluirse del modelo mensual. Conservarla duplicaría los conteos. Para una vista por hora usaría [otra tabla de hechos](../resultados/horas.csv), relacionada por dimensiones comunes y sin unir sus filas directamente a las de mes.

## Importar la salida local

En Power BI Desktop crear una consulta en blanco llamada `CalidadMes`. En el editor avanzado pegar este código M, ajustando la ubicación local del CSV. El parámetro de versión se conserva como texto. La consulta importa solo claves y conteos enteros para evitar que se promedien los porcentajes de origen.

```powerquery
let
    Ruta = "C:\SIATA\resultados\indicadores.csv",
    Fuente = Csv.Document(File.Contents(Ruta), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Tabla = Table.PromoteHeaders(Fuente, [PromoteAllScalars=true]),
    Claves = {"version", "estacion", "variable", "periodo"},
    Conteos = {"esperados", "presentes", "sin_par", "n", "ambos_sin",
               "d_proveedor", "d_propia", "ambos_dudan", "tiempo_real", "base_i3"},
    Columnas = Table.SelectColumns(Tabla, Claves & Conteos),
    Tipos = Table.TransformColumnTypes(Columnas,
        List.Transform(Claves, each {_, type text}) &
        List.Transform(Conteos, each {_, Int64.Type}), "en-US"),
    Meses = Table.SelectRows(Tipos, each [periodo] <> "Periodo"),
    Unicos = if Table.RowCount(Meses) = Table.RowCount(Table.Distinct(Meses, Claves))
             then Meses else error "Clave mensual duplicada"
in
    Unicos
```

Para producción sustituiría el paso de archivo local por el [conector Parquet de Power Query](https://learn.microsoft.com/es-es/power-query/connectors/parquet) sobre la versión de producto de Azure Data Lake Storage Gen2. Mantendría el contrato de columnas, el control de claves y los permisos de solo lectura. El prototipo genera CSV. La escritura en Parquet y la actualización en el servicio son propuestas.

## Medidas del modelo

Crear por separado estas medidas en `CalidadMes`. Formatear las tres últimas como porcentaje con dos decimales. Configurar una matriz con estación y variable en filas, mes en columnas y una sola versión seleccionada. Los totales que mezclan series o versiones quedan vacíos.

```dax
Serie única =
    HASONEVALUE(CalidadMes[version])
    && HASONEVALUE(CalidadMes[estacion])
    && HASONEVALUE(CalidadMes[variable])
```

```dax
I1a Cobertura =
IF([Serie única], DIVIDE(SUM(CalidadMes[presentes]), SUM(CalidadMes[esperados])))
```

```dax
I2 Sin objeción conjunta =
IF([Serie única], DIVIDE(SUM(CalidadMes[ambos_sin]), SUM(CalidadMes[n])))
```

```dax
I3 Oportunidad declarada =
IF([Serie única], DIVIDE(SUM(CalidadMes[tiempo_real]), SUM(CalidadMes[base_i3])))
```

Cuando el divisor es cero, [DIVIDE](https://learn.microsoft.com/es-es/dax/divide-function-dax) devuelve un valor en blanco. [HASONEVALUE](https://learn.microsoft.com/es-es/dax/hasonevalue-function-dax) limita la medida a una serie. I1a solo mide cobertura. El semáforo de I1 necesita además el hueco y la cobertura en la ventana de amenaza. I3 se basa en los códigos de origen y no mide segundos de latencia.

## Prueba de aceptación

Con el perfil 0.3 y los cinco meses de la estación 803, nivel, el resultado de I2 debe ser **190 712 / 217 318 = 87,76 %**. El promedio simple de las tasas mensuales daría 87,84 %. Los meses tienen bases distintas. Comprobar también el denominador, porque duplicar numerador y denominador conserva el porcentaje.

Desde la raíz, `python -m src.consumo_bi` comprueba las 60 filas mensuales frente a los 12 totales y recalcula las tres razones. [Código](../src/consumo_bi.py) · [Resultado](../resultados/control_bi.json) · [Pruebas](../tests/test_consumo_bi.py). La conciliación se ejecutó en Python. La consulta M y las medidas DAX quedan pendientes de ejecución en Power BI Desktop.
