# Estación 803 · ¿Qué significa un nivel negativo?

**Recomendación para la quebrada La Aguadita**  
Conservar la lectura original y su etiqueta. Usar −2 cm como corte provisional para priorizar la revisión. Antes de ajustar el cero o corregir por temperatura, comparar la serie con mediciones independientes vinculadas a la misma referencia vertical.

## Decisión por registro y por episodio

| Condición | Bandera propia propuesta | Tratamiento |
| --- | --- | --- |
| −2 cm ≤ nivel < 0 | `NEG_CERCA_CERO` | Conservar para análisis con nota. Mantener cualquier advertencia del proveedor. |
| Nivel < −2 cm | `REV_NEG_MAGNITUD` | Agrupar minutos consecutivos bajo el corte y abrir una revisión por episodio. |
| Más de 360 minutos consecutivos bajo cero | `REV_NEG_PERSISTENTE` | Escalar en el minuto 361, incluso si el nivel nunca baja de −2 cm. Comprobar montaje y referencia. |
| Mediana bajo cero en dos días secos completos consecutivos | `REV_REFERENCIA` | Revisar bitácora y programar verificación de campo si persiste el desacuerdo. Dos días es una convención del ensayo. |
| Medición ausente o contexto insuficiente | `NO_EVALUABLE` para la prueba afectada | Conservar el hueco, interrumpir la racha y continuar los controles que sí tienen datos. |

Las banderas se acumulan. En el piloto se calculan recuentos y episodios. La decisión de utilizar una lectura para un producto operativo queda sujeta a su protocolo. Para la mediana diaria se exigen 1 440 niveles y 1 440 lecturas de p1 de la 35 con acumulado cero, sin filtro de calidad. El día sigue el reloj de los CSV. Esta definición difiere de las 24 horas móviles del análisis térmico.

## Qué detectaría la regla

Entre diciembre de 2025 y abril de 2026 hubo **11 680 niveles negativos entre 217 318 mediciones**. Las modas, redondeadas solo para mostrarlas, fueron −0,1, −0,2 y −0,3 cm. Sustituir los negativos por cero elevaría la media del nivel de todo el periodo en 0,0394 cm. El efecto en caudal requiere una relación nivel–caudal válida en estiaje.

| Corte | Negativos desde el corte hasta menos de cero | Bajo el corte | Episodios bajo el corte |
| --- | ---: | ---: | ---: |
| −1 cm | 8 883 (76,05 %) | 2 797 | 752 |
| −2 cm | 11 116 (95,17 %) | 564 | 159 |
| −3 cm | 11 583 (99,17 %) | 97 | 29 |

El percentil 5 de los negativos fue −2 cm. La igualdad queda en la primera banda. Entre las 564 lecturas bajo ese corte, **299 tienen código 1**. En la banda cercana al cero solo 7 026 de 11 116 tienen ese código. El control de magnitud y la clasificación original aportan información distinta.

Las 2 900 rachas bajo cero alcanzaron un máximo de 217 minutos. Ninguna superó seis horas. En los 54 días secos completos evaluables, ninguna mediana fue negativa. Ambos criterios de persistencia quedan sin casos positivos para evaluar su utilidad. Los 159 episodios de magnitud son grupos de minutos, no 159 fallas demostradas.

## ¿Cambió la forma de calificar?

| Mes | Negativos | Código 1 | 151 | 1502 | 1504 | Bajo −2 cm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dic 2025 | 2 988 | 0 | 1 | 0 | 2 987 | 124 |
| Ene 2026 | 2 570 | 2 241 | 3 | 326 | 0 | 59 |
| Feb 2026 | 3 159 | 2 930 | 2 | 227 | 0 | 5 |
| Mar 2026 | 745 | 573 | 39 | 133 | 0 | 170 |
| Abr 2026 | 2 218 | 1 581 | 5 | 632 | 0 | 206 |

Incluso al comparar niveles redondeados a −0,1 cm, las 453 lecturas de diciembre tenían 1504. En enero, 379 tenían código 1 y 33 tenían 1502. El patrón de etiquetado cambió para valores similares. También cambió la distribución de las magnitudes. Para atribuirlo a una versión del algoritmo se necesita el historial de reglas, parámetros y reprocesamientos.

