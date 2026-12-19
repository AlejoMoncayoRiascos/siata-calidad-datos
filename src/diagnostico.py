"""Exploración horaria de los agregados públicos. Ningún predictor lee estas salidas."""
from pathlib import Path
import json

import pandas as pd
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf, pacf
from threadpoolctl import threadpool_limits

OBJETIVOS = ("nivel", "p1", "t", "radiacion")
LINEALES = ("t", "h", "pr", "vv", "vv_max", "p")
CARPETA = Path("resultados")


def observaciones():
    datos = pd.read_csv(CARPETA / "series.csv", usecols=["hora", "variable", "valor"],
                        parse_dates=["hora"])
    return datos.pivot(index="hora", columns="variable", values="valor").sort_index().asfreq("h")


def matriz_367(horas):
    """Igual soporte por celda y transformación. Se excluyen grados circulares."""
    x = horas.loc[:, list(LINEALES)].dropna()
    anomalias = x - x.groupby(x.index.hour).transform("mean")
    salida = {"n": len(x), "columnas": list(LINEALES)}
    for clave, valores in [("original", x), ("sin_ciclo", anomalias)]:
        rho = valores.corr(method="spearman")
        salida[clave] = json.loads(rho.to_json(orient="values", double_precision=6))
    return salida


def ciclos(y, variable):
    """Perfil por hora y por día de semana. La semana usa solo días completos."""
    por_hora = y.groupby(y.index.hour)
    dias = y.resample("D")
    if variable == "nivel":
        horario, diario = por_hora.median(), dias.median()
    elif variable == "p1":
        horario, diario = por_hora.mean(), dias.sum(min_count=24)
    else:
        horario, diario = por_hora.mean(), dias.mean()
    diario = diario.where(dias.count().eq(24))
    semana = diario.groupby(diario.index.dayofweek)
    resumen = semana.median() if variable == "nivel" else semana.mean()
    return pd.DataFrame({"valor": horario, "n": por_hora.count()}), pd.DataFrame(
        {"valor": resumen, "n": semana.count()})


def huecos():
    """Asignar cada minuto ausente a su hora real, incluso si la racha cruza el mes."""
    d = pd.read_csv(CARPETA / "horas.csv", parse_dates=["hora_archivo"])
    d["ausentes"] = 60 - d.observados
    return d.groupby(["variable", d.hora_archivo.dt.strftime("%Y-%m"),
                      d.hora_archivo.dt.hour.rename("hora")]).ausentes.sum().unstack()


def tramo_continuo(y):
    regular = y.sort_index().asfreq("h")
    bloques = regular.dropna().groupby(regular.isna().cumsum())
    return max((b for _, b in bloques), key=len)


def diagnosticar(y, variable):
    """STL aditiva en un bloque continuo. ACF y PACF hasta dos días."""
    z = tramo_continuo(y)
    if len(z) < 98:
        raise ValueError("El tramo es demasiado corto para estimar 48 rezagos de PACF")
    with threadpool_limits(limits=1):
        ajuste = STL(z, period=24, seasonal=13, robust=variable != "p1").fit()
        componentes = pd.DataFrame({"serie": z, "tendencia": ajuste.trend,
                                    "diaria": ajuste.seasonal, "resto": ajuste.resid})
        coef = {}
        for nombre in ("serie", "resto"):
            a = componentes[nombre]
            coef["acf_" + nombre] = acf(a, nlags=48, fft=False)[1:]
            coef["pacf_" + nombre] = pacf(a, nlags=48, method="ywm")[1:]
    return componentes, pd.DataFrame(coef, index=range(1, 49))


def resumen(horas):
    d = {"matriz_367": matriz_367(horas), "series": {}}
    for v in OBJETIVOS:
        partes, coef = diagnosticar(horas[v], v)
        dia, semana = ciclos(horas[v], v)
        d["series"][v] = {
            "inicio": str(partes.index[0]), "fin": str(partes.index[-1]), "n": len(partes),
            "robusto": v != "p1",
            "rezagos_h": json.loads(coef.to_json(orient="index", double_precision=6)),
            "horas_0_23": json.loads(dia.to_json(orient="records", double_precision=6)),
            "lunes_a_domingo": json.loads(semana.to_json(orient="records", double_precision=6)),
        }
    return d


def ejecutar():
    datos = resumen(observaciones())
    (CARPETA / "diagnostico.json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf8", newline="\n")


if __name__ == "__main__":
    ejecutar()
