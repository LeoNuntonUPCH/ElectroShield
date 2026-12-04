import csv
from datetime import date, timedelta
import io
from pathlib import Path
import sys
import unittest

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api import create_app


class Ventana(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(create_app())
        cls.start = date(2018, 1, 1)
        cls.days = [(cls.start + timedelta(days=i)).isoformat() for i in range(1034)]
        cls.meta = dict(inicio=cls.days[0], fin=cls.days[-1], corte=cls.days[-1],
                        unidad="kWh/día", zona="UTC", fuente_datos="fixture", k="2")

    def post(self, dates, readings, legacy=False, **overrides):
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["CONS_NO", *(d.replace("-", "/") for d in dates)])
        writer.writerow(["001", *readings])
        return self.client.post("/priorizaciones" if legacy else "/experimental/v1/priorizaciones",
                                data={"k": "2"} if legacy else self.meta | overrides,
                                files={"archivo": ("lote.csv", buffer.getvalue())})

    def test_paridad(self):
        values = [None if i % 8 == 2 else (i*7) % 17 for i in range(1034)]
        old = self.client.get("/modelo/calendario").json()["fechas"]
        base = self.post(old, values, legacy=True).json()["resultados"][0]
        result = self.post(self.days[::-1], values[::-1]).json()
        new = result["resultados"][0]
        self.assertEqual((new["curva"], new["puntuacion"]), (base["curva"], base["puntuacion"]))
        self.assertEqual(result["fechas"], self.days)
        self.assertEqual(self.post(self.days, values, legacy=True).status_code, 422)

    def test_sgcc_guardado(self):
        folder = ROOT / "evidencias/integracion_y_pruebas/evidencias"
        response = self.client.post("/priorizaciones", data={"k":"2"},
                                    files={"archivo":("fixture.csv",(folder / "success.csv").read_bytes())})
        with (folder / "download_priorizacion_api.csv").open() as f:
            expected = [(r["CONS_NO"], float(r["puntuacion"])) for r in csv.DictReader(f)]
        self.assertEqual([(r["suministro_id"],r["puntuacion"]) for r in response.json()["resultados"]],expected)

    def test_calidad(self):
        values = [1]*1034
        values[1:104] = [None]*103
        self.assertEqual(self.post(self.days,values).json()["resultados"][0]["dias_validos_por_mitad"], [414,517])
        values[104] = None
        self.assertEqual(self.post(self.days,values).json()["excluidos"][0]["codigo"], "COBERTURA_INSUFICIENTE")
        values[-1] = None
        self.assertEqual(self.post(self.days,values).json()["excluidos"][0]["codigo"], "ALCANCE_NO_VERIFICADO")

    def test_rechazos(self):
        values = [1]*1034
        for options in ({"unidad":"kW"}, {"zona":"desconocida"}, {"fin":self.days[6]}, {"corte":self.days[0]}):
            self.assertEqual(self.post(self.days,values,**options).status_code,422)
        self.assertEqual(self.post(self.days[:-1]+self.days[:1],values).status_code,422)
        self.assertEqual(self.post(self.days,[-1]+values[1:]).status_code,422)
