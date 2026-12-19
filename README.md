# SIATA · Calidad de cuatro estaciones

**Alejandro Moncayo Riascos** · 1 de diciembre de 2025 a 30 de abril de 2026

**[Explorar el tablero](tablero/salud.html)** · [Cuaderno de trabajo](revision.ipynb) · [Análisis de la Parte 2](docs/analisis.md) · [Manifiesto de IA](MANIFIESTO_IA.md)

Para interactuar, descarga el archivo `salud.html` y ábrelo en Chrome o Edge. La captura de esta página es estática. El tablero funciona sin conexión, sin instalar Python y sin los CSV originales.

## Resumen ejecutivo

1. **Revisar el nivel de la 803 antes de descartar extremos.** Las reglas señalan 1 965 minutos y coinciden con SIATA en 1 593. Otros 24 641 están objetados solo por SIATA. Recomiendo contrastar con la mira, bitácoras y reglas vigentes. [Evidencia](docs/contraste_803.md)
2. **Investigar interrupciones por duración.** La radiación de la 6004 presenta un hueco de 1 752 minutos consecutivos. La 35 tiene todas las filas, pero siete lecturas de lluvia son centinelas. Revisaría primero el incidente prolongado y conservaría los faltantes sin rellenar con cero. [Episodios](resultados/huecos.csv)
3. **Evaluar los pronósticos en las horas de interés.** En abril el pronóstico constante de cero lluvia tiene el menor error absoluto medio entre las alternativas ensayadas, pero omite las 64 horas con lluvia. No lo usaría para emitir avisos. [Comparación](resultados/modelos.csv)

![Captura del explorador de las cuatro estaciones con el nivel de la 803](tablero/vista_803.png)

## Recorrido de la prueba

| Parte 1 | Aplicación en la Parte 2 |
| --- | --- |
| [1.1–1.2 · Calidad y capas](parte1/01_calidad.md) | A · [Perfil de las cuatro estaciones](resultados/perfil.csv) |
| [1.3–1.4 · Cobertura](parte1/02_indicadores.md) e [indicadores de validez y oportunidad](parte1/I2_I3.md) | B y F · [Series, pronósticos y tablero](docs/analisis.md) |
| [1.5–1.6 · Normas y controles](parte1/03_estandares.md) | C y D · [Anomalías](docs/contraste_803.md) y [relaciones](resultados/rezagos.csv) |
| [1.7–1.8 · Arquitectura y Git](parte1/04_arquitectura.md) | E · [Producción](docs/produccion.md) y pruebas automáticas |
| [1.9 · Auditoría](parte1/05_auditoria.md) y [1.10–1.12 · Alertas y referentes](parte1/06_alertas.md) | F · [Boceto](tablero/boceto.md), límites y trazabilidad |

## Cómo ejecutarlo

Para abrir el tablero desde la raíz, ejecutar `python reproducir.py --abrir`. Para estudiar el análisis, abrir `revision.ipynb` con Jupyter o VS Code. El ejemplo de la sección C permite cambiar una sola regla.

Para regenerar todo, usar Python 3.12, instalar `python -m pip install -r requirements.txt` y guardar sin modificar los cuatro originales en `data/raw/`. Mantener el nombre entregado por el evaluador.

- `Estacion_meteorologica_367_2025-12-01_2026-04-30.csv`
- `Estacion_nivel_803_2025-12-01_2026-04-30.csv`
- `Estacion_piranometro_6004_2025-12-01_2026-04-30.csv`
- `Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv`

```bash
python reproducir.py
```

El comando ejecuta las pruebas, calcula las tablas, prepara la carpeta local `PowerBI/` y actualiza el HTML. Para ejecutar solo pruebas usa `python -m unittest`. El [modelo de consumo opcional](docs/consumo_power_bi.md) usa agregados. Los CSV originales, el listado de contraste particular y las conexiones empresariales quedan fuera del repositorio.

**Alcance.** Es un prototipo retrospectivo con reglas provisionales. La causa física de cada señal requiere corroboración. La clasificación es orientativa. Power BI Desktop, la nube y la operación en vivo quedan fuera de la ejecución probada.
