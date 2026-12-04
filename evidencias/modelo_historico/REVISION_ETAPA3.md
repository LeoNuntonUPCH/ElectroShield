# ElectroShield · etapa 3: revisión del pipeline y reproducción

Revalidación de la versión actual de `modelado.py` (`BD819303…`, 5 640 B) y de los experimentos de `modelo_historico/`. No se modificaron `data/sgcc_original.csv` ni `datos_y_procedencia/particiones.csv`; la corrida regeneró los artefactos de `modelo_historico/`.

## 1. Reproducción

**Comando ejecutado** desde `C:\Users\leona\Downloads\ML_pro`:

```powershell
& .\.venv-stage3\Scripts\python.exe -B ElectroShield\modelado.py
```

El README pide Python 3.12 y `python -B ElectroShield/modelado.py` (`modelo_historico/README.md:3-8`). Se usó `.venv-stage3`, que tiene las versiones de `modelo_historico/requirements.txt`.

- Python: `3.12.14`; salida: código `0`; duración: `29.5 s`.
- Semilla: `42`.
- Datos: original `99f8fd31…`; particiones `7c2b9260…`; `train_model.py` `83c230e2…`.
- Código actual: `modelado.py` `bd819303…`.
- Exclusión: 5 series vacías; train 29 656, validation 6 354, test 6 357.
- Características: 8 (`media_total`, `std_total`, `max_consumo`, `min_consumo`, `dias_cero`, `proporcion_faltante`, `ratio_caida`, `coef_variacion`).
- Familias: `caida`, `isolation`, `lightgbm`, `hibrido`; reserva interna del 20 % de train; árboles 100/150; híbrido con Isolation Forest fijo en 100.

Salida:

```text
caida None 0.06619758337738987
isolation 100 0.13483307687262575
lightgbm 150 0.326344794022471
hibrido 150 0.3177215723973119
```

| Familia | AP validation | ROC-AUC validation |
|---|---:|---:|
| caida | 0.06619758337738987 | 0.37934017416567833 |
| isolation | 0.13483307687262575 | 0.6226965839857986 |
| lightgbm | 0.326344794022471 | 0.7882461975858575 |
| hibrido | 0.3177215723973119 | 0.7841417299238375 |

**Comparación con la corrida anterior:** `validacion.csv` (`233a6aef…`), `seleccion.joblib` (`c2f816c8…`) y `requirements.txt` (`9c55190b…`) quedaron byte a byte idénticos. `corridas.json` (`9d0773c1…`) cambió solo en `hashes.modelado.py` (`00158b76…` → `bd819303…`), como era esperable por el cambio de scoring; AP/ROC, parámetros y `seleccion: "lightgbm"` no cambian. Las AP/ROC recalculadas desde `validacion.csv` coinciden con `corridas.json`; la diferencia máxima al releer el CSV es `1.11e-16` (redondeo decimal).

## 2. Hallazgos

| # | Hallazgo | Evidencia (archivo y línea) | Impacto | Resultado de la prueba |
|---|---|---|---|---|
| 1 | No hay cruces de `CONS_NO` entre train, validation y test. | `train_model.py:35-36` rechaza IDs vacíos/duplicados; `:49-53` exige una partición por ID; `:74-78` exige igualdad exacta de IDs y FLAG; `modelado.py:85-86` verifica índice único, alineación y conteos; `:93` verifica disjunción. | Sin fuga por identificador. | Intersecciones: train∩validation=0, train∩test=0, validation∩test=0; IDs duplicados=0; conteos 29 656 / 6 354 / 6 357. |
| 2 | `FLAG` y `CONS_NO` no son variables predictoras. | `train_model.py:83-97` solo agrega ocho estadísticas de lecturas; `modelado.py:88-89` afirma que `FLAG` y `CONS_NO` no están en `x`. | Sin fuga de etiqueta ni del identificador. | `x.columns` son solo las 8 características; `FLAG`/`CONS_NO` ausentes; renombrar el índice de IDs no cambia ninguna puntuación (igualdad exacta). |
| 3 | La imputación se ajusta solo con filas de entrenamiento. | `modelado.py:22-25` calcula medianas sobre el `x` recibido; `:105` usa `x.loc[inner]`; `:110` usa `x.loc[train]`; `:69` aplica las medianas guardadas. Las características de `train_model.py:83-97` son por fila, no transformaciones ajustadas globalmente. | Sin fuga por imputación ni escalado. | Medianas del artefacto = medianas de train, diferencia máxima `0.0`; medianas de validation difieren hasta `0.42`. Las 12 llamadas de ajuste usan solo subconjuntos de train (23 724 o 29 656 filas); 0 filas de validation/test. |
| 4 | Isolation Forest se ajusta solo con train (o con la reserva interna de train). | `modelado.py:27-32` ajusta el bosque; `:105` y `:110` le pasan solo `inner`/`train`. | Sin fuga no supervisada desde validation/test. | 6 ajustes de Isolation Forest: todos subconjunto de train; 0 filas de validation; 0 de test; 2 ajustes exactos sobre train completo. |
| 5 | Test no se usa para seleccionar parámetros, familias ni umbrales. | `modelado.py:87` excluye test de `x`; `:111-112` puntúa validation; `:117-120` selecciona por AP de validation; `modelo_historico/README.md:10-12`. | Test permanece reservado; la selección no está contaminada. | `test ∩ x.index = 0`; `test` no aparece en `validacion.csv`; `corridas.json` no contiene métricas de test; la familia seleccionada (`lightgbm`) tiene la mayor AP de validation (`0.32634`). |
| 6 | El scoring conserva el orden de fechas y la correspondencia ID-puntuación. | `score` valida el calendario y ordena antes de extraer características (`modelado.py:56-65`); la corrida comprueba que fechas y conjuntos son coherentes (`:83-86`); relee el artefacto y compara puntuaciones (`:121-123`). | Sin desalineación en la corrida ni en la API documentada. | Fechas monótonas; `dates` del artefacto = columnas de `raw`; índice de `validacion.csv` = `val`; al barajar columnas el resultado es idéntico (diferencia `0.0`); al barajar filas, la puntuación sigue al ID (diferencia `0.0`); renombrar IDs no cambia puntuaciones. |
| **F1** | **Resuelto:** la versión anterior de `score` no ordenaba ni validaba fechas. La versión actual exige el calendario exacto y ordena las columnas antes de `extract_features`. | `modelado.py:41-65` valida nombres/fechas, rechaza duplicados y exige claves exactas; `modelo_historico/README.md:14` documenta el contrato. | Ya no hay riesgo de que el orden de llegada cambie las puntuaciones. | `score` ordena las 1 034 fechas; con columnas barajadas (semilla 42) la diferencia es `0.0`. Rechaza fecha ausente, fecha extra, fecha imposible, duplicado exacto/normalizado y serie totalmente vacía con `ValueError`. |
| **F2** | El Writeup afirma 81.2 % de precisión con umbral 0.65; la corrida de etapa 3 no lo respalda. | Afirmación: `docs/WRITEUP_3_PAGINAS.md:18`. La etapa 3 registra AP/ROC, no precisión umbralizada. | Afirmación no trazable; puede sobreprometer desempeño en la sustentación. | Con `lightgbm` y umbral 0.65: validation 238/730 = **32.60 %** de precisión (recall 43.91 %); test post-hoc 232/741 = **31.31 %** (recall 42.80 %). La precisión@10 es 80 % (8/10); 81.25 % aparece como precisión@16 en validation, no como precisión al umbral 0.65. |

