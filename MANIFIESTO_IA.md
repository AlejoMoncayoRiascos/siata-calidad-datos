# Manifiesto de uso de inteligencia artificial

**Alejandro Moncayo Riascos · Prueba SIATA · 18 de diciembre de 2026**

## Qué delegué y por qué

Pedí apoyo para interpretar el enunciado, contrastar mis hipótesis con literatura y convertirlas en código reproducible. Me interesaba poder explicar qué decisión cambia cuando una medición queda en revisión. También pedí simplificar la entrega para que se pudiera recorrer desde el repositorio.

- **ChatGPT con Codex** revisó mis ejemplos y archivos, buscó fuentes, propuso buena parte de la implementación, escribió y ejecutó código, preparó las tablas, el cuaderno, la documentación y el tablero. También asistió con Git. La redacción de este manifiesto recibió el mismo apoyo.
- **Claude y Gemini.** Según mis notas de trabajo, empleé Claude para explorar las series, las guías y los códigos de calidad, y Gemini para revisar el resumen, el plan de pruebas y la declaración de IA. No tengo una atribución comprobable de cada sugerencia individual. Los cálculos que presento tienen como referencia los programas del repositorio.
- También aporté una revisión externa con posibles objeciones de un evaluador. Sus puntajes son estimaciones. Pedí contrastar las observaciones con el enunciado y las mediciones.

## Qué aporté y qué cambió durante el trabajo

| Mi planteamiento | Contraste y decisión |
| --- | --- |
| Un dato puede llegar tarde para la alerta y conservar valor científico. Distinguí el CSV recibido del nivel calculado por SIATA. | Separé la conservación del original, la revisión con banderas y la decisión por audiencia. El contraste con el portal quedó separado del flujo que procesa la prueba. |
| A partir de mi experiencia en laboratorio pedí buscar criterios metrológicos y reglas de aceptación. | La IA revisó guías y propuso controles. Conservé la distinción entre marcar una observación y declarar una falla de instrumento. Los cortes locales requieren calibración. |
| Ante un nivel negativo propuse revisar valores vecinos, otras estaciones, socavación y errores del sensor. | Descarté equiparar −2 cm con la incertidumbre del instrumento. Lo uso para priorizar. Los 144 negativos de marzo bajo ese corte con código 1 preceden al día 14. La cronología contradice una explicación que los situaba después de una supuesta intervención. |
| Separé filas presentes de valores útiles y propuse usar la duración del hueco y la lluvia previa. | El asistente probó pérdidas artificiales sobre horas observadas. La débil relación de lluvia y nivel impide fijar un tiempo de respuesta de cuenca con estos datos. |
| Propuse tratar a SIATA y a las reglas como dos evaluadores imperfectos. Aporté el cruce, el script de objeciones y el listado de contraste. | La tabla sumaba 217 318 minutos. La magnitud sola daba 564 objeciones. El asistente reconstruyó las tres reglas para explicar las 1 965 y contrastó el listado privado. El acuerdo no demuestra exactitud física. |
| Quise conectar los lotes y los eventos con mi experiencia en Power BI. | Codex propuso continuidad local con histórico en Azure y tablas de consumo. El HTML es la entrega funcional. No se desplegó Azure ni se probó un archivo PBIX. |

## Qué comprobé personalmente

Abrí el HTML, probé la interacción, observé que GitHub mostraba el código al entrar al archivo y activé GitHub Pages. Pedí validar el enlace público. Las ejecuciones de Python, comparaciones de huellas y salidas, pruebas automatizadas y comprobaciones del navegador descritas en esta entrega corresponden al asistente. No he realizado una reproducción independiente del flujo completo.

## Qué significa el historial

Los cambios preparados con Codex agrupan trabajo de conversaciones y archivos previos. La hora y la cuenta de un commit identifican su incorporación a GitHub. Por sí solas no acreditan revisión manual ni horas de trabajo personal. Mantengo la responsabilidad por las decisiones que presente y por explicar sus límites en la sustentación.

## Revisión de los resultados y literatura

Pedí revisar B5 y B6 con artículos y trasladar los cambios a las demás tareas. Codex ajustó una autorregresión y árboles, separó ocurrencia y cantidad de lluvia, agregó pruebas de estacionariedad y comparó cobertura, ancho y penalización por fallos. Los artículos orientan el método. La ventana, los parámetros y las recomendaciones son propuestas para estos datos. El diseño se amplió después de conocer resultados iniciales de abril, lo que limita la independencia de la evaluación.

Se descartó interpretar la media de diciembre como evidencia de un descenso sostenido. Las medias de la revisión externa se reproducen si se permiten horas parciales entre las lecturas con códigos 1 y 2. También se corrigió el alcance de los 46 minutos de ceros de viento con 1567. Corresponden al periodo completo. El 5 de marzo hubo 27. La clasificación horaria propone hipótesis de revisión, sin afirmar una falla confirmada.

## Publicación y revisión del tablero

Al comprobar que el repositorio mostraba el HTML como código, activé Pages. El asistente enlazó la versión interactiva desde el README, incorporó los tipos de evento, las bandas por condición y las capturas. La versión se probó con Chromium en dos anchos de pantalla. La dirección del viento usa una escala de 0° a 360° y la lluvia se representa con barras. La radiación conserva UTC porque los otros relojes necesitan confirmación.
