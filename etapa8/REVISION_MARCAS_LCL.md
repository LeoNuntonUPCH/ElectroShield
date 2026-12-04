# Revisión de marcas LCL y contraste diario

Fecha: 4 de diciembre de 2026. Alcance: documentación pública y lectura del prefijo ya autorizado de 100 000 registros de `datos_prueba/CC_LCL-FullData.csv`. No se modificaron la fuente, los diarios existentes, el modelo ni las métricas.

## Convención temporal

La [descripción de Simon H. Tindemans, TU Delft / 4TU.ResearchData](https://research.tudelft.nl/en/datasets/low-carbon-london-smart-meter-data-refactored/) identifica su versión filtrada LCL (2013, tarifa Std) como kWh de la media hora **precedente** a cada sello, en GMT sin ajuste al horario de verano. En esa versión, la marca identifica el fin del intervalo: para el día GMT 2013-02-01 se usan marcas desde 2013-02-01 00:30 hasta 2013-02-02 00:00, ambas incluidas. No se multiplica la energía en kWh por 0,5; la conversión a potencia media kW sería multiplicar por 2.

Es evidencia primaria del responsable de una versión derivada, no una especificación de UK Power Networks del CSV local. El [catálogo de origen](https://data.london.gov.uk/dataset/smartmeter-energy-consumption-data-in-london-households-vqm0d) confirma kWh por media hora y periodo noviembre 2011–febrero 2014, pero no precisa si la marca del CSV descargado es inicio o fin ni la zona. Las 48 lecturas y marcas de la muestra indicada más abajo coinciden con la versión de TU Delft. Esto respalda aplicar sello de fin a esa muestra local; no demuestra identidad de todo el archivo ni sustituye documentación directa de su productor. No extrapolar GMT a Europe/London ni asumir 46/50 registros hasta aclarar el calendario de la copia original. El 1 de febrero GMT y la hora civil londinense coinciden, pero eso no valida el resto del año.

## Cotejo del día

Lectura independiente del script `preparar_lcl.py`, sobre el mismo prefijo local, con `csv.DictReader` y suma `Decimal`, ID [ID-LCL-RESERVADO] y fecha 2013-02-01:

| Convención | Marcas incluidas | Registros | Total kWh |
|---|---|---:|---:|
| Inicio provisional | 2013-02-01 00:00 a 23:30 | 48 | 9,9529999 |
| Fin respaldado por TU Delft | 2013-02-01 00:30 a 2013-02-02 00:00 | 48 | 9,9769999 |

La diferencia es 0,024 kWh: se sustituye el valor de 00:00 del día (0,215) por el de 00:00 del día siguiente (0,239). Los totales coinciden con `lote_local/auditoria.json`. Este recálculo es independiente del código anterior, pero **no es una referencia de medición independiente**: usa la misma copia del archivo, y solo comprueba aritmética y fronteras dentro del prefijo. Posteriormente se comparó la muestra con la copia derivada publicada por 4TU, como se detalla abajo. El archivo diario existente sigue siendo provisional con sello de inicio: sus valores no deben presentarse como totales confirmados bajo la convención de fin.

## Historial y decisiones

El catálogo LCL abarca globalmente noviembre de 2011–febrero de 2014, menos de 1 034 días civiles, de modo que la fuente tal como se describe no puede proporcionar la ventana experimental diaria exigida incluso para un hogar cubierto de principio a fin. La identificación de la copia local se basa en el esquema y no en una firma verificada. Para continuar con el modelo congelado hace falta una fuente de al menos 1 034 días consecutivos, unidades y zona documentadas, y pasar las reglas actuales de calidad; la longitud por sí sola no demuestra transferencia ni capacidad predictiva. No rellenar períodos ausentes ni tratar lecturas interpoladas como observadas.

Una fuente candidata para investigar es [OPSD Household Data, versión 2020-04-15](https://data.open-power-system-data.org/household_data/2020-04-15/), con energía de hogares y marcas de inicio UTC y CET/CEST; su cobertura varía por hogar y el proveedor declara interpolación o relleno. No se ha demostrado aquí que un medidor cumpla los 1 034 días y 414 días observados por mitad: no presentar la fuente como apta sin verificar cobertura original, política de interpolación, permisos y correspondencia de variables. Su población alemana tampoco prueba transferencia a Perú ni ofrece por sí sola etiquetas de hurto.

Para historiales cortos de LCL, diseñar una nueva versión de características y modelo para una duración predefinida, separar suministros y/o tiempo según el propósito, entrenar y evaluar fuera de muestra con resultados verificables y etiquetas comparables o seguimiento autorizado. Sin etiquetas no puede medirse precisión para detección de hurto. La regla experimental de 414 días por mitad y extremos observados es un criterio de cobertura propuesto, no garantía de rendimiento; puede excluir altas/bajas, fallas o usuarios con mayor ausencia y sesgar la población. Cuantificar exclusiones por motivo y grupo antes de adoptar el umbral.

## Pendiente verificable

1. Obtener documentación directa del emisor de `CC_LCL-FullData.csv` que fije sello horario y zona para todo el archivo. La muestra de 48 lecturas y su total ya se comparó con la versión trazable de 4TU, comprobando ID y metadatos. Si la segunda referencia se calcula de las mismas mediciones, es independiente en procesamiento y copia, no en medición física.
2. Obtener una factura, acumulado de medidor o total diario de fuente independiente con ID, fecha y zona equivalentes para contrastar energía medida; no sustituirlo por otra suma del mismo archivo.
3. Documentar cobertura por hogar y si los valores son observados/interpolados en una fuente larga antes de usar el contrato congelado. Las pruebas de ventanas cortas requieren una versión nueva entrenada y evaluada, no cambios silenciosos al modelo vigente.

## Cotejo con copia independiente de 4TU — continuación

Se consultó el [registro original de 4TU](https://data.4tu.nl/datasets/fbbe775b-48d8-469f-a39b-b64488bfd6fd) y se descargó su archivo `LCL_2013_kWh.csv.zip` de 137 223 875 bytes, SHA-256 `bce91566326674d82ad3afd1b8cf73f5852f4fdbc0a1bbbfc5120b0ecf22b919`. La versión extraída lógicamente (`LCL_2013.csv`) incluye columna `DateTime` y columna `[ID-LCL-RESERVADO]`. Para 2013-02-01 GMT se seleccionaron las 48 marcas 00:30–00:00 del día siguiente, conforme a la documentación de fin de intervalo de 4TU, y se sumaron con `Decimal`: **9,9769999 kWh**. Los 48 valores y las 48 marcas coinciden individualmente con la copia local y el resultado de `auditoria.json` bajo `fin`.

La referencia 4TU es una publicación derivada y filtrada de las mismas lecturas LCL; aporta una copia y un procesamiento independientes, no otra medición del medidor ni una factura. El cotejo respalda el total y sello de fin para el hogar y día comparados. No demuestra por sí solo la convención ni la integridad de todos los registros del CSV local, ni confirma la zona de ese archivo durante los cambios estacionales. El archivo ZIP temporal de 4TU se eliminó tras comprobarlo; se conserva su identificador, tamaño y hash para reproducibilidad. No se transformaron los archivos locales originales ni se reentrenó el modelo.


> En esta copia pública se ocultaron identificadores individuales.
