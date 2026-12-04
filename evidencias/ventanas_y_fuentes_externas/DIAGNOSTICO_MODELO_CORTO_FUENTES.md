# Ventanas cortas · datos, evaluación y decisiones

## Decisión inicial

Para estudiar el efecto de la duración propongo comparar **90 y 365 días sobre SGCC**, manteniendo la misma definición de etiqueta FLAG y el mismo tipo de lectura diaria. Es una comparación metodológica dentro de SGCC, no una validación en Londres ni en Perú. **365 días es el candidato principal para el primer ensayo**, porque cubre un ciclo estacional completo y la primera ventana auditada conserva 19.760 suministros elegibles; 90 días es el comparador para medir cobertura, variación por estación y utilidad de un historial más breve. Esta prioridad no elige aún una duración de producción: faltan la auditoría de todos los cortes, la sensibilidad a exclusiones y la evaluación. No extender las lecturas SGCC con datos ficticios.

No entrenar aún. Aunque hay etiquetas en SGCC, el esquema y los informes disponibles no vinculan FLAG con una fecha de inspección verificable ni explican completamente su asignación individual. El estudio puede medir asociación retrospectiva con FLAG dentro de SGCC y estabilidad entre cortes, con esa limitación explícita. No se debe denominar predicción de un hallazgo futuro, acierto de inspección o detección confirmada.

## Fuentes y etiquetas encontradas

| Fuente | Lecturas | Etiquetas/resultados conocidos | Uso defendible ahora |
|---|---|---|---|
| SGCC | 42.372 suministros, 1.034 columnas observadas dentro del periodo 2014-01-01 a 2016-10-31; existe un día ausente en el calendario. El informe de etapa 2 registra 25,64 % de celdas vacías. Las series completamente vacías se excluyen. | 3.615 FLAG=1 y 38.757 FLAG=0 antes de las exclusiones de curvas vacías. FLAG procede del archivo. Las fuentes no detallan suficientemente su asignación individual; no constan fechas de inspección o recuperación enlazadas. | Entrenamiento y evaluación supervisados internos de FLAG, con cautela de etiqueta. No es etiqueta operativa verificada. |
| Home B | Archivos separados por medidor y año, variables de kW, intervalos mezclados según la preparación provisional. El agregado candidato contiene 1.034 columnas, 925 días de media hora, 103 días de un minuto y seis vacíos, además del hueco de calendario del 18-09-2016. | No se encontró etiqueta de irregularidad ni resultado de visita. | Exploración de calidad tras verificar la semántica del kW, cadencia, cortes y zona. No entrenamiento supervisado. |
| Low Carbon London | Energía kWh por media hora. Muestra diaria corregida de dos hogares durante siete días de febrero de 2013. La documentación de 4TU confirma fin de intervalo y GMT para su versión derivada, y el cotejo respalda una jornada de un hogar. | No hay etiqueta de hurto, inspección ni recuperación vinculada. | Prueba técnica de ingestión, curva y frontera diaria; exploración sin etiquetas. |

En ningún conjunto inspeccionado se encontraron registros de visitas con IDs, fechas y resultados auditados. La falta de visita no equivale a resultado negativo. Una puntuación externa o una anomalía no constituye etiqueta.

## Ventanas y cobertura

SGCC tiene 1.034 lecturas observadas por fila estructural, pero sus fechas abarcan 1.035 días naturales por la columna ausente. Las ventanas deben construirse por intervalos civiles reales. Para cada ID y corte, tomar exclusivamente columnas disponibles hasta el corte. Calcular antes de entrenar la cantidad de ventanas que tienen el 90 % de días observados en cada mitad, con ambos extremos presentes y sin rellenar el día ausente. El 90 % es umbral propuesto para sensibilidad, no estándar. Reportar también resultados a 80 % y 95 % y los IDs y etiquetas excluidos por cada causa.

