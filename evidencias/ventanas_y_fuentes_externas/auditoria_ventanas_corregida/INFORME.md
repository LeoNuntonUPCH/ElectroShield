# Auditoría corregida de elegibilidad de ventanas SGCC

**Estado:** corrección de producto por el arrastre de faltantes por fecha señalado en la revisión independiente. No se entrenó ni puntuó ningún modelo. Los conteos de FLAG son descriptivos de la etiqueta fija SGCC, no métricas de detección.

## Corrección y representación de calendario incompleto

La versión anterior marcaba 12 filas como `ventana_calendario_incompleta` por el hueco del 2016-09-18, pero serializaba en `lecturas_ausentes_por_fecha` el desglose de la ventana completa calculada antes en el bucle. La corrección inicializa el desglose por ventana y usa **campo vacío** (nulo al leer CSV) tanto en `lecturas_ausentes_por_fecha` como en `dias_con_alguna_lectura_ausente` y `lecturas_ausentes_en_ventana` cuando falta una fecha de calendario. El vacío significa **no disponible/no calculable**, no “se comprobó y no hay lecturas faltantes”. Las fechas no observables permanecen explícitas en `fechas_calendario_ausentes`.

Las ventanas afectadas siguen clasificadas como incompletas: las 12 filas corresponden a dos cortes (2016-09-30 y 2016-10-31), dos duraciones (90 y 365 días) y tres coberturas (80 %, 90 % y 95 %). En ellas se mantienen cero elegibles y 42.367 registros excluidos por `fecha_calendario_sin_columna`. **Cero elegibles aquí no demuestra que existan cero hogares con lecturas**; el calendario de la ventana no permite evaluarlos conforme a la regla civil completa.

## Comparación exacta con productos anteriores

Los anteriores permanecen intactos en `ventanas_y_fuentes_externas/auditoria_ventanas/`. La comparación por clave `(duracion_dias, fecha_corte, cobertura_minima)` está en [COMPARACION_ANTERIOR.md](COMPARACION_ANTERIOR.md) y las 12 celdas individuales en [cambios_resumen.csv](cambios_resumen.csv).

- Cambiaron exactamente **12 celdas en 12 filas**, solo el campo `lecturas_ausentes_por_fecha`: pasa de un JSON obsoleto arrastrado de 365 fechas a campo vacío/no disponible.
- Las filas son los cortes 2016-09-30 y 2016-10-31 × duraciones 90/365 × coberturas 80/90/95 %.
- `resumen_elegibilidad.csv`: todos los demás campos, incluidos elegibilidad, exclusiones, motivos, FLAG y desglose por train/validation/test, son iguales.
- `comparacion_cohortes.csv`: sus **27 filas y todas sus columnas** son iguales; no cambiaron intersecciones ni proporciones.
- `metadatos.json` conserva hashes de datos/particiones, cortes y recuentos; se añadieron `python_version` y `pandas_version` para reproducibilidad.

La revisión de Hector recalculó independientemente dos cortes completos (2014-12-31 y 2015-03-31), ambas duraciones y los tres umbrales, y reprodujo los tres productos entregados. **No recalculó independientemente los nueve cortes fila por fila.** Su alcance está descrito en [REVISION_AUDITORIA_VENTANAS.md](../REVISION_AUDITORIA_VENTANAS.md).

## Reglas y alcance estadístico

Se preservan los nueve cortes candidatos del manifiesto original; las ventanas son inclusivas y usan únicamente lecturas de fecha menor o igual al corte. Se exigen ambos extremos observados y el mínimo de lecturas por mitad: 90 días se divide 45/45 y 365 días 182/183, con techo al calcular 80 %, 90 % y 95 %. Los umbrales son candidatos de sensibilidad, no estándares validados. NaN permanece faltante; cero medido sí cuenta como observación. La tabla por fecha registra recuentos de lecturas faltantes únicamente cuando el calendario de la ventana está completo.

Los conteos se desglosan por partición original para describir elegibilidad. No se calcularon métricas y no se usó test para seleccionar duración, atributos o parámetros. La cohorte común para 90/365 por corte y umbral permanece igual a la versión anterior.

FLAG no tiene una fecha individual de inspección verificada asociada a cada suministro. El estudio con SGCC mide asociación retrospectiva con FLAG; no demuestra predicción de un hallazgo futuro. Home B y Londres no se tratan como fuentes de etiquetas verificadas.

