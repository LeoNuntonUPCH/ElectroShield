# Plan técnico · modelo para ventanas cortas

## Decisión

**Detener el entrenamiento.** Hay etiquetas FLAG en SGCC y existe un agregado provisional de HomeB, pero no hay una etiqueta operativa verificada para ninguno de los historiales cortos externos. El diario LCL disponible tiene siete días y no contiene resultados de inspección. HomeB se preparó como kWh/día con una interpretación expresamente provisional de `use [kW]`; además, su calendario candidato de 1.034 días incluye seis días vacíos y el día 2016-09-18 no aparece. No se deben tratar esas ausencias como negativos ni completar el calendario con valores inventados.

La existencia de FLAG en SGCC no autoriza a reutilizarla como desenlace de otra población. Las fuentes describen FLAG como etiqueta del dataset y los documentos señalan que no se conoce con precisión la asignación individual. No se encontraron fechas de inspección, hallazgos confirmados, recuperación de energía o resultados de cobro asociados con HomeB o LCL. Por tanto no se pueden definir ejemplos supervisados externos válidos ni afirmar suficiencia de clases para entrenar esa población.

## Duraciones candidatas

| Ventana | Uso potencial | Condición actual |
|---|---|---|
| 7 días | Ingestión, visualización y auditoría técnica | LCL contiene una semana GMT invernal para dos hogares; no alcanza el mínimo del modelo. |
| 90 días | Piloto exploratorio si se obtienen series verificadas | Es una propuesta a evaluar con cobertura y estacionalidad; no está respaldada por etiquetas ni por equivalencia de características. |
| 365 días | Candidato inicial para estudiar estacionalidad anual | Requiere datos etiquetados y observación de año calendario por hogar. La cobertura provisional de HomeB no la acredita. |
| 1.034 días | Ventana del contrato experimental actual | HomeB casi alcanza ese número de posiciones, pero tiene días vacíos y el hueco de calendario documentado. LCL es globalmente más corto. No hay lote externo conforme. |

No fijar una duración definitiva hasta conocer el desenlace, la cadencia de operación y cuánto historial está disponible antes de cada decisión. Cada duración requiere su propia evaluación y puede requerir características distintas.

## Objetivo, etiqueta y corte

Antes de diseñar el conjunto etiquetado, el equipo operativo debe escoger uno de estos objetivos y precisar su proceso:

1. Priorizar una inspección futura que encuentre una irregularidad confirmada según un protocolo documentado.
2. Estimar energía recuperable dentro de un horizonte definido a partir de un resultado de inspección y mediciones antes/después.

Una alerta, anomalía, FLAG importada o ausencia de visita no constituye por sí sola un positivo o negativo operacional. La etiqueta debe proceder de una visita con resultado verificable y fechada, con la definición de hallazgo y evidencia conservada. Un suministro sin visita, o con visita inconclusa, queda sin etiqueta. Registrar inspecciones, fecha, ID, resultado, incertidumbre y motivo de selección para medir sesgo de verificación.

Para cada ejemplo, `t0` es la fecha en que se genera la prioridad. Solo se permiten lecturas publicadas y disponibles hasta `t0), metadatos conocidos entonces y estado previo. Excluir del vector toda lectura posterior a `t0), resultado de la visita y cualquier ajuste posterior. Definir por adelantado cuánto tiempo después de `t0` se busca la etiqueta y cómo se manejan visitas canceladas, medidores sustituidos y reclamos.

## Calidad y tratamiento de ausencias

Como punto de partida para un protocolo nuevo, fijar N días consecutivos y exigir al menos 80 % de días observados en cada mitad, junto con cobertura al inicio y final de la ventana. El umbral es una hipótesis de diseño, no un estándar validado. Hacer sensibilidad por cobertura y reportar cuántos IDs y etiquetas se excluyen en cada estrato.

Mantener NaN para cada día sin observación. Cero solo representa cero medido. Excluir duplicados ambiguos y días con agregación inválida; documentar cada causa. Aceptar un día agregado únicamente cuando la fuente, unidad, zona, límites del intervalo y completitud estén definidos. Ajustar medianas, escalas y cualquier transformación solo en entrenamiento. Una serie sin observaciones no aporta un historial ni se vuelve negativa.

