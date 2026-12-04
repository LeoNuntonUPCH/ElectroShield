# Informe de avances · fase 8

**Alcance:** consolidación documental de los pasos disponibles, desde el diagnóstico hasta el contrato y la presentación de resultados. No se ejecutaron nuevas pruebas ni se alteraron datos, particiones, código o modelos al preparar este informe. El responsable se identifica solo cuando consta en la evidencia; una tarea propuesta no acredita su ejecución ni aprobación humana.

## 1. Problema y alcance

La ruta histórica de la API exige las 1.034 fechas exactas del calendario SGCC: 2014-01-01 a 2016-10-31, sin 2016-09-18. Un CSV externo puede tener datos reales y aun así fallar por esquema, fechas, frecuencia o unidad. Además, cargar un archivo grande en memoria puede superar recursos disponibles, y una puntuación aislada no explica por sí misma qué debe revisar una persona. El diagnóstico inicial y sus alternativas están en [DIAGNOSTICO_Y_CONTRATO.md](DIAGNOSTICO_Y_CONTRATO.md); el antecedente de integración histórica y las limitaciones de entrega están en [REVISION_FINAL.md](../entrega_y_revision/REVISION_FINAL.md).

## 2. Cambios implementados y pruebas disponibles

| Cambio | Archivos | Prueba o evidencia y límite |
|---|---|---|
| Ruta histórica conservada y ruta experimental con 1.034 días consecutivos, metadatos de fuente, unidad, zona y corte; exclusiones por cobertura y extremos. | [api.py](../../api.py), [modelado.py](../../modelado.py), [README](README.md) | [test_ventana.py](../../tests/test_ventana.py) y [test_api.py](../../tests/test_api.py): el README reporta 4 y 7 pruebas aprobadas. La paridad usa datos sintéticos; no demuestra transferencia. |
| Selector de ruta histórica/experimental en la Mesa; formulario de metadatos, errores, resultados y exportación que identifican el contrato experimental. | [panel_api.js](../../panel_api.js), [index.html](../../index.html) | [test_panel_api.cjs](../../tests/test_panel_api.cjs) contiene pruebas con respuestas controladas; el README reporta su aprobación. No demuestra una petición real externa conforme por la ruta experimental. |
| Presentación del resultado con lista, curva y resumen; para el modo experimental se muestran fuente declarada, contrato, unidad, zona, corte y advertencia de rendimiento. | [panel_api.js](../../panel_api.js), [test_panel_api.cjs](../../tests/test_panel_api.cjs) | Inspección del código y prueba controlada reportada; no acredita comprensión del usuario ni validación de campo. |
| Preparación por lectura secuencial de una muestra limitada de LCL y corrección exploratoria del límite temporal. | [preparar_lcl.py](preparar_lcl.py), corregir_semana_lcl.py (no incluido en esta copia pública), [CORRECCION_SEMANA_LCL.md](CORRECCION_SEMANA_LCL.md) | Auditoría de dos suministros durante siete días; no es un cargador general por bloques de la API. |

La API usa `archivo.file.read()` en la ruta experimental y lee la carga completa en la histórica ([api.py](../../api.py)); **no hay procesamiento general por bloques ni límite seguro de archivo demostrado**. El cliente tiene un plazo configurado de diez minutos ([panel_api.js](../../panel_api.js)); no equivale a capacidad validada para archivos grandes.

## 3. Fuentes y preparación

**SGCC.** Conjunto histórico de consumo de China, 2014-01-01 a 2016-10-31 y 1.034 columnas de fechas. Se ordenan las fechas, se excluyen series totalmente vacías y se imputan características indefinidas con medianas de train. La evaluación con `FLAG` corresponde a la población SGCC; test tuvo una consulta previa. Procedencia, perfil y dudas de etiqueta/redistribución: [INFORME_DATOS.md](../datos_y_procedencia/INFORME_DATOS.md), [corridas](../modelo_historico/corridas.json), [resultados de etapa 4](../evaluacion_ranking/resultados/metricas.csv). El lote local `datos_prueba/sgcc_real_50_train.csv` es un subconjunto de train preparado para pruebas; su uso no constituye una evaluación independiente.

