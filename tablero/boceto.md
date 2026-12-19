# F1 · Boceto de la vista de salud

**Audiencia.** Responsable de calidad de red que organiza el turno de revisión. Debe identificar qué variable revisar, distinguir ausencia de objeción y retraso, y consultar la evidencia detrás del color.

| Franja | Izquierda | Derecha |
| --- | --- | --- |
| Cabecera | Salud de la red y alcance | Mes o periodo completo |
| Selección | Estación y variable | Horas disponibles y minutos comparables |
| Indicadores | I1, I2 e I3 con estado en texto y valor | Denominadores y detalle de horas críticas |
| Investigación | Cruce de las dos decisiones por minuto | Evolución mensual de I2 y κ |
| Pie | Método, umbrales, límites y relojes | Fuente y versión |

En móvil se apilan los paneles en ese orden. Las barras parten de cero y el texto permite interpretar estados sin depender del color. Para una siguiente versión se reservan vistas separadas de serie y pronóstico, eventos filtrables y relaciones. El prototipo actual cubre salud y concordancia.

## Ampliación antes de construir las otras vistas

- F3. Cuatro botones de estación, selector de variable y fechas. Serie horaria con marcas de calidad y pronóstico retrospectivo para abril.
- F4. Debajo de la serie, revisar horas por motivo y gravedad. Una hora puede contener varias señales.
- F5. En una vista independiente, comparar lluvia y nivel por desfase antes y después de quitar el ciclo diario.
- F6 y F7. Ayuda sobre unidades y límites junto a los controles. Un HTML autónomo y una descarga de datos horarios.
