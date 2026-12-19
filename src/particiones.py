"""Ensayo de reproceso de nivel 803 por día, según el reloj de los CSV.

Ejecutar desde la raíz con python -m src.particiones. Solo escribe conteos.
"""
import json
from pathlib import Path

import pandas as pd

from src.reglas import INDICE, leer
from .concordancia import VERSION, cruce, etiquetas
from .nivel import MINUTOS, PASO, condiciones

HISTORIA = max(MINUTOS, PASO)


def por_dia(nivel, lluvia, historia=HISTORIA):
    """Lee contexto anterior y solo devuelve filas del día en proceso."""
    idx = nivel.index
    if not isinstance(historia, int) or historia < 0:
        raise ValueError("La historia debe expresarse en minutos enteros no negativos")
    if (idx.empty or not idx.equals(lluvia.index) or
            not idx.to_series().diff().dropna().eq(pd.Timedelta(minutes=1)).all()):
        raise ValueError("Usar la misma malla de minutos, con NaN en los huecos")

    partes = []
    for posiciones in nivel.groupby(idx.normalize()).indices.values():
        primero, fin = int(posiciones[0]), int(posiciones[-1]) + 1
        inicio = max(0, primero - historia)
        control = condiciones(nivel.iloc[inicio:fin], lluvia.iloc[inicio:fin])
        partes.append(control.iloc[primero - inicio:])
    return pd.concat(partes)


def evaluar(nivel, lluvia, calidad):
    """Compara contra una ejecución continua, incluida la falta de contexto."""
    referencia = condiciones(nivel, lluvia)
    aislado = por_dia(nivel, lluvia, 0)
    recuperado = por_dia(nivel, lluvia)
    pd.testing.assert_frame_equal(recuperado, referencia, check_freq=False)
    perdida = referencia.escalon & ~aislado.escalon
    duda, _ = etiquetas(803, "nivel", calidad)
    if not duda.index.equals(nivel.index):
        raise ValueError("La calidad debe corresponder a la malla de nivel")

    def concordancia(control):
        objecion = control[["rango", "escalon", "negativo"]].any(axis=1)
        return cruce(duda.where(nivel.notna()), objecion.where(nivel.notna()))

    return {
        "version_perfil": VERSION,
        "reloj": "marcas originales de nivel 803 y p1 de 35, bajo supuesto de sincronía",
        "minutos_calendario": len(nivel),
        "dias": int(nivel.index.normalize().nunique()),
        "historia_min": HISTORIA,
        "escalones_continuo": int(referencia.escalon.sum()),
        "escalones_dias_aislados": int(aislado.escalon.sum()),
        "escalones_perdidos": int(perdida.sum()),
        "perdidos_sin_objecion_siata": int((perdida & ~duda).sum()),
        "perdidos_con_objecion_siata": int((perdida & duda).sum()),
        "perdidos_sin_etiqueta": int((perdida & duda.isna()).sum()),
        "sin_contexto_continuo": int(referencia.sin_contexto.sum()),
        "sin_contexto_dias_aislados": int(aislado.sin_contexto.sum()),
        "sin_contexto_adicional": int((aislado.sin_contexto & ~referencia.sin_contexto).sum()),
        "escalones_con_historia": int(recuperado.escalon.sum()),
        "filas_distintas_con_historia": int(recuperado.ne(referencia).any(axis=1).sum()),
        "continuo": concordancia(referencia),
        "dias_aislados": concordancia(aislado),
        "con_historia": concordancia(recuperado),
    }


def ejecutar():
    nivel = leer(803).reindex(INDICE)
    lluvia = leer(35).p1.reindex(INDICE)
    datos = evaluar(nivel.nivel, lluvia, nivel.calidad)
    destino = Path("resultados/particiones_803.json")
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n")
    print(destino)


if __name__ == "__main__":
    ejecutar()
