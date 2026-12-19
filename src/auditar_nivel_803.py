"""Auditoría exploratoria de la extracción SIATA 803. Solo biblioteca estándar.

Desde la raíz del proyecto, ejecutar python -m src.auditar_nivel_803
o python -m src.auditar_nivel_803 RUTA_AL_CSV. La salida JSON solo contiene agregados.
Fuente: Prueba técnica SIATA v1.1, sección 3.2 y guía P-GAA-SIATA-110,
tablas 1 y 2. El umbral de 20 cm es una hipótesis de trabajo.
"""
import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import struct

ARCHIVO = Path("data/raw/Estacion_nivel_803_2025-12-01_2026-04-30.csv")
MINUTO = timedelta(minutes=1)
UMBRAL_CM = Decimal("20")
CASO_CM = Decimal("-2.5")


def contexto_negativo(observaciones):
    """Análisis retrospectivo. El minuto posterior nunca se usa como predictor."""
    total = completos = rodeados = rachas = 0
    inicio = fin = None
    n = n_q1 = 0
    contiene_caso = False
    primera = None
    previo = None
    for t, v, q in observaciones:
        continuo = previo is not None and t - previo[0] == MINUTO
        if continuo and previo[1] == CASO_CM and previo[2] == 1 and previo[3] is not None:
            completos += 1
            rodeados += previo[3] < 0 and v < 0
        if v >= 0 or not continuo:
            if contiene_caso and primera is None:
                primera = dict(inicio=str(inicio), fin=str(fin), lecturas=n, calidad_1=n_q1)
            n = n_q1 = 0
            contiene_caso = False
        if v < 0:
            if n == 0:
                inicio = t
            fin = t
            n += 1
            n_q1 += q == 1
            if v == CASO_CM and q == 1:
                total += 1
                rachas += not contiene_caso
                contiene_caso = True
        previo = (t, v, q, previo[1] if continuo else None)
    if contiene_caso and primera is None:
        primera = dict(inicio=str(inicio), fin=str(fin), lecturas=n, calidad_1=n_q1)
    return dict(nivel_cm=str(CASO_CM), calidad=1, coincidencias=total,
                con_ambos_vecinos_a_un_minuto=completos, ambos_vecinos_negativos=rodeados,
                rachas_negativas_con_coincidencias=rachas, primera_racha=primera)


def resumir(filas):
    negativos, cruces = Counter(), Counter()
    intervalos = []
    anterior = None
    n = n_min = n_float32 = cambios = 0
    error_max = Decimal("0")
    for fila in filas:
        t = datetime.fromisoformat(fila["fecha_hora"])
        v = Decimal(fila["nivel"])
        q = int(fila["calidad"])
        if fila["codigo"] != "803" or not v.is_finite() or v == -999:
            raise ValueError(f"Observación no comparable en la fila {n + 2}")
        n += 1
        if v < 0:
            negativos[q] += 1
        # Compatibilidad de la representación numérica, sin inferir el tipo de origen.
        x = float(v)
        n_float32 += struct.unpack("!f", struct.pack("!f", x))[0] == x
        decima = v.quantize(Decimal("0.1"))
        error_max = max(error_max, abs(v - decima))
        if anterior is not None:
            t0, v0, q0, decima0 = anterior
            dt = t - t0
            if dt <= timedelta(0) or dt % MINUTO:
                raise ValueError(f"Revisar orden o cadencia en la fila {n + 1}")
            supera = abs(v - v0) > UMBRAL_CM
            if dt == MINUTO:
                n_min += 1
                cambios += supera != (abs(decima - decima0) > UMBRAL_CM)
                if supera:
                    cruces[q0, q] += 1
            elif supera:
                intervalos.append(dt // MINUTO)
        anterior = t, v, q, decima
    saltos = sum(cruces.values())
    return {
        "filas": n, "negativos": sum(negativos.values()),
        "negativos_por_calidad": dict(negativos),
        "pares_adyacentes": max(0, n - 1), "pares_de_un_minuto": n_min,
        "umbral_estricto_cm_absolutos": int(UMBRAL_CM),
        "diferencias_sobre_umbral_entre_filas": saltos + len(intervalos),
        "intervalos_excluidos_min": intervalos,
        "saltos_de_un_minuto": saltos,
        "saltos_por_calidad_inicial_y_final": {
            f"{a}->{b}": total for (a, b), total in sorted(cruces.items())
        },
        "saltos_con_calidad_final_1": sum(c for (_, b), c in cruces.items() if b == 1),
        "saltos_con_ambas_calidades_1": cruces[1, 1],
        "valores_compatibles_con_float32": n_float32,
        "maxima_diferencia_al_redondear_cm": str(error_max),
        "saltos_que_cambian_al_redondear_a_decimas": cambios,
    }


def auditar(ruta):
    huella = sha256(ruta.read_bytes()).hexdigest()
    if not huella.startswith("2599ff306a22"):
        raise ValueError("El prefijo SHA-256 difiere del publicado para la estación 803.")
    with ruta.open(encoding="utf-8-sig", newline="") as entrada:
        lector = csv.DictReader(entrada)
        if lector.fieldnames != ["codigo", "fecha_hora", "nivel", "calidad"]:
            raise ValueError("Cabecera inesperada")
        resultado = resumir(lector)
        entrada.seek(0)
        resultado["contexto_retrospectivo"] = contexto_negativo(
            (datetime.fromisoformat(f["fecha_hora"]), Decimal(f["nivel"]), int(f["calidad"]))
            for f in csv.DictReader(entrada)
        )
    if resultado["filas"] != 217318 or sha256(ruta.read_bytes()).hexdigest() != huella:
        raise ValueError("Revisar integridad del archivo")
    return {"sha256": huella, **resultado}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path, nargs="?", default=ARCHIVO)
    print(json.dumps(auditar(parser.parse_args().archivo), indent=2))
