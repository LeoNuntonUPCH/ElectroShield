# Etapa 4 · Evaluación y ranking — sección propuesta

## Protocolo

El protocolo declarado para la evaluación compara el LightGBM sin puntuación de anomalía seleccionado por AP en validación con la regla de caída de la etapa 3. El cupo principal es **K=100**; se consideran también **K=50 y K=200**. Los tres son capacidades supuestas para el proyecto, no capacidades confirmadas de una distribuidora. El orden es puntuación descendente y, en caso de empate, `CONS_NO` ascendente. Se informan precisión@K, cobertura de positivos@K y precisión promedio (AP). La elección del modelo y de los cupos no debe modificarse según los resultados de test.

El [README de etapa 4](README.md) registra ese protocolo como fijado antes de evaluar; los archivos disponibles no demuestran por sí solos cuándo se fijó en relación con la ejecución. El orden documentado aquí corresponde a esta evaluación; no acredita su integración en el panel ni en una API.

## Resultados comparativos

Elvis reportó la ejecución sobre los mismos 6.357 suministros elegibles para ambas estrategias. Hector reportó la revisión técnica de los tres artefactos, sin declarar aprobación humana adicional. Al contrastar las salidas guardadas se observaron los mismos identificadores, sin duplicados por estrategia, y los seis recuentos y el orden indicado. Los resultados son de **test**, no de visitas realizadas.

| Estrategia | K | Positivos / K | Precisión@K | Positivos / total de positivos | Cobertura@K | AP |
|---|---:|---|---|---|---|---|
| LightGBM sin anomalía | 50 | 36/50 | 72,00 % | 36/542 | 6,64 % | 0,3367 |
| LightGBM sin anomalía | 100 | 65/100 | 65,00 % | 65/542 | 11,99 % | 0,3367 |
| LightGBM sin anomalía | 200 | 112/200 | 56,00 % | 112/542 | 20,66 % | 0,3367 |
| Regla de caída | 50 | 2/50 | 4,00 % | 2/542 | 0,37 % | 0,0638 |
| Regla de caída | 100 | 2/100 | 2,00 % | 2/542 | 0,37 % | 0,0638 |
| Regla de caída | 200 | 3/200 | 1,50 % | 3/542 | 0,55 % | 0,0638 |

En cada fila, el numerador es el número de suministros con `FLAG=1` entre los K primeros del ranking. Para precisión@K el denominador es K; para cobertura@K es el total de suministros elegibles con `FLAG=1` en la partición evaluada. AP resume la relación precisión-cobertura a lo largo del ranking completo y no es una precisión para un cupo concreto. Las etiquetas del conjunto no representan visitas de campo realizadas por el equipo ni, por sí solas, confirmaciones de hurto.

Al aumentar el cupo de 50 a 100 y 200, LightGBM pasa de 36 a 65 y 112 positivos etiquetados: aumenta la cobertura, del 6,64 % al 11,99 % y al 20,66 %, mientras la precisión baja del 72 % al 65 % y al 56 %. Para la regla de caída los positivos son 2, 2 y 3, con una cobertura de 0,37 %, 0,37 % y 0,55 %. Los empates de la regla cruzan los tres cortes, por lo que los resultados de esos cortes dependen del desempate por `CONS_NO`. AP es la misma en los tres renglones de una estrategia porque resume todas sus puntuaciones, no solo las K primeras. Estas cifras no miden el efecto en una distribuidora ni demuestran rendimiento en campo.

## Alcance y limitaciones

La partición test ya tuvo una consulta previa al umbral 0,65 para auditar una afirmación anterior del Writeup, como documentan [REVISION_ETAPA3.md](../modelo_historico/REVISION_ETAPA3.md) y el [README de etapa 4](README.md). Por ello no debe describirse como una primera consulta completamente intacta. La selección de LightGBM consta en la validación de etapa 3; no se selecciona usando los resultados de test.

Los resultados de esta evaluación se calcularon por separado. Desde la fase 5, el flujo principal del panel envía el lote a la API, que utiliza el modelo LightGBM guardado; la heurística local y la simulación permanecen como flujos separados. La visualización de etapa 4 muestra resultados guardados y no ejecuta el modelo. Véase [el informe de integración](../integracion_y_pruebas/INFORME_INTEGRACION.md).

## Registro de afirmaciones y revisión humana

| Afirmación | Resultado o estado | Archivo de evidencia | Revisión humana |
|---|---|---|---|
| Protocolo: LightGBM frente a caída; K=100 principal, K=50 y 200 adicionales; orden y métricas | Registrado; anterioridad a la ejecución sin comprobante independiente identificado | [README de etapa 4](README.md), [registro.json](resultados/registro.json) | Pendiente de confirmar |
| Comparación de estrategias por K | Elvis reportó la ejecución; los seis numeradores y el orden concuerdan con los rankings guardados | [metricas.csv](resultados/metricas.csv), rankings.csv (no incluido en esta copia pública), [registro.json](resultados/registro.json) | Hector: revisión técnica informada por el usuario y en [VISUALIZACION.md](VISUALIZACION.md); sin aprobación adicional declarada |
| Consulta previa de test al umbral 0,65 | Documentada como auditoría post hoc | [REVISION_ETAPA3.md](../modelo_historico/REVISION_ETAPA3.md), [README de etapa 4](README.md) | Pendiente de confirmar |
| Panel y modelo | La evaluación se calculó por separado; el flujo principal del panel utiliza ahora la API y el modelo guardado. La heurística permanece separada. | [Informe de integración](../integracion_y_pruebas/INFORME_INTEGRACION.md), [VISUALIZACION.md](VISUALIZACION.md) | Verificación técnica documentada en etapa 5 |
| Leo: reproducción previa de Isolation Forest | Evidencia de etapa 3; interpretación propuesta, sin aprobación registrada | [FICHA.md](../modelo_historico/reproduccion_leo/FICHA.md) | Pendiente de asignación |
| Yhonaiker: reproducción previa de la regla de caída | Ejecución asistida registrada; interpretación pendiente de confirmación | [resultado.json](../modelo_historico/reproduccion_yhonaiker/resultado.json) | Pendiente de confirmar |
| Elvis | El usuario informa que generó la evaluación y reportó 65/100 frente a 2/100 | evaluar.py (no incluido en esta copia pública), [metricas.csv](resultados/metricas.csv), rankings.csv (no incluido en esta copia pública), [registro.json](resultados/registro.json), [README](README.md) | Hector informó una revisión técnica; sin aprobación adicional declarada |
