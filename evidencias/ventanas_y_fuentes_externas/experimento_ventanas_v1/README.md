# Experimento v1 · ventanas SGCC

Ejecución del protocolo preestablecido en `ventanas_y_fuentes_externas/PROTOCOLO_EXPERIMENTO_VENTANAS.md`: corte 2015-12-31, ventanas inclusivas 90/365 días, cohorte común, cobertura 90 % por mitad, LightGBM fijo y regla de caída. El script filtra test fuera de la construcción de características, ajuste, rankings y métricas. No se ejecuta selección de parámetros.

## Requisitos y comando

Desde la raíz `ElectroShield/`, use el entorno fijado de etapa 3 y ejecute:

```powershell
..\.venv-stage3\Scripts\python.exe ventanas_y_fuentes_externas/experimento_ventanas_v1/run_experiment.py --output-dir ventanas_y_fuentes_externas/experimento_ventanas_v1_reproduccion_YYYYMMDD
```

Use una ruta nueva para cada reproducción; el programa rechaza una carpeta de salida que ya exista y nunca sobrescribe artefactos. El programa comprueba que Python y todas las dependencias coinciden con `modelo_historico/requirements.txt`. Los datos SGCC y `datos_y_procedencia/particiones.csv` deben ser los archivos autorizados del proyecto; quedan identificados con SHA-256 en `manifest.json` y en metadatos por duración. `--resume-partial` solo aplica a una ejecución interrumpida sin manifest final y valida los modelos parciales antes de reutilizarlos.

## Archivos de salida

```text
experimento_ventanas_v1/
  run_experiment.py
  README.md
  manifest.json
  corte_2015-12-31/
    INFORME.md
    metricas_validation.csv
    elegibilidad_train_validation.csv
    cohorte_comun_train_validation.csv
    bootstrap_validation.json
    90d/
      modelo.joblib
      metadatos.json
      metricas_validation.json
      ranking_lightgbm_validation.csv
      ranking_regla_validation.csv
    365d/
      (los mismos productos, separados por duración)
```

Los rankings contienen un hash SHA-256 de CONS_NO en vez del ID legible y siguen siendo datos seudonimizados: acceso restringido al proyecto, no publicar. `manifest.json` guarda hashes de datos, particiones y artefactos/métricas protegidos antes y después para comprobar que no cambiaron.

## Reanudación de esta corrida

La corrida guardada en esta carpeta se completó en dos pasos: una interrupción después de guardar el modelo de 90 días por una ruta incorrecta al protocolo; luego se corrigió la ruta, se validó el modelo parcial de 90 días contra el protocolo, las medianas de train y parámetros fijados, y se reutilizó sin volver a ajustarlo mientras se ajustaba el modelo de 365 días. `manifest.json` distingue lo reutilizado y lo ajustado en la reanudación. Para reproducir toda la ejecución desde cero, use el comando con `--output-dir` anterior.