La [guía SIATA 110, pp. 3 y 5](https://datos.siata.gov.co/api/access/datafile/75421) describe medición por ondas electromagnéticas o ultrasonido para la red. Define el nivel como distancia de referencia al fondo menos distancia al agua. La tabla 2 asigna la misma descripción a 1502 y 1504. La mención de cambios del lecho en 2504 no demuestra que 1504 signifique lo mismo.

## Ciclo diario y temperatura

En el conjunto completo las proporciones negativas por hora, desde las 00 hasta las 03 inclusive, fueron 10,62 %, 12,15 %, 11,77 % y 11,36 %. Entre las 12 y las 12:59 fueron 0,16 %. Se divide entre minutos observados de cada franja. Este cálculo usa todas las calidades.

Para estudiar la temperatura emparejé nivel 803 y temperatura 367 según el reloj de los CSV. Asumí sincronía al minuto, pendiente de confirmar. Para cada hora exigí 60 pares con código 1 en las dos estaciones y calculé sus medias. Para definir una hora precedida de tiempo seco exigí cero lluvia durante los 1 440 minutos anteriores a su inicio. Se excluyen centinelas y ventanas incompletas. No excluyo lluvia iniciada dentro de la propia hora. Las variantes que usan p1 y p2 requieren ambos canales, sin filtrar el código de lluvia.

| Filtro de lluvia y cobertura | Horas | Días | Diferencia entre máximo y mínimo del perfil horario | Hora de máximo | ρ con centrado diario | ρ de cambios a 24 h (pares) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| p1 y p2, 60 pares | 314 | 78 | 3,86 cm | 14 | 0,592 | −0,101 (42) |
| Solo p1, 60 pares | 348 | 85 | 3,74 cm | 14 | 0,624 | −0,117 (43) |
| p1 con calidad 1, 60 pares | 305 | 77 | 3,86 cm | 14 | 0,623 | −0,092 (39) |
| Solo p1, mínimo 30 pares | 1 254 | 94 | 3,36 cm | 14 | 0,571 | 0,231 (594) |

**Qué representa el 0,59.** Resté a cada media horaria el promedio de las horas disponibles de ese día en su propia serie y calculé Spearman sobre todos los pares centrados, con rangos medios para empates. Con ambos pluviómetros, excluir los días con una sola hora deja ρ = 0,591. Es una reconstrucción compatible con la cifra propuesta. Se desconoce la receta exacta del cálculo inicial.

**Comprobación del ciclo compartido.** Con ambos canales, para 42 pares de horas separadas exactamente por un día, la correlación entre los niveles y las temperaturas de las horas finales fue 0,621. Al correlacionar los cambios de ambas variables frente a la misma hora del día anterior fue −0,101. La asociación depende del tratamiento temporal y de la cobertura. La muestra emparejada es pequeña. No permite afirmar ni descartar un sesgo térmico.

La [revisión de Gribovszki, Szilágyi y Kalicz (2010)](https://www.sciencedirect.com/science/article/abs/pii/S0022169410000685) describe mecanismos hidrológicos que también pueden producir ciclos diarios, entre ellos el consumo de agua por la vegetación y cambios de conductividad del lecho asociados a la temperatura. El horario del máximo por sí solo tampoco permite excluir descargas urbanas.

**Perfil y cambio dentro de un día.** El perfil mezcla días diferentes. Solo tres días del filtro de ambos canales aportaron simultáneamente las 00 y las 14. El cambio medio entre esas dos horas en los tres días fue 2,54 cm. Con p1 y mínimo 30 pares hubo 41 días emparejados y el cambio medio fue 3,05 cm. No se puede atribuir a cada día una subida de 3 cm. El filtro de calidad también selecciona la muestra, en particular excluye todos los negativos de diciembre.

## Lluvia y nivel

| Regla de contexto en la 35 para cada minuto negativo t | Positivo | Cero completo | Incierto |
| --- | ---: | ---: | ---: |
| p1, 180 minutos completos terminados en t | 1 105 | 10 566 | 9 |
| p1, 180 minutos completos anteriores a t | 1 108 | 10 563 | 9 |
| p1 con código 1, ventana anterior completa | 817 | 10 304 | 559 |
| I1, p1 con código 1, basta un positivo previo para acreditar lluvia | 981 | 10 304 | 395 |

Se reproducen **1 107** casos si basta un p1 positivo entre t−179 y t, sin exigir ventana completa ni filtrar la calidad de p1. Para mantener la definición de I1 usaría la última fila. Un registro positivo en una estación cercana no garantiza lluvia efectiva en toda el área aportante, ni especifica la magnitud o el retardo de la respuesta. Para evaluar una aparente contradicción revisaría la lluvia acumulada, cobertura espacial, nivel inicial y respuesta posterior.

## Cómo distinguir las causas

La [OMM 1044, vol. I, §4.2.2, p. I.4-2](https://old.wmo.int/extranet/pages/prog/hwrp/publications/stream_gauging/1044_Vol_I_en.pdf#page=44) recomienda situar un plano de referencia arbitrario por debajo del nivel mínimo esperado y comprobar su estabilidad. El [USGS explica la diferencia entre altura de escala, profundidad y caudal](https://mn.water.usgs.gov/infodata/FAQStreamgaging.htm). Para la 803 primero hay que establecer la relación entre ese plano, el fondo usado en el cálculo y la posición efectiva del sensor.

| Hipótesis compatible | Comprobación que permitiría avanzar | Precaución |
| --- | --- | --- |
| Sesgo térmico o ruido en la cadena de medición | Comparar sensor y mira independiente en el mismo plano y momento, durante varias noches y tardes secas. Evaluar el residual sensor menos mira frente a temperatura del equipo y del aire. | Un ciclo reversible y una deriva sostenida son fenómenos distintos. Revisar también soporte, reloj y compensación. |
| Cero desplazado, montaje o fondo modificado | Nivelación desde referencias estables, bitácora de montaje y nueva sección transversal frente a la inicial. | Un desplazamiento puede ser previo al archivo o gradual. Una diferencia constante también admite sesgo instrumental. |
| Cálculo o etiqueta | Recalcular desde distancia original, referencia vigente, unidades, reloj y versión del algoritmo. Repetir por separado la asignación del código. | Reproducir el CSV con los mismos parámetros demuestra consistencia del cálculo. Una referencia errónea también se reproduce. |
| Agua realmente bajo el plano de referencia | Comprobar con mira nivelada o levantamiento independiente y fotos fechadas. | La foto contextualiza. Para cuantificar centímetros se requiere una referencia trazable. |

**Evidencia prioritaria.** El [informe SIATA de abril de 2025, tabla 10.1](https://siata.gov.co/Informes_Aire/126_InformeOperacion_Abril2025/202504_InformeMensual_CCT016_2024V2.pdf#page=83) registra la instalación de la 803 el 14 de abril y menciona la medición de secciones transversales en esas instalaciones. Solicitaría el levantamiento original, la distancia al fondo configurada y la bitácora de ajustes para contrastarlos con la situación actual.

**Límite metrológico.** El corte estadístico clasifica magnitudes observadas. El [VIM, 2.13](https://jcgm.bipm.org/vim/en/2.13.html), la [incertidumbre, 2.26](https://jcgm.bipm.org/vim/en/2.26.html) y el [error máximo permitido, 4.26](https://jcgm.bipm.org/vim/en/4.26.html) distinguen conceptos diferentes. El error máximo permitido se aplica a un error frente a una referencia conocida. Para interpretar el signo del nivel se requiere la incertidumbre de la diferencia entre las dos distancias, incluida la referencia, su estabilidad y la covarianza cuando corresponda. Si el intervalo del nivel incluye cero, el signo queda sin resolver al nivel de cobertura declarado.

**Reproducción.** Desde la raíz, ejecutar `python -m src.negativos_803` y `python -m unittest` con el entorno del README. El programa genera `resultados/negativos_803.json` y verifica las huellas de los originales que usa. Los cortes se exploraron en la misma muestra en que se describen. Su validación prospectiva requiere datos independientes y eventos contrastados.
