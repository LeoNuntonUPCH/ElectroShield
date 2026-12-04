# Revisión técnica de etapa 6 — impacto económico simulado

Fecha: 3 de diciembre de 2026. Revisión continuada con Codex a solicitud de Hector, a partir del informe parcial existente de OpenCode. Es una revisión técnica asistida; no consta aprobación humana y este documento no la atribuye.

Alcance: contrastar `impacto_y_arquitectura/simular.py`, `impacto_y_arquitectura/resultados.csv` y `impacto_y_arquitectura/README.md` con los resultados guardados de `evaluacion_ranking/resultados/`, recalcular la base y probar casos límite sin reentrenar, volver a puntuar el modelo ni modificar datos, particiones o artefactos.

Nota de contexto: `AGENTS.md`, `INFORME_CONTEXTO_CONTINUACION.md` y `PLAN_ElectroShield.md` se leyeron desde el ZIP de continuación porque no estaban extraídos en el árbol de trabajo. El original de `PLAN_ElectroShield.md` está en `ML_pro/`.

## Resultado general

No se encontraron errores aritméticos, de unidades ni de alineación de horizonte en el cálculo de etapa 6. La revisión original identificó un error en el simulador separado del panel: un costo de visita igual a cero se sustituía por 120. Elvis lo corrigió; véase la comprobación posterior al final de este informe. La afirmación de Elvis coincide con los entregables: con K=100, LightGBM tiene 65 FLAG=1 y caída 2; en el escenario base el beneficio neto es S/ 1 689,00 frente a −S/ 11 578,80, con una diferencia de S/ 13 267,80. Las observaciones siguientes son de presentación, trazabilidad y alcance del script, no correcciones de las cifras.

## Tabla de comprobaciones

