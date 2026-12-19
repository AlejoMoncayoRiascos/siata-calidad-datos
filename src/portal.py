"""1.9. Auditoría opcional de los artículos de datos con corte fijo.

Las descargas públicas se comprueban en memoria. Nunca se reemplaza la prueba.
"""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import pandas as pd
from .reglas import HUELLAS


def cotejar(carpeta=None):
    cortes = pd.read_csv('docs/cortes_portal.csv')
    for estacion, grupo in cortes.groupby('estacion'):
        bruto = next(Path('data/raw').glob(f'*_{estacion}_*.csv')).read_bytes()
        if sha256(bruto).hexdigest() != HUELLAS[estacion]:
            raise ValueError(f'Original distinto para {estacion}')
        base = pd.read_csv(BytesIO(bruto),parse_dates=['fecha_hora'],index_col='fecha_hora')
        for fila in grupo.itertuples():
            k = fila.id_archivo
            if carpeta:
                raw = (carpeta / f'{k}.csv').read_bytes()
            else:
                url = f'https://datos.siata.gov.co/api/access/datafile/{k}?format=original'
                with urlopen(url,timeout=40) as respuesta:
                    raw = respuesta.read()
            if sha256(raw).hexdigest() != fila.sha256_descarga:
                raise ValueError(f'El archivo público {k} difiere del corte documentado')
            portal = pd.read_csv(BytesIO(raw),parse_dates=['fecha_hora'],index_col='fecha_hora')
            prueba = base.loc[fila.mes]
            pd.testing.assert_index_equal(prueba.index,portal.index)
            if not prueba.index.is_unique or not portal.codigo.eq(estacion).all():
                raise ValueError(f'Revisar las claves del archivo {k}')
            columnas = prueba.columns.drop(['codigo','calidad'])
            np.testing.assert_allclose(prueba[columnas],portal[columnas],rtol=0,atol=1e-10)
            cambio = prueba.calidad.ne(portal.calidad)
            pares = prueba.calidad[cambio].astype(str)+'→'+portal.calidad[cambio].astype(str)
            yield dict(estacion=estacion,mes=fila.mes,id_archivo=k,filas=len(prueba),
                       diferencias=int(cambio.sum()),codigos=' | '.join(sorted(pares.unique())),
                       mm_en_discrepancia=prueba.loc[cambio,'p' if estacion==367 else 'p2'].sum()
                       if estacion in (367,35) else np.nan)


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--carpeta',type=Path,help='Copia de los originales públicos con nombre ID.csv')
    df = pd.DataFrame(cotejar(cli.parse_args().carpeta))
    print(df.groupby('estacion')[['filas','diferencias']].sum())
    df.to_csv('resultados/portal.csv',index=False,float_format='%.3f', lineterminator="\n")
