# Protocolo previo · primer experimento de ventanas cortas

**Estado:** protocolo de trabajo fijado para revisión antes de ejecutar. Esta tarea solo verificó elegibilidad y especificó el análisis: no entrenó, no calculó puntuaciones y no evaluó test. El experimento, si se ejecuta, será una comparación retrospectiva interna contra `FLAG` de SGCC, no una validación de hallazgos futuros.

## 1. Pregunta, unidad y alcance

Pregunta: al ordenar los suministros de la cohorte que tiene historial suficiente para **ambas** duraciones en el mismo corte, ¿cómo cambia el orden contra el FLAG almacenado al representar los últimos 90 o 365 días, comparando LightGBM con una regla de caída?

Unidad de análisis: un `CONS_NO`, una observación por suministro y corte. Objetivo estadístico disponible: asociarse/ordenar respecto de `FLAG=1` almacenado en el conjunto SGCC. No afirmar que el modelo anticipe una inspección, que FLAG=1 sea una confirmación individual auditada ni que FLAG=0 descarte una irregularidad. No existen fechas individuales verificadas de inspección ligadas a FLAG y su disponibilidad temporal frente al corte es desconocida; por eso no puede descartarse toda fuga temporal de etiqueta ni llamarse evaluación prospectiva.

## 2. Fuente, corte y rangos de entrada

Fuente: `data/sgcc_original.csv`, unido uno a uno con la partición acordada de `datos_y_procedencia/particiones.csv` mediante el cargador validado. Se excluyen las cinco series totalmente vacías según el acuerdo de etapa 2; no se reubican suministros entre particiones.

Fecha de corte común e inclusiva: **2015-12-31**.

| Duración | Inicio inclusivo | Fin inclusivo | Días civiles | Mitades para cobertura y características |
|---:|---|---|---:|---|
| 90 días | **2015-10-03** | **2015-12-31** | 90 | 45 + 45 |
| 365 días | **2015-01-01** | **2015-12-31** | 365 | 182 + 183 |

Se usarán solo columnas con fecha `<= 2015-12-31` pertenecientes al rango de cada ventana. Las dos ventanas tienen calendario completo en SGCC, no incluyen el hueco del 2016-09-18 y ninguna contiene lecturas posteriores al corte. Cualquier fecha futura se excluye por construcción y se considera error de protocolo si entra al vector.

## 3. Elegibilidad, cohorte y clases

Regla central: en cada mitad se requieren al menos `ceil(0.90 × días_de_mitad)` lecturas no nulas, y lectura presente en ambos extremos. Así, 90 días exige 41/45 en cada mitad; 365 días exige 164/182 en la primera y 165/183 en la segunda. Cero medido es observado; NaN es faltante, no cero. No se rellena el calendario ni se interpolan lecturas.

La cohorte del experimento es la **intersección** de los suministros que satisfacen la regla para 90 y 365 días en el corte elegido. Los conteos se calcularon restringiendo el análisis a train y validation; no se consultaron ni usaron diferencias de test para estas decisiones.

| Partición | Elegibles en ambas ventanas | FLAG=1 | FLAG=0 | Prevalencia FLAG=1 |
|---|---:|---:|---:|---:|
| Train | **16.100** | **1.083** | **15.017** | **6,73 %** |
| Validation | **3.452** | **232** | **3.220** | **6,72 %** |
| Total train + validation | **19.552** | **1.315** | **18.237** | **6,73 %** |

Los recuentos de validation superan 100 elegibles y contienen ambas clases; por tanto, **K=100 es computable** y hay soporte de clases suficiente para el primer análisis interno. En train hay 1.083 positivos etiquetados y 15.017 negativos etiquetados. Esto acredita tamaño de muestra para ajustar y comparar métricas contra FLAG en esta cohorte; no valida la etiqueta ni asegura potencia para diferencias pequeñas. La reserva contiene 232 positivos FLAG para calcular cobertura y estimar incertidumbre. Los totales no autorizan a presentar los FLAG positivos como hurtos confirmados.

Evidencia de cohorte: `ventanas_y_fuentes_externas/auditoria_ventanas_corregida/comparacion_cohortes.csv`, corte `2015-12-31`, cobertura `0.9`, intersección train=16.100 y validation=3.452. Los conteos por clase de esa intersección se verificaron directamente desde lecturas y etiquetas SGCC, usando solo filas train/validation.

## 4. Variables y tratamiento de faltantes

Para la comparación principal se mantiene en **ambas duraciones** la misma definición y orden de las ocho características de `train_model.extract_features`:

1. `media_total`: media de lecturas observadas.
2. `std_total`: desviación estándar muestral de las lecturas observadas.
3. `max_consumo`: máximo observado.
4. `min_consumo`: mínimo observado.
5. `dias_cero`: número de lecturas observadas exactamente iguales a cero.
6. `proporcion_faltante`: celdas NaN del calendario de la ventana dividido por días de esa ventana.
7. `ratio_caida`: media observada en la mitad reciente dividida por `(media observada en mitad inicial + 1e-5)`.
8. `coef_variacion`: desviación estándar dividida por `(media + 1e-5)`.

