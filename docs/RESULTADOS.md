# Resultados e impacto

## Evaluación SGCC

La selección histórica de LightGBM obtuvo AP 0,3263 y ROC-AUC 0,7882 en validación. En una evaluación retrospectiva SGCC con K=100, 65 de los primeros 100 tenían `FLAG=1`, frente a 2/100 para la regla de caída. El conjunto de prueba ya había tenido una consulta previa; las cifras describen acuerdo con la etiqueta histórica, no inspecciones efectuadas por el equipo. [Metodología y métricas](../evidencias/evaluacion_ranking/README.md).

## Experimento de ventanas cortas

En una misma cohorte de validación y con K=100:

| Ventana | Alternativa | FLAG=1 en los 100 primeros | AP |
|---|---|---:|---:|
| 90 días | LightGBM | 39 | 0,19788 |
| 90 días | Regla de caída | 2 | 0,06109 |
| 365 días | LightGBM | 38 | 0,22690 |
| 365 días | Regla de caída | 2 | 0,05528 |

La fecha de asignación de `FLAG` frente al corte es desconocida y validation había sido consultada antes. La diferencia de un caso en el top 100 no establece una duración ganadora para producción. [Informe completo](../evidencias/ventanas_y_fuentes_externas/INFORME_PASO_5_VENTANAS.md) · [Trazabilidad](../evidencias/ventanas_y_fuentes_externas/NOTA_TRAZABILIDAD_EXPERIMENTO_VENTANAS_V1.md).

## Impacto económico

Los escenarios con tarifa, energía recuperable y costo de visita son **simulaciones**, no ingresos ni ahorros reales. Sus supuestos y horizonte están en [impacto y viabilidad](../evidencias/impacto_y_arquitectura/README.md); la validación en una distribuidora requiere resultados de inspecciones y costos observados.