**Nota sobre test y exclusión:** la detección de las 5 series vacías se calcula sobre el conjunto completo (incluye test) con una regla determinista de ausencia total de lecturas, sin usar etiquetas ni parámetros ajustados. Está aceptada como política de etapa 2 y no interviene en la selección de familia, hiperparámetros ni umbral; no se considera fuga de selección.

## 3. Pruebas ejecutadas

- `python -B -m unittest tests.test_training_loader tests.test_scoring_dates -v`: **12 pruebas OK** (10 del cargador y 2 de scoring).
- `tests/test_scoring_dates.py:28-33` comprueba que columnas barajadas producen la misma puntuación y que coincide con `validacion.csv`.
- `tests/test_scoring_dates.py:35-42` comprueba que fecha ausente, fecha imposible, duplicado, columna extra y duplicado normalizado fallan con `ValueError`.
- Auditoría adicional: serie totalmente vacía, fecha extra válida, filas barajadas y renombrado de índice. Todos los casos inválidos fallan; los válidos conservan la puntuación.

### F2: precisión al umbral 0.65

1. Cargar `validacion.csv` y unir por `CONS_NO` con las etiquetas de validation.
2. Aplicar `score >= 0.65` a la columna `lightgbm`.
3. Contar TP/FP: 238 TP, 492 FP → `238/730 = 0.32603`.
4. Repetir en test (solo para auditar la afirmación, no para seleccionar): 232 TP, 509 FP → `232/741 = 0.31309`.
5. Verificar el origen del 81.2 %: no está en `corridas.json`, `validacion.csv` ni en el README de etapa 3. La precisión@10 es 80 %; la precisión@16 en validation es 81.25 %. Antes de corregir el Writeup, confirmar qué métrica y qué conjunto se querían reportar.

## 4. Conclusión

El pipeline actual de etapa 3 es metodológicamente correcto en los seis puntos revisados: no hay cruces de IDs, no usa `FLAG`/`CONS_NO` como predictores, ajusta imputación y Isolation Forest solo con train, reserva test y conserva orden/identificadores. La corrida documentada se reproduce; solo cambia el hash de `modelado.py` en `corridas.json` por la corrección de scoring.

F1 quedó resuelto en la versión actual y cubierto por regresión. Queda F2: la cifra de 81.2 % del Writeup no corresponde al umbral 0.65 de esta corrida. No se modificaron datos, particiones ni código en esta revalidación; la corrida regeneró los artefactos de `modelo_historico/`.

## 5. Artefactos de verificación

- `modelo_historico/corridas.json`: `9d0773c1…`, 11 entradas, `seleccion: "lightgbm"`.
- `modelo_historico/validacion.csv`: `233a6aef…`; `modelo_historico/seleccion.joblib`: `c2f816c8…`; `modelo_historico/requirements.txt`: `9c55190b…`.
- `C:\Users\leona\AppData\Local\Temp\opencode\es_stage3_audit_v2.json`: auditoría actual de cruces, características, imputación, scoring, calendario, test y métricas.
- `C:\Users\leona\AppData\Local\Temp\opencode\es_stage3_fit_audit.json`: registro de las 12 llamadas de ajuste y sus índices.
- `C:\Users\leona\AppData\Local\Temp\opencode\es_stage3_run_v2.log`: salida de la corrida actual.
