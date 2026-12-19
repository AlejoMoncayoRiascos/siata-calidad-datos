# SIATA · Calidad de cuatro estaciones

**Alejandro Moncayo Riascos** · 1 de diciembre de 2025 a 30 de abril de 2026

**[Explorar el tablero](https://alejomoncayoriascos.github.io/siata-calidad-datos/tablero/salud.html)** · [Cuaderno de trabajo](revision.ipynb) · [Análisis de la Parte 2](docs/analisis.md) · [Manifiesto de IA](MANIFIESTO_IA.md)

Abre **Explorar el tablero** para cambiar de estación y consultar los eventos. Para usarlo sin conexión, descarga el [HTML autónomo](tablero/salud.html) y ábrelo en Chrome o Edge.

## Resumen ejecutivo

**Prioridad del turno.** Antes de respaldar una alerta, comprobar cuánto llovió y si el nivel de la quebrada tiene una referencia confiable. El tablero ayuda a decidir qué revisar primero.

1. **Comprobar los dos medidores de lluvia.** En los mismos minutos, la estación 367 registró 268,60 mm y la 35 registró 846,84 mm. El catálogo las ubica en el mismo lugar. Antes de usar una en reemplazo de la otra, instrumentación debe comprobar el montaje, el reloj y la conversión a milímetros. [Comparación](resultados/lluvia_comun.csv)
2. **Verificar el nivel en campo.** En diciembre, el promedio de los niveles horarios de la 803 baja de 20,18 a 2,66 cm al retirar lecturas que SIATA cuestiona y exigir horas completas. Esa diferencia impide concluir que la quebrada haya bajado. Hidrología debe revisar el punto de referencia y las visitas de mantenimiento. [Cálculo](resultados/nivel_mensual.csv)
3. **Evitar que el pronóstico decida una alerta de lluvia.** En abril, el intervalo previsto incluyó 658 de 720 mediciones horarias. Cuando llovió, solo incluyó 2 de 64. Operación debe contrastar los medidores con las demás observaciones disponibles y evaluar por separado si lloverá y cuánto. [Resultados](docs/analisis.md)

[![Nivel de la 803, disponibilidad e intervalo de una hora en abril](tablero/vista_803.png)](https://alejomoncayoriascos.github.io/siata-calidad-datos/tablero/salud.html)

*El 14 de abril, la 803 perdió 10 minutos seguidos en la hora de las 12. El 99,977 % de cobertura mensual oculta esa interrupción. [Detalle horario](resultados/horas.csv)*

![Cobertura en horas secas, lluviosas y tras una hora con lluvia](tablero/vista_lluvia.png)

## Recorrido de la prueba

[Distribuciones](docs/figuras/distribuciones.png) · [Huecos](docs/figuras/ausencias.png) · [Ciclos](docs/figuras/ciclos.png) · [STL](docs/figuras/stl.png) · [ACF y PACF](docs/figuras/acf_pacf.png) · [Correlaciones](docs/figuras/spearman_367.png)

| Parte 1 | Aplicación en la Parte 2 |
| --- | --- |
| [1.1–1.2 · Calidad y capas](parte1/01_calidad.md) | A · [Perfil de las cuatro estaciones](resultados/perfil.csv) |
| [1.3–1.4 · Tres indicadores y cálculo](parte1/02_indicadores.md) | B · [Pronósticos](resultados/modelos.csv) y [calibración](resultados/calibracion.csv) |
| [1.5 · Normas](parte1/03_estandares.md) y [1.6 · Tabla de controles](parte1/03_estandares.md#16-cadena-de-control-en-seis-etapas) | C y D · [Anomalías](docs/contraste_803.md) y [contrastes](resultados/contrastes.json) |
| [1.7–1.8 · Arquitectura y Git](parte1/04_arquitectura.md) | E · [Producción](docs/produccion.md) y pruebas automáticas |
| [1.9 · Auditoría](parte1/05_auditoria.md) y [1.10–1.12 · Alertas y referentes](parte1/06_alertas.md) | F · [Boceto](tablero/boceto.md), límites y trazabilidad |

## Cómo ejecutarlo

**Versión de entrega** · `v1.0.1` incorpora aclaraciones de documentación y conserva el código y los resultados de `v1.0.0`. El [perfil de concordancia](src/concordancia.py) mantiene su propia versión `0.3`. Para volver a esta entrega en un clon limpio, usa `git switch --detach v1.0.1`.

Para abrir el tablero desde la raíz, ejecutar `python reproducir.py --abrir`. Para estudiar el análisis, abrir `revision.ipynb` con Jupyter o VS Code. El ejemplo de C permite cambiar el corte de nivel sin alterar los resultados publicados.

Para volver a ejecutar el cuaderno con las tablas publicadas, instala las dependencias y usa `jupyter nbconvert --to notebook --execute --inplace revision.ipynb`. El interruptor `REGENERAR` empieza apagado. Así se pueden consultar las salidas y reproducir el recorrido sin tener acceso a los CSV privados.

Para regenerar todo, usar Python 3.12 o 3.13, instalar `python -m pip install -r requirements.txt` y guardar sin modificar los cuatro originales en `data/raw/`. Mantener el nombre entregado por el evaluador.

- `Estacion_meteorologica_367_2025-12-01_2026-04-30.csv`
- `Estacion_nivel_803_2025-12-01_2026-04-30.csv`
- `Estacion_piranometro_6004_2025-12-01_2026-04-30.csv`
- `Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv`

```bash
python reproducir.py
```

El comando ejecuta las pruebas, calcula las tablas de los cuatro CSV, crea las [seis figuras](docs/figuras/), prepara la carpeta local `PowerBI/` y actualiza el HTML. Para reconstruir solo las figuras basta con `python -m src.figuras` y las tablas públicas. La [auditoría externa 1.9](parte1/05_auditoria.md) se reproduce aparte con `python -m src.portal` y acceso al portal. Las capturas documentan la vista de entrega. Para ejecutar solo pruebas usa `python -m unittest`. El [flujo de GitHub Actions](https://github.com/AlejoMoncayoRiascos/siata-calidad-datos/actions/workflows/tests.yml) ensaya Python 3.12 y 3.13 con las tablas públicas. Las dos comprobaciones de integración requieren `data/raw/`. Solo se omiten si falta esa carpeta. El [modelo de consumo opcional](docs/consumo_power_bi.md) usa agregados. Los CSV originales, el listado de contraste particular y las conexiones empresariales quedan fuera del repositorio.

### Comprobar sin sobrescribir

Con las dependencias instaladas, ejecutar `python reproducir.py --verificar`. También se puede indicar otra carpeta con los cuatro originales, por ejemplo `python reproducir.py --verificar "C:\SIATA\datos"`.

La verificación comprueba las cuatro huellas completas, ejecuta las pruebas en una carpeta temporal con las salidas vacías y compara **25 archivos** con la copia local del repositorio. Son 23 tablas o resúmenes en `resultados/`, el informe de la 803 y el HTML.

Las salidas usan saltos de línea LF. El programa distingue coincidencias exactas, cambios de formato y diferencias de contenido. Solo admite como formato los saltos CRLF frente a LF y la compresión del tablero cuando coinciden la plantilla y los datos descomprimidos. Si detecta un cambio de contenido muestra el primer fragmento distinto por archivo. Una prueba fallida, un dato distinto o un archivo faltante producen un código de error. Para diagnosticarlo, conservar la salida anterior al resumen y el identificador del commit.

Para incluir el archivo 26, `portal.csv`, añadir `--portal data/portal` con las 20 descargas públicas nombradas según el [inventario](docs/cortes_portal.csv). Las figuras se regeneran, pero sus píxeles pueden variar según las fuentes y el sistema. El cotejo incluye los resultados numéricos del diagnóstico. Las imágenes, el cuaderno, los textos escritos a mano y la carpeta local de Power BI quedan fuera de este cotejo. Para identificar la versión comprobada, consultar `git rev-parse HEAD` y `git status --short` en una copia limpia.

**Alcance.** Es un prototipo retrospectivo con reglas provisionales. La causa física de cada señal requiere corroboración. La clasificación es orientativa. Power BI Desktop, la nube y la operación en vivo quedan fuera de la ejecución probada.
