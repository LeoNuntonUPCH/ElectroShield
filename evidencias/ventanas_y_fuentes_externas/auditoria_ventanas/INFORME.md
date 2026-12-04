# Manifiesto de elegibilidad para ventanas SGCC

> **Versión anterior preservada.** La revisión independiente detectó un arrastre en `lecturas_ausentes_por_fecha` para las ventanas de calendario incompleto. Consulte el [informe corregido](../auditoria_ventanas_corregida/INFORME.md) y la [comparación exacta](../auditoria_ventanas_corregida/COMPARACION_ANTERIOR.md). Los productos de esta carpeta son la base de comparación y no fueron modificados.

**Tipo de trabajo:** auditoría descriptiva de disponibilidad; no se entrenó, ajustó ni puntuó ningún modelo. Los recuentos de FLAG describen asociación retrospectiva con la etiqueta guardada y no miden eficacia predictiva.

## Fuentes y alcance

Se reutilizaron en modo lectura `data/sgcc_original.csv`, `datos_y_procedencia/particiones.csv`, `train_model.py`, `modelado.py` y los documentos de etapa 8. El cargador validó el cruce exacto por CONS_NO/FLAG, los tres grupos, fechas únicas y lecturas finitas o vacías; luego ordenó cronológicamente las 1.034 columnas disponibles y aplicó la exclusión ya acordada de las cinco series sin lecturas. Se auditaron 42.367 suministros con alguna lectura. No se escribieron identificadores individuales en los resultados.

Los SHA-256 de datos y particiones se guardan en `metadatos.json` para identificar exactamente las entradas utilizadas. La partición original se conservó tal cual.

## Cortes y reglas

Se fijaron nueve fechas reproducibles: cierres trimestrales de 2014-12-31 a 2016-09-30, más el cierre de datos 2016-10-31. Cubren el periodo SGCC desde el comienzo de los datos hasta su último día disponible y permiten comparar cierres estacionales. Para cada corte se examinó una ventana inclusiva terminada en la fecha de corte: `inicio = corte - (duración - 1 día)`. La auditoría no incluye los cientos de otros cortes diarios posibles; por ello no constituye un censo de todos los cortes ni identifica el mejor corte.

Duraciones: 90 días (45/45) y 365 días (182/183). Umbrales candidatos: 80 %, 90 % y 95 % de lecturas observadas **en cada mitad**, redondeando hacia arriba el mínimo requerido. También se exigió lectura presente en el primer y último día. Los umbrales son hipótesis de sensibilidad, no estándares validados. Cero medido cuenta como observación; una celda vacía es faltante y nunca se reemplaza por cero. Las lecturas posteriores al corte no entran en ningún cálculo.

El día 2016-09-18 no existe como columna en la fuente. Las ventanas 90/365 días que lo atraviesan se marcan `ventana_calendario_incompleta`, se reportan como no auditables y todos los suministros se excluyen por `fecha_calendario_sin_columna`. No se elimina ese día del denominador ni se crea una fecha o lectura sintética. En ventanas completas, `lecturas_ausentes_por_fecha` registra por fecha el número de celdas vacías; `fechas_calendario_ausentes` registra fechas sin columna. Los motivos de exclusión por suministro son mutuamente excluyentes con prioridad: fecha de calendario ausente, extremo faltante, cobertura insuficiente en una mitad.

## Resultados principales

Los archivos `resumen_elegibilidad.csv` y `comparacion_cohortes.csv` contienen todos los cortes y umbrales, incluyendo recuentos total, FLAG=0/1 y train/validation/test. La columna `test` es un desglose descriptivo de elegibilidad contra la partición existente: no se calcularon métricas de modelo ni se usó test para escoger cortes, duración, características o parámetros.

Ejemplos al umbral candidato de 90 %:

| Corte | Periodo de 90 días | Elegibles 90 d (FLAG=1/0) | Periodo de 365 días | Elegibles 365 d (FLAG=1/0) | Cohorte común | FLAG=1 común |
|---|---|---:|---|---:|---:|---:|
| 2015-03-31 | 2015-01-01–2015-03-31 | 27.316 (1.994/25.322) | 2014-04-01–2015-03-31 | 19.974 (1.486/18.488) | 19.330 | 7,47 % |
| 2015-12-31 | 2015-10-03–2015-12-31 | 23.544 (1.624/21.920) | 2015-01-01–2015-12-31 | 23.276 (1.566/21.710) | 22.988 | 6,75 % |
| 2016-03-31 | 2016-01-02–2016-03-31 | 39.933 (3.343/36.590) | 2015-04-02–2016-03-31 | 22.927 (1.581/21.346) | 22.299 | 6,92 % |
| 2016-06-30 | 2016-04-02–2016-06-30 | 40.296 (3.303/36.993) | 2015-07-02–2016-06-30 | 23.432 (1.587/21.845) | 22.992 | 6,71 % |

