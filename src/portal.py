"""1.9. Auditoría opcional de los artículos de datos con corte fijo.

Las descargas públicas se comprueban en memoria. Nunca se reemplaza la prueba.
"""
import argparse
import json
from urllib.parse import urlencode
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


def metadatos(carpeta=None):
    """Recuperar únicamente las versiones del inventario. No publicar contactos."""
    inventario = pd.read_csv("docs/cortes_portal.csv", dtype={"version": str})
    for codigo, filas in inventario.groupby("estacion"):
        doi, version = filas.iloc[0][["doi", "version"]]
        if carpeta:
            respuesta = json.loads((carpeta/f"{codigo}.json").read_text(encoding="utf8"))
        else:
            url = ("https://datos.siata.gov.co/api/datasets/:persistentId/versions/"
                   + version + "?" + urlencode({"persistentId": doi}))
            with urlopen(url, timeout=40) as datos:
                respuesta = json.load(datos)
        bloque = respuesta["data"]
        v = bloque.get("latestVersion", bloque)
        identificador = f"{v['versionNumber']}.{v['versionMinorNumber']}"
        if identificador != version or v["datasetPersistentId"] != doi or v["versionState"] != "RELEASED":
            raise ValueError(f"Corte inesperado para {codigo}")
        campos = {c["typeName"] for c in v["metadataBlocks"]["citation"]["fields"]}
        archivos = {f["dataFile"]["id"]: f["dataFile"] for f in v["files"]}
        tabla = [archivos[k] for k in filas.id_archivo]
        fila = dict(estacion=codigo, doi=doi, version=version, archivos=len(tabla),
                    tab_original_csv=sum(f["contentType"] == "text/tab-separated-values"
                                         and f.get("originalFileFormat") == "text/csv" for f in tabla),
                    periodo_en_citation="timePeriodCovered" in campos,
                    enlace_uso_draft="version=DRAFT" in v.get("termsOfUse", ""))
        if codigo == 6004:
            ficha = archivos[521]
            if carpeta:
                pdf = (carpeta / "registro.pdf").read_bytes()
            else:
                with urlopen("https://datos.siata.gov.co/api/access/datafile/521", timeout=60) as datos:
                    pdf = datos.read()
            if len(pdf) != ficha["filesize"]:
                raise ValueError("Tamaño distinto en la ficha 521")
            fila.update(tipo_521=ficha["contentType"], firma_pdf=pdf.startswith(b"%PDF-"),
                        sha256_521=sha256(pdf).hexdigest())
        yield fila


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--carpeta", type=Path, help="Directorio de las copias públicas")
    cli.add_argument("--metadatos", action="store_true", help="Auditar el catálogo sin usar la prueba")
    args = cli.parse_args()
    if args.metadatos:
        datos = pd.DataFrame(metadatos(args.carpeta))
        print(datos.drop(columns=["sha256_521"]).to_string(index=False))
        datos.to_csv("docs/auditoria_portal.csv", index=False, lineterminator="\n")
    else:
        df = pd.DataFrame(cotejar(args.carpeta))
        print(df.groupby("estacion")[["filas","diferencias"]].sum())
        df.to_csv("resultados/portal.csv",index=False,float_format="%.3f", lineterminator="\n")