**Auditoría ejecutada de la primera ventana contigua:** de 42.367 suministros con alguna lectura, 19.488 cumplen la regla propuesta para 90 días entre 2014-01-01 y 2014-03-31, con 1.702 FLAG=1 y 17.786 FLAG=0. Para 365 días entre 2014-01-01 y 2014-12-31 cumplen 19.760, con 1.443 FLAG=1 y 18.317 FLAG=0. Son conteos de elegibilidad, no métricas de modelo. La ventana de 90 días tiene algo más de positivos y menos cobertura temporal que la anual.

**Reproducción de los conteos.** Se leyó `data/sgcc_original.csv` en modo solo lectura, se cruzó cada `CONS_NO` con `datos_y_procedencia/particiones.csv` y se seleccionaron por fecha civil las primeras 90 o 365 columnas, aunque el encabezado original no esté ordenado. Se exigieron ambos extremos observados y al menos 41/45 días observados en cada mitad de 90; para 365 días, al menos 164/182 en la primera mitad y 165/183 en la segunda. Vacío significa ausente; cero medido cuenta como observado. Un recálculo independiente reprodujo todos los totales y desglose por partición de la tabla siguiente. El recálculo no modificó los archivos. La diferencia de prevalencias entre las dos poblaciones elegibles advierte que comparar métricas sin fijar la cohorte puede mezclar efecto de duración con efecto de selección.

| Duración | Grupo original | Elegibles | FLAG=1 | FLAG=0 |
|---|---|---:|---:|---:|
| 90 días | train | 13.685 | 1.184 | 12.501 |
| 90 días | validation | 2.882 | 240 | 2.642 |
| 90 días | test | 2.921 | 278 | 2.643 |
| 365 días | train | 13.869 | 1.018 | 12.851 |
| 365 días | validation | 2.949 | 204 | 2.745 |
| 365 días | test | 2.942 | 221 | 2.721 |

Esto basta para plantear entrenamiento interno supervisado de FLAG en los grupos de entrenamiento acordados, sujeto a documentar que es un experimento interno sobre la etiqueta almacenada. Test ya fue consultado en etapas anteriores y queda vedado para seleccionar duración, atributos o umbrales. La evaluación de generalización temporal necesita una partición temporal nueva, reportada aparte y con ventanas sin solapamiento.

| Duración | Cobertura y estacionalidad | Lectura de decisión |
|---|---|---|
| 90 días | Cuarto de año; puede quedar sesgada por estación o por eventos del periodo. Comparar ventanas de estaciones diferentes. | Útil para estimar pérdida de estabilidad y cobertura disponible; evaluar cada trimestre y resumir con incertidumbre. |
| 365 días | Ciclo anual, si los 365 días y la cobertura existen antes del corte. | Candidato principal si hay masa suficiente para ventanas sin fuga. Facilita control de estacionalidad, no garantiza generalización. |
| 1.034 días | Se aproxima al largo fijo actual, pero el calendario SGCC tiene un día sin columna. | Mantener solo como referencia del contrato histórico. No usarlo como justificación automática para ventanas externas. |

No solapar ventanas entre entrenamiento y evaluación. Cada ejemplo de una ventana de L días termina en `t0` y usa solo lecturas disponibles hasta entonces. Para **etiquetas futuras fechadas**, reservar suministros disjuntos y un bloque cronológico posterior; con horizonte de seguimiento H, purgar de ajuste todo ejemplo cuyo intervalo `[t0-L+1, t0+H]` cruce el bloque de evaluación. Informar por separado generalización a hogares nuevos y evolución temporal de hogares conocidos. **SGCC solo aporta un FLAG fijo sin fecha individual de evento:** con los archivos actuales puede hacerse una prueba retrospectiva de estabilidad entre cortes, pero ni la purga ni el corte convierten ese FLAG en un desenlace futuro verificable. Una evaluación temporal prospectiva queda pendiente de etiquetas fechadas y disponibles después de cada `t0`.

## Ocho características actuales

Las funciones están en `train_model.py:extract_features`; las medianas se calculan en `fit_bundle`. Reducir la ventana cambia el significado distributivo aunque la lista de columnas siga idéntica.

