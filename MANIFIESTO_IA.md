# Manifiesto de uso de inteligencia artificial

**Alejandro Moncayo Riascos · Prueba SIATA · 19 de diciembre de 2026**

## Qué delegué y por qué

Pedí apoyo para interpretar el enunciado, contrastar mis hipótesis con literatura y convertirlas en código reproducible. Me interesaba poder explicar qué decisión cambia cuando una medición queda en revisión. También pedí simplificar la entrega para que se pudiera recorrer desde el repositorio.

- **ChatGPT con Codex** revisó mis ejemplos y archivos, buscó fuentes, propuso buena parte de la implementación, escribió y ejecutó código, preparó las tablas, el cuaderno, la documentación y el tablero. También asistió con Git. La redacción de este manifiesto recibió el mismo apoyo.
- **Claude** preparó un perfil de los cuatro archivos, revisó el cálculo circular del viento y contrastó las guías y catálogos con los análisis. La distribución diaria de radiación motivó revisar el reloj. La evidencia de UTC es la guía 111. Se corrigieron dos interpretaciones iniciales al consultar las tablas. El código 2 distingue la entrega tardía y el 1567 por sí solo no identifica una tormenta.
- **Gemini** cuestionó el plan de pruebas, la calibración del pronóstico y el boceto. De esa revisión quedaron las pruebas de regresión y el diseño previo del tablero. Se descartaron una calibración fija para varios meses y la interpretación de todo nivel negativo como válido.
- **ChatGPT con Codex** también contrastó los 20 archivos mensuales y propuso la auditoría. Se retiró la atribución de las diferencias de etiqueta a una intervención manual porque dos cortes no prueban la causa.
- El 19 de diciembre pedí a **Claude** que evaluara el repositorio contra la rúbrica. Según su revisión, ejecutó `reproducir.py --verificar` en un entorno aislado y recalculó cifras clave. Sus observaciones orientaron las mejoras del cuaderno, los gráficos y las pruebas automáticas. Sus puntajes son estimaciones.

## Qué aporté y qué cambió durante el trabajo

| Mi planteamiento | Contraste y decisión |
| --- | --- |
| Un dato puede llegar tarde para la alerta y conservar valor científico. Distinguí el CSV recibido del nivel calculado por SIATA. | Separé la conservación del original, la revisión con banderas y la decisión por audiencia. El contraste con el portal quedó separado del flujo que procesa la prueba. |
| A partir de mi experiencia en laboratorio pedí buscar criterios metrológicos y reglas de aceptación. | La IA revisó guías y propuso controles. Conservé la distinción entre marcar una observación y declarar una falla de instrumento. Los cortes locales requieren calibración. |
| Ante un nivel negativo propuse revisar valores vecinos, otras estaciones, socavación y errores del sensor. | Descarté equiparar −2 cm con la incertidumbre del instrumento. Lo uso para priorizar. Los 144 negativos de marzo bajo ese corte con código 1 preceden al día 14. La cronología contradice una explicación que los situaba después de una supuesta intervención. |
| Separé filas presentes de valores útiles y propuse usar la duración del hueco y la lluvia previa. | El asistente probó pérdidas artificiales sobre horas observadas. La débil relación de lluvia y nivel impide fijar un tiempo de respuesta de cuenca con estos datos. |
| Propuse tratar a SIATA y a las reglas como dos evaluadores imperfectos. Aporté el cruce, el script de objeciones y el listado de contraste. | La tabla sumaba 217 318 minutos. La magnitud sola daba 564 objeciones. El asistente reconstruyó las tres reglas para explicar las 1 965 y contrastó el listado privado. El acuerdo no demuestra exactitud física. |
| Quise conectar los lotes y los eventos con mi experiencia en Power BI. | Codex propuso continuidad local con histórico en Azure y tablas de consumo. El HTML es la entrega funcional. No se desplegó Azure ni se probó un archivo PBIX. |

## Una decisión sobre lluvia que cambió al contrastar los datos

Propuse descartar el pronóstico de cero y su banda como disparadores de una alerta en la 35, contrastar varias fuentes y separar ocurrencia e intensidad. Al principio interpreté las 62 horas fuera de la banda como falsos negativos y el 54,7 % como una mejora. Codex cruzó la lluvia de cada hora con la anterior en el [cuaderno](revision.ipynb). De las 35 horas cubiertas tras lluvia, 33 ya eran secas. El [análisis](docs/analisis.md) distingue cobertura de detección y propone corroborar en paralelo, sin exigir que todos los sensores coincidan. La calibración por condición previa queda como hipótesis para otro periodo.

## Qué comprobé personalmente