**Low Carbon London (LCL).** La fuente descrita por UK Power Networks comprende hogares de Londres entre noviembre de 2011 y febrero de 2014, con kWh por media hora. Se leyó un prefijo de 100.000 filas de la copia local y se seleccionaron dos hogares para el 1–7 de febrero de 2013. El diario corregido suma los intervalos de fin de sello bajo GMT para esa semana; el cotejo con 4TU confirmó directamente los 48 valores y marcas de un hogar en un día. Los 13 totales restantes extienden esa convención como hipótesis limitada; faltan confirmación de todo el archivo, cambios de hora y verificación de duplicados fuera del prefijo. Identidad de la copia por firma del proveedor no verificada. La muestra de siete días fue rechazada con `VENTANA_INVALIDA` en el ensayo reportado, antes de puntuar. Véanse [README](README.md), [revisión de marcas](REVISION_MARCAS_LCL.md), [corrección](CORRECCION_SEMANA_LCL.md) e [informe de preparación](INFORME_PREPARACION_EXTERNA.md). No hay etiquetas de hurto verificadas para esta prueba: no se puede calcular precisión de detección.

**Home B (Smart\*).** En la carpeta local hay lecturas de 2014–2016 de una vivienda; los `SUMMARY` indican `use [kW]`, no energía diaria ya confirmada. Se creó una copia provisional con el calendario histórico SGCC y 1.034 columnas: 925 días calculados suponiendo intervalos de 30 minutos, 103 suponiendo intervalos de un minuto y seis vacíos; 2016-09-18 se omite por el contrato histórico. La conversión supone que kW representa potencia media por intervalo: esa semántica, la zona y la convención temporal siguen sin confirmar. La imagen aportada por el usuario muestra que la Mesa devolvió para `HomeB` un puesto 1 y una puntuación visual 0,860 con K=1; es evidencia de la respuesta observada en la interfaz, no una validación independiente de la conversión ni del modelo. El CSV no satisface el calendario consecutivo del modo experimental y no se ha demostrado una petición real conforme a ese modo. La fuente no aporta una etiqueta de hurto verificada para esta prueba: no se puede calcular precisión. Evidencia local: auditoría provisional (no incluido en esta copia pública), preparador (no incluido en esta copia pública) e [informe de ruta](INFORME_RUTA_EXPERIMENTAL.md). **No considerar `meter1` y `meter2` como viviendas distintas sin comprobar su relación.**

## 4. Registro de afirmaciones

| Afirmación | Evidencia | Resultado | Estado | Responsable |
|---|---|---|---|---|
| Contrato experimental | [README](README.md), [test_ventana.py](../../tests/test_ventana.py) | Cuatro pruebas sintéticas reportadas aprobadas | Implementado; transferencia no validada | Autor individual pendiente de confirmar |
| Formulario y exportación experimental | [panel_api.js](../../panel_api.js), [test_panel_api.cjs](../../tests/test_panel_api.cjs) | Comportamiento implementado; pruebas controladas reportadas | Revisión visual integral pendiente | Autor individual pendiente de confirmar |
| LCL no cumple la ventana | [README](README.md), auditoría de corrección (no incluido en esta copia pública) | Semana real de siete días; rechazo 422 reportado | Preparación exploratoria, sin ranking del modelo | Revisión de marcas atribuida a Hector en [REVISION_MARCAS_LCL.md](REVISION_MARCAS_LCL.md); aprobación no registrada |
| Home B mostrado en la Mesa | Captura aportada por el usuario; auditoría (no incluido en esta copia pública) | Una fila mostrada, puesto 1 y 0,860 | Observación reportada; conversión provisional | Preparación asistida por Codex; revisión humana pendiente |
| Desempeño con etiquetas | [corridas de etapa 3](../modelo_historico/corridas.json), [métricas de etapa 4](../evaluacion_ranking/resultados/metricas.csv) | Métricas históricas de SGCC | Evaluación SGCC, no evaluación externa | Ejecución registrada por Codex; revisión humana según registros de cada etapa |