| comprobación | resultado | evidencia | observación |
|---|---|---|---|
| Mismo K en ambas estrategias | Cumple | `simular.py:9` fija `K=100`; `resultados.csv` filas 2–7 muestran `k=100` y `visitas=100` en las seis filas; `registro.json:26` declara `K_principal=100` | El script exige que el K principal guardado sea 100 y detiene la ejecución si no coincide. |
| Mismo horizonte en ambas estrategias | Cumple | `simular.py:16` fija `DAYS=180`; `resultados.csv` filas 2–7 muestran `dias=180` en las seis filas | El horizonte se aplica a la energía; la tarifa es un precio unitario S//kWh y no requiere un horizonte propio. |
| Mismos supuestos intra-escenario | Cumple | `simular.py:11–15,43–50`; `resultados.csv` filas 2–7: en cada escenario ambas estrategias comparten `fraccion_recuperable`, `kwh_por_caso`, `dias`, `tarifa_pen_kwh` y `pen_por_visita` | Los escenarios varían recuperación, energía y costo de visita por diseño de sensibilidad; dentro de cada escenario no hay diferencias entre estrategias. |
| Positivos etiquetados contra métricas guardadas | Cumple | `metricas.csv:2,5`: LightGBM 65/100 y caída 2/100; `BORRADOR_WRITEUP.md:11–24` registra una revisión anterior de los rankings y los recuentos; `registro.json` consigna 6 357 suministros | El script comprueba `positives`, denominador K y `precision=positives/K`; no lee `rankings.csv`. Se conserva la evidencia previamente documentada; Codex no volvió a consultar ni recalcular el ranking individual de test. |
| Precisión, cobertura y positivos no confundidos | Cumple | `metricas.csv:2,5`: LightGBM precisión 65/100 = 65 %, cobertura 65/542 = 11,99 %; caída 2/100 = 2 %, cobertura 2/542 = 0,37 % | `precision` usa K como denominador; `cobertura` usa los 542 positivos elegibles. La simulación usa el numerador de FLAG=1, no la cobertura ni la precisión como si fueran visitas. |
| Fórmula y unidades | Cumple | `simular.py:46–50`; `README.md:9–11`; `resultados.csv` campos `energia_kwh`, `ingreso_pen`, `costo_visitas_pen` y `beneficio_neto_pen` | Fórmula aplicada: positivos × fracción × kWh/día × 180 días × S//kWh − K × S//visita. `casos_esperados` es una esperanza y puede ser fraccionario. |
| Subtotales, beneficio neto y diferencia | Cumple | `resultados.csv:2–7`; verificación independiente con `Decimal` sobre las seis filas: todos los campos y las tres diferencias coinciden | Base LightGBM: S/ 13 689,00 − S/ 12 000,00 = S/ 1 689,00. Base caída: S/ 421,20 − S/ 12 000,00 = −S/ 11 578,80. Diferencia: S/ 13 267,80. |
| Costo de todas las visitas consideradas | Cumple | `simular.py:49` usa `cost = K * unit_cost`, no `positives * unit_cost`; `resultados.csv` usa `visitas=100` y costos S/ 15 000, S/ 12 000 y S/ 9 000 | Se cobran las 100 visitas priorizadas aunque solo 65 o 2 tengan FLAG=1. Esto es coherente con el supuesto de una visita por suministro priorizado, incluidos los falsos positivos. |
| Energía y tarifa en el mismo horizonte | Cumple | `simular.py:16–17,47–48`; `README.md:15–21`; `index.html:112–117,357` | La energía usa 180 días y la tarifa es S//kWh. El panel aporta 180 días, S/ 0,78/kWh y S/ 120/visita como valores por defecto; el README los marca como ilustrativos y sujetos a contraste local. |
| Supuestos sin fuente externa identificados | Cumple con observación | `README.md:13–21` denomina la tabla “Supuestos ilustrativos”; 1–3 kWh/día y 50–100 % de recuperación se declaran hipótesis; S/ 0,78 y S/ 120 se atribuyen al simulador del proyecto, no a una fuente peruana | La trazabilidad es suficiente para un escenario, pero la tarifa y el costo no tienen una fuente externa verificable; La aclaración posterior del README ya dice expresamente que carecen de fuente externa verificada. |
| FLAG positivo relacionado con recuperación económica | Cumple con observación | `README.md:11` explica que los casos recuperables son positivos etiquetados × fracción supuesta, que FLAG es una etiqueta histórica SGCC y que no hay observaciones de inspección, recuperación o cobro | El supuesto está explicado, pero no está validado empíricamente: 65/2 son etiquetas de test, no casos confirmados ni visitas. La fracción 50–100 % es una hipótesis de sensibilidad. |
| La proyección no se presenta como recuperación real | Cumple con observación | `README.md:1–3,11,21` usa “simulado”, “estimado”, “supuesto” y aclara que no hay inspecciones, recuperación ni cobro; `README.md:49` separa la simulación del flujo del panel | La narrativa es correcta. En el CSV aislado, `ingreso_pen`, `energia_kwh` y `beneficio_neto_pen` no llevan el sufijo `_simulado`; podrían leerse como dinero o energía realmente recuperados. No es un error de cálculo. |
| Reproducibilidad del cálculo | Cumple | Codex ejecutó `python -B ElectroShield/impacto_y_arquitectura/simular.py` desde una carpeta temporal con copias del script, `metricas.csv` y `registro.json`, usando Python 3.12.14: salida y error vacíos, código 0; regeneró un CSV con SHA-256 `7643EFAD37CA7C2E3B82732D404FAA2F4D083A9BA915F0BBEDC11076D1A47BB2`, idéntico al `resultados.csv` original | Los bytes coinciden con el entregable de Elvis, que no se sobrescribió. Se usó el ejecutable de `.venv-stage3/Scripts/python.exe` porque el alias `python` de Windows no estaba disponible; el comando y estructura fueron los indicados en `README.md`. |
| Caso cero positivos | Cumple en cálculo; limitación de interfaz | Prueba en copia temporal del módulo sustituyendo el retorno de `read_counts` por `{lightgbm: 0, caida: 0}`: ambas estrategias dieron 0 kWh, S/ 0 de ingreso, S/ 12 000 de costo y −S/ 12 000 de beneficio | El script no acepta K, conteos ni escenarios por línea de comandos. Para probar este caso hay que editar constantes o monkeypatchear en una copia; no se modificó el original. El costo negativo es correcto: se pagan las 100 visitas aunque no haya positivos. |
| Caso costo de visita cero | Cumple en cálculo; limitación de interfaz | Prueba en copia temporal con `unit_cost=0`: LightGBM S/ 13 689,00 y caída S/ 421,20, ambos sin costo de visitas y con la misma diferencia de S/ 13 267,80 | El script tampoco expone el costo por visita como parámetro. El error del panel detectado inicialmente fue corregido; véase la comprobación posterior. |
| Caso beneficio negativo | Cumple | `resultados.csv:3,5,7`: caída es negativa en los tres escenarios; conservador es negativa para ambas estrategias; prueba temporal con 2 positivos por estrategia dio −S/ 11 578,80 en base | La fórmula no fuerza beneficio positivo. El caso ya existe en el entregable y la prueba independiente lo reprodujo. |
| Diferencia entre estrategias | Cumple | `resultados.csv` columna `ventaja_lightgbm_pen`; recálculo: 63 positivos adicionales × fracción × kWh/caso × tarifa | Conservador S/ 4 422,60; base S/ 13 267,80; optimista S/ 26 535,60. El costo se cancela porque es el mismo dentro de cada escenario. |

## Recálculo manual

Ejemplo base, LightGBM:

