import csv
import io
import unittest
from datetime import date, timedelta
from pathlib import Path
from starlette.datastructures import UploadFile
from api import BatchError, create_app


class Externo90(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app = create_app()
        cls.routes = {r.path: r.endpoint for r in app.routes if hasattr(r, 'endpoint')}
        cls.start = date(2012, 11, 1)
        cls.end = cls.start + timedelta(days=89)

    def call(self, path, payload, start=None, end=None, **override):
        start, end = start or self.start, end or self.end
        args = dict(archivo=UploadFile(filename='x.csv', file=io.BytesIO(payload)), k=2,
                    inicio=start, fin=end, corte=end, unidad='kWh/día', zona='UTC', fuente_datos='prueba')
        args.update(override)
        return self.routes[path](**args)

    @staticmethod
    def payload(start, rows):
        out = io.StringIO(newline='')
        writer = csv.writer(out)
        writer.writerow(['CONS_NO'] + [(start + timedelta(days=i)).strftime('%Y/%m/%d') for i in range(90)])
        writer.writerows(rows)
        return out.getvalue().encode()

    def test_shifted_values_preserve_scores_and_real_dates(self):
        rows = [['X'] + [str(i % 7 + 1) for i in range(90)]]
        fixed = date(2015, 10, 3)
        old = self.call('/experimental/v2/90d/priorizaciones', self.payload(fixed, rows), fixed, fixed + timedelta(days=89))
        new = self.call('/experimental/v3/90d-externo/priorizaciones', self.payload(self.start, rows))
        self.assertAlmostEqual(old['resultados'][0]['puntuacion'], new['resultados'][0]['puntuacion'])
        self.assertEqual(new['fechas'][0], '2012-11-01')
        self.assertFalse(new['validacion_externa'])

    def test_real_london_sample_and_insufficient_coverage(self):
        p = Path(__file__).resolve().parents[2] / 'datos_prueba/lcl_90d_exploratorio_v2/diario.csv'
        if not p.exists():
            self.skipTest('La muestra privada de Londres no está disponible')
        result = self.call('/experimental/v3/90d-externo/priorizaciones', p.read_bytes())
        self.assertEqual((result['recibidos'], result['validos']), (2, 2))
        self.assertTrue(any(v is None for row in result['resultados'] for v in row['curva']))
        insufficient = self.payload(self.start, [['X'] + ['1'] * 40 + [''] * 5 + ['1'] * 45])
        excluded = self.call('/experimental/v3/90d-externo/priorizaciones', insufficient)
        self.assertEqual(excluded['excluidos'][0]['codigo'], 'COBERTURA_INSUFICIENTE')

    def test_rejects_incompatible_window(self):
        payload = self.payload(self.start, [['X'] + ['1'] * 90])
        with self.assertRaises(BatchError):
            self.call('/experimental/v3/90d-externo/priorizaciones', payload, end=self.end - timedelta(days=1))


if __name__ == '__main__':
    unittest.main()
