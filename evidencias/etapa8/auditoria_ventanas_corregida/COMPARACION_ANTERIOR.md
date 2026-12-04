# Comparación de auditoría anterior y corregida

La comparación se realizó por fila `(duracion_dias, fecha_corte, cobertura_minima)` y por campo.
Cambios en resumen: **12 celdas**, en **12 filas**.
Campo cambiado: `lecturas_ausentes_por_fecha` únicamente. Las 12 filas son los cortes 2016-09-30 y 2016-10-31, ambas duraciones (90 y 365 días) y los tres umbrales (80 %, 90 %, 95 %).
Antes, esos campos heredaban el JSON de faltantes de la última ventana completa. Ahora están vacíos (campo CSV vacío) porque las fechas reales del calendario son incompletas y no se puede calcular un desglose fiable.

| Corte | Duración | Umbral | Valor anterior | Valor corregido |
|---|---:|---:|---|---|
| 2016-09-30 | 90 | 80% | JSON arrastrado | vacío (no disponible) |
| 2016-09-30 | 90 | 90% | JSON arrastrado | vacío (no disponible) |
| 2016-09-30 | 90 | 95% | JSON arrastrado | vacío (no disponible) |
| 2016-09-30 | 365 | 80% | JSON arrastrado | vacío (no disponible) |
| 2016-09-30 | 365 | 90% | JSON arrastrado | vacío (no disponible) |
| 2016-09-30 | 365 | 95% | JSON arrastrado | vacío (no disponible) |
| 2016-10-31 | 90 | 80% | JSON arrastrado | vacío (no disponible) |
| 2016-10-31 | 90 | 90% | JSON arrastrado | vacío (no disponible) |
| 2016-10-31 | 90 | 95% | JSON arrastrado | vacío (no disponible) |
| 2016-10-31 | 365 | 80% | JSON arrastrado | vacío (no disponible) |
| 2016-10-31 | 365 | 90% | JSON arrastrado | vacío (no disponible) |
| 2016-10-31 | 365 | 95% | JSON arrastrado | vacío (no disponible) |

Conteos de elegibilidad, motivos de exclusión y todas las celdas de `comparacion_cohortes.csv` permanecen idénticos.
Los metadatos incorporan las versiones de Python y pandas; diferencias de metadatos: `{"pandas_version": {"anterior": null, "corregido": "3.0.1"}, "python_version": {"anterior": null, "corregido": "3.12.14"}}`.
Los productos anteriores no fueron modificados.
