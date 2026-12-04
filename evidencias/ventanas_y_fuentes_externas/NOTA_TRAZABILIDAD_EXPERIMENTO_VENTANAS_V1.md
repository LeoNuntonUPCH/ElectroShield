# Nota de trazabilidad · experimento de ventanas v1

**Para:** Hector, revisión técnica  
**Preparada:** 2026-12-04  
**Alcance:** procedencia del ejecutor, reanudación del modelo de 90 días, diferencias entre informe/modelo serializado. No modifica los rankings ni las métricas de validation.

## Resumen

La huella SHA-256 del ejecutor actual es `328ab001133dfaba1b7c264cbe1ddca83fb2c04cc27503c231062ba96315ecc3`. En los metadatos guardados para 90 y 365 días se registró `e29e35e1f2eba8beb905328ddbcc99f2e1056a4f0b904978f98e525f9d68b4ff`. Por tanto, el ejecutor actual no es byte por byte la versión registrada al generar los artefactos.

Se identifican en el ejecutor actual cambios posteriores para aceptar `--output-dir` (líneas 136–139) y para escribir la huella del `modelo.joblib` en los metadatos (líneas 365–374). Estos cambios facilitan reproducir en una carpeta separada y dejar huella del modelo. No se conserva la copia exacta de código con SHA `e29e…`; no se reconstruyó desde el hash ni se presenta el ejecutor actual como equivalente byte por byte. Las búsquedas en el árbol del proyecto, el historial Git disponible y los dos ZIP locales no encontraron esa copia.

## Huellas SHA-256

| Artefacto / contenido | Hash registrado en metadatos 90d | Hash registrado en metadatos 365d | Nota |
|---|---|---|---|
| `data/sgcc_original.csv` | `99f8fd315626b1f729a9a03a97cb52ed097ab4d43e5771e21554c9e0c369b9b7` | Igual | Entrada |
| `datos_y_procedencia/particiones.csv` | `7c2b9260173ae57b8f6c4d491ad62d0e12ad9edfe4d93f5f97bf9e36ee18796b` | Igual | Entrada |
| Protocolo | `1140b11474517dbe811fb99a1405c68d35a7ed9ee4a61d243f346e470391dae6` | Igual | `PROTOCOLO_EXPERIMENTO_VENTANAS.md` |
| Ejecutor registrado | `e29e35e1f2eba8beb905328ddbcc99f2e1056a4f0b904978f98e525f9d68b4ff` | Igual | Hash recogido durante la ejecución según ambos metadatos |
| `train_model.py` | `83c230e2d1849fcc273509328c86aa0127bc6a2b5f8171db4ed1f31ffbbda045` | Igual | Código de preparación/características |
| `modelado.py` | `f42590eb3bf2d23bca3465c374c60a4ba2ea2ae367711616611d784b445828ac` | Igual | Código de puntuación |
| Revisión de auditoría | `b76f05962460aa36e69d7938f75ee13a781ddfe43c01f27dcff2bd01bbae4ccf` | Igual | `REVISION_AUDITORIA_VENTANAS.md` |
| `run_experiment.py` actual | `328ab001133dfaba1b7c264cbe1ddca83fb2c04cc27503c231062ba96315ecc3` | Igual | SHA-256 recalculado sobre el archivo actual |
| `90d/modelo.joblib` actual | `9e88e1a41353b8503726e55a47bb732f4359a51733f45f32c3c93ecd05f9ff73` | — | SHA-256 del artefacto entregado |
| `90d/modelo.joblib` reproducido por Hector | `6c93c0f87a6d8ee3356fae0557175793659046369589864af3600f6c9896fb43` | — | SHA-256 impreso por el comando de comparación en la revisión de Hector; la carpeta temporal fue retirada |
| `365d/modelo.joblib` actual | — | `c2adaebe4966e9e9c4d24d66d21ff4706eea19803646f2e97a6b7be6f07ceb2c` | SHA-256 actual |

Los hashes actuales de ambos modelos se añadieron después de la ejecución como `sha256_modelo_al_cierre` en cada metadato y como `modelos_sha256_al_cierre` en `manifest.json`. Son huellas de cierre recalculadas; no son hashes históricos registrados al entrenar. El `manifest.json` también contiene los hashes de `seleccion.joblib` de etapa 3, validación de etapa 3 y métricas/rankings de etapa 4.

## Reanudación del modelo de 90 días

La ejecución inicial guardó el modelo 90d y se detuvo al intentar resolver el protocolo desde una ruta incorrecta. Una vez corregida esa ruta, la reanudación encontró el modelo parcial y lo reutilizó; el 365d se ajustó en esa reanudación. El manifiesto consigna `duraciones_reutilizadas_de_ejecucion_parcial: [90]`, `duraciones_entrenadas_esta_ejecucion: [365]` y `reanudacion_de_ejecucion_parcial: true`.