`FLAG`, `CONS_NO`, la partición, la fecha de corte y el número de fila no son variables de entrada. La ventana se ordena por fecha ascendente antes de dividir en mitades. Se conserva NaN en la serie y las estadísticas ignoran lecturas faltantes según las operaciones de pandas existentes. Después, cualquier característica no calculable se imputa con la **mediana de esa característica calculada solo en la subcohorte de train**. Se ajusta un vector de medianas separado para 90 y otro para 365 días; se aplica sin reestimarlo a validation. Si una mediana de train no está definida o queda una característica no finita tras imputar, detener y documentar; no usar validation para resolverlo. Registrar recuentos de valores imputados por característica y duración.

Limitación deliberada de comparabilidad: aunque los nombres y fórmulas se mantienen, el significado estadístico cambia con la duración. `dias_cero` es un conteo bruto (45/90 días por mitad frente a 182/183 y 365 totales); `proporcion_faltante` tiene distinto denominador; máximos/mínimos y desviación son más/menos estables según longitud; y `ratio_caida` compara dos periodos de duración y estación diferentes. Este primer ensayo conserva esas definiciones para aislar un protocolo simple y reproducible, pero no atribuir cualquier diferencia solo a “más historial”. Un extractor con proporción de ceros u otras características sería una versión posterior preespecificada, nunca un cambio silencioso durante este ensayo.

## 5. LightGBM fijo, semilla y versiones

Ajustar **un LightGBM por duración** sobre exactamente los mismos IDs train de la cohorte común. No hacer búsqueda ni seleccionar hiperparámetros con validation; no usar parada temprana, selección de variables o calibración con validation.

Configuración inicial fijada antes de ejecutar:

```text
LGBMClassifier(
  objective="binary",
  n_estimators=150,
  learning_rate=0.05,
  class_weight="balanced",
  random_state=42,
  n_jobs=1,
  verbosity=-1,
  num_leaves=31,
  max_depth=-1,
  min_child_samples=20,
  subsample=1.0,
  colsample_bytree=1.0,
  reg_lambda=0.0
)
```

La configuración fija 150 árboles y learning rate 0,05, coherentes con el `train_model.py` actual; la ponderación balanceada usa exclusivamente la prevalencia de train de esa cohorte. Los demás parámetros listados hacen explícitos defaults relevantes para evitar que una versión los cambie. Semilla: **42**. No se toma la variante que resulte mejor en validation para cambiar el protocolo; ambos modelos se reportan.

Entorno de referencia: Python **3.12.14** y versiones fijadas por [modelo_historico/requirements.txt](../modelo_historico/requirements.txt): NumPy 2.3.5, pandas 3.0.1, scikit-learn 1.9.1, LightGBM 4.7.0, joblib 1.6.0, SciPy 1.18.1, threadpoolctl 3.8.0, narwhals 2.30.0 y cloudpickle 3.1.3. Registrar la versión real completa en cada ejecución y reproducir con el archivo de requisitos; no actualizar dependencias a mitad del ensayo.

## 6. Referencia de regla de caída

Aplicar para cada duración y suministro de la misma cohorte: `score_caida = 1 - ratio_caida`, usando la característica `ratio_caida` definida arriba y, en caso de valor indefinido, la mediana de `ratio_caida` ajustada solo con train de esa duración. En validation no debe surgir ningún ratio indefinido bajo la regla de cobertura; registrar y detener si sucede, en vez de improvisar un reemplazo distinto.

Casos límite que se reportan: si la media inicial es cero, el denominador queda en `1e-5`; si ambas medias son cero, la fórmula da ratio 0 y score 1, de modo que una curva completamente en cero puede quedar arriba aunque no signifique una caída entre consumos positivos; si la mitad reciente supera la inicial, el score puede ser negativo; los empates se conservan y resuelven solo para ranking por la clave definida en §7. La regla y LightGBM usan los mismos cortes, filas, cohortes y K en cada duración.

## 7. Ranking, identificador y métricas

Para listas top-K ordenar por puntuación descendente y luego por `CONS_NO` normalizado ascendente. La normalización de desempate es **convertir a texto, recortar espacios exteriores y convertir a mayúsculas**; no convertir a número ni eliminar ceros iniciales. Conservar el CONS_NO original como identidad y no alterar particiones. Validar que la clave normalizada siga siendo única dentro de train y validation; la comprobación de la cohorte actual no encontró colisiones (19.552/19.552 claves distintas). Para scores idénticos la ordenación lexicográfica ascendente es la regla determinista, no un criterio de relevancia.

En validation y para cada par (duración, estrategia), publicar:

