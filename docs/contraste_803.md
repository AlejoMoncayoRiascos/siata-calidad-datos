# Nivel 803 · Concordancia y contraste de anomalías

**Resultado.** En 217 318 minutos con nivel, el 87,76 % queda sin objeción de ambos criterios con tres motivos de revisión (v0.3). El componente de SIATA es 87,93 %. La diferencia es de 0,171 puntos porcentuales. El acuerdo total, que incluye la objeción conjunta, es 88,49 %.

## Reconciliación de la matriz

A cuenta minutos sin objeciones, B objeciones solo locales, C objeciones solo de SIATA y D objeciones conjuntas. I2 = 100 × A/(A+B+C+D). El código 2 se considera confiable aunque sea diferido.

| Origen | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tabla aportada | 190 712 | 372 | 24 641 | 1 593 | 87,757 | 0,09780 |
| CSV · tres controles | 190 712 | 372 | 24 641 | 1 593 | 87,757 | 0,09780 |
| Solo nivel < −2 cm | 190 785 | 299 | 25 969 | 265 | 87,791 | 0,01477 |
| 2025-12 | 35 332 | 34 | 9 070 | 175 | 79,200 | 0,02812 |
| 2026-01 | 41 400 | 32 | 3 166 | 27 | 92,773 | 0,01405 |
| 2026-02 | 36 501 | 5 | 3 809 | 0 | 90,540 | -0,00025 |
| 2026-03 | 37 541 | 183 | 5 550 | 1 303 | 84,216 | 0,27266 |
| 2026-04 | 39 938 | 118 | 3 046 | 88 | 92,470 | 0,04414 |

Las cuatro celdas aportadas y las reconstruidas coinciden. La fila de magnitud es un contraste aislado. Las filas mensuales usan las tres reglas. Las etiquetas de SIATA no intervienen en la construcción de los motivos.

| Motivo | Minutos | SIATA sin objeción | SIATA objeta |
| --- | ---: | ---: | ---: |
| RANGO | 1 212 | 0 | 1 212 |
| NEGATIVO | 564 | 299 | 265 |
| ESCALON_SECO | 189 | 73 | 116 |

La mayoría de las objeciones conjuntas procede del control de rango. Todos los minutos de ese grupo traen código 151. No se ha establecido que SIATA aplicara el mismo criterio. El código 151 expresa una duda genérica.

**Soporte.** La matriz principal mide ausencia de objeción registrada. En 611 minutos falta contexto para la prueba de escalón. Si además se exige ese contexto cuando el motivo es aplicable, la base queda en 216 707 minutos e I2 en 87,740 %. En ningún caso certifico la validez física de esos datos.

**Control de cronología.** Hubo 144 casos B por nivel negativo del 1 al 13 de marzo, 0 del 14 al 17 y 0 del 18 al 31. No hay evidencia documental aquí de una intervención durante esos días. Los casos de marzo por magnitud negativa son anteriores a la ventana propuesta. Para investigar una modificación del cero se necesita la bitácora de ajustes y una referencia independiente.

## Sensibilidad del corte

Solo varía el control de negativos. Se mantienen rango y escalón en seco. El corte de 0 cm reconstruye la propuesta anterior.

| Nivel menor que | A | B | C | D | I2 (%) | κ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 cm | 183 686 | 7 398 | 20 551 | 5 683 | 84,524 | 0,22701 |
| -1 cm | 189 508 | 1 576 | 23 612 | 2 622 | 87,203 | 0,14380 |
| -2 cm | 190 712 | 372 | 24 641 | 1 593 | 87,757 | 0,09780 |
| -3 cm | 190 963 | 121 | 24 857 | 1 377 | 87,873 | 0,08741 |
| -4 cm | 191 011 | 73 | 24 881 | 1 353 | 87,895 | 0,08646 |
| -5 cm | 191 011 | 73 | 24 893 | 1 341 | 87,895 | 0,08572 |

Entre −1 y −5 cm el cambio absoluto de I2 es de 0,692 puntos. En cambio B pasa de 1 576 a 73. Usar solo I2 ocultaría esta diferencia de carga. El corte de −2 cm es exploratorio. El percentil de los negativos describe este periodo y requiere validación independiente.

## Tarea C · Dos métodos y una etiqueta débil

- **C1.** Aplico el [perfil de tres reglas](../parte1/02_indicadores.md) sobre nivel y lluvia sin imputación. La diferencia a diez minutos en seco se distingue del diagnóstico auxiliar a un minuto. La persistencia y las pruebas de coherencia de las otras redes se documentan en [1.6](../parte1/03_estandares.md).
- **C2.** Calculo el valor absoluto del puntaje Z modificado usando la mediana y la desviación absoluta mediana (MAD) de los 60 minutos estrictamente anteriores. Si 0,67448975 × abs(nivel − mediana) / MAD supera 3,5 marco el minuto. El [NIST, apartado 1.3.5.17](https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) documenta el criterio exploratorio. La ventana móvil es una adaptación local. Faltantes, historia insuficiente o MAD nula dejan 1 595 minutos con nivel sin puntuación.
- **C3.** Restrinjo los tres cruces a los mismos minutos con contexto local suficiente, etiqueta interpretable y MAD calculable. El primer método predice y el segundo sirve de comparación. Un positivo es una solicitud de revisión. La precisión divide las objeciones conjuntas entre las del primero. La exhaustividad divide las conjuntas entre las del segundo.

| Comparación | Minutos comunes | Ambos objetan | Precisión relativa | Exhaustividad relativa |
| --- | ---: | ---: | ---: | ---: |
| Regla frente a SIATA | 215 527 | 1 588 | 81,02 % | 6,13 % |
| MAD frente a SIATA | 215 527 | 7 017 | 48,15 % | 27,07 % |
| MAD frente a regla | 215 527 | 535 | 3,67 % | 27,30 % |

El detector estadístico encuentra más objeciones de la fuente y genera más consultas. Puede señalar el ascenso de una creciente real. El control determinista detecta extremos prefijados y puede pasar por alto oscilaciones moderadas. No seleccionaría el método con mayor κ sin arbitraje.

**Casos para arbitraje.** En 7 466 minutos solo MAD objeta, en 282 solo la regla determinista y en 17 760 solo SIATA. Contrastar episodios completos con lluvia, nivel de referencia y bitácoras. El archivo JSON incluye los ocho patrones en el orden SIATA, regla y MAD, con 1 para objeción.

[Definiciones y literatura](../parte1/02_indicadores.md) · [Código](../src/indicadores.py) · [Cálculos](../resultados/contraste_803.json) · [Tabla mensual](../resultados/indicadores.csv)

Documento generado mediante `python -m src.informe` desde la raíz.
