# ElectroShield · diagnóstico y contrato propuesto para otros periodos

**Recomendación.** Empezar con un piloto de ingestión y agregación diaria de LCL. Conservar el contrato SGCC existente. Ensayar el modelo congelado en un adaptador experimental solo si hay ventanas comparables; si predominan historiales cortos, diseñar y validar un modelo para esa duración. La muestra examinada permite diseñar pruebas del adaptador. Todavía no sustenta un ranking operativo en LCL.

## 1. Qué fija el calendario

El [perfil SGCC](../datos_y_procedencia/INFORME_DATOS.md) registra 1.034 fechas entre el 1 de enero de 2014 y el 31 de octubre de 2016. En esos 1.035 días naturales falta la columna del 18 de septiembre de 2016. El cargador ordena las columnas por fecha. El entrenamiento guarda sus nombres en `bundle["dates"]`, además del clasificador y las medianas de las características. [Preparación](../../train_model.py) · [Puntuación](../../modelado.py)

Hay dos controles independientes. La [API](../../api.py) publica el calendario guardado, compara las columnas recibidas con él y señala fechas ausentes, adicionales, duplicadas o inválidas. Después ordena las lecturas, separa el ID, ignora FLAG y excluye filas vacías. A su vez, `modelado.score` exige igualdad de conjuntos de fechas normalizadas, ordena cronológicamente, rechaza series vacías y llama a `extract_features`. Por ello, desplazar todas las fechas un año falla incluso si hay 1.034 columnas. Renombrarlas con fechas SGCC falsearía el periodo mostrado al analista.

El LightGBM seleccionado recibe **ocho números por suministro** en el orden del índice de medianas y devuelve `predict_proba(...)[:, 1]`. El árbol no recibe fechas, ID, FLAG ni puntuación de Isolation Forest. La ventana y su calendario son parte de la preparación con la que se obtuvo el modelo. El [panel](../../panel_api.js) valida fechas crecientes, curvas de la misma longitud y valores finitos o nulos; dibuja las fechas devueltas. Para otro periodo, la API tendrá que devolver esas fechas reales y el panel deberá identificar el contrato y la cobertura de la ventana. [Informe de integración](../integracion_y_pruebas/INFORME_INTEGRACION.md)

## 2. Significado de las ocho entradas

Sea N el número de posiciones diarias ordenadas de la ventana, incluidos sus huecos. Las estadísticas de consumo usan únicamente valores observados. Para comparar fuentes se propone energía diaria en kWh por suministro.

| Característica exacta | Cálculo actual y sensibilidad |
|---|---|
| `media_total` | Media de energía diaria observada. Cambia con unidades, estacionalidad y días ausentes. |
| `std_total` | Desviación estándar muestral de días observados (divisor n−1), en las mismas unidades. Indefinida con una sola lectura. |
| `max_consumo` | Máximo diario observado. Una ventana más corta ofrece menos oportunidades de observar picos. |
| `min_consumo` | Mínimo diario observado. Un día parcial sumado como completo introduciría un mínimo artificial. |
| `dias_cero` | Número absoluto de días observados con valor exactamente cero. Un NaN no suma. Depende de N y de la cobertura. |
| `proporcion_faltante` | Número de posiciones NaN dividido por N. Quitar columnas vacías cambia el denominador. El día ausente del encabezado SGCC nunca integró N. |
| `ratio_caida` | Media de la segunda mitad dividida por (media de la primera + 0,00001). El corte está en N entero dividido por dos, redondeado hacia abajo. Se divide el eje temporal antes de omitir los NaN. Una mitad vacía deja la razón indefinida. |
| `coef_variacion` | Desviación muestral dividida por (media + 0,00001). Sensible a medias próximas a cero; el término fijo también depende de la escala utilizada. |

Solo la razón entre mitades depende directamente de la permutación de las lecturas. Todas pueden cambiar al modificar el horizonte o la composición de días. El extractor convierte infinitos en NaN y el puntuador rellena características indefinidas con las medianas guardadas del ajuste en entrenamiento. La curva conserva los ausentes. Una mediana de característica no reconstruye la lectura diaria perdida. [Contrato de etapa 3](../modelo_historico/README.md)

## 3. Contrato diario propuesto para el piloto