- `N`, FLAG=1, FLAG=0 y prevalencia `FLAG=1/N` de la cohorte validation.
- `K aplicado = min(100, N)`; aquí la regla permite K=100.
- FLAG=1 y FLAG=0 entre los primeros 100; precisión@100 = FLAG=1 en top100 / 100.
- Cobertura@100 de FLAG=1 = FLAG=1 en top100 / 232 positivos elegibles validation.
- Average Precision (AP) en todos los 3.452 suministros validation usando puntuaciones sin redondear (`sklearn.metrics.average_precision_score`). AP es concordancia de ranking con FLAG, no precisión de inspección.
- Exclusiones por motivo antes de formar cohortes y número de valores imputados, aunque las tablas principales se restrinjan a la intersección.
- Puntuación en el límite de posición 100, tamaño del grupo empatado que cruza ese límite y rango mínimo/máximo posible de FLAG=1 en los puestos de corte si se permutaran solo los empatados. El resultado principal sigue la normalización y desempate lexicográfico fijados; no usar la sensibilidad a empates para escoger un modelo.

La precisión y cobertura se describirán como medidas **frente al FLAG almacenado**. No escribir TP/FP como confirmaciones/falsos hurtos; si se usan siglas, aclarar que son aciertos/errores relativos a FLAG.

Incertidumbre: calcular intervalos percentiles del 95 % con **2.000 réplicas bootstrap pareadas por suministro** en validation, semilla 42. En cada réplica muestrear con reemplazo los IDs validation, usar exactamente la misma muestra para las cuatro combinaciones (90/365 × LightGBM/caída), recalcular AP y las métricas top100; desempatar puntuaciones iguales con CONS_NO normalizado y el índice de extracción de la réplica como última clave para copias repetidas. Informar intervalos para cada estrategia y para diferencias pareadas LightGBM menos regla por duración. El bootstrap cuantifica variación muestral respecto a esta cohorte y etiqueta; no corrige selección de inspecciones, incertidumbre sobre FLAG ni fuga temporal desconocida.

## 8. Contención de artefactos y reproducción del experimento

Si se autoriza la ejecución tras revisar este protocolo, crear una carpeta completamente nueva, por ejemplo `ventanas_y_fuentes_externas/experimentos_ventanas_20151231/90d/` y `.../365d/`. En cada carpeta guardar el modelo de esa duración, medianas, nombres y fórmulas de características, rango de fechas, cobertura, semilla, parámetros, hashes SHA-256 de datos/particiones/código, versiones, resultado de validación, puntuaciones validation y registro de imputaciones. Guardar además un manifiesto común con regla de elegibilidad y hash de las listas ordenadas de CONS_NO por split; cualquier lista identificable se conserva bajo permisos del proyecto, no se publica.

`modelo_historico/seleccion.joblib`, `modelo_historico/validacion.csv`, `evaluacion_ranking/resultados/`, `datos_y_procedencia/particiones.csv` y los datos originales permanecen intactos. No escribir en esas rutas. No producir ni reportar métricas de test. Ningún modelo ya seleccionado se reemplaza por este experimento.

Registro antes de ejecutar: responsable, fecha, comando exacto, commit/hash de los scripts, hash SGCC, hash particiones, semilla, cohortes train/validation, versiones, parámetros, características, outputs y límites de interpretación. Usar solo train para ajustar medianas/modelos y validation para métricas descritas; no probar variantes de configuración después de ver resultados sin registrar un nuevo protocolo.

## 9. Análisis de estabilidad posterior, preespecificado

Solo después del análisis central y como reporte secundario, usar los cortes **2015-03-31** y **2016-06-30**, seleccionados ahora porque son cierres disponibles con calendario completo en el manifiesto corregido y representan cortes más temprano y más tardío que el central. Mantener 90/365 días, 90 % por mitad, ambos extremos, intersección por corte, mismos grupos de suministro, mismas ocho características y el modelo fijo de §5; no buscar el mejor corte, umbral o duración. Si alguno deja validation con menos de 100 elegibles, no mostrar P@100; aplicar una regla alternativa solo si se registra antes de mirar puntuaciones.

El análisis es sensibilidad temporal retrospectiva contra el FLAG fijo. Las ventanas de distintos cortes pueden solaparse entre sí para un mismo suministro, así que no se presentará como validación temporal independiente ni se combinará para inflar el tamaño muestral. No escoger una duración con estos cortes. Cualquier corte que no cumpla calendario/umbral se declara no evaluable, sin inventar días.

La evaluación prospectiva queda separada: necesita registros de inspección con fecha individual posterior al corte, definición auditada del resultado y un horizonte de seguimiento acordado; los no inspeccionados quedan sin etiqueta y se debe registrar cómo se seleccionaron los inspeccionados. FLAG SGCC no sustituye esos datos.

## 10. Criterio para seguir o detener

Para el **experimento interno retrospectivo con FLAG**, las comprobaciones previas dan luz verde de elegibilidad: ambas ventanas válidas, 16.100 train y 3.452 validation en la cohorte común, ambas clases en ambos grupos, y K=100 posible. El problema de etiquetas no impide describir la asociación interna si se preservan todas las advertencias de este protocolo.

Si el requisito de éxito cambia a “predecir un hallazgo futuro” o “priorizar inspecciones que luego confirman irregularidad”, **detenerse**: la falta de fecha individual verificada y la incertidumbre sobre asignación/temporalidad de FLAG lo impiden. No corregirlo cambiando cortes o reinterpretando FLAG. En esta etapa no se ejecutó entrenamiento.
