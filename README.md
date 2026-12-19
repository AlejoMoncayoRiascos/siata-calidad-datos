# SIATA · Completitud y reglas de control

Avance parcial para revisión. [Marco conceptual 1.1 y 1.2](parte1/01_calidad.md) · [Ficha I1 y cálculo 1.3–1.4](parte1/02_indicadores.md) · [Ensayo y límites](parte1/ensayo_I1.md) · [Estándares y cadena de control 1.5 y 1.6](parte1/03_estandares.md) · [Diagnóstico del nivel 803](parte1/negativos_803.md) · [Manifiesto](MANIFIESTO_IA.md).

## Ejecución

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
python -m src.informe
```

Las pruebas usan casos pequeños independientes de los archivos. Para repetir toda la cadena, colocar los cuatro originales entregados, sin cambiar los nombres, en `data/raw/`. Se excluyen del repositorio mediante `.gitignore`.

- `Estacion_meteorologica_367_2025-12-01_2026-04-30.csv`
- `Estacion_nivel_803_2025-12-01_2026-04-30.csv`
- `Estacion_piranometro_6004_2025-12-01_2026-04-30.csv`
- `Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv`

`completitud.py` reproduce el contraste inicial de las estaciones 35 y 6004 en `resultados/completitud.json`. `piloto_i1.py` calcula los componentes por hora, ensaya pérdidas y rezagos y regenera los cuatro CSV derivados de `resultados/`. `auditar_nivel_803.py` imprime el diagnóstico independiente de la pregunta 1.2. `reglas.py` verifica el SHA-256 completo de las copias, contrasta criterios externos y genera `resultados/reglas.json` con recuentos por control. `negativos_803.py` analiza la sensibilidad de la regla, los códigos, la lluvia previa y el ciclo diario, con salida en `resultados/negativos_803.json`. Los originales se leen sin alteraciones.

Los cortes se usan para evaluar una propuesta de calidad de los datos. Las fichas de [I2 e I3](parte1/I2_I3.md) se conectan con [C3](docs/contraste_803.md). Los umbrales aún requieren calibración operativa.
