"""Usar desde la raíz. Los errores detienen el proceso antes del informe."""
import subprocess
import sys
from pathlib import Path

if __name__=='__main__':
    raiz=Path(__file__).resolve().parent
    for paso in ['-m unittest','completitud.py','piloto_i1.py','auditar_nivel_803.py',
                 'reglas.py','negativos_803.py','-m src.indicadores','-m src.particiones',
                 '-m src.consumo_bi','-m src.informe','-m src.tablero']:
        print(paso,flush=True)
        subprocess.run([sys.executable,*paso.split()],cwd=raiz,check=True)
    print('Abrir tablero/salud.html')
