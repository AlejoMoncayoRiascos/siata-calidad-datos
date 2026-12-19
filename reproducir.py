"""Un comando para la prueba. Ejecutar sin argumentos para regenerar."""
from pathlib import Path
import subprocess
import sys
import webbrowser

RAIZ = Path(__file__).resolve().parent
PASOS = [
    "unittest",
    "src.completitud", "src.piloto_i1", "src.auditar_nivel_803",
    "src.reglas", "src.negativos_803", "src.indicadores",
    "src.particiones", "src.consumo_bi", "src.informe",
    "src.contrastes", "src.series", "src.tablero",
]


def ejecutar():
    for modulo in PASOS:
        print("Ejecutando", modulo, flush=True)
        subprocess.run([sys.executable, "-m", modulo], cwd=RAIZ, check=True)
    print("Listo. Abrir tablero/salud.html")


def abrir():
    webbrowser.open((RAIZ / "tablero/salud.html").as_uri())


if __name__ == "__main__":
    if sys.argv[1:] == ["--abrir"]:
        abrir()
    else:
        ejecutar()
