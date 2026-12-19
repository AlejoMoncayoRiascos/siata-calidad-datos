"""Control opcional. El archivo de contraste no es necesario para calcular I2."""
import argparse
from src.reglas import leer, INDICE
from src.nivel import condiciones, validar_listado

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('listado',help='Ruta local al CSV de contraste entregado por el candidato')
    n=leer(803).reindex(INDICE)
    p=leer(35).reindex(INDICE).p1
    f=condiciones(n.nivel,p)
    print('Filas idénticas en las seis columnas:',validar_listado(n,f,cli.parse_args().listado))
