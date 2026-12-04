# Visualización de ranking

Abrir `visualizacion_ranking.html` en un navegador. La página es independiente de `index.html` y no ejecuta modelos ni conecta FastAPI.

Las cifras corresponden a test: `resultados/metricas.csv` contiene numeradores, denominadores, precisión, cobertura y empates; `resultados/registro.json` documenta 6.357 suministros, K principal 100 y orden por puntuación descendente y CONS_NO ascendente. Los seis cortes tienen 542 positivos elegibles. Los empates de la regla de caída cruzan los cortes K=50, 100 y 200 y se resuelven por CONS_NO ascendente.

Hector informó en el chat una revisión técnica de los tres artefactos, sin declarar aprobación humana. Se contrastaron los valores con metricas.csv y los IDs y el orden con rankings.csv. No se recalcularon métricas de test para actualizar esta vista.

La consulta previa post hoc de test está documentada en `README.md` y `../modelo_historico/REVISION_ETAPA3.md`. La evaluación es independiente de la heurística local del panel, que no está conectada al modelo entrenado.
