import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from src.portal import metadatos


class Catalogo(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.base = Path(carpeta.name)
        self.muestra = pd.DataFrame([dict(estacion=6004, doi="doi:ejemplo",
                                          version="4.0", id_archivo=12)])
        self.version = dict(datasetPersistentId="doi:ejemplo", versionState="RELEASED",
                            versionNumber=4, versionMinorNumber=0,
                            termsOfUse="https://ejemplo.invalid/?version=DRAFT",
                            metadataBlocks={"citation": {"fields": []}},
                            files=[{"dataFile": {"id": 521, "filesize": 5, "contentType": "text/csv"}},
                                   {"dataFile": {"id": 12, "contentType": "text/tab-separated-values",
                                                 "originalFileFormat": "text/csv"}}])
        (self.base / "registro.pdf").write_bytes(b"%PDF-")

    def extraer(self, bloque):
        (self.base / "6004.json").write_text(json.dumps({"data": bloque}), encoding="utf8")
        with patch("src.portal.pd.read_csv", return_value=self.muestra):
            return list(metadatos(self.base))[0]

    def test_mismos_campos_en_version_y_en_ficha(self):
        r = self.extraer(self.version)
        self.assertEqual(r, self.extraer({"latestVersion": self.version}))
        self.assertTrue(r["firma_pdf"] and r["enlace_uso_draft"])
        self.assertFalse(r["periodo_en_citation"])
        self.assertEqual(r["tab_original_csv"], 1)
        self.assertEqual(r["tipo_521"], "text/csv")

    def test_rechaza_cambios_de_version(self):
        self.version["versionMinorNumber"] = 1
        with self.assertRaises(ValueError):
            self.extraer(self.version)