- **Identidad y lote.** Un ID textual único por suministro; preservar ceros iniciales. CSV ancho UTF-8 con `CONS_NO` y fechas civiles reales `AAAA/M/D`. Una fila por ID y una columna por día esperado. Si hay FLAG, separarlo antes de preparar entradas. El CSV largo de LCL requiere conversión previa.
- **Metadatos obligatorios.** Fuente, versión de preparación, unidad (kWh por día), frecuencia diaria, zona y convención temporal documentadas, inicio y fin inclusivos comunes al lote y fecha de corte de disponibilidad. Usar únicamente lecturas disponibles al corte. Registrar cobertura por mitad y motivos de exclusión.
- **Ventana experimental A.** Fijar previamente 1.034 días civiles consecutivos con dos mitades de 517 posiciones. Mantiene la longitud de las características, aunque difiere en un día de la extensión histórica SGCC. Documentar y probar esa diferencia. La ruta histórica conserva su calendario exacto, incluido el día omitido. No eliminar un día del calendario nuevo para imitar ese hueco. Solicitar otra ventana o abstenerse si la fuente no abarca el intervalo; evitar rellenar meses anteriores al alta.
- **Calidad.** Un día desconocido ocupa una celda vacía; un cero medido conserva el valor cero. Rechazar lotes con fechas duplicadas o imposibles, columnas fuera del intervalo, unidades ambiguas o IDs repetidos. Para el piloto, excluir series vacías, sin alcance temporal verificable o con menos del 80 % de días válidos en cualquiera de las dos mitades (mínimo 414 de 517 por mitad). Es un umbral de ensayo propuesto, pendiente de análisis de sensibilidad y del sesgo que introduce al excluir hogares. Una fecha ausente del CSV diario es error de esquema; el adaptador crea previamente su posición vacía.
- **Salida verificable.** Devolver fechas y curva con huecos, versión del contrato, hash del artefacto, coberturas y exclusiones. Conservar puntuación descendente, desempate por ID ascendente y K aplicado como mínimo entre K solicitado y elegibles. Mantener identificables los rankings experimentales.

## 4. Inspección acotada de CC_LCL-FullData.csv

El tamaño del archivo local es **8.542.818.238 bytes**. Se leyó con `csv.reader` desde el encabezado hasta los primeros **100.000 registros de datos**, en orden de archivo. El encabezado contiene cuatro campos: `LCLid`, `stdorToU`, `DateTime` y `KWH/hh (per half hour) ` (espacio final). La estructura es larga: un ID y una marca temporal por registro. No hay columna de resultado equivalente a FLAG en ese esquema.

| En el prefijo leído | Observación |
|---|---|
| Suministros y modalidad | 4 IDs distintos; las 100.000 filas indican `Std`. |
| Fechas observadas | Desde 2012-01-30 11:30 hasta 2014-02-28 00:00, considerando los cuatro IDs juntos. Las marcas examinadas carecen de desplazamiento horario explícito. |
| Cadencia por ID, en orden de lectura | De 99.996 transiciones, 99.910 duran 30 minutos, 69 duran cero, 9 duran 60 minutos, 2 duran 1.470 minutos y 6 presentan otros saltos inferiores a media hora. |
| Calidad de las lecturas | 3 valores literales `Null`, 24.328 ceros numéricos y 69 repeticiones del par ID–marca temporal. Una repetición de reloj local requiere aclaración antes de clasificarla como duplicado de energía. |

El prefijo es contiguo y no aleatorio. Su intervalo conjunto **no alcanza los 1.034 días** y no prueba la cobertura total de ninguno de los hogares ni del archivo. La muestra tampoco estima prevalencias globales, distribución de tarifas, regularidad de todos los medidores o elegibilidad final. Para reproducirla desde la carpeta que contiene ElectroShield:

~~~python
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from itertools import islice

last, seen, times = {}, set(), []
steps, tariffs, missing = Counter(), Counter(), Counter()
zeros = repeats = 0
with open("datos_prueba/CC_LCL-FullData.csv", encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)
    print(next(reader))
    for meter, tariff, stamp, token in islice(reader, 100_000):
        t = datetime.fromisoformat(stamp)
        tariffs[tariff] += 1
        repeats += (meter, t) in seen
        seen.add((meter, t))
        if meter in last:
            steps[(t - last[meter]).total_seconds() / 60] += 1
        last[meter] = t
        times.append(t)
        try:
            zeros += Decimal(token.strip()) == 0
        except InvalidOperation:
            missing[token.strip()] += 1
print(len(times), len(last), min(times), max(times), steps, tariffs, missing, zeros, repeats)
~~~

## 5. De intervalos de media hora a energía diaria

