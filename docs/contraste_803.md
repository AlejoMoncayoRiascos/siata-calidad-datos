# Nivel 803 · Concordancia y contraste de anomalías

**Resultado.** En 217 318 minutos con nivel, el 87,79 % queda sin objeción de ambos criterios cuando la regla local marca únicamente nivel < −2 cm. El componente de SIATA es 87,93 %. La diferencia es de 0,138 puntos porcentuales. El acuerdo total, que incluye la objeción conjunta, es 87,91 %.

## Reconciliación de la matriz

A cuenta minutos sin objeciones, B objeciones solo locales, C objeciones solo de SIATA y D objeciones conjuntas. I2 = 100 × A/(A+B+C+D). El código 2 se considera confiable aunque sea diferido.

| Origen | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tabla aportada | 190 712 | 372 | 24 641 | 1 593 | 87,757 | 0,09780 |
| CSV · umbral −2 cm | 190 785 | 299 | 25 969 | 265 | 87,791 | 0,01477 |
| 2025-12 | 35 366 | 0 | 9 121 | 124 | 79,276 | 0,02110 |
| 2026-01 | 41 400 | 32 | 3 166 | 27 | 92,773 | 0,01405 |
| 2026-02 | 36 501 | 5 | 3 809 | 0 | 90,540 | -0,00025 |
| 2026-03 | 37 580 | 144 | 6 827 | 26 | 84,304 | -0,00004 |
| 2026-04 | 39 938 | 118 | 3 046 | 88 | 92,470 | 0,04414 |

Las celdas aportadas suman 217 318. La tabla recibida identifica 1 965 objeciones propias frente a 564 por magnitud, una diferencia neta de 1 401. La tabla aportada se registra como entrada declarada en APORTADA. Se reproduce su aritmética. Sin sus reglas completas y máscaras por minuto no se puede establecer qué observaciones cambiaron. Las filas mensuales corresponden al umbral aislado.

**Control de cronología.** Hubo 144 casos B del 1 al 13 de marzo, 0 del 14 al 17 y 0 del 18 al 31. No hay evidencia documental aquí de una intervención durante esos días. Los casos de marzo son anteriores a la ventana propuesta. Para investigar una modificación del cero se necesita la bitácora de ajustes y una referencia independiente.

## Sensibilidad del corte

| Nivel menor que | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 cm | 183 759 | 7 325 | 21 879 | 4 355 | 84,558 | 0,16784 |
| -1 cm | 189 581 | 1 503 | 24 940 | 1 294 | 87,237 | 0,06745 |
| -2 cm | 190 785 | 299 | 25 969 | 265 | 87,791 | 0,01477 |
| -3 cm | 191 036 | 48 | 26 185 | 49 | 87,906 | 0,00283 |
| -4 cm | 191 084 | 0 | 26 209 | 25 | 87,928 | 0,00167 |
| -5 cm | 191 084 | 0 | 26 221 | 13 | 87,928 | 0,00087 |

Entre −1 y −5 cm el cambio absoluto de I2 es de 0,692 puntos. En cambio B pasa de 1 503 a 0. Usar solo I2 ocultaría esta diferencia de carga. El corte de −2 cm es exploratorio. El percentil de los negativos describe este periodo y requiere validación independiente.

## Tarea C · Dos métodos y una etiqueta débil

- **C1.** Para esta comparación añado a la regla de magnitud una diferencia absoluta mayor de 20 cm entre minutos consecutivos. No interpolo huecos. La persistencia y las pruebas de coherencia de las otras redes se documentan en [1.6](../parte1/03_estandares.md).
- **C2.** Calculo el valor absoluto del puntaje Z modificado usando la mediana y la desviación absoluta mediana (MAD) de los 60 minutos estrictamente anteriores. Si 0,67448975 × abs(nivel − mediana) / MAD supera 3,5 marco el minuto. El [NIST, apartado 1.3.5.17](https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) documenta el criterio exploratorio. La ventana móvil es una adaptación local. Faltantes, historia insuficiente o MAD nula dejan 1 595 minutos con nivel sin puntuación.
- **C3.** Restrinjo los tres cruces a los mismos minutos evaluables. El primer método predice y el segundo sirve de comparación. Un positivo es una solicitud de revisión. La precisión divide las objeciones conjuntas entre las del primero. La exhaustividad divide las conjuntas entre las del segundo.

| Comparación | Minutos comunes | Ambos objetan | Precisión relativa | Exhaustividad relativa |
| --- | ---: | ---: | ---: | ---: |
| Regla frente a SIATA | 215 723 | 308 | 50,16 % | 1,19 % |
| MAD frente a SIATA | 215 723 | 7 019 | 48,14 % | 27,08 % |
| MAD frente a regla | 215 723 | 175 | 1,20 % | 28,50 % |

El detector estadístico encuentra más objeciones de la fuente y genera más consultas. Puede señalar el ascenso de una creciente real. El control determinista detecta extremos prefijados y puede pasar por alto oscilaciones moderadas. No seleccionaría el método con mayor κ sin arbitraje.

**Casos para arbitraje.** En 7 539 minutos solo MAD objeta, en 283 solo la regla determinista y en 18 747 solo SIATA. Contrastar episodios completos con lluvia, nivel de referencia y bitácoras. El archivo JSON incluye los ocho patrones en el orden SIATA, regla y MAD, con 1 para objeción.

[Definiciones y literatura](../parte1/I2_I3.md) · [Código](../src/indicadores.py) · [Cálculos](../resultados/contraste_803.json) · [Tabla mensual](../resultados/indicadores.csv)

Documento generado mediante `python -m src.informe` desde la raíz.