| Característica | Cambio de escala o estabilidad al acortar |
|---|---|
| `media_total` | Media de kWh observados. Menos estaciones observadas pueden desplazar el nivel. |
| `std_total` | Desviación muestral menos estable con menos observaciones. |
| `max_consumo` | Menor probabilidad de capturar el pico anual. Sensible a errores puntuales. |
| `min_consumo` | Menor oportunidad de ver mínimos y periodos de baja demanda. |
| `dias_cero` | Recuento bruto depende de la duración. Para comparar 90 y 365 días en nuevo modelo, evaluar proporción de ceros entre días observados. |
| `proporcion_faltante` | El denominador cambia con N y con las fechas faltantes. Fijar calendario de la ventana e informar cobertura por mitad. |
| `ratio_caida` | Compara media de primeras y segundas mitades. A 90 días compara 45 contra 45, a 365 compara 182 contra 183. La estación y el punto de corte cambian la interpretación. |
| `coef_variacion` | Desviación/media es más variable en ventanas cortas y cerca de media cero. Revisar también el término fijo 1e-5 y unidades. |

Propuesta para experimento: mantener exactamente las ocho características en un brazo de ablación para medir deriva, y añadir un segundo extractor versionado que sustituya `dias_cero` por proporción de días observados con cero y registre explícitamente N. No cambiar unidades, imputación ni nombres de forma silenciosa. Comparar sus distribuciones y la tasa de NaN por duración, clase y estación. Imputadores, escaladores y selección se ajustan solo con entrenamiento.

## Objetivo y etiqueta del experimento

Objetivo admisible con los archivos presentes: **ordenar suministros SGCC usando lecturas anteriores a cada corte y contrastar el orden con el FLAG almacenado**. FLAG=1 es la clase positiva del dataset; FLAG=0 es la clase alternativa registrada, no necesariamente una inspección negativa confirmada. No se conoce cuándo se asignó cada FLAG ni si incorporó información posterior al corte. Por ello, el ensayo entre cortes es una prueba retrospectiva de asociación y estabilidad; no acredita predicción anticipada de un evento ni ausencia completa de fuga de etiqueta.

Si el producto requiere predecir un hallazgo de campo, hay que obtener etiquetas operativas externas con definición, fecha y evidencia, enlazadas al suministro, y conservar estados no visitados/sin conclusión como desconocidos. No convertir su ausencia en negativo.

## Protocolo si SGCC pasa el perfil de elegibilidad

1. Antes de entrenar, generar una tabla de elegibilidad por ventana y corte con ID seudonimizado, etiqueta, rango de fechas, días observados por mitad y motivos de exclusión. No modificar particiones. Confirmar con el equipo si se puede evaluar sobre una partición nueva derivada de SGCC; guardar su manifest en una subcarpeta nueva y no reemplazar `particiones.csv`.
2. Mantener los grupos originales por ID: ajustar en train y seleccionar duración, atributos y parámetros usando solo train y validation. No usar el test histórico, ya consultado, para selección. Como análisis adicional, comparar cortes tempranos y tardíos con ventanas no solapadas y dejar claro que el FLAG fijo impide llamarlo evaluación prospectiva. Para un futuro conjunto con etiquetas fechadas, diseñar una reserva posterior, disjunta por ID cuando se evalúen hogares nuevos, y purgar ventanas y horizontes solapados. Reportar si cada reserva deja suficientes positivos para K; si no, no entrenar.
3. Ajustar medianas y toda transformación únicamente con entrenamiento. Mantener FLAG, ID, grupo y fechas fuera de las entradas del clasificador. Asegurar que cada vector fue reconstruido desde lecturas con fecha ≤ t0.
4. Comparar LightGBM con una regla simple: `1 - media_mitad_reciente / (media_mitad_inicial + 1e-5)`, sobre las mismas ventanas y elegibles. Fijar antes del ajuste un K que la capacidad del equipo pueda sostener, y reportar K=50 y K=100 solo si los conteos permiten intervalos útiles.
5. Para cada estrategia y duración reportar n elegibles, FLAG=1, FLAG=0, K aplicado, seleccionados de cada clase, precision@K respecto a FLAG = seleccionados FLAG=1/K, cobertura de FLAG=1 = seleccionados FLAG=1/FLAG=1 elegibles, matriz de exclusiones y prevalencia. Si se emplean TP/FP, calificarlos expresamente como **aciertos/errores frente a FLAG**, nunca como hallazgos de inspección. Mostrar incertidumbre por bootstrap agrupado por suministro y estrato temporal; informar la unidad de remuestreo, cantidad de réplicas e intervalo. Fijar desempate por ID y examinar sensibilidad del corte cuando haya empates.
6. No usar test SGCC de etapas anteriores para elegir duración, features o umbrales. Un estudio nuevo requeriría protocolo nuevo, pero conservar la evidencia y las particiones anteriores. Cualquier resultado se rotula como experimento interno sobre FLAG, con test histórico ya consultado en etapas previas.