Al comparar poblaciones completas, la proporción FLAG=1 cambia entre duraciones y cortes: por ejemplo, en 2016-03-31 es 8,37 % para 90 días y 6,90 % para 365 días; en la cohorte común de ese corte es 6,92 %. En 2015-03-31, las proporciones son 7,30 % y 7,44 %, y 7,47 % en la cohorte común. Esto indica que la selección por cobertura y duración modifica quién entra y la mezcla de etiquetas; una comparación de modelos debería usar la misma cohorte por corte, sin inferir que una ventana sea superior a partir de estos conteos.

La sensibilidad al umbral es material. En el corte 2015-03-31, 90 días deja 28.307 elegibles al 80 %, 27.316 al 90 % y 26.377 al 95 %; 365 días deja 21.465, 19.974 y 17.634. En todos los casos más exigentes reducen la cohorte. En el primer cierre (2014-12-31), la ventana de 90 días solo tiene nueve elegibles a 90 % (seis train, uno validation, dos test), y ninguno a 95 %: no es suficiente para una comparación útil por grupo ni para cupos K como 50/100. La ventana anual en ese corte sí tiene 19.760 elegibles a 90 % (13.869 train, 2.949 validation, 2.942 test), con 1.443 FLAG=1. Recuentos bajos por corte/grupo deben revisarse en las tablas antes de cualquier protocolo.

El resumen audita siete fechas con calendario completo para ambas duraciones (2014-12-31 a 2016-06-30). Los cortes 2016-09-30 y 2016-10-31 no son calculables para ninguna duración por la fecha de calendario ausente. Las fechas omitidas fuera de los nueve cortes y cualquier otro intervalo que cruce el hueco quedan fuera de la auditoría.

## Comparación de cohortes

Para cada corte y umbral, la tabla de cohortes da IDs elegibles en ambas ventanas, solo en 90 días y solo en 365 días, además de recuentos y proporciones FLAG para cada población. La cohorte común (intersección de elegibles de ambas duraciones al mismo corte y umbral) es la propuesta de comparación justa del **efecto de cambiar duración**; debe fijarse antes de modelar, y su tamaño por train y validation debe comprobarse. Sus proporciones de FLAG también se incluyen. No se publican los IDs de ninguna cohorte.

## Limitación de etiqueta y uso de test

FLAG es una etiqueta fija del archivo SGCC. No hay una fecha individual de inspección verificada enlazada a cada suministro ni documentación suficiente del proceso individual de asignación. Por tanto, esta auditoría —y cualquier ensayo supervisado con esos datos— mide asociación retrospectiva con FLAG; no demuestra predicción de un hallazgo futuro, resultado confirmado de inspección o ausencia de irregularidad. No se empleó Home B ni Londres como fuente de etiquetas verificadas.

Aunque los conteos están desglosados por train, validation y test para describir el cruce con la partición acordada, **no se consultaron métricas de test**. No se recomienda escoger duración/atributos/parámetros por diferencias de FLAG en el test histórico; ya fue consultado en etapas anteriores y no representa una reserva nueva. Para comparar modelos, usar train y validation según protocolo previo, con la cohorte definida por adelantado. Una afirmación de predicción futura requiere resultados de inspección fechados después del corte, casos no inspeccionados tratados como desconocidos y una reserva temporal independiente.

## Reproducción

Desde `ElectroShield/`, con el entorno Python del proyecto:

```powershell
..\.venv-stage3\Scripts\python.exe ventanas_y_fuentes_externas/auditoria_ventanas/auditar.py
```

El script solo lee entradas, calcula máscaras de elegibilidad y prevalencias descriptivas y reemplaza los tres productos agregados de esta carpeta (`resumen_elegibilidad.csv`, `comparacion_cohortes.csv`, `metadatos.json`) al reproducirse. No llama `modelado.py`, no entrena, no puntúa y no modifica datos, particiones ni productos de etapas anteriores. Mantener precaución con cualquier futura tabla a nivel individual: CONS_NO requiere revisión de permisos antes de publicación.

## Propuesta para el equipo

**Propuesta:** revisar primero la intersección 90/365 al mismo corte y 90 % como análisis de sensibilidad central, sin declararlo estándar. Considerar varios cortes válidos y por estación, excluir del modelado cualquier ventana que cruce una fecha sin columna salvo que exista una fuente autorizada que resuelva ese calendario, y descartar comparaciones por grupo cuyo número de positivos no permita la métrica/K preacordada. Antes de entrenar, acordar con el equipo un corte y protocolo de selección solo con train/validation; no usar la proporción de FLAG de test para decidir. Ninguna duración queda seleccionada por esta auditoría.