1. Obtener el diccionario y condiciones de uso de la fuente. Confirmar si la lectura es energía de intervalo en kWh, potencia media en kW o contador acumulado; significado de `Std`, `Null`, negativos y correcciones; zona, horario de verano y si el sello marca inicio o fin. El encabezado sugiere energía por media hora, pero por sí solo no fija esas convenciones. Una lectura de fin de intervalo a medianoche puede pertenecer al día anterior.
2. Con las convenciones confirmadas, generar los intervalos físicos esperados para cada día civil. En un día de 24 horas se esperan 48; con reloj local y cambios de una hora pueden ser 46 o 50. Si se documenta UTC, usar su calendario y declarar qué día se entrega. Dos marcas civiles iguales pueden representar instantes físicos distintos. Si no pueden desambiguarse, marcar el día como indeterminado. Registrar fuera de rejilla, duplicados y conflictos; nunca redondear marcas ni sumar repeticiones a ciegas.
3. Aceptar un día solo con cobertura exacta de intervalos únicos esperados y lecturas finitas válidas. Sumar kWh de intervalo; si fueran kW medios, integrar potencia por duración en horas; los acumulados requieren otro tratamiento validado de diferencias y reinicios. Con un intervalo ausente, nulo o ambiguo, conservar NaN diario y motivo. Registrar suma parcial solo como diagnóstico, además de intervalos esperados y válidos. Un día completo de ceros sí suma cero.
4. Para perfilar más datos, leer por bloques y agrupar en disco por ID e instante normalizado, conservando continuidad entre bloques y fechas sin filas. No asumir que todas las lecturas de un hogar sean contiguas. Conciliar filas leídas, rechazadas y duplicadas; contrastar la suma de días completos con la de sus intervalos aceptados.

## 6. Alternativas y puertas de decisión

| Alternativa | Cambios y prueba de significado | Evidencia para avanzar |
|---|---|---|
| A · Congelar LightGBM y medianas | Crear un adaptador versionado para ventana fija móvil, separar validación histórica de validación experimental y devolver calendario efectivo. Reutilizar el mismo extractor y orden de ocho columnas. En un fixture diario de 1.034 posiciones, desplazar fechas manteniendo valores y máscaras: deben coincidir características, puntuaciones y orden. Comparar además el camino histórico con su referencia sintética. | Medir elegibles, huecos por mitad, estacionalidad, niveles, extremos y frecuencia de imputación frente a referencias de entrenamiento autorizadas. Si no hay ventanas comparables, detener el ensayo del modelo. La paridad sintética demuestra coherencia mecánica. |
| B · Entrenar una versión para ventanas distintas | Elegir antes de evaluar una duración viable (por ejemplo, 365 días) y política de cobertura. Redefinir si el recuento de ceros pasa a proporción de días observados; fijar corte de mitades y efecto de estación. Entrenar y guardar juntos extractor, calendario relativo, medianas y clasificador con nueva versión. | Obtener etiquetas comparables y autorizadas. Separar por hogar y tiempo para impedir solapamiento entre ajuste y evaluación, reservar un periodo posterior, ajustar transformaciones solo con entrenamiento y contrastar con regla de caída. Documentar representatividad de los excluidos y resultados por cobertura y modalidad. |

**Plan de aceptación.** Primero probar el adaptador con días completos, un intervalo perdido, ceros reales, `Null`, duplicados, marca fuera de rejilla, medianoche y ambos cambios de hora. Exigir energía conocida en fixtures completos y hueco con motivo en los incompletos. Segundo, validar que la API experimental acepta solo el contrato documentado y conserva ID, fechas, unidad y huecos en la curva. Tercero, exigir puntuaciones finitas, ranking determinista, desempate, exclusiones y K coherentes en una réplica. Estos tres pasos son pruebas propuestas.

**Utilidad en la población nueva.** Antes de recomendar inspecciones, acordar qué resultado operativo se intenta predecir y obtener evidencia independiente y autorizada de ese resultado. Evaluar fuera de muestra frente a una referencia, con K predefinido, precisión y cobertura a K, incertidumbre y desglose por población y calidad de medición. Controlar sesgo de verificación si solo se inspeccionan los primeros del ranking. Sin etiquetas comparables o seguimiento independiente, limitar el informe a calidad de datos, elegibilidad y estabilidad técnica. Una respuesta HTTP válida acredita ingestión; una puntuación finita acredita ejecución; ninguna mide acierto en LCL.
