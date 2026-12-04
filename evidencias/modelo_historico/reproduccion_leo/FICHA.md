# Ficha de reproducción · Isolation Forest

- **Integrante:** Leo. Ejecución realizada por Codex a solicitud de Leo; interpretación propuesta para que Leo la revise y exprese con sus palabras.
- **Experimento:** reproducción aislada de Isolation Forest de etapa 3, sin cambiar la selección LightGBM.
- **Comando**, desde la carpeta que contiene `ElectroShield`:

  ```powershell
  & '.\.venv-stage3\Scripts\python.exe' -B 'ElectroShield\modelo_historico\reproduccion_leo\reproducir.py'
  ```

- **Configuración:** semilla 42; ocho características sin FLAG ni identificador; medianas ajustadas en cada conjunto de ajuste; reserva interna estratificada de 20 % de train; ensayo de 100 y 150 árboles, selección por AP interna y ajuste final con train completo. Isolation Forest usa 100 árboles, `max_samples=auto`, `contamination=auto`, `n_jobs=1` y los demás parámetros registrados en `resultado.json`.
- **Recuentos:** 29 656 train y 6 354 validation elegibles; 23 724 para ajuste interno y 5 932 para reserva interna. Cuatro series vacías se excluyeron entre train y validation (3 y 1). Las 6 358 filas de test se descartaron antes de analizar sus lecturas. La quinta serie vacía del conjunto completo está documentada en la revisión previa; no se inspeccionó test para verificarla aquí.
- **Resultado en validation:** AP 0,13483307687262575 y ROC-AUC 0,6226965839857986. Coinciden exactamente con `../corridas.json` en las cifras registradas; diferencias: 0 para ambas. La selección interna también reproduce AP 0,13127114097316547 para 100 árboles y 0,1294262524637815 para 150.
- **Comparación documentada:** la regla de caída obtuvo AP 0,06619758337738987 y ROC-AUC 0,37934017416567833 en validation, según `../corridas.json`.
- **Interpretación propuesta para Leo:** «En esta validación, Isolation Forest ordenó mejor los suministros con FLAG positivo que la regla de caída y obtuvo mayor precisión promedio. Eso no significa que cada anomalía sea hurto confirmado ni demuestra su desempeño en otros datos. La selección del proyecto sigue siendo LightGBM».
- **Comprobaciones:** pertenencia de IDs a train/validation; ajuste solo con train; sin FLAG en características; resultados y métricas únicamente en la reserva interna o validation; parámetros y versiones coincidentes con la corrida documentada; hashes de datos, particiones y artefactos protegidos iguales antes y después. La lectura secuencial de test solo permite descartar sus filas por identificador; no calcula características, puntuaciones ni métricas sobre ellas. Los controles pasaron en la ejecución que generó `resultado.json`.
- **Evidencia:** `reproducir.py`, `resultado.json`, `../corridas.json`, `../README.md`, `../../modelado.py` y `../../datos_y_procedencia/particiones.csv`.
- **Entorno:** Python 3.12.14, scikit-learn 1.9.1 y versiones completas en `resultado.json`; asistencia de Codex. No se identifica un modelo de IA porque no está disponible de forma verificable en el entorno de ejecución.
- **Revisor:** pendiente de asignación.

El primer intento terminó antes de entrenar por una diferencia de separadores de ruta en Windows; se corrigió el ejecutor y la ejecución documentada finalizó con código 0. No se ejecutó el programa principal `modelado.py`.