## Prueba de regresión

Se añadió `ventanas_y_fuentes_externas/test_regresion_auditoria_ventanas.py`. La prueba procesa secuencialmente una ventana completa con faltantes por fecha seguida de una ventana de calendario incompleto. Comprueba que el resultado incompleto no herede el JSON previo y repite la comprobación para las 12 combinaciones afectadas (dos cortes, dos duraciones, tres coberturas); además confirma que esos dos cortes cruzan el 18/09/2016. También inspecciona el manifiesto corregido y exige las 12 combinaciones con desglose no disponible, cero elegibles y exclusión por calendario. La generación corregida contiene una aserción que exige exactamente 12 filas incompletas y que todas tengan desglose no disponible.

Comando ejecutado desde la carpeta `ElectroShield/`:

```powershell
..\.venv-stage3\Scripts\python.exe -m unittest ventanas_y_fuentes_externas.test_regresion_auditoria_ventanas -v
```

Resultado: **3 pruebas OK**.

## Reproducción para otro equipo

La ejecución local usó Python **3.12.14**, pandas **3.0.1** y NumPy **2.3.5**. Las dependencias directas y versiones están fijadas en requirements.txt (no incluido en esta copia pública). Se recomienda Python 3.12.x; crear un entorno aislado e instalar esas dependencias. El script emplea `train_model.py` para validar fechas, etiquetas y la unión de datos con particiones.

El CSV SGCC no se distribuye con esta auditoría. Obtenerlo del repositorio de los autores o del custodio de datos **solo si la licencia, las condiciones de acceso y los permisos del proyecto autorizan ese uso**; si no, solicitar una copia aprobada al custodio. No redistribuir ni publicar el CSV ni identificadores sin autorización. La ruta debe apuntar a una copia local autorizada. Las particiones deben ser la copia acordada del proyecto y su SHA-256 debe coincidir con el manifiesto si se pretende reproducir exactamente estos resultados.

Comandos PowerShell completos desde una carpeta de trabajo indicada (ajustar `$workDir` y `$sgccCsv` a rutas locales autorizadas):

```powershell
 $workDir = 'C:\work\ElectroShield'
 $sgccCsv = 'D:\datos_autorizados\sgcc_original.csv'
Set-Location $workDir
py -3.12 -m venv .venv-auditoria
.\.venv-auditoria\Scripts\python.exe -m pip install -r ventanas_y_fuentes_externas\auditoria_ventanas_corregida\requirements.txt
.\.venv-auditoria\Scripts\python.exe ventanas_y_fuentes_externas\auditoria_ventanas\auditar.py `
  --data $sgccCsv `
  --partitions datos_y_procedencia\particiones.csv `
  --output-dir ventanas_y_fuentes_externas\auditoria_ventanas_repro_20261204
.\.venv-auditoria\Scripts\python.exe -m unittest ventanas_y_fuentes_externas.test_regresion_auditoria_ventanas -v
.\.venv-auditoria\Scripts\python.exe ventanas_y_fuentes_externas\comparar_auditoria_ventanas.py `
  --previous ventanas_y_fuentes_externas\auditoria_ventanas `
  --corrected ventanas_y_fuentes_externas\auditoria_ventanas_repro_20261204
```

`--output-dir` es obligatorio y debe ser una carpeta que todavía no exista; el script se detiene si ya existe para evitar sobrescribir evidencia. Cambiar el nombre de salida para cada reproducción. Para comparar una ejecución nueva con la evidencia anterior, usar el script comparador desde la misma carpeta de trabajo y escribir únicamente dentro de la carpeta nueva.

## Archivos de esta entrega

- `resumen_elegibilidad.csv`: 54 combinaciones corte/duración/cobertura.
- `comparacion_cohortes.csv`: 27 cruces de cohortes comunes y proporciones FLAG.
- `metadatos.json`: hashes de entrada, versiones y definición de la auditoría.
- `cambios_resumen.csv` y `COMPARACION_ANTERIOR.md`: diferencia exacta frente a productos previos.
- `requirements.txt`: dependencias directas fijadas.

Los productos son agregados y no contienen CONS_NO. Cualquier futura exportación a nivel de suministro requiere revisión de permisos antes de compartirla.