Abrí el HTML, probé la interacción, observé que GitHub mostraba el código al entrar al archivo y activé GitHub Pages. Pedí validar el enlace público. La revisión externa de la versión 97448b9 describió un clon limpio y 61 pruebas.

El 19 de diciembre ejecuté desde VS Code en Windows la verificación de la versión 2e5949b con Python 3.13.5 y una ayuda preparada por Codex. Las cuatro huellas SHA-256 coincidieron y pasaron las 65 pruebas. El cotejo terminó con código 1. Consulté el registro y encontré 20 archivos que solo cambiaban en los saltos de línea y cuatro con diferencias de contenido. Eran las tablas de modelos, calibración y series, y el HTML. El clon quedó limpio. El cotejo excluyó el portal.

Ejecuté el diagnóstico sugerido por Codex. Coincidieron las firmas de control de las cuatro series horarias, pero el seno de la hora dio 21 valores distintos en Windows y 22 en Linux. Al redondear las dos coordenadas del reloj a 12 decimales, sus firmas coincidieron. Codex reprodujo la diferencia en los errores de los árboles, corrigió la codificación del reloj, unificó los saltos de línea y añadió dos pruebas.

Actualicé mi copia a [ba5a904](https://github.com/AlejoMoncayoRiascos/siata-calidad-datos/commit/ba5a904e1738ee158dbbf310c05b74ed59fe9287) y volví a ejecutar `reproducir.py --verificar` en la terminal de VS Code con los cuatro originales. En Windows pasaron las 67 pruebas, las cuatro huellas se conservaron y los 24 archivos coincidieron byte a byte. Python terminó con código 0 y Git quedó sin cambios. El I2 de nivel de la 803 fue 87,757 % para los cinco meses. Compartí la salida con Codex, que había obtenido el mismo resultado en Linux. Mi ejecución excluyó `portal.csv`. La comprobación adicional con los cortes archivados del portal la hizo Codex.

## Qué significa el historial

Los cambios preparados con Codex agrupan trabajo de conversaciones y archivos previos. La hora y la cuenta de un commit identifican su incorporación a GitHub. Por sí solas no acreditan revisión manual ni horas de trabajo personal. Mantengo la responsabilidad por las decisiones que presente y por explicar sus límites en la sustentación.

## Revisión de los resultados y literatura

Pedí revisar B5 y B6 con artículos y trasladar los cambios a las demás tareas. Codex ajustó una autorregresión y árboles, separó ocurrencia y cantidad de lluvia, agregó pruebas de estacionariedad y comparó cobertura, ancho y penalización por fallos. Los artículos orientan el método. La ventana, los parámetros y las recomendaciones son propuestas para estos datos. El diseño se amplió después de conocer resultados iniciales de abril, lo que limita la independencia de la evaluación.

Se descartó interpretar la media de diciembre como evidencia de un descenso sostenido. Las medias de la revisión externa se reproducen si se permiten horas parciales entre las lecturas con códigos 1 y 2. También se corrigió el alcance de los 46 minutos de ceros de viento con 1567. Corresponden al periodo completo. El 5 de marzo hubo 27. La clasificación horaria propone hipótesis de revisión, sin afirmar una falla confirmada.

## Publicación y revisión del tablero

Al comprobar que el repositorio mostraba el HTML como código, activé Pages. El asistente enlazó la versión interactiva desde el README, incorporó los tipos de evento, las bandas por condición y las capturas. La versión se probó con Chromium en dos anchos de pantalla. La dirección del viento usa una escala de 0° a 360° y la lluvia se representa con barras. La radiación conserva UTC porque los otros relojes necesitan confirmación.

## Revisión de fuentes y autoría

Solicité revisar la atribución por herramienta y la prueba de reproducibilidad. La revisión externa señaló que faltaba verificar la inactividad de la 6004. Codex consultó la copia de la ficha 521 y comprobó su huella en los metadatos del corte. La fecha corresponde a la actualización de la ficha. Se retiró la interpretación de que fechara una interrupción. La comparación con IDEAM y USGS ahora incluye explícitamente el punto de partida de SIATA.

La revisión también propuso aclarar la peor hora, los rótulos del eje y el pico de viento. Codex programó los tres cambios y un detalle de ausencias por mes y hora. Contrastó el cálculo del pico con el del canal de viento máximo. Para comparar radiación y temperatura ensayó dos interpretaciones del reloj de la 367. La correlación observada no permite decidir cuál es la correcta.

Para facilitar una revisión independiente, pedí una comprobación que pudiera ejecutar desde mi equipo. Codex añadió la opción `--verificar` y la probó con los cuatro originales, con y sin los cortes públicos archivados. También preparó una ayuda para ejecutar el comando en una copia local y guardar el resultado en privado. El registro técnico identifica la versión y la salida del programa. La interpretación y la sustentación me corresponden.

## Revisión solicitada tras el envío del enlace

La última revisión de Claude mencionó 24 de 25 archivos coincidentes sin identificar la diferencia. Codex repitió la verificación de `v1.0.0` con los originales en Linux y obtuvo 25 de 25 tanto en Python 3.12 como en 3.13. La causa de la discrepancia queda abierta. GitHub Actions comprueba las pruebas públicas y el cuaderno. Mi reproducción personal en Windows corresponde a [ba5a904](https://github.com/AlejoMoncayoRiascos/siata-calidad-datos/commit/ba5a904e1738ee158dbbf310c05b74ed59fe9287).

También pedí contrastar las objeciones con la entrega. La tabla de 1.6 ya existía. Codex facilitó su acceso desde el índice y precisó en B6 para qué variables el suavizado se aproxima a la persistencia. Esta revisión documental conserva los modelos y los resultados.

Pedí hacer visibles los resultados del cuaderno y automatizar las pruebas. Codex añadió las dependencias y separó la comprobación con originales de las pruebas con casos pequeños. En el entorno del asistente el núcleo externo de Jupyter no pudo iniciar la comunicación local. Codex ejecutó el cuaderno con IPython en el mismo proceso mediante Ploomber Engine y conservó las salidas. El recorrido ordinario usa Jupyter y los agregados versionados.

También pedí gráficos, un modelo estadístico adicional y evidencia contra el uso de información futura. Codex programó y ejecutó seis figuras, STL, ACF y PACF en tramos continuos, ETS(A,N,N) y las dos matrices de Spearman. Se explica el parentesco de ARX con una autorregresión restringida, se distingue ARX de ETS y se mantienen visibles las limitaciones de abril. El asistente cambió observaciones futuras en copias en memoria y comprobó que las predicciones anteriores permanecían iguales. La nueva selección con febrero conserva los cuatro ganadores. El cuaderno ahora permite comparar perfiles semanales, rezagos y matrices. Esas comprobaciones adicionales corresponden al asistente.

En la Parte 1 pedí un vínculo más directo con ISO/IEC 25012 y DAMA-DMBOK 2, tres fichas comparables y una auditoría por audiencia. Codex consultó las fichas y síntesis públicas de los marcos, mantuvo la diferencia entre actualidad y demora y separó el porcentaje I1 de la prioridad de revisión. Para la auditoría volvió a leer las respuestas del catálogo y los documentos públicos guardados, incorporó dos extractos y comprobó la diferencia entre el tipo declarado y la firma del archivo 521. El nuevo intento de abrir el portal no permitió confirmar su estado en vivo. Se conserva la fecha del recorrido original. También simplificó el resumen ejecutivo y documentó el riesgo de cambios del entorno físico de la estación.

El primer boceto era una tabla de distribución de contenidos. A petición mía, Codex dibujó un boceto visual para la siguiente iteración del tablero. El archivo distingue ese diseño del esquema inicial y de las capturas de la aplicación.

Solicité que el tablero permitiera distinguir la urgencia de las revisiones y comparar correlaciones. Codex conservó las 538 horas señaladas en nivel en abril y añadió tres prioridades provisionales. Los cortes de 5 y 30 minutos organizan la revisión y requieren validación operativa. El asistente contrastó las 43.488 filas con la versión previa. Solo cambiaron la hipótesis, su evidencia y la prioridad. También hizo visibles los umbrales, añadió las dos matrices de la 367 y regularizó las marcas del eje lineal. Comprobó la interacción local en Chromium a 1.140, 375 y 320 píxeles, renovó las capturas y ejecutó las 14 celdas de código con salida. GitHub Actions comprueba el cuaderno con Jupyter en las versiones de Python indicadas en el README.

Para fijar la entrega pedí coherencia entre la propuesta de Git y el repositorio. Codex incorporó una etiqueta de versión condicionada al éxito de las dos pruebas de integración continua, sin reescribir los commits previos. En [64f09ce](https://github.com/AlejoMoncayoRiascos/siata-calidad-datos/commit/64f09cee0a09fe48d062f4b92d711d125a4a8660) el [flujo público](https://github.com/AlejoMoncayoRiascos/siata-calidad-datos/actions/runs/50503631440) ejecutó las pruebas y el cuaderno con Jupyter. En un clon sin los originales se ejecutan 77 pruebas y se omiten las dos que los necesitan. Con los cuatro originales el asistente comprobó las 79 en Linux, la integridad de entrada y la igualdad byte a byte de 25 salidas en Python 3.12 y 26 en Python 3.13 al añadir el cotejo con el portal. Estas ejecuciones automáticas son distintas de mi verificación en Windows.