1. 65 FLAG=1 × 0,75 = 48,75 casos recuperables esperados.
2. 48,75 casos × 2 kWh/día × 180 días = 17 550 kWh.
3. 17 550 kWh × S/ 0,78/kWh = S/ 13 689,00.
4. 100 visitas × S/ 120/visita = S/ 12 000,00.
5. Beneficio neto: S/ 13 689,00 − S/ 12 000,00 = S/ 1 689,00.

Ejemplo base, regla de caída:

1. 2 × 0,75 = 1,50 casos recuperables esperados.
2. 1,50 × 2 × 180 = 540 kWh.
3. 540 × 0,78 = S/ 421,20.
4. 421,20 − 12 000,00 = −S/ 11 578,80.

Diferencia base: S/ 1 689,00 − (−S/ 11 578,80) = S/ 13 267,80. También equivale a 63 × 0,75 × 360 × 0,78 = S/ 13 267,80. El recálculo independiente con `Decimal` reprodujo las seis filas y las tres ventajas sin diferencias.

## Observaciones para Elvis (no alteran las cifras de etapa 6)

1. **Nomenclatura del CSV.** `ingreso_pen`, `energia_kwh` y `beneficio_neto_pen` pueden leerse como valores reales si se abre el CSV sin el README. Recomendación: renombrarlos a variantes con `_simulado` o añadir una nota en el README justo antes de la tabla. No es un error de cálculo.
2. **Fórmula escrita en el README.** La línea 9 omite visualmente la fracción recuperable; la línea 11 y el script sí la aplican. Recomendación: escribir la fórmula completa como `positivos_etiquetados × fracción_recuperable × kWh_por_caso × tarifa − K × costo_visita`.
3. **Origen de tarifa y costo: aclarado en el README.** S/ 0,78/kWh y S/ 120/visita son valores por defecto del simulador, no una fuente externa peruana. Ya están marcados como ilustrativos; conviene decirlo de forma explícita y no solo por enlace.
4. **Consulta previa de test: aclarada en el README.** Los 65/2 provienen de test y etapa 4 documenta una consulta previa de test al umbral 0,65. La simulación hereda esa limitación; no debe describirse como una estimación prospectiva intacta. El enlace a `BORRADOR_WRITEUP.md` existe, pero el README de etapa 6 podría explicitarlo.
5. **Error del panel con costo cero: corregido.** La versión inicialmente revisada reemplazaba 0 por 120. La comprobación posterior de la corrección está al final de este informe.
6. **Empates y transferencia.** En `metricas.csv` la regla de caída empata en el corte de K=100; el resultado depende del desempate por `CONS_NO` (`evaluacion_ranking/BORRADOR_WRITEUP.md`). Los datos son SGCC históricos de China y no validan la recuperación ni el desempeño en Perú.
7. **Casos límite.** `simular.py` no acepta parámetros de entrada; los casos cero positivos y costo cero requieren editar constantes o una copia con monkeypatch. Si se quieren dejar como pruebas reproducibles, conviene añadir argumentos CLI o un pequeño verificador separado.

## Integridad

- `impacto_y_arquitectura/resultados.csv` no fue modificado: SHA-256 `7643EFAD37CA7C2E3B82732D404FAA2F4D083A9BA915F0BBEDC11076D1A47BB2`.
- `impacto_y_arquitectura/simular.py` SHA-256 `560626A56426CDB7604319F3AD224A1C96AF4F5B946C18F8D0A7E71D33730B6D`.
- `evaluacion_ranking/resultados/metricas.csv` SHA-256 `E5ABEFB7BD464A4ABE0DCB02D4FBEA1F357C6EFD197F71CC56E4E9A24FF2F62F`.
- `evaluacion_ranking/resultados/rankings.csv` SHA-256 `F5528F15D8366054971CC3E2C5AF73C4A36300BACDA046409CB9BBF31A3D49F8`.
- En esta continuación no se leyó `rankings.csv` ni se consultaron registros individuales de test; la comprobación anterior de rankings se conserva como evidencia reportada, no se atribuye a Codex.
- No se reentrenó, no se volvió a puntuar el modelo y no se tocaron `data/`, `datos_y_procedencia/particiones.csv` ni `modelo_historico/seleccion.joblib`.

## Comprobación posterior de la corrección de Elvis — 3 de diciembre de 2026

Revisión continuada con Codex a solicitud de Hector. Se inspeccionaron `index.html`, el README actualizado y el informe previo; no consta aprobación humana formal. Se ejecutaron las funciones reales `recalculate` y `exportCSV` en Node con un DOM simulado y dos registros ficticios, uno priorizado, de ingreso proyectado S/ 280,80. La prueba no es una prueba visual ni cubre todas las entradas posibles.

