# SIATA · Calidad de datos hidrometeorológicos

**Avance para revisión · Alejandro Moncayo Riascos**
Diciembre de 2025 a abril de 2026 · Cuatro estaciones · Perfil de reglas 0.3

## Resumen ejecutivo provisional

**Revisaría primero la trazabilidad del nivel en la estación 803.** De 217 318 minutos con medición, las reglas locales objetan 1 965. SIATA objeta también 1 593 de esos minutos. En la dirección inversa, hay 24 641 minutos cuestionados solo por SIATA. Conviene solicitar las reglas y bitácoras vigentes, contrastar ambos sentidos y preservar el original. Una discrepancia no identifica por sí sola al responsable.

**El 87,76 % de los minutos queda sin objeciones de ambos controles.** Ese porcentaje cambia poco al mover el corte de negativos, pero el trabajo de revisión es sensible al umbral. No usaría el porcentaje aislado para aprobar una regla. Los casos de marzo con código 1 bajo −2 cm anteceden al día 14 y no respaldan una explicación basada en una intervención posterior.

**La completitud del periodo puede ocultar horas difíciles.** El nivel alcanza 99,94 % de cobertura y el semáforo de revisión detecta 11 horas críticas con los cortes del piloto. El equipo de operación debería revisar esos intervalos y validar los umbrales con episodios conocidos antes de adoptar el indicador.

[Informe calculado](docs/contraste_803.md) · [Resultados por red y variable](resultados/indicadores.csv) · [Semáforo por hora](resultados/horas.csv) · [Manifiesto de IA](MANIFIESTO_IA.md)

![Captura del prototipo de salud para la estación 803](tablero/vista_803.png)

## Ruta de lectura y ejecución

| Pregunta | Documento | Implementación y salida |
| --- | --- | --- |
| 1.1 y 1.2 | [Calidad y niveles de procesamiento](parte1/01_calidad.md) | [Auditoría 803](auditar_nivel_803.py) |
| 1.3 y 1.4 | [Completitud](parte1/02_indicadores.md) · [Ensayo](parte1/ensayo_I1.md) | [Cálculo I1](piloto_i1.py) · [Pérdidas simuladas](resultados/errores.csv) |
| 1.3, C y F2 | [Validez y oportunidad](parte1/I2_I3.md) | [Indicadores](src/indicadores.py) · [Control de nivel](src/nivel.py) · [Métricas](src/concordancia.py) |
| 1.5, 1.6 y C1 | [Normas y controles](parte1/03_estandares.md) | [Reglas](reglas.py) · [Resultados](resultados/reglas.json) |
| C y D | [Interpretación del nivel](parte1/negativos_803.md) | [Diagnóstico](negativos_803.py) · [Contraste C3](resultados/contraste_803.json) |
| 1.7 y E4 | [Arquitectura híbrida](parte1/04_arquitectura.md) · [Paso a producción](docs/produccion.md) | [Ensayo de reproceso](resultados/particiones_803.json) · [Consumo opcional en Power BI](docs/consumo_power_bi.md) |
| F1 y F2 | [Boceto](tablero/boceto.md) | [Vista de salud](tablero/salud.html) · [Generador](src/tablero.py) |

**Control del reproceso.** Al cortar en medianoche desaparecían 11 marcas de la 803 sin cambiar I2. El [ensayo por día](src/particiones.py) recupera las 11 al incluir las dos horas anteriores. El [control de consumo](src/consumo_bi.py) concilia los conteos de cada mes antes de calcular porcentajes por serie.

**Abrir el tablero.** Abrir `tablero/salud.html` descargado en un navegador. También se puede ejecutar `python -m http.server 8000 --bind 127.0.0.1 --directory tablero` y visitar [la vista local](http://127.0.0.1:8000/salud.html). Solo se sirve la carpeta del tablero. Los agregados viajan dentro del HTML.

**Reproducir todo el avance.** Desde la raíz, con Python 3.12, instalar las dependencias una vez y colocar los cuatro originales en `data/raw/`. Luego ejecutar lo siguiente.

```bash
python -m pip install -r requirements.txt
python reproducir.py
```

El Markdown de GitHub presenta el informe. Los módulos de Python producen las tablas y actualizan el documento `docs/contraste_803.md`. El [cuaderno opcional](revision.ipynb) permite ejecutar los mismos módulos por etapas desde Jupyter con el entorno del proyecto. La versión en GitHub es una [vista estática](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files).

**Contraste independiente opcional.** Si se dispone del listado del candidato, ejecutar `python verificar_c3.py ruta/al/C3_objetados_803.csv`. Compara por minuto motivo, bandera, dictamen de SIATA, código y nivel. El listado no se distribuye ni interviene en la generación de los indicadores. Los umbrales se comprobaron en este mismo periodo y requieren evaluación posterior.

**Alcance.** Prototipo parcial. La arquitectura es una propuesta sin despliegue en la nube. Faltan las preguntas 1.8 a 1.12, completar la exploración, la modelación y la evaluación de pronósticos, ampliar el análisis de anomalías y relaciones y desarrollar las vistas de series, eventos y correlaciones. El resumen y las fichas están pendientes de revisión del candidato.

## Comandos individuales


Probado con Python 3.12.16. Desde la raíz del paquete, con el entorno virtual activo, ejecutar lo siguiente.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python completitud.py
python piloto_i1.py
python auditar_nivel_803.py
python reglas.py
python negativos_803.py
python -m src.indicadores
python -m src.particiones
python -m src.consumo_bi
python -m src.informe
python -m src.tablero
```

Las pruebas usan casos pequeños independientes de los archivos. Para repetir toda la cadena, colocar los cuatro originales entregados, sin cambiar los nombres, en `data/raw/`. Se excluyen del repositorio mediante `.gitignore`.

- `Estacion_meteorologica_367_2025-12-01_2026-04-30.csv`
- `Estacion_nivel_803_2025-12-01_2026-04-30.csv`
- `Estacion_piranometro_6004_2025-12-01_2026-04-30.csv`
- `Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv`

`completitud.py` reproduce el contraste inicial de las estaciones 35 y 6004 en `resultados/completitud.json`. `piloto_i1.py` calcula los componentes por hora, ensaya pérdidas y rezagos y regenera los cuatro CSV derivados de `resultados/`. `auditar_nivel_803.py` imprime el diagnóstico independiente de la pregunta 1.2. `reglas.py` verifica el SHA-256 completo de las copias, contrasta criterios externos y genera `resultados/reglas.json` con recuentos por control. `negativos_803.py` analiza la sensibilidad de la regla, los códigos, la lluvia previa y el ciclo diario, con salida en `resultados/negativos_803.json`. Los originales se leen sin alteraciones.

Los cortes se usan para evaluar una propuesta de calidad de los datos. Las fichas de [I2 e I3](parte1/I2_I3.md) se conectan con [C3](docs/contraste_803.md). Los umbrales aún requieren calibración operativa.