## Alternativa no supervisada

Isolation Forest ajustado solo con ventanas de entrenamiento puede ordenar observaciones inusuales sin etiqueta. Definir si puntúa nivel de consumo o rareza de características, revisar estabilidad por estación y medir cuánto cambia el top K entre ventanas consecutivas. No hay base para llamar “hurto” a una anomalía ni para medir precision@K sin resultados de inspección. En operación necesitaría revisión humana y una muestra auditada que incluya también hogares fuera del top K.

## Qué probar en Londres

Sin etiqueta se puede comprobar lectura, conversión diaria según origen, huecos, ventanas disponibles por hogar, estabilidad de características por temporada, carga del API y visualización. LCL disponible no tiene 90 ni 365 días en el lote revisado. La documentación global cubre noviembre de 2011 a febrero de 2014, pero no acredita cobertura continua por hogar ni convención del archivo local durante cambios de hora. HomeB agregado tiene largo nominal cercano a 1.034, pero faltan seis días y una fecha del calendario, y la unidad de origen sigue sin confirmación. Ninguno se debe usar para evaluar el modelo hasta resolver esas brechas.

Para medir detección en Londres se necesitan etiquetas de inspección o un resultado fiable asociado a cada suministro, fechas de corte y visita, criterios uniformes, IDs enlazables con permisos, un número suficiente de positivos y no visitados tratados como desconocidos. También hacen falta medidas de consumo con semántica, zona y cobertura validadas. Sin ello solo hay prueba técnica y exploración.

## Riesgos y siguiente acción

- Confirmar qué significa FLAG y evitar presentarlo como hallazgo de campo.
- Decidir si el propósito académico es predecir FLAG retrospectivamente o conseguir etiquetas operativas.
- Auditar elegibilidad de 90 y 365 días en SGCC antes de ajustar modelos; informar el conteo de positivos que quedaría para cada fold.
- No usar HomeB ni LCL para entrenamiento supervisado hasta verificar la medición y conseguir etiquetas.
- Pedir al operador un conjunto seudonimizado con lecturas, fecha de decisión y resultados auditables de inspección, incluyendo el proceso de selección de inspecciones.
- Si SGCC se usa para un experimento interno, crear código y artefactos versionados en ventanas_y_fuentes_externas/modelos_ventana_corta, con reporte separado y revisión previa de protocolo. No sustituir `modelo_historico/seleccion.joblib` ni métricas de etapa 4.

**Siguiente acción concreta:** producir, sin entrenar, un manifiesto nuevo de elegibilidad para todos los cortes candidatos de 90 y 365 días. Para cada corte y duración, registrar calendario, cobertura por mitad, extremos, exclusiones por causa, conteos FLAG por partición y estación, y una tabla de intersección de IDs elegibles entre duraciones. Revisar ese manifiesto con el equipo antes de fijar cortes, K, cohorte común y protocolo de ajuste. Los conteos de la primera ventana anteriores no sustituyen esa auditoría.