Antes de reutilizar el parcial, el ejecutor verificó duración, corte, nombres de características, calendario esperado, medianas calculadas con train y parámetros LightGBM fijados. Para 90d, esas comprobaciones coincidieron; el modelo no se volvió a ajustar en la reanudación. No se usó test.

La reproducción local adicional cargó los dos bundles y volvió a puntuar solo los 3.452 casos elegibles de validation con `modelado.score`. La máxima diferencia absoluta contra las puntuaciones guardadas en cada ranking LightGBM fue `1.11e-16` para 90d y 365d. Esta comprobación confirma las puntuaciones de validation dentro de precisión numérica; no demuestra identidad binaria con el modelo que Hector entrenó de nuevo.

## Informe entregado y regeneración

El informe sobre el que se hizo la comparación local es el `corte_2015-12-31/INFORME.md` actualmente guardado. Regeneré en un directorio temporal un informe desde el generador del ejecutor actual, usando los CSV/JSON ya guardados; no reentrené ni reescribí el informe fuente. Para contrastar el escenario de Hector, usé la lista de duraciones de su manifest de reproducción (`[90, 365]` ajustadas, ninguna reutilizada); esto replica el texto que genera el código con ese estado, aunque la copia temporal exacta de Hector fue retirada. El diff observable muestra que la regeneración añade:

- una interpretación explícita de que LightGBM supera a la regla en validation y una tabla de intervalos individuales y diferencias pareadas del 95 %;
- el desglose tabular de exclusiones por duración y partición;
- una explicación ampliada de los motivos de exclusión y de las series vacías.

El informe almacenado, por su parte, contiene la procedencia de la reanudación y el comando `--resume-partial`; el generado con el manifest de Hector refleja que él ajustó ambas duraciones desde cero y termina con el comando genérico `run_experiment.py`. En su revisión, Hector confirmó que `INFORME.md` no coincidió byte por byte, pero no dejó el diff del informe. Por tanto, las diferencias de contenido arriba son las reproducidas localmente con el generador y los insumos guardados, no una afirmación de que se recuperó el archivo temporal exacto de Hector.

## Bytes frente a equivalencia de contenido

La huella SHA-256 identifica bytes serializados; la discrepancia entre `9e88e1…` (entregado) y `6c93c0…` (reproducido por Hector) prueba que los archivos no son idénticos, pero por sí sola no indica qué cambió ni invalida la equivalencia funcional. La salida de su comparación, preservada en el historial de la tarea de Hector, registra `same_keys`, `same_medians`, `same_params`, `same_model_text` y `same_feature_importance` como verdaderos. Su revisión también reporta el mismo ranking. La carpeta temporal fue retirada; el hash se recuperó del output de su comando de comparación en el historial, no de un artefacto que siga en el workspace.

La evidencia disponible debe leerse por separado:

1. **Identidad de bytes:** los hashes 90d `9e88e1…` (entregado) y `6c93c0…` (Hector) son diferentes.
2. **Configuración y transformaciones:** la reanudación verificó los parámetros y medianas de train del modelo parcial frente al protocolo/datos de train; Hector también comprobó igualdad de parámetros y medianas entre ambos bundles.
3. **Contenido/puntuación:** Hector comprobó igualdad de `booster_.model_to_string()`, importancia de características y ranking. La comprobación local reprodujo las puntuaciones guardadas de validation con diferencia máxima `1.11e-16`. Estas concordancias no convierten los archivos serializados en bytes idénticos.

## Pendientes para cerrar

- Hector: confirmar que el hash recuperado del output de su comando (`6c93c0…`) es el hash de su serialización 90d, y confirmar su procedencia tras retirar la carpeta temporal.
- Hector: si conserva el informe temporal regenerado o su diff, adjuntarlo; el archivo no está en el workspace ni en los ZIP revisados.
- Proyecto: conservar desde futuras ejecuciones una copia inmutable del ejecutor bajo su hash y registrar el comando real por ejecución. La versión exacta `e29e…` no está disponible en las fuentes consultadas.

## Fuentes locales

- `ventanas_y_fuentes_externas/experimento_ventanas_v1/manifest.json`
- `ventanas_y_fuentes_externas/experimento_ventanas_v1/corte_2015-12-31/{90d,365d}/metadatos.json`
- `ventanas_y_fuentes_externas/experimento_ventanas_v1/corte_2015-12-31/INFORME.md`
- `ventanas_y_fuentes_externas/INFORME_PASO_5_VENTANAS.md` (resumen local de la revisión comunicada por Hector)
- Historial de la tarea Codex titulada **Hector**, revisión del 2026-12-04: output del hash del modelo nuevo 90d y comparaciones de bundle/modelo; la salida temporal ya no está disponible.
- `ventanas_y_fuentes_externas/experimento_ventanas_v1/run_experiment.py`
