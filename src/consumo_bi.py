"""Control de los conteos que usaría Power BI. Entrada agregada, sin originales."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

CLAVE = ["version", "estacion", "variable"]
CONTEOS = ["esperados", "presentes", "sin_par", "n", "ambos_sin", "d_proveedor",
           "d_propia", "ambos_dudan", "tiempo_real", "base_i3"]
MEDIDAS = {"i1a": ("presentes", "esperados"), "i2": ("ambos_sin", "n"),
           "i3": ("tiempo_real", "base_i3")}


def conciliar(datos):
    if datos.empty or datos[CLAVE + ["periodo"] + CONTEOS].isna().any().any():
        raise ValueError("Faltan claves o conteos")
    if datos.duplicated(CLAVE + ["periodo"]).any():
        raise ValueError("Hay más de una fila por serie, versión y periodo")
    mensual = datos.loc[datos.periodo.ne("Periodo")]
    if not mensual.periodo.str.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])").all():
        raise ValueError("Se esperaba el formato AAAA-MM")
    total = datos.loc[datos.periodo.eq("Periodo")].set_index(CLAVE).sort_index()
    suma = mensual.groupby(CLAVE)[CONTEOS].sum()
    pd.testing.assert_frame_equal(suma, total[CONTEOS], check_exact=True)
    for nombre, (num, den) in MEDIDAS.items():
        medida = 100 * suma[num] / suma[den].replace(0, np.nan)
        np.testing.assert_allclose(medida, total[nombre], rtol=0, atol=1e-8, equal_nan=True)
    return mensual, suma


def ejecutar():
    carpeta = Path("resultados")
    datos = pd.read_csv(carpeta / "indicadores.csv", dtype={k: str for k in CLAVE})
    mensual, suma = conciliar(datos)
    nivel = mensual.loc[mensual.estacion.eq("803") & mensual.variable.eq("nivel")]
    if nivel.version.nunique() != 1:
        raise ValueError("Seleccionar una sola versión del perfil de nivel")
    conteos = suma.loc[(nivel.version.iloc[0], "803", "nivel")]
    salida = {
        "filas_mensuales": len(mensual),
        "series_conciliadas": len(suma),
        "version_nivel": nivel.version.iloc[0],
        "nivel_803_ambos_sin": int(conteos.ambos_sin),
        "nivel_803_n": int(conteos.n),
        "nivel_803_i2_pct": float(100 * conteos.ambos_sin / conteos.n) if conteos.n else None,
        "nivel_803_media_simple_pct_solo_para_contraste": float(nivel.i2.mean()) if nivel.i2.notna().any() else None,
    }
    destino = carpeta / "control_bi.json"
    destino.write_text(json.dumps(salida, indent=2, allow_nan=False) + "\n", encoding="utf8", newline="\n")
    print(destino)


def exportar():
    """Prepara tablas de distinto grano y evita que BI duplique el total."""
    origen = Path("resultados")
    destino = Path("PowerBI")
    destino.mkdir(exist_ok=True)
    mensual, _ = conciliar(pd.read_csv(origen / "indicadores.csv", dtype={k: str for k in CLAVE}))
    mensual[CLAVE + ["periodo"] + CONTEOS].to_csv(destino / "CalidadMes.csv", index=False, lineterminator="\n")
    for fuente, nombre in [("series", "SerieHora"), ("modelos", "Pronosticos"), ("rezagos", "Rezagos")]:
        (destino / (nombre+".csv")).write_bytes((origen / (fuente+".csv")).read_bytes())


if __name__ == "__main__":
    ejecutar()