## Qué cambia en las características

El LightGBM actual recibe ocho características extraídas por `extract_features`. El comportamiento depende de la duración:

| Característica | Efecto al acortar la ventana | Cambio que se debe estudiar |
|---|---|---|
| `media_total` | Menos estaciones y potencial mayor variación entre periodos. | Ver distribución por temporada y cobertura. |
| `std_total` | Estimación más inestable con menos días observados. | Mantener definición muestral y medir estabilidad. |
| `max_consumo` | Máximos extremos menos probables a menor duración. | Comparar por duración; considerar cuantiles solo en una versión nueva. |
| `min_consumo` | Menor oportunidad de observar el mínimo. | Analizar sensibilidad a días parciales y huecos. |
| `dias_cero` | Recuento bruto depende directamente de N. | Cambiar a fracción de días observados en nueva versión, o mantenerlo con una sola ventana fija. |
| `proporcion_faltante` | Denominador depende del calendario y cobertura. | Fijar N y el calendario relativo por versión. |
| `ratio_caida` | Cada mitad representa menos tiempo; cambia estación y punto de corte. | Definir duración de cada mitad, corte de día, y ventana antes del evento. |
| `coef_variacion` | Menos datos e imputación hacen más variable la media/desviación. | Revisar medias cercanas a cero y distribución por unidad. |

El clasificador y las medianas congeladas no son automáticamente válidos si cambian estas distribuciones. Mantener la misma longitud solo conserva la forma mecánica de entrada, no el significado estadístico. Una versión nueva debe encapsular extractor, orden y definición de características, política de ausencias, duración, modelo y metadatos en un artefacto separado.

## Protocolo propuesto cuando existan etiquetas

- Definir ejemplos por `CONS_NO` y `t0`. No crear dos ventanas solapadas para el mismo suministro a ambos lados del corte de evaluación. Si hay múltiples ventanas por ID, asignar el ID completo a un único bloque o purgar todas las ventanas cuyo horizonte temporal se solape.
- Reservar un bloque temporal posterior como prueba. Separar los suministros entre entrenamiento y prueba para medir transferencia a hogares no vistos, y añadir un análisis temporal entre hogares recurrentes. Documentar exactamente qué estimando responde cada evaluación.
- Ajustar imputadores, escaladores, selección y cualquier umbral únicamente con entrenamiento. Elegir modelo e hiperparámetros con validación temporal; revelar prueba una sola vez al cerrar protocolo.
- Comparar con una regla simple de caída definida con la misma ventana, mismo corte, mismos suministros elegibles y mismo K. Fijar desempate por ID. Informar precision@K = positivos etiquetados entre los primeros K / K y recall@K = positivos encontrados / positivos etiquetados elegibles, junto al conteo TP, FP, FN y casos sin etiqueta. Dar intervalos de incertidumbre y resultados por cobertura, estación y subpoblación.
- Describir que precisión y recall miden acuerdo con el proceso de etiquetado. Si solo se inspeccionan elementos priorizados, estimar el sesgo de verificación mediante muestreo de auditoría independiente o un diseño que también inspeccione una muestra de no priorizados.

## Evidencia y requisitos para continuar

1. El responsable de operación documenta el desenlace que se pretende predecir y el horizonte de la etiqueta.
2. El proveedor confirma unidad, límites temporales, zona y condición de los faltantes para las lecturas.
3. Se reúne un diccionario de etiquetas externas con IDs, fecha de visita y resultado auditado. Los casos no visitados quedan sin etiqueta.
4. Se perfila cuántos IDs tienen una ventana completa para cada duración candidata y cobertura mínima, con motivo de exclusión y sin acceder a resultados futuros.
5. Se demuestra que entrenamiento y evaluación no comparten ID ni ventanas solapadas; se fijan semilla, cortes, métrica primaria y K antes de modelar.
6. Se crean extractor y artefacto versionados, con medianas ajustadas solo en entrenamiento, y se comparan con la regla simple bajo el protocolo anterior.

Hasta reunir esos datos, el trabajo admisible es perfilado, control de calidad, conversión documentada y pruebas de API/visualización. Una solicitud HTTP aceptada o una puntuación finita acredita ejecución técnica, no utilidad ni precisión en otra población.
