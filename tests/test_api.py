import sys
import unittest
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from api import create_app

H = "CONS_NO,2020/1/3,FLAG,2020/1/1,2020/1/2\n"
ROWS = "B,3,1,4,\nC,,0,,\nA,3,0,4,\n"


class Contract(unittest.TestCase):
    def setUp(self):
        def mock(bundle, frame):
            self.assertEqual(list(frame), ["2020/1/1","2020/1/2","2020/1/3"])
            return frame.iloc[:,0].to_numpy()
        self.client = TestClient(create_app({"dates":["2020/1/3","2020/1/1","2020/1/2"]}, mock, "0"*64, "fixture"))

    def post(self, data, ks=("1",)):
        return self.client.post("/priorizaciones", files=[("archivo", ("x.csv", data))]+[("k",(None,k)) for k in ks])

    def test_public_panel_routes(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertIn('panel_api.js', self.client.get('/').text)
        self.assertEqual(self.client.get('/panel_api.js').status_code, 200)
        self.assertEqual(self.client.get('/data/sgcc_original.csv').status_code, 404)

    def test_ranking(self):
        result = self.post(H+ROWS).json()
        self.assertEqual(result["resultados"], [dict(suministro_id="A",posicion=1,puntuacion=4,curva=[4,None,3])])
        self.assertEqual(result["excluidos"], [dict(suministro_id="C",codigo="SIN_LECTURAS",registro=3)])
        reduced = self.post(H+ROWS, ["5"]).json()
        self.assertEqual(reduced["avisos"],[dict(codigo="CUPO_REDUCIDO",k_solicitado=5,k_aplicado=2)])
        self.assertEqual([r["suministro_id"] for r in reduced["resultados"]],["A","B"])
        fine = self.post(H+"A,0,foo,.74041,\nB,0,bar,.74049,").json()
        self.assertEqual(fine["resultados"][0]["suministro_id"],"B")
        self.assertEqual(fine["resultados"][0]["puntuacion"],.74049)

    def test_empty(self):
        r=self.post(H+"C,,whatever,,").json()
        self.assertEqual((r["validos"],r["k_aplicado"],r["resultados"]),(0,0,[]))
        self.assertEqual(r["avisos"][0]["codigo"],"CUPO_REDUCIDO")

    def test_identity(self):
        keys=["a","Ａ","001","1","A","é","é"]
        r=self.post(H+"\n".join(f" {key} ,1,,0,2" for key in keys),["9"]).json()
        self.assertEqual([i["suministro_id"] for i in r["resultados"]],sorted(keys,key=str.encode))

    def test_bad_k(self):
        for ks in [[],["1","2"],["0"],["-1"],["+1"],["1.5"],["１"],["x"]]:
            r=self.post(H+ROWS,ks)
            self.assertEqual((r.status_code,r.json()["errores"][0]["codigo"]),(422,"CUPO_INVALIDO"))

    def test_bad_inputs(self):
        for text, code in [(b"\xff","CSV_FORMATO"),(H,"CSV_FORMATO"),(H+"x,1","CSV_FORMATO"),
                (H+'"unfinished','CSV_FORMATO'),(H+ROWS.replace('B,',' A ,'),'ID_DUPLICADO'),
                (H+ROWS.replace('B,',','),'ID_VACIO'),(H+ROWS.replace('B,3','B,inf'),'LECTURA_INVALIDA'),
                (H.replace('2020/1/3','FLAG')+ROWS,'ESQUEMA_INVALIDO'),
                (H.replace('FLAG','OTHER')+ROWS,'ESQUEMA_INVALIDO'),
                (H.replace('2020/1/3','2020/01/02')+ROWS,'FECHA_DUPLICADA'),
                (H.replace('2020/1/3','2020/2/30')+ROWS,'FECHA_INVALIDA')]:
            with self.subTest(code=code):
                r=self.post(text)
                self.assertEqual(r.status_code,400 if code=='CSV_FORMATO' else 422)
                e=r.json()['errores'][0]
                self.assertEqual(set(e),{'codigo','registro','columna','mensaje'})
                self.assertEqual(e['codigo'],code)
        r=self.post(H.replace('2020/1/3','2020/1/4')+ROWS)
        self.assertEqual([e['codigo'] for e in r.json()['errores']],['FECHA_AUSENTE','FECHA_EXTRA'])

    def test_real(self):
        self.client=TestClient(create_app())
        meta=self.client.get('/modelo/calendario').json()
        self.assertEqual(meta['modelo_version'],'sha256:c2f816c894f8bd8592876100f094bb01a8e9d6fe2ab901c9dce5f8a5a973fed9')
        dates=meta['fechas']
        self.assertEqual(len(dates),1034)
        self.assertEqual(dates,sorted(set(dates)))
        readings={d:str(i%17) for i,d in enumerate(dates)}
        def query(order, flag):
            header=['CONS_NO']+(['FLAG'] if flag else [])+[d.replace('-','/') for d in order]
            cells=['001']+(['arbitrario'] if flag else [])+[readings[d] for d in order]
            r=self.post(','.join(header)+'\n'+','.join(cells))
            self.assertEqual(r.status_code,200,r.text[:250])
            return r.json()['resultados'][0]
        a=query(dates,False)
        self.assertTrue(np.isfinite(a['puntuacion']))
        self.assertEqual(a,query(dates[::-1],True))


if __name__=="__main__":
    unittest.main()
