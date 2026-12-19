"""Indicador de completitud por variable. Python 3.10+, biblioteca estándar."""
import csv
import json
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path

INICIO = datetime(2025, 12, 1)
FIN = datetime(2026, 5, 1)
HORA = datetime(2026, 1, 8, 11)
# Guía 107 p. 5 y guía 111 p. 4. Cada red tiene su propio centinela.
FUENTES = {
    "35": ("pluviometrica", "423eddaa1be6", 217440, ("p1", "p2"), -999),
    "6004": ("piranometro", "f5ca2bdc6485", 214824, ("radiacion",), -9999),
}


def numero(valor):
    try:
        x = Decimal(str(valor))
    except InvalidOperation:
        return None
    return x if x.is_finite() else None


def medir(filas, codigo, inicio, fin, minutos, centinela):
    """Una variable por llamada. Inicio alineado con la programación, fin exclusivo.

    Las filas tienen codigo, fecha_hora, valor y calidad. El código de calidad
    describe otra dimensión y no filtra presencia. Solo se usan originales.
    """
    if not isinstance(minutos, int) or minutos <= 0 or fin < inicio:
        raise ValueError("Frecuencia o período incorrectos")
    paso = timedelta(minutes=minutos)
    esperados = (fin - inicio) // paso
    if (fin - inicio) % paso:
        raise ValueError("Usar ventanas completas alineadas con la frecuencia")
    con_fila, con_valor = set(), set()
    n = fuera = centinelas = ceros = 0
    for fila in filas:
        if str(fila["codigo"]) != str(codigo):
            continue
        t = datetime.fromisoformat(fila["fecha_hora"])
        if not inicio <= t < fin:
            continue
        n += 1
        fuera += bool((t - inicio) % paso)
        k = (t - inicio) // paso
        con_fila.add(k)
        v = numero(fila["valor"])
        if v is None:
            continue
        if v == centinela:
            centinelas += 1
            continue
        ceros += v == 0
        con_valor.add(k)
    return dict(esperados=esperados, filas=n, intervalos_con_fila=len(con_fila),
                filas_extra=n-len(con_fila), marcas_fuera_de_inicio=fuera,
                filas_centinela=centinelas, filas_cero=ceros,
                intervalos_sin_fila=esperados-len(con_fila),
                intervalos_con_fila_sin_valor=len(con_fila)-len(con_valor),
                intervalos_con_valor=len(con_valor),
                porcentaje=100*len(con_valor)/esperados if esperados else None)


def leer(ruta, variable):
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            yield dict(codigo=r["codigo"], fecha_hora=r["fecha_hora"],
                       valor=r[variable], calidad=r["calidad"])


def lluvia(ruta, variable):
    # La extracción de 35 tiene una fila por minuto. Se comprueba antes de sumar.
    bruta = observada = Decimal(0)
    for f in leer(ruta, variable):
        x = numero(f["valor"])
        if x is None:
            raise ValueError("Revisar valor de lluvia no numérico")
        bruta += x
        if x != -999:
            observada += x
    return dict(suma_incluyendo_centinelas=str(bruta), suma_sin_centinelas=str(observada))


def auditar(datos):
    salida = {}
    for codigo, (red, prefijo, n, variables, centinela) in FUENTES.items():
        ruta = datos / f"Estacion_{red}_{codigo}_2025-12-01_2026-04-30.csv"
        huella = sha256(ruta.read_bytes()).hexdigest()
        if not huella.startswith(prefijo):
            raise ValueError(f"Huella incorrecta para {codigo}")
        resultado = salida[codigo] = {"sha256": huella}
        for v in variables:
            m = medir(leer(ruta, v), codigo, INICIO, FIN, 1, centinela)
            if m["filas"] != n:
                raise ValueError("Revisar número de filas, estación o fechas")
            resultado[v] = m
            if codigo == "35":
                if m["filas_extra"] or m["marcas_fuera_de_inicio"]:
                    raise ValueError("Resolver marcas antes de acumular lluvia")
                m.update(lluvia(ruta, v))
                resultado[v+"_2026-01-08_11"] = medir(
                    leer(ruta, v), codigo, HORA, HORA+timedelta(hours=1), 1, centinela)
        if sha256(ruta.read_bytes()).hexdigest() != huella:
            raise ValueError("El archivo de origen cambió durante la ejecución")
    return salida


if __name__ == "__main__":
    salida = auditar(Path("data/raw"))
    destino = Path("resultados/completitud.json")
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(salida, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(destino)
