# Fase 8 · contrato experimental y disponibilidad de lotes reales

La ruta `POST /experimental/v1/priorizaciones` existe en `api.py`, pero las fuentes reales encontradas no producen un lote que satisfaga todo su contrato. No ejecuté una solicitud válida con datos reales. HomeB tiene 1.034 encabezados diarios en una preparación provisional, pero su calendario incluye un hueco, hay seis días vacíos y la interpretación de mediciones como potencia media no está confirmada. LCL solo cubre siete días en la muestra corregida. No se deben completar ni renombrar esos periodos.

## Contrato implementado

La ruta acepta multipart con los campos:

| Campo | Validación observada |
|---|---|
| `archivo` | CSV con CONS_NO único, fechas `AAAA/M/D`, misma ventana exacta. FLAG opcional se descarta. Celdas vacías quedan NaN. Lecturas finitas no negativas. Fechas duplicadas, faltantes o extra se rechazan. |
| `inicio`, `fin`, `corte` | ISO. 1.034 días consecutivos inclusivos, con `corte >= fin`. |
| `unidad` | Debe ser literalmente `kWh/día`. |
| `zona` | Nombre IANA reconocido por ZoneInfo. |
| `fuente_datos` | Texto no vacío. |
| `k` | Entero positivo de formulario; el resultado limita K a elegibles. |

La cobertura requerida es ≥414 de 517 días en cada mitad. Se excluye la serie totalmente vacía, la que no tiene ambos extremos observados y la que no llega al umbral por mitad. La respuesta lleva hash y origen del artefacto, fechas, contrato, zona, fuente, corte, unidad, puntuaciones, posiciones, curvas y coberturas. Este código reusa las características y medianas del modelo actual. La igualdad de duración permite ejecutar la fórmula, pero no prueba equivalencia estadística, transferencia ni precisión.

## Auditoría de los datos locales

**HomeB.** `homeb_prueba_provisional.csv` registra 1.034 encabezados desde 2014-01-01 hasta 2016-10-31, con 2016-09-18 omitido. La auditoría declara 925 días regulares de media hora, 103 de un minuto y seis sin datos. Ese hueco contradice el contrato de fechas consecutivas. Además, el script de preparación convierte `use [kW]` a kWh multiplicando por la duración del intervalo, pero declara como provisional la interpretación de kW medio. No se verificó que esos sean intervalos de potencia media ni su convención temporal o zona. El lote no es aceptable como kWh/día confirmado ni como ventanas de 1.034 fechas. Se clasifica para exploración exclusivamente hasta resolver origen, medición, zona, cobertura y una ventana consecutiva. No se subió a la ruta.

**Low Carbon London.** El diario de 2013 contiene siete días completos de dos hogares, bajo el sello GMT de fin aplicado al periodo invernal. Es apto para mostrar curvas y explorar fronteras. Su semana es insuficiente para el contrato y conserva incertidumbre sobre extrapolar esa convención a toda la copia local. Tampoco se subió a la ruta.

## Ejemplo de integración para Leo

Ejemplo enteramente sintético: las lecturas 1 kWh/día no pertenecen a un medidor ni son puntuaciones esperadas. El arreglo de una fila del CSV corresponde en orden a las 1.034 fechas entre 2020-01-01 y 2022-10-30 inclusive. Para la prueba de rechazo por longitud debe usarse el lote real de siete fechas y esperar HTTP 422; no se completa con valores ficticios.

~~~text
POST /experimental/v1/priorizaciones
Content-Type: multipart/form-data

archivo = demo_sintetica_1034d.csv
k = 1
inicio = 2020-01-01
fin = 2022-10-30
corte = 2022-10-30
unidad = kWh/día
zona = UTC
fuente_datos = fixture-sintetico-fase8
~~~

El CSV de interfaz tendría el encabezado `CONS_NO,2020/1/1,...,2022/10/30` y una fila sintética `FICTICIO_001,1,...,1`. La respuesta esperada para un fixture válido incluye `contrato=diario-1034-v1-experimental`, `unidad=kWh/día`, `fechas`, `modelo_version=sha256:...`, `modelo_origen`, `recibidos`, `validos`, `k_solicitado`, `k_aplicado`, `resultados` y `excluidos`. No se afirma una puntuación para ese ejemplo sin ejecutar la petición.

## Ruta histórica y pruebas

Las cuatro pruebas de `tests/test_ventana.py` verifican paridad con puntuación SGCC para fechas sintéticas reordenadas, conservación del ranking SGCC de referencia, umbral de cobertura y rechazos de unidad, fecha y lectura. Las siete pruebas de `tests/test_api.py` cubren la ruta histórica. Resultado registrado el 4 de diciembre de 2026: ambas suites pasaron. No se recalcularon métricas anteriores. El test de paridad usa una curva fabricada con fin matemático: prueba estabilidad mecánica del extractor, no que datos HomeB o LCL tengan la misma distribución.

## Decisión recomendada para Hector

No enviar HomeB al modelo hasta confirmar en la documentación del proveedor la semántica de `use [kW]`, el intervalo que representa, la zona y las marcas de tiempo. Su lote agregado es provisional y no cumple calendario consecutivo. Mantener LCL como demostración de siete días. Si Leo integra el formulario, marcarlo experimental y enviar solo contratos conformes. Separar cualquier puntuación ejecutada de una evaluación de calidad predictiva. Esta última requiere etiqueta de resultado adecuada y una evaluación independiente en la población objetivo.