| comprobación | resultado | evidencia | observación |
|---|---|---|---|
| Costo inicial | Cumple | `index.html` conserva `value="120"`; con una visita ficticia: beneficio S/ 160,80 y ROI 134 % | El valor inicial se inspeccionó en el HTML. |
| Costo cero | Cumple en Node | Costo 0: beneficio S/ 280,80 y `ROI no definido (costo total cero)` | `valueAsNumber` conserva el cero; el beneficio coincide con el ingreso. |
| Costo positivo | Cumple en Node | Costo S/ 20,50: beneficio S/ 260,30 y ROI 1270 % | Resultado para una visita y S/ 280,80 de ingreso. |
| Negativo y vacío | Cumple en Node | −1 y `NaN` (campo vacío): beneficio `—`, ROI pendiente, mensaje para corregir costo y `aria-invalid=true` | La prueba simula `valueAsNumber`; el navegador no se comprobó visualmente. |
| Priorización y exportación local | Cumple en el caso sintético | En los cinco estados se conservó `FICTICIO` como priorizado y el texto CSV generado por `exportCSV` fue idéntico | La tabla y gráfica se simularon durante la prueba; no se comprobó descarga real. El código filtra por umbral, no por costo. |
| Exportación de API | Cumple prueba existente | `node tests/test_panel_api.cjs`: OK, incluidas exportación y respuestas ficticias | Esta prueba no utiliza el backend real ni un navegador. |
| Aclaraciones | Cumple | `impacto_y_arquitectura/README.md`, Datos y cálculo / Supuestos / Comparación | Identifica importes como proyecciones, ausencia de fuente externa verificada, consulta previa de test y desempate por `CONS_NO`. No implica validación local ni ingresos reales. |
| Cifras guardadas | Sin cambios detectados | SHA-256 de `impacto_y_arquitectura/resultados.csv`: `7643EFAD37CA7C2E3B82732D404FAA2F4D083A9BA915F0BBEDC11076D1A47BB2` | Coincide con el hash registrado antes de la corrección. No se regeneró el CSV. |
| Comprobación visual | Comprobada mediante capturas facilitadas por el usuario | Cinco imágenes de la conversación: costos 120, 20, 0, −20 y 0,50 | Evidencia visual de los estados indicados; las capturas no prueban una descarga de CSV ni el campo vacío. |

**Comprobación visual manual:** abrir `ElectroShield/index.html` en el navegador, desplegar «Heurística local», anotar la priorización y probar el costo inicial 120, luego 0, 20.50 (o 20,50 según la configuración del navegador) y un valor negativo o vacío. Con cero debe aparecer «ROI no definido» y el neto debe ser igual al ingreso proyectado; para cotejar el ingreso, multiplicar los kWh recuperables sin redondear por la tarifa o usar una muestra de ingreso conocido. Con negativo o vacío deben aparecer el mensaje y `—`. Comprobar que los suministros y el CSV local exportado sean iguales al variar únicamente el costo. La API requiere servidor y debe comprobarse por separado según `docs/PANEL_API.md`.

**Pendientes:** comprobar visualmente el campo vacío y la descarga real del CSV si se desea evidencia de navegador para esos casos; contraste local de tarifa, costos y recuperación. La advertencia sobre el CSV abierto por separado sigue vigente; el README ahora sí lo identifica como proyección. La fórmula abreviada del README define los casos estimados en el párrafo siguiente. No se modificaron cálculos, datos, particiones ni resultados de etapas anteriores; no se reentrenó ni se consultaron registros individuales de test.

## Evidencia visual aportada por el usuario

El usuario facilitó cinco capturas del panel con 40 suministros y 14 alertas. Son evidencia de los estados visibles, no una ejecución de navegador por Codex ni una aprobación humana formal.

| Costo por visita | Beneficio mostrado | ROI o aviso mostrado |
|---:|---:|---|
| S/ 120 | S/ 25 495,82 | 1518 % |
| S/ 20 | S/ 26 895,82 | 9606 % |
| S/ 0 | S/ 27 175,82 | No definido por costo total cero |
| −S/ 20 | — | Mensaje para introducir un costo de cero o más; pendiente de costo válido |
| S/ 0,50 | S/ 27 168,82 | 388126 % |

Las diferencias de beneficio frente a costo cero son S/ 1 680, S/ 280 y S/ 7, respectivamente: corresponden a 14 visitas por S/ 120, S/ 20 y S/ 0,50. El orden de las filas visibles y la curva seleccionada coinciden entre capturas; no se puede concluir que todas las filas o el contenido de una descarga sean idénticos solo con estas imágenes. El beneficio con costo cero representa el ingreso proyectado sin costo de visitas, no dinero recuperado. El ROI muy elevado con S/ 0,50 es coherente con un denominador pequeño y no demuestra viabilidad real.
