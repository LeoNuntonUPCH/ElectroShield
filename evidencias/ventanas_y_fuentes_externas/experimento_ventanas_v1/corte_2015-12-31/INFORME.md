# Resultado · experimento de ventanas cortas v1

## Qué se ejecutó

Se ajustó un LightGBM para cada duración con la configuración fijada en el protocolo, y se calculó la regla `1 - ratio_caida` en los mismos suministros. La comparación usa SGCC, corte inclusivo 2015-12-31, cobertura mínima 90 % por mitad, extremos presentes e intersección de elegibles de 90/365 días. Se usaron train para medianas/modelos y validation para métricas. No se generaron métricas ni puntuaciones de test.

Ventanas: 90 días 2015-10-03–2015-12-31; 365 días 2015-01-01–2015-12-31. Las columnas de entrada terminan en el corte.

Ejecución de modelos: duraciones ajustadas en esta corrida [365]; modelos recuperados de la ejecución parcial previa y validados contra protocolo/train [90].

## Cohorte

| Partición | N | FLAG=1 | FLAG=0 | Prevalencia FLAG=1 |
|---|---:|---:|---:|---:|
| train | 16,100 | 1,083 | 15,017 | 6.73% |
| validation | 3,452 | 232 | 3,220 | 6.72% |

## Validation frente al FLAG almacenado

| Alternativa | N elegible | FLAG=1/0 | Prevalencia FLAG=1 | FLAG=1 top100 | Precision@100 | Cobertura FLAG=1@100 | AP | Empate en límite (n; FLAG=1) | Rango FLAG=1 top100 por empates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 90 días · LightGBM | 3,452 | 232/3,220 | 6.72% | 39 | 0.390 | 0.168 | 0.19788 | 1; 0 | 39–39 |
| 90 días · Regla de caída | 3,452 | 232/3,220 | 6.72% | 2 | 0.020 | 0.009 | 0.06109 | 318; 7 | 0–7 |
| 365 días · LightGBM | 3,452 | 232/3,220 | 6.72% | 38 | 0.380 | 0.164 | 0.22690 | 1; 0 | 38–38 |
| 365 días · Regla de caída | 3,452 | 232/3,220 | 6.72% | 2 | 0.020 | 0.009 | 0.05528 | 234; 5 | 0–5 |

La tabla informa asociación/orden frente a `FLAG`; `FLAG=1` no se denomina hallazgo confirmado. AP se calculó con las puntuaciones sin redondear. La ordenación top100 es puntuación descendente, luego CONS_NO convertido a texto, espacios exteriores recortados y mayúsculas (sin quitar ceros iniciales). El rango en la última columna solo refleja posibles elecciones dentro del empate que cruza K; el resultado principal sigue el desempate normalizado.

### ¿LightGBM supera a la regla?

- **90 días:** ΔAP=+0.13679; Δprecision@100=+0.370; Δcobertura FLAG=1@100=+0.159 (LightGBM menos regla). La comparación es descriptiva en esta validación; no cambia el protocolo ni escoge una duración de producción.
- **365 días:** ΔAP=+0.17161; Δprecision@100=+0.360; Δcobertura FLAG=1@100=+0.155 (LightGBM menos regla). La comparación es descriptiva en esta validación; no cambia el protocolo ni escoge una duración de producción.

### Incertidumbre

Se usó bootstrap pareado por suministro, con reemplazo, 2,000 réplicas, semilla 42; la misma muestra de IDs se aplicó a las cuatro alternativas. Los intervalos percentiles del 95 % y las diferencias pareadas están en `bootstrap_validation.json`. Cuantifican variación muestral frente a esta cohorte y estos FLAG; no corrigen sesgo de selección ni incertidumbre de etiqueta.

## Exclusiones e imputación

Los motivos por duración y split constan en `elegibilidad_train_validation.csv`; los dos modelos usan la intersección común descrita arriba. Las medianas se ajustaron por duración únicamente con train y se aplicaron a validation. El recuento de características imputadas está en cada `metadatos.json` y en el manifest.

## Artefactos y protección de evidencia

Cada duración tiene su propio `modelo.joblib`, `metadatos.json` y rankings de validation dentro de su carpeta. El modelo previo de etapa 3, las particiones, datos originales y métricas/rankings de etapa 4 se hashearon antes y después; igualdad: **sí**. Los rankings guardan hashes SHA-256 de ID, no CONS_NO en claro; trátelos igualmente como datos seudonimizados de acceso restringido.

## Limitaciones y siguiente paso

FLAG no está enlazado con una fecha individual verificada de inspección. Además, se desconoce cuándo se asignó cada etiqueta respecto al corte. Estos resultados no prueban predicción de un hallazgo futuro, desempeño de inspección ni ausencia de fuga temporal de etiqueta. No son evidencia de hurto ni de causalidad.

Home B y Londres no se usaron como etiquetas ni como validación supervisada. Para datos externos se necesitan series autorizadas con unidad, cadencia, zona horaria, calendario y faltantes verificados; y etiquetas de inspección con fecha, resultado auditado, definición común y registro de casos no inspeccionados como desconocidos, además del proceso de selección de inspecciones. Hasta entonces, cualquier puntuación externa sería técnica/exploratoria, no precisión de detección.

Reanudación ejecutada desde `ElectroShield/`: `..\.venv-stage3\Scripts\python.exe ventanas_y_fuentes_externas/experimento_ventanas_v1/run_experiment.py --resume-partial`. La primera ejecución se interrumpió después de guardar el modelo 90d por una ruta incorrecta al protocolo; tras corregirla, se validó y reutilizó ese modelo parcial y se ajustó 365d. Los hashes de cierre de ambos modelos están en `manifest.json`.
