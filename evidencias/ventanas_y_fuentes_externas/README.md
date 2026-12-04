# Fase 8 · prueba técnica de ventanas diarias

La ruta histórica `POST /priorizaciones` conserva el calendario SGCC. Para el piloto se añadió `POST /experimental/v1/priorizaciones` con el contrato **diario-1034-v1-experimental**. Ambos caminos validan y ordenan las fechas antes de llamar a la misma preparación de ocho características y al mismo LightGBM con sus medianas guardadas. El hash SHA-256 de `modelo_historico/seleccion.joblib` es `c2f816c894f8bd8592876100f094bb01a8e9d6fe2ab901c9dce5f8a5a973fed9`. Para identificar una puntuación experimental conserve el par contrato y hash. [Diagnóstico y criterios](DIAGNOSTICO_Y_CONTRATO.md)

## Ejecutar

Desde la carpeta que contiene `api.py`, en un entorno Python 3.12:

~~~powershell
python -m pip install -r requirements-api.txt
python -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000
~~~

La Mesa abre con la ruta histórica SGCC. Para probar otro periodo, elija **Experimental · otros periodos**, declare las fechas, zona y fuente, seleccione el CSV diario e indique el cupo. El informe y su exportación identifican el contrato experimental y la versión del modelo. También puede abrir `http://127.0.0.1:8000/docs`, elija la ruta experimental y envíe multipart con estos campos:

| Campo | Contrato |
|---|---|
| archivo | CSV UTF-8 con CONS_NO textual único y una columna AAAA/M/D por cada día esperado. FLAG opcional se ignora. Días en cualquier orden; duplicados, extras o ausentes invalidan el lote. Celdas vacías conservan NaN; las observadas deben ser energía finita no negativa. |
| inicio, fin, corte | Fechas ISO. Inicio y fin inclusivos abarcan 1.034 fechas civiles consecutivas; fin debe ser anterior o igual al corte de disponibilidad declarado. El productor responde por la procedencia y disponibilidad de sus datos. |
| unidad, zona, fuente_datos | Literal `kWh/día`, zona de calendario reconocida por IANA y nombre/versión de la fuente. El productor entrega energía diaria ya agregada. |
| k | Entero positivo. Se reduce al número de elegibles. |

Se exigen al menos 414 días observados en **cada** mitad de 517. En esta versión los dos días extremos deben tener lectura para acreditar conservadoramente el alcance de la serie. Esto puede excluir un historial largo con un extremo ausente. Las exclusiones llevan código y recuentos por mitad. El JSON conserva fechas reales, curvas con nulos, metadatos, orden por puntuación y desempate por ID.

## Lote real local

La fuente identificada es **SmartMeter Energy Consumption Data in London Households**, de UK Power Networks, proyecto Low Carbon London. Su catálogo describe energía en kWh por intervalo de media hora y el periodo noviembre de 2011 a febrero de 2014. El archivo local tiene 8.542.818.238 bytes. La identificación se basa en esquema y descripción; no se verificó una firma del proveedor. [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-consumption-data-in-london-households-vqm0d)

~~~powershell
python -B ventanas_y_fuentes_externas/preparar_lcl.py ../datos_prueba/CC_LCL-FullData.csv ventanas_y_fuentes_externas/lote_local_replica
~~~

Use un directorio de salida nuevo. El script recorre las primeras 100.000 filas por flujo. Selecciona los dos primeros IDs distintos por orden de aparición y la semana fija del 1 al 7 de febrero de 2013, sin transición de horario londinense. Conserva 674 registros que cubren ambas hipótesis de sello horario; 99.326 quedan fuera por ID o fecha. El archivo diario usa provisionalmente sello de inicio. La auditoría calcula también la hipótesis de fin, incluyendo la medianoche del día siguiente. Cada hipótesis utiliza 672 intervalos (2 × 7 × 48); las dos marcas adicionales permiten contrastar los límites. No se reutiliza un intervalo dos veces dentro de un mismo total diario.

En las 14 combinaciones suministro–día de la muestra, bajo ambas hipótesis, hubo **cero intervalos esperados ausentes, cero nulos, cero duplicados, cero registros fuera de rejilla y cero días excluidos**. Se conservaron ceros reales y se sumó con Decimal. Ante cualquier incidencia el total del día queda vacío. Estos recuentos corresponden a los registros del prefijo, sin presuponer que el archivo entero esté ordenado o carezca de duplicados posteriores. El script es específico de esta semana; para extenderlo deben resolverse la convención de sellado, los cambios de hora y la cobertura de toda la fuente.

Los dos archivos privados de la corrida están en `ventanas_y_fuentes_externas/lote_local/`: `diario_provisional.csv` y `auditoria.json`. La API rechazó el lote real con HTTP 422 y `VENTANA_INVALIDA` antes de puntuar. La semana aporta siete días y hasta el periodo completo declarado por el proveedor resulta más corto que 1.034 días. Para obtener un ranking con este modelo se necesita otra fuente con historial suficiente. Para trabajar con ventanas cortas de LCL se requiere versionar las características, entrenar con ventanas representativas y disponer de etiquetas comparables y evaluación independiente antes de afirmar utilidad.

## Comprobaciones

~~~powershell
python -B -m unittest discover -s tests -p test_ventana.py -v
python -B -m unittest discover -s tests -p test_api.py -v
node tests/test_panel_api.cjs
~~~

Pasaron las cuatro pruebas de fase 8, las siete de API y la prueba Node del panel. Se reprodujeron las puntuaciones de la referencia sintética SGCC, se verificó la igualdad de puntuación con fechas sintéticas desplazadas y columnas invertidas, y se probaron el límite de cobertura, extremos ausentes, duplicados, fechas, unidad, zona y valores negativos. Las pruebas sintéticas demuestran ejecución, sin medir desempeño en otra población.

**Revisión de Hector.** Confirmar con documentación de origen el significado temporal del sello, contrastar un total diario con una referencia independiente y evaluar el sesgo de exigir lecturas en los extremos y 414 días por mitad. El resultado LCL de esta fase es un lote de auditoría y una abstención documentada.
