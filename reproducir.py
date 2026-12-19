"""Un comando para la prueba. Ejecutar sin argumentos para regenerar."""
import argparse
import base64
import gzip
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import subprocess
import sys
import webbrowser

RAIZ = Path(__file__).resolve().parent
PASOS = [
    "unittest",
    "src.completitud", "src.piloto_i1", "src.auditar_nivel_803",
    "src.reglas", "src.negativos_803", "src.indicadores",
    "src.particiones", "src.consumo_bi", "src.informe",
    "src.series", "src.contrastes", "src.diagnostico", "src.figuras", "src.tablero",
]


def ejecutar(carpeta=RAIZ):
    for modulo in PASOS:
        print("Ejecutando", modulo, flush=True)
        subprocess.run([sys.executable, "-m", modulo], cwd=carpeta, check=True)
    if carpeta == RAIZ:
        print("Listo. Abrir tablero/salud.html")


def abrir():
    webbrowser.open((RAIZ / "tablero/salud.html").as_uri())


def partes_tablero(texto):
    """Separar la plantilla de los datos para no comparar la compresión de gzip."""
    prefijo, datos = texto.split(b"atob('", 1)
    carga, sufijo = datos.split(b"')", 1)
    return prefijo, gzip.decompress(base64.b64decode(carga, validate=True)), sufijo


def comparar(publicado, nuevo):
    """Informa cambios de formato por separado de una diferencia de contenido."""
    if not publicado.is_file() or not nuevo.is_file():
        return "falta archivo"
    a, b = publicado.read_bytes(), nuevo.read_bytes()
    if a == b:
        return "idéntico"
    a, b = (texto.replace(b"\r\n", b"\n") for texto in (a, b))
    if a == b:
        return "solo fin de línea"
    if publicado.suffix == ".html":
        if partes_tablero(a) == partes_tablero(b):
            return "misma plantilla y datos, distinta compresión o fin de línea"
    return "diferente"


def primer_cambio(publicado, nuevo):
    """Mostrar un fragmento de la primera diferencia en las salidas agregadas."""
    a, b = (p.read_bytes().replace(b"\r\n", b"\n") for p in (publicado, nuevo))
    lugar = ""
    if publicado.suffix == ".html":
        for nombre, x, y in zip(("plantilla", "datos", "plantilla"), partes_tablero(a), partes_tablero(b)):
            if x != y:
                a, b = x, y
                lugar = nombre + ", "
                break
    for n, (x, y) in enumerate(zip_longest(a.splitlines(True), b.splitlines(True)), 1):
        if x == y:
            continue
        x, y = (s.decode("utf8", errors="backslashreplace") if s is not None else "<sin línea>" for s in (x, y))
        i = next((k for k, (u, v) in enumerate(zip_longest(x, y)) if u != v), 0)
        zona = slice(max(0, i - 35), i + 45)
        return f"{lugar}línea {n}, columna {i+1} · publicado {x[zona]!r} · generado {y[zona]!r}"


def cotejar(raiz, carpeta, archivos):
    """El formato y la integridad del contenido se informan por separado."""
    exactos = formato = problemas = 0
    for p in sorted(archivos):
        a, b = raiz / p, carpeta / p
        estado = comparar(a, b)
        if estado == "idéntico":
            exactos += 1
            continue
        if estado == "diferente":
            problemas += 1
            estado += " · " + primer_cambio(a, b)
        elif estado == "falta archivo":
            problemas += 1
            estado += " publicado" if not a.is_file() else " generado"
        else:
            formato += 1
        print(p.as_posix(), estado, flush=True)
    print(f"Coincidencia byte a byte · {exactos}/{len(archivos)}", flush=True)
    print(f"Solo formato · {formato} · Diferentes o faltantes · {problemas}", flush=True)
    if problemas:
        raise SystemExit("Hay diferencias de contenido o archivos ausentes. Revisar el detalle anterior.")


def verificar(origen, portal=None):
    """Reconstruye sin llevar a la copia ningún resultado ya calculado."""
    from src.reglas import HUELLAS, REDES
    import pandas as pd

    with TemporaryDirectory(prefix="siata-") as temporal:
        carpeta = Path(temporal)
        for patron in ("src/*.py", "tests/*.py", "reproducir.py", "docs/diccionario.json",
                       "docs/cortes_portal.csv", "tablero/plantilla.html"):
            for archivo in RAIZ.glob(patron):
                destino = carpeta / archivo.relative_to(RAIZ)
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(archivo, destino)

        datos = carpeta / "data/raw"
        datos.mkdir(parents=True)
        for codigo, huella in HUELLAS.items():
            nombre = f"Estacion_{REDES[codigo][0]}_{codigo}_2025-12-01_2026-04-30.csv"
            archivo = origen / nombre
            if not archivo.is_file() or sha256(archivo.read_bytes()).hexdigest() != huella:
                raise SystemExit(f"Revisar nombre o SHA-256 de {nombre}")
            shutil.copyfile(archivo, datos / nombre)
            print(f"SHA-256 correcto · {codigo} · {huella}", flush=True)

        ejecutar(carpeta)
        if portal:
            subprocess.run([sys.executable, "-m", "src.portal", "--carpeta", str(portal.resolve())],
                           cwd=carpeta, check=True)
        else:
            print("Portal externo sin ejecutar. Se excluye portal.csv.")
        for archivo in datos.glob("*.csv"):
            esperada = HUELLAS[int(archivo.stem.split('_')[2])]
            for ruta in (archivo, origen / archivo.name):
                if sha256(ruta.read_bytes()).hexdigest() != esperada:
                    raise SystemExit(f"Entrada modificada · {archivo.name}")

        archivos = {Path("tablero/salud.html"), Path("docs/contraste_803.md")}
        for raiz in (RAIZ, carpeta):
            archivos.update(p.relative_to(raiz) for p in (raiz / "resultados").iterdir()
                            if p.is_file() and (portal or p.name != "portal.csv"))
        cotejar(RAIZ, carpeta, archivos)
        filas = pd.read_csv(carpeta / "resultados/indicadores.csv")
        nivel = filas.loc[(filas.estacion == 803) & (filas.periodo == "Periodo")].iloc[0]
        print(f"Nivel 803 · cinco meses · I2 {nivel.i2:.3f} %")
        print("Verificación técnica completa. Los cuatro originales conservan su SHA-256.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    acciones = cli.add_mutually_exclusive_group()
    acciones.add_argument("--abrir", action="store_true", help="Abrir el tablero publicado en disco")
    acciones.add_argument("--verificar", nargs="?", type=Path, const=RAIZ/"data/raw",
                          metavar="CARPETA", help="Comparar desde cero con los CSV de esta carpeta")
    cli.add_argument("--portal", type=Path, help="Añadir al cotejo los 20 CSV públicos locales")
    args = cli.parse_args()
    if args.portal and not args.verificar:
        cli.error("--portal requiere --verificar")
    if args.abrir:
        abrir()
    elif args.verificar:
        verificar(args.verificar, args.portal)
    else:
        ejecutar()
