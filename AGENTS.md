# Instrucciones para trabajar en ElectroShield

## Objetivo y alcance

ElectroShield es un prototipo académico que ordena suministros para revisión humana con un cupo K. Una alerta no confirma hurto. La validación en SGCC no demuestra utilidad, precisión ni probabilidad calibrada en otras poblaciones.

## Estructura

- `api.py`, `modelado.py`, `train_model.py`: API, puntuación y características.
- `index.html`, `panel_api.js`, `demostraciones.html`: interfaz principal y heurística separada.
- `docs/`: guías, resultados y Writeup; `ejemplos/`: CSV sintéticos.
- `evidencias/`: modelos guardados e informes por fase; `tests/`: pruebas.

Los artefactos de `evidencias/modelo_historico/` y `evidencias/ventanas_y_fuentes_externas/` son necesarios para la API. No moverlos ni sobrescribirlos sin actualizar rutas, documentación y pruebas. Conservar la trazabilidad de resultados anteriores.

## Datos y metodología

No añadir ni publicar datos originales SGCC, particiones individuales, rankings reales, identificadores o muestras externas sin comprobar permisos. Las celdas vacías no equivalen a consumo cero. La heurística local es distinta del modelo. Las etiquetas FLAG son retrospectivas y no deben presentarse como inspecciones futuras verificadas. No afirmar precisión para datos externos sin etiquetas y evaluación adecuada.

## Verificación

Desde la raíz, ejecutar `node tests/test_panel_api.cjs` y las pruebas Python afectadas, con las dependencias de `requirements-api.txt`. La demo histórica usa `ejemplos/demo_historica.csv` con K=2. La demo sintética de 90 días está en `ejemplos/demo_sintetica_90d.csv`. Las pruebas que necesitan datos privados deben informar su ausencia en lugar de inventarlos. Antes de cambiar rutas, comprobar API, frontend, exportación y enlaces de documentación.
