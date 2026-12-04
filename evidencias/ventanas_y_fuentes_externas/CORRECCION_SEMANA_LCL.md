# Semana LCL con sello de fin de intervalo

La muestra local corregida comprende los dos primeros suministros distintos de las primeras 100.000 filas de CC_LCL-FullData.csv, [ID-LCL-RESERVADO] y [ID-LCL-RESERVADO], del 1 al 7 de febrero de 2013. Se conservaron 674 filas para comparar convenciones; 99.326 quedaron fuera por fecha o suministro. Los cálculos se limitan al prefijo. En la carpeta nueva están el diario corregido en kWh (no incluido en esta copia pública), la comparación de los 14 totales (no incluido en esta copia pública) y la auditoría por día y convención (no incluido en esta copia pública).

## Origen y alcance

UK Power Networks documenta energía por media hora para el periodo noviembre de 2011 a febrero de 2014. El catálogo consultado deja sin especificar la posición del sello y el tratamiento del reloj. Tindemans documenta explícitamente GMT fijo y energía de la media hora precedente para su versión derivada, filtrada a tarifa Std y año 2013. El cotejo de Hector respalda directamente 48 marcas y valores de [ID-LCL-RESERVADO] del 1 de febrero. Aplicar esa convención a los otros 13 totales es una hipótesis de trabajo restringida a la misma semana de invierno. La copia de 4TU procede de las mismas mediciones. [Catálogo de UK Power Networks](https://data.london.gov.uk/dataset/smartmeter-energy-consumption-data-in-london-households-vqm0d) · [Descripción del autor en TU Delft](https://research.tudelft.nl/en/datasets/low-carbon-london-smart-meter-data-refactored/) · [Revisión del cotejo](REVISION_MARCAS_LCL.md)

## Cálculo y prueba de frontera

El preparador anterior calculaba ambas convenciones en la auditoría, pero escribía la de inicio en el CSV. Para cada día GMT, el corregido suma las 48 marcas entre las 00:30 del día y las 00:00 del siguiente, ambas incluidas. La marca de las 00:00 representa la energía de 23:30 a 00:00 del día anterior. El resto de las marcas conserva su fecha de asignación. Para ambos hogares se revisaron ocho medianoches por hogar, del 1 al 8: la primera sale de la semana, seis pasan al día anterior dentro de la semana y la última entra. La energía ya está en kWh y se suma directamente con aritmética decimal.

| Suministro y día | Inicio provisional (kWh) | Fin GMT (kWh) | Sale a las 00:00 | Entra a las 00:00 siguientes | Cambio (kWh) |
|---|---:|---:|---:|---:|---:|
| [ID-LCL-RESERVADO] · 1 feb. | 9,9529999 | 9,9769999 | 0,215 | 0,239 | +0,024 |
| [ID-LCL-RESERVADO] · 2 feb. | 15,097 | 15,069 | 0,239 | 0,211 | −0,028 |
| [ID-LCL-RESERVADO] · 1 feb. | 21,7589999 | 22,8789999 | 1,933 | 3,053 | +1,120 |

Se reprodujo exactamente el archivo provisional en una carpeta temporal. Para los 14 pares se comprobó con las lecturas originales que la diferencia entre totales coincide con la energía entrante menos la saliente. El día cotejado por Hector reprodujo 9,9769999 kWh. Cada convención utiliza 672 intervalos. Hubo cero duplicados, marcas fuera de rejilla, intervalos ausentes o inválidos y días incompletos en la selección. El preparador deja el total vacío ante cualquiera de esas incidencias; preserva los ceros medidos.

## Reproducción y decisión sobre el modelo

Desde ElectroShield, con Python 3.12 y una ruta de salida nueva:

~~~powershell
python -B ventanas_y_fuentes_externas/corregir_semana_lcl.py ../datos_prueba/CC_LCL-FullData.csv ventanas_y_fuentes_externas/lote_local/diario_provisional.csv ventanas_y_fuentes_externas/lote_local_fin_gmt_replica
~~~

Los dos suministros tienen siete días completos. El contrato congelado exige 1.034 días consecutivos, lectura en ambos extremos y al menos 414 días observados en cada mitad de 517. El periodo de todo el estudio declarado por el proveedor también es demasiado corto. La muestra sirve para verificar la agregación; no se puntuó. Para ventanas más cortas, elegir previamente una duración viable, redefinir atributos sensibles a longitud y estacionalidad, conseguir etiquetas confiables con un resultado operativo definido y entrenar un artefacto nuevo. Separar hogares y periodos sin ventanas solapadas entre ajuste y evaluación, estimar transformaciones solo en entrenamiento y evaluar en una reserva independiente frente a una referencia y con K predefinido.

Antes de extender la regla al resto del archivo, queda por obtener la especificación del productor para el sello y la zona de la copia original, cotejar días de verano y ambas transiciones de reloj, y verificar procedencia y cobertura. Si se necesita validar la energía medida, buscar un registro independiente del medidor o de facturación con la misma frontera temporal.


> En esta copia pública se ocultaron identificadores individuales.
