# ElectroShield

Prototipo académico de machine learning que ayuda a priorizar suministros eléctricos para revisión cuando existe un cupo limitado de inspecciones. LightGBM ordena el lote según características de consumo. Una puntuación es una señal de revisión y **no confirma hurto**.

## Empezar

Con Python 3.12, desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt
.\.venv\Scripts\python.exe -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000
```

Abre `http://127.0.0.1:8000/`. En la Mesa de inspección elige «Histórica · calendario SGCC», carga [ejemplos/demo_historica.csv](ejemplos/demo_historica.csv) y escribe **2** en el cupo. Es una muestra sintética; el resultado esperado es Z001 seguido de Z002, con una serie vacía excluida. Consulta la [guía de usuario](docs/GUIA_USUARIO.md) para otros modos.

## Código y carpetas

| Ubicación | Contenido |
|---|---|
| `api.py` | API, validación de archivos y ranking. |
| `modelado.py` y `train_model.py` | Modelo, puntuación y características. |
| `index.html`, `panel_api.js` y `demostraciones.html` | Interfaz principal y heurística local separada. |
| [`docs/`](docs/) | Guías breves, resultados y Writeup. |
| [`ejemplos/`](ejemplos/) | Archivos sintéticos para probar la aplicación. |
| [`tests/`](tests/) | Pruebas de API e interfaz. |
| [`evidencias/`](evidencias/) | Modelos guardados y documentación histórica por fase. |

## Documentación

- [Guía de usuario](docs/GUIA_USUARIO.md): carga, cupo, curvas y descarga.
- [Modelo y datos](docs/MODELO_Y_DATOS.md): características, fuentes y límites.
- [Resultados e impacto](docs/RESULTADOS.md): evaluación y escenarios simulados.
- [Writeup de tres páginas](docs/WRITEUP_ELECTROSHIELD_PAGINADO.pdf) y [versión editable](docs/WRITEUP_3_PAGINAS.md).
- [Guía de demostración](docs/GUIA_DEMO.md) y [alcance de datos públicos](docs/ALCANCE_DATOS_PUBLICOS.md).
- [Índice de evidencias](evidencias/README.md): informes y pruebas de respaldo.

El modelo fue entrenado con SGCC. Su rendimiento en otras poblaciones no está validado. La muestra exploratoria de Low Carbon London no está incluida, y la ejecución con otra fuente no demuestra precisión. Los modelos `.joblib` deben cargarse únicamente si se confía en su origen.
