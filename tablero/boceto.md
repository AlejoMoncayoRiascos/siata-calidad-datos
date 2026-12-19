# F1 · Boceto del tablero para el turno de calidad

**Audiencia.** Quien recibe el turno debe decidir qué estación y qué variable revisar, localizar la hora y distinguir una interrupción, una objeción y una entrega tardía. El equipo de análisis necesita comprobar si una relación persiste al controlar el reloj.

![Boceto de seis bloques. Selección, salud y umbrales, serie y pronóstico, revisión priorizada, relaciones y ayuda](boceto.png)

## Qué debería resolver cada bloque

1. **Selección.** ¿De qué estación, variable y mes estoy hablando?
2. **Salud.** ¿Cuánto llegó, qué proporción supera los controles y cuánto llegó en tiempo real según el proveedor? Mostrar el límite junto al valor. Una mala hora debe ser visible incluso si el mes parece completo.
3. **Serie.** ¿Cuándo faltaron observaciones y dónde dejó de cubrir la banda? Conservar unidades, reloj y escala. Las fechas filtran esta serie y las horas para revisar.
4. **Revisión.** ¿Qué reviso primero y por qué? Mostrar severidad, regla, evidencia e hipótesis. Reservar una categoría para lo que todavía no se puede atribuir.
5. **Relaciones.** ¿Cuánto comparten dos variables por la hora del día? ¿Qué ocurre si desplazo una serie respecto a otra? Las comparaciones tienen su propia cobertura de cinco meses.
6. **Ayuda.** ¿Qué significan las banderas y cuáles son los límites del análisis?

En móvil se apilan los bloques. El texto y las formas deben seguir comunicando los estados sin depender del color.

## Evolución del boceto

El [esquema inicial](https://github.com/AlejoMoncayoRiascos/siata-calidad-datos/blob/37e2a4b7b30b6217203f2f9efa63fea98818bdff/tablero/boceto.md) organizaba la vista de salud en una tabla de franjas. El prototipo incorporó la serie y el desempeño de las bandas en lugar de una curva mensual de κ. La imagen de arriba es el diseño de la revisión del 19 de diciembre, preparado antes de implementar la priorización, los cortes visibles y la matriz de correlaciones. El tablero mantiene el eje lineal de la serie, identifica la escala y separa las tres prioridades de revisión. En la matriz se puede seleccionar cualquier par de variables y alternar entre las dos transformaciones. Las capturas del [resumen ejecutivo](../README.md) muestran la aplicación funcionando.

[Explorar el tablero](https://alejomoncayoriascos.github.io/siata-calidad-datos/tablero/salud.html)
