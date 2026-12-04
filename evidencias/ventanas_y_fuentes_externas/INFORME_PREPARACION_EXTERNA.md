# Preparación externa LCL · fase 8, paso 2

**Decisión recomendada.** Usar la semana corregida para una demostración técnica de la heurística y explorar su calidad. Mantener la ampliación diaria como hipótesis pendiente de cotejo. Las series disponibles tienen siete días y el contrato experimental requiere 1.034; ningún suministro de este lote es elegible para LightGBM.

## Muestra actual y comprobaciones

Se leyeron el diagnóstico, README, revisión de marcas, corrección semanal y su código. Las copias del diario y auditoría en ventanas_y_fuentes_externas/lote_local_fin_gmt y datos_prueba/lcl_semana_verificada coinciden byte por byte. El SHA-256 del diario es 7d597c78d180a0d5a611d02c0882f4c58a26e1a920eb9f18e603b3cc18f387d0 y el de la auditoría es fb5291bb9e9ad281ec814c83b54f04871de6a81b5554130326ebbec121112158.

Los suministros son [ID-LCL-RESERVADO] y [ID-LCL-RESERVADO], del 1 al 7 de febrero de 2013. Se seleccionaron los dos primeros IDs distintos del prefijo de 100.000 filas del archivo CC_LCL-FullData.csv, de 8.542.818.238 bytes. La frecuencia original es media hora y la unidad kWh por intervalo. El script conserva 674 filas para contrastar fronteras y deja fuera 99.326 por suministro o fecha. Cada convención utiliza 672 intervalos; las dos filas de frontera adicionales permiten comparar inicio y fin.

Cada total corregido suma 48 lecturas desde las 00:30 del día hasta las 00:00 del siguiente. La suma usa Decimal. Los 14 días tienen todos sus intervalos; la auditoría registra cero ausentes, duplicados, nulos y marcas fuera de rejilla en la selección. Se preservan los ceros medidos. El criterio del preparador deja vacío el total si detecta un intervalo ausente, duplicado, inválido o fuera de rejilla. Estas cifras describen el prefijo seleccionado; faltan comprobaciones de duplicados que pudieran aparecer posteriormente en el archivo.

La prueba de medianoche de [ID-LCL-RESERVADO] del 1 de febrero cambia 9,9529999 a 9,9769999 kWh al retirar 0,215 e incorporar 0,239 kWh. El código de corrección comprueba que las 14 diferencias equivalen al valor entrante menos el saliente. Comparaciones (no incluido en esta copia pública) · Auditoría (no incluido en esta copia pública) · Método reproducible (no incluido en esta copia pública)

## Documentación y alcance temporal

La ficha de UK Power Networks describe energía por media hora entre noviembre de 2011 y febrero de 2014 y señala Creative Commons Attribution. La página consultada no fija la posición del sello ni documenta una regla de resolución de duplicados. Conviene conservar autor, fuente y transformaciones al compartir, y comprobar la versión exacta de licencia asociada al archivo. [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-consumption-data-in-london-households-vqm0d)

Tindemans documenta para su versión derivada de 2013 y tarifa Std marcas GMT sin ajuste de verano y energía de la media hora precedente. Declara que eliminó lecturas Null y atribuye al origen una licencia CC-BY. Esto identifica Null como lectura descartada en esa transformación, sin explicar su causa física. Tampoco proporciona una política para duplicados del CSV original. Los nulos se mantienen ausentes y los conflictos requieren investigación. [TU Delft / 4TU](https://research.tudelft.nl/en/datasets/low-carbon-london-smart-meter-data-refactored/)

Según la revisión de Hector, las 48 marcas y valores de [ID-LCL-RESERVADO] del 1 de febrero coinciden con 4TU. Es el alcance directamente cotejado. Los otros 13 totales aplican la misma convención como hipótesis limitada a esa semana invernal. GMT y la hora civil londinense coinciden entonces. Esa coincidencia no resuelve el verano ni demuestra la convención de todos los registros locales. [Evidencia del cotejo](REVISION_MARCAS_LCL.md)

## Posible ampliación por partes

Es viable preparar una ampliación exploratoria, etiquetada con su convención supuesta, o cotejar primero más intervalos contra la versión derivada documentada. Para este paso se conserva la muestra existente: no hay nueva evidencia que permita presentar un mes completo como confirmado. La expansión recomendada empieza con febrero de 2013 para los mismos hogares y un cotejo de las fronteras diarias. Después incluye días próximos a ambas transiciones de reloj, contrastando marcas y energía individualmente.

Leer por bloques de tamaño fijo, conservar ID, sello y valor originales y acumular la auditoría por día en disco. Para certificar completitud debe revisarse la totalidad de filas pertinentes o establecerse documentalmente su orden; cortar un prefijo solo certifica lo observado en él. Resolver los sellos antes de construir el calendario esperado. En GMT fijo cada día tiene 48 intervalos. En un calendario civil con cambio de hora se necesitaría otra política explícita. Mantener vacíos los días incompletos y registrar causa, cobertura y duplicados; abstenerse ante sellos ambiguos. Todo nuevo lote debe ir a una carpeta nueva.

## Uso de la muestra

| Destino | Decisión |
|---|---|
| Demostración de heurística | Los dos suministros completos pueden cargarse en demostraciones.html con fechas reales AAAA/M/D. La revisión del parser confirma que admite esas columnas y las ordena. No se hizo una nueva prueba visual en esta revisión. |
| Contrato experimental | Cero elegibles. Se requieren 1.034 días consecutivos, extremos observados y 414 días válidos en cada mitad de 517. Siete días no satisfacen esa ventana. |
| Exploración | Los 14 totales, las diferencias entre convenciones y la auditoría permiten estudiar fronteras y cobertura. La precisión predictiva requiere etiquetas adecuadas. |

La heurística sustituye temporalmente celdas vacías o no numéricas por cero. Por ello, para una futura ampliación con huecos, usar la exploración fuera de esa función o modificar y verificar primero su tratamiento de ausencias. La semana actual tiene todas sus celdas completas. La interfaz contiene una leyenda fija de 90 días que no describe esta muestra de siete días; durante la demostración debe aclararse el periodo real. La puntuación heurística depende del corte entre mitades y su interpretación requiere cautela con una semana.

Incluso el periodo completo descrito para LCL es inferior a la ventana congelada. Una versión apropiada para ventanas cortas requeriría fijar horizonte, revisar recuentos de ceros, extremos y estacionalidad, contar con etiquetas comparables y separar hogares y periodos entre entrenamiento y evaluación. Hasta entonces la recomendación es demostrar ingestión y curvas con alcance explícito.

## Archivos y reproducción

Esta revisión crea únicamente este informe. Los diarios y auditorías comparados ya existían. Para reproducir la corrección desde ElectroShield en una salida nueva:

~~~powershell
python -B ventanas_y_fuentes_externas/corregir_semana_lcl.py ../datos_prueba/CC_LCL-FullData.csv ventanas_y_fuentes_externas/lote_local/diario_provisional.csv ventanas_y_fuentes_externas/lote_local_fin_gmt_replica
~~~

Quedan pendientes para Hector el cotejo ampliado, la especificación temporal del productor original y la comprobación visual de la semana en la versión actual de la heurística.


> En esta copia pública se ocultaron identificadores individuales.
