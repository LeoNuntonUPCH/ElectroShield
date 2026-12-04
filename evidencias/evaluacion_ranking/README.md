# Etapa 4 · Evaluación y ranking

Protocolo fijado el 3 de diciembre de 2026. Se compara el LightGBM seleccionado por AP en validación con la regla de caída de etapa 3. Se aplica el calendario y las medianas del artefacto guardado. Para cada suministro, la regla resta de uno la característica ratio_caida después de la imputación documentada. Antes de puntuar test se contrasta cada estrategia con el vector guardado de validación.

En test se excluye la única serie totalmente vacía documentada. El cupo principal es 100 y los secundarios son 50 y 200. La ordenación usa puntuación descendente y CONS_NO ascendente. Precisión divide los FLAG positivos recuperados por el cupo y cobertura los divide por todos los positivos elegibles. AP usa average_precision_score sobre todas las puntuaciones y agrupa los empates por nivel de puntuación.

## Consultas anteriores

REVISION_ETAPA3.md registra una consulta post hoc para auditar el Writeup. Al umbral 0,65 hubo 232 positivos entre 741 alertas en test (509 falsos positivos, precisión 31,31 %, cobertura 42,80 %). También se habían comprobado etiquetas y recuentos por partición, cruces de identificadores y ausencia total de lecturas para la exclusión. Los resultados previos de precisión@10 y @16 documentados corresponden a validación. La elección del modelo consta en corridas.json y precede a esta evaluación.

## Reproducción desde ML_pro

Primera ejecución:

    .\.venv-stage3\Scripts\python.exe -B ElectroShield/evaluacion_ranking/evaluar.py

Para reproducir con los mismos archivos y versiones, indicar un directorio nuevo:

    .\.venv-stage3\Scripts\python.exe -B ElectroShield/evaluacion_ranking/evaluar.py ElectroShield/evaluacion_ranking/replica

El registro contiene los hashes SHA-256 contrastados con la evidencia previa, las versiones, la exclusión y el protocolo. rankings.csv incluye ambos rankings completos y metricas.csv los seis cortes y AP.
