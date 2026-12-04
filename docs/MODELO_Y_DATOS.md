# Modelo y datos

El sistema seleccionó un modelo supervisado LightGBM para ordenar suministros según patrones del historial de consumo. Se entrenó y evaluó frente a la etiqueta histórica `FLAG` del conjunto SGCC; la fecha y el procedimiento individual de esa etiqueta no están suficientemente documentados. Una predicción no es un hallazgo de inspección.

## Preparación

Cada fila representa un suministro y cada columna temporal una lectura diaria. `train_model.py` calcula media, desviación estándar, máximos, mínimos, días con cero observado, proporción de faltantes, relación entre las mitades y coeficiente de variación. Las lecturas vacías no se convierten en cero. Las características indefinidas se imputan con medianas ajustadas en entrenamiento; las series sin lecturas se excluyen.

## Versiones disponibles

- **Histórica:** LightGBM entrenado con SGCC y el calendario guardado de 1.034 fechas. Su artefacto está en [seleccion.joblib](../evidencias/modelo_historico/seleccion.joblib).
- **90 días:** modelo experimental con su propio [artefacto](../evidencias/ventanas_y_fuentes_externas/experimento_ventanas_v1/corte_2015-12-31/90d/modelo.joblib). La demo fija exige sus fechas SGCC; la ruta externa admite 90 días consecutivos, cobertura y metadatos declarados, y no cuenta con validación externa.
- **Heurística local:** demostración separada basada en reglas; no utiliza LightGBM y puede tratar faltantes como cero. No equivale a una evaluación del modelo.

La fuente original SGCC y las particiones individuales no están incluidas en este repositorio; véase el [perfil de datos](../evidencias/datos_y_procedencia/INFORME_DATOS.md) y el [alcance público](ALCANCE_DATOS_PUBLICOS.md). Home B y Low Carbon London requieren preparación y comprobación de unidades y tiempos. No hay precisión validada para esas fuentes.

Más detalle: [resultados](RESULTADOS.md), [Writeup editable](WRITEUP_3_PAGINAS.md) y [evidencias del experimento](../evidencias/ventanas_y_fuentes_externas/INFORME_PASO_5_VENTANAS.md).
