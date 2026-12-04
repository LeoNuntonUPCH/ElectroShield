# ElectroShield · guía rápida de presentación

ElectroShield ayuda a priorizar suministros eléctricos para revisión humana. Una puntuación no confirma hurto. El prototipo y sus modelos son académicos, no están validados para decisiones en campo.

## Inicio

En PowerShell, desde la carpeta `ElectroShield`, con Python 3.12 y las dependencias de `requirements-api.txt` instaladas:

```powershell
python -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000
```

En esta computadora puede usarse el entorno existente:

```powershell
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
..\.venv-stage3\Scripts\python.exe -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000
```

Abra `http://127.0.0.1:8000/` y entre en la Mesa de inspección.

## Demostración histórica comprobada anteriormente

Seleccione «Histórica · calendario SGCC», cargue `ejemplos/demo_historica.csv` e indique K=2. Es un lote sintético: se esperan Z001 y Z002, y una fila sin lecturas excluida. Muestre las curvas y descargue la lista. Es una prueba de funcionamiento, no una inspección real.

## Demostración de 90 días: experimental

Seleccione «Demo experimental SGCC · 90 días fijos», cargue `ejemplos/demo_sintetica_90d.csv` en el equipo local, use K=2 y declare la fuente SGCC train y la zona `Asia/Shanghai`. La zona es una declaración de demostración no verificada en la fuente. El archivo es sintético y sirve para comprobar el funcionamiento. La ventana es fija del 03/10/2015 al 31/12/2015; se exige 90 % de lecturas en cada mitad y ambos extremos.

La ruta de 90 días ha superado pruebas de función con el lote, una prueba controlada del panel y una petición HTTP real: ocho suministros recibidos y válidos, tres resultados para K=3 y 90 valores en la primera curva. Sigue pendiente comprobar en navegador el recorrido visual de esta ruta en el equipo de exposición; si falla, utilice la demo histórica descrita arriba.

## Exploración externa de 90 días

La opción «Exploración externa · 90 días (sin validación)» recibe una ventana diaria consecutiva con fechas reales, unidad `kWh/día`, fuente declarada y zona IANA. Usa el mismo modelo SGCC de 90 días, sin renombrar fechas, con 41 días observados por mitad y extremos presentes. Es una **prueba técnica**, no una evaluación de precisión ni una base para decidir inspecciones.

En este equipo existe una muestra provisional local de Low Carbon London en `../datos_prueba/lcl_90d_exploratorio_v2/diario.csv`, del 01/11/2012 al 29/01/2013; para esa muestra indicar esas fechas como inicio y fin, corte 2013-01-29, zona `UTC` como hipótesis exploratoria y fuente `LCL prefijo 100000; GMT de fin hipotético`. La convención horaria de la copia local y su integridad fuera del prefijo no están confirmadas; la muestra no contiene etiquetas. No se incluye en el paquete ni debe distribuirse sin revisar sus permisos.

La prueba HTTP con la muestra local recibió dos suministros, procesó dos y devolvió dos resultados; las pruebas de función y del panel controlado también pasaron. Una prueba con Edge en segundo plano cargó el archivo, mostró dos resultados, cambió de curva al seleccionar otra fila y descargó el CSV experimental. Repetir la comprobación en el equipo de exposición.

## Resultados que pueden presentarse

La evaluación retrospectiva SGCC con ventana histórica y K=100 registró 65 FLAG=1 entre los primeros 100, frente a 2 para la regla de caída; test se había consultado antes. En el experimento de ventana corta, en validation y para la misma cohorte, LightGBM obtuvo 39/100 con 90 días y 38/100 con 365 días; sus AP fueron 0,19788 y 0,22690. Son comparaciones con FLAG histórico, sin fecha de inspección individual verificada, no inspecciones confirmadas por el equipo. La validación también se había consultado previamente.

Los escenarios económicos son simulaciones, no ahorros demostrados. Home B se probó con una conversión provisional. La muestra inicial de Low Carbon London tiene siete días y no cumple el contrato de 90 días; después se preparó una muestra exploratoria distinta de 90 días, con las limitaciones descritas arriba. No hay validación externa de precisión para estas fuentes ni para Perú.

## Material de presentación

- Writeup: `docs/WRITEUP_3_PAGINAS.md`; verificar paginación, plantilla y enlaces en el formato de entrega.
- Resultados de ventana corta: `evidencias/ventanas_y_fuentes_externas/INFORME_PASO_5_VENTANAS.md` y `evidencias/ventanas_y_fuentes_externas/NOTA_TRAZABILIDAD_EXPERIMENTO_VENTANAS_V1.md`.
- Guion: `evidencias/entrega_y_revision/GUION_PRESENTACION.md`.
- Presentación editable: consultar el enlace en `evidencias/entrega_y_revision/PRESENTACION.md` y comprobar acceso de terceros.
- Antes de entregar: confirmar URL GitHub/Kaggle y accesos, plantilla y hora oficiales; no publicar datos SGCC, particiones, curvas privadas o identificadores sin revisar sus permisos.