## 5. Qué se ha demostrado y qué no

1. **Archivo aceptado:** la captura de Home B muestra una respuesta de la Mesa histórica; no hay evidencia en este informe de aceptación del lote por la ruta experimental. LCL semanal fue rechazado por ventana insuficiente.
2. **Ranking producido:** la captura muestra un único suministro, HomeB, en posición 1. No es una comparación entre viviendas. Las pruebas del contrato incluyen datos sintéticos.
3. **Desempeño con etiquetas:** hay métricas registradas para SGCC en validation y test; no hay precisión calculable para Home B o LCL sin etiquetas de resultado verificadas.
4. **Validación externa o inspecciones:** no se documenta validación de LightGBM en estas poblaciones ni inspecciones o hallazgos de campo realizados por el equipo. Aceptación o una puntuación no prueban exactitud ni probabilidad calibrada.

## 6. Guion de demostración

1. Abrir la Mesa con la API iniciada según [README](README.md). Para una demo reproducible de integración, cargar [success.csv](../integracion_y_pruebas/evidencias/success.csv): **es sintético**, pero utiliza el modelo guardado. Introducir K=2.
2. Mostrar recibidos, válidos, exclusiones y cupo aplicado; explicar que los dos puestos ordenan solo ese lote. Consultar las curvas y señalar huecos.
3. Exportar y cotejar identificadores y orden con [download_priorizacion_api.csv](../integracion_y_pruebas/evidencias/download_priorizacion_api.csv); la pantalla redondea, el CSV conserva la puntuación.
4. Como ejemplo externo exploratorio, solo si el equipo decide mostrarlo con advertencias, cargar la copia provisional Home B en la ruta histórica con K=1. Indicar que un único puesto no compara hogares, que la conversión y la transferencia no están validadas y que no demuestra hurto. La captura no demuestra descarga de su CSV.
5. Si el archivo no es compatible, leer el código de error; comprobar esquema, identificador, calendario, unidad y cobertura según la ruta. No cambiar fechas ni rellenar ausencias para superar la validación. LCL semanal se conserva como ejemplo de abstención, no como ranking LightGBM.

## 7. Pendientes antes de entrega

- Confirmar semántica de potencia, zona y límites de intervalos de Home B y contrastar su agregación con una referencia adecuada; repetir la prueba en navegador y exportar solo después de identificarlos como provisionales.
- Corroborar convención temporal LCL con el productor y ampliar el cotejo fuera del prefijo, incluidos cambios de hora; no inferir que toda la fuente fue verificada.
- Obtener datos externos apropiados y resultados de inspección verificables, definir separación por suministro y tiempo, evaluar transferencia y sesgo de exclusión por cobertura antes de afirmar precisión.
- Probar la ruta experimental y exportación con un lote real **conforme**, registrar evidencia y revisar comprensión de la interfaz con usuarios. Demostrar procesamiento seguro de archivos grandes antes de prometerlo.
- Comprobar [entrega y enlaces de etapa 7](../entrega_y_revision/INFORME_ENTREGA_Y_ENLACES.md), URL, permisos, plantilla, formato y alcance de los datos compartidos. Los enlaces a `datos_prueba/` son locales al espacio de trabajo y no necesariamente estarán en el paquete; no publicar datos o identificadores sin comprobar permisos.
- Confirmar responsables y revisiones humanas por cada cambio y mantener la distinción entre pruebas sintéticas, datos históricos y mediciones externas.
