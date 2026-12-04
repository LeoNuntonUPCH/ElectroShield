# Informe de integración de la fase 5

**Proyecto:** ElectroShield  
**Fecha:** 2026-12-03  
**Alcance:** verificación técnica de la integración CSV → API → panel → exportación  
**Estado:** verificación técnica reportada. No consta aprobación humana formal; este informe no la sustituye.

No se repitieron evaluaciones de test ni se entrenaron modelos para preparar este informe. Los resultados se tomaron de la evidencia ya registrada. No se consultó el split de test ni se recalcularon métricas.

## 1. Recorrido completo

1. El usuario abre `http://127.0.0.1:8000/`, selecciona un CSV con el calendario completo del artefacto e introduce un cupo `K` entero positivo.
2. `panel_api.js` invalida la petición anterior, valida el archivo y el formato de `K`, y envía `multipart/form-data` a `POST /priorizaciones` mediante `fetch`.
3. `api.py` valida que la petición sea multipart, que `K` aparezca una sola vez como dígitos ASCII mayores que cero y que el CSV sea UTF-8 con BOM opcional.
4. La API valida el encabezado contra el calendario del artefacto, exige un `CONS_NO`, admite como máximo un `FLAG`, valida IDs y lecturas, y separa las series completamente vacías como exclusiones `SIN_LECTURAS`.
5. Las series con al menos una lectura se puntúan con el artefacto real; se ordenan por puntuación descendente y, en empate, por `CONS_NO` normalizado ascendente.
6. Se aplica `k_aplicado = min(K, válidos)`. Si `K` supera el número de válidos se devuelve el aviso estructurado `CUPO_REDUCIDO`.
7. El panel valida los recuentos, el orden de fechas, las posiciones, las curvas, las exclusiones y los avisos. Después muestra la tabla, la curva y el resumen de la petición vigente.
8. La exportación se habilita solo si hay resultados. El CSV se genera con el encabezado `CONS_NO,posicion,puntuacion,modelo_version,modelo_origen`, UTF-8 sin BOM, comas y CRLF, usando la puntuación completa.

Referencias principales: `api.py:57` (`prioritize`), `api.py:93` (orden), `api.py:94` (cupo), `api.py:128` (`POST /priorizaciones`), `panel_api.js:85` (`submit`), `panel_api.js:107` (validación/render) y `panel_api.js:119` (exportación).

## 2. Componentes y responsabilidades

| Componente | Responsabilidad |
|---|---|
| `modelado.py` y `modelo_historico/seleccion.joblib` | Puntuador congelado. `score` valida el calendario, rechaza series sin lecturas y calcula la puntuación con las medianas y el modelo guardados. No se modificó ni se reentrenó. |
| `api.py` | Adaptador HTTP. Valida la petición, interpreta el CSV, comprueba el calendario, excluye series vacías, puntúa, ordena, aplica el cupo, construye la respuesta y sirve únicamente `/`, `/panel_api.js`, `/modelo/calendario` y `/priorizaciones`. |
| `index.html` | Interfaz. Contiene el formulario de API, la tabla, la curva, los avisos, las exclusiones y el botón de exportación. La heurística local y la simulación son flujos separados y no forman parte de la integración API. |
| `panel_api.js` | Cliente de la API. Realiza la petición vigente, cancela peticiones anteriores, valida la respuesta, renderiza la tabla/curva, controla la exportación y muestra los errores de red, timeout y servidor. |
| `tests/test_api.py` | Pruebas de contrato de la API. La mayoría usa un puntuador mock; `test_real` usa el artefacto real. |
| `tests/test_panel_api.cjs` | Pruebas del panel con respuestas ficticias. No usa el artefacto real ni un navegador. |

## 3. Orden, desempate, cupo y exclusiones

- **Orden:** puntuación descendente.
- **Desempate:** `CONS_NO` normalizado ascendente, usando la codificación UTF-8 como criterio estable.
- **Cupo:** `k_aplicado = min(K, válidos)`. Un `K` mayor que el lote es válido.
- **Cupo reducido:** si `k_aplicado < K`, la respuesta contiene exactamente un aviso `CUPO_REDUCIDO` con `k_solicitado` y `k_aplicado`.
- **Series vacías:** una serie cuyas lecturas son todas ausentes se excluye con `SIN_LECTURAS` y el número de registro CSV. No se pasa al puntuador y no recibe una puntuación artificial.
- **Recuentos:** `recibidos = validos + longitud(excluidos)`.
- **Cero válidos:** la API devuelve `200`, `resultados=[]`, todas las exclusiones y el aviso de reducción si corresponde. El panel muestra “Ningún suministro con lecturas.” y deshabilita la exportación.
- **FLAG:** es opcional. Se descarta antes de puntuar, incluso si su contenido es vacío o arbitrario. Un segundo encabezado `FLAG` invalida el esquema.

## 4. Resultado observado de `success.csv` con K=2

Entrada: `success.csv`, 4 filas de datos y 1036 columnas (`CONS_NO`, `FLAG` y 1034 fechas).

| Concepto | Valor observado |
|---|---|
| Petición | K=2 |
| Recibidos | 4 |
| Válidos | 3 |
| Aplicados | 2 |
| Avisos | Ninguno |
| Exclusión | `VACIA`, registro 5, `SIN_LECTURAS` |

| Posición | CONS_NO | Puntuación completa | Mostrado en pantalla |
|---:|---|---:|---:|
| 1 | `Z001` | `0.8371357766061602` | `0.837` |
| 2 | `Z002` | `0.8347416975352367` | `0.835` |

`Z003` también fue válido, con puntuación completa `0.7990283384033061`, pero quedó fuera del cupo K=2.

La coincidencia observada fue:

- Python → API: IDs, posiciones y puntuaciones completas coinciden.
- API → CSV exportado: IDs, posiciones y puntuaciones binary64 coinciden.
- Tabla del panel: mismos IDs, mismo orden y representación redondeada a tres decimales, conforme al contrato. La precisión completa no se muestra en la tabla; sí está en la respuesta JSON y en el CSV.

## 5. Pruebas realizadas

### 5.1 Pruebas Python

Comando ejecutado desde `ElectroShield`:

```powershell
..\.venv-stage3\Scripts\python.exe -B -m unittest discover -s tests -v
```

| Métrica | Resultado |
|---|---:|
| Ejecutadas | 23 |
| Pasaron | 23 |
| Fallaron | 0 |
| Errores | 0 |
| Omitidas | 0 |

Desglose: 7 pruebas de `test_api`, 4 de `test_precision_at_k`, 2 de `test_scoring_dates` y 10 de `test_training_loader`.

**Con modelo real:** `test_api.Contract.test_real` carga `modelo_historico/seleccion.joblib`, comprueba el digest `sha256:c2f816c894f8bd8592876100f094bb01a8e9d6fe2ab901c9dce5f8a5a973fed9`, verifica 1034 fechas y comprueba que el orden de columnas no altera la puntuación. No consulta el split de test ni calcula métricas de test.

**Con respuestas o puntuaciones controladas:** el resto de `tests/test_api.py` usa un puntuador mock y fechas ficticias de 2020. `tests/test_panel_api.cjs` usa respuestas ficticias y no carga el artefacto real.

### 5.2 Pruebas del panel

Comando ejecutado desde `ElectroShield`:

```powershell
node tests/test_panel_api.cjs
```

Resultado registrado:

```text
OK: éxito, cupo reducido, cero válidos, 422, red, 500, timeout, respuesta tardía, exportación y calendario
```

Estas pruebas son controladas: no usan el artefacto real ni un navegador.

### 5.3 Verificación de navegador con el modelo real

Se utilizó Playwright con Microsoft Edge en modo headless porque el binario de Chrome del entorno MCP no estaba instalado. Se levantó uvicorn con el artefacto real y se probaron `success.csv`, `reduced.csv`, `zero.csv`, `visual.csv`, `invalid_date.csv` e `invalid_reading_inf.csv`.

Resultados principales:

- Éxito K=2: tabla con `Z001`/`Z002`, exportación habilitada y CSV descargado con precisión completa.
- Cupo reducido K=5: `R1`, `R2`, aviso 5→2 y `R0` excluido.
- Cero válidos: `resultados=[]`, aviso 2→0, mensaje “Ningún suministro con lecturas.” y exportación deshabilitada.
- Precisión visual: `V_LOW` y `V_HIGH` muestran `0.837`; el orden usa la puntuación completa y coloca primero `V_LOW`.
- Fecha inválida y lectura inválida: error mostrado en el panel, tabla vacía y exportación deshabilitada.
- API inaccesible: mensaje “API inaccesible. Comprueba la conexión y vuelve a intentarlo.”, resumen oculto y exportación deshabilitada.

## 6. Errores y casos inválidos comprobados

| Caso | HTTP | Código observado | Detalle |
|---|---:|---|---|
| Fecha imposible `2014/2/30` | 422 | `FECHA_INVALIDA` | registro 1, columna `2014/2/30` |
| Fecha faltante | 422 | `FECHA_AUSENTE` | columna `2014-01-01` |
| Fecha adicional | 422 | `FECHA_EXTRA` | columna `2016/11/1` |
| Fecha duplicada | 422 | `FECHA_DUPLICADA` | columna `2014/1/2` |
| ID duplicado | 422 | `ID_DUPLICADO` | registro 3, columna `CONS_NO` |
| ID vacío | 422 | `ID_VACIO` | registro 2, columna `CONS_NO` |
| Lectura `inf`, `nan` o `abc` | 422 | `LECTURA_INVALIDA` | registro 2, columna `2014/1/1` |

También se comprobaron mediante las pruebas existentes: K ausente/repetido/cero/negativo/decimal/texto, CSV vacío o malformado, comillas incompletas, ancho irregular, codificación inválida, `FLAG` ausente o con valores vacíos/arbitrarios y series completamente vacías.

La corrección de `invalid_reading_inf.csv` quedó verificada con respuesta 422 y con el mensaje mostrado por el panel. No quedó una comprobación funcional pendiente de ese fixture.

## 7. Warnings y eventos de consola

- `StarletteDeprecationWarning`: aviso por el uso de `httpx` con `starlette.testclient`. No es un fallo de las pruebas.
- `PerformanceWarning` de pandas: aviso por DataFrame fragmentado en una prueba de calendario. No es un fallo.
- En la primera ejecución de navegador se registraron dos eventos de recurso:
  - `404 Not Found`, asociado a `/favicon.ico`;
  - `ERR_FAILED`, producido por la simulación deliberada de API inaccesible.

Estos eventos no son errores JavaScript de la aplicación. La evidencia de la prueba adicional registra `pageErrors: []` y `notFound: []`. El flag `noConsoleErrors: false` de `browser_result.json` refleja los dos eventos de recurso anteriores, no una excepción de la aplicación.

## 8. Reproducción

### Pruebas

Desde `C:\Users\leona\Downloads\ML_pro\ElectroShield`:

```powershell
..\.venv-stage3\Scripts\python.exe -B -m unittest discover -s tests -v
node tests/test_panel_api.cjs
```

### Demo con el modelo real

Desde `C:\Users\leona\Downloads\ML_pro\ElectroShield`:

```powershell
..\.venv-stage3\Scripts\python.exe -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000
```

Abrir `http://127.0.0.1:8000/`, cargar `integracion_y_pruebas/evidencias/success.csv`, introducir `K=2`, solicitar la priorización y usar “Exportar resultados de API”. El CSV esperado es equivalente a `integracion_y_pruebas/evidencias/download_priorizacion_api.csv`.

## 9. Evidencias y hashes

Los originales temporales se conservaron en `C:\Users\leona\AppData\Local\Temp\opencode\fase5_final\`. Las copias siguientes son idénticas a sus originales y no incluyen el CSV original de SGCC, particiones, modelo ni artefacto.

| Evidencia | SHA-256 de la copia | Uso |
|---|---|---|
| [summary.json](evidencias/summary.json) | `E2E258178D8437EC06AF4F04EF588CB2301299721CB8C698F498B082D9FA9AC3` | Resultados Python/API de todos los casos |
| [browser_result.json](evidencias/browser_result.json) | `343D1C89DE5CA1A9FA3D3AF51FB696865061682864DF6748A5BB74C31DD725C6` | Flujo real: éxito, exportación, cupo, cero y offline |
| [browser_extra_result.json](evidencias/browser_extra_result.json) | `B26A993BEE44C4C7988AAB54EBC8A703C37ABFE8A1DCB6C4ECDBFC52E309249F` | Redondeo visual, fecha inválida, lectura inválida y `pageErrors` |
| [download_priorizacion_api.csv](evidencias/download_priorizacion_api.csv) | `D20370D7A98F81DD2F588269892F7155B9FDF509BA62B103432B9FEC6A7EF7BD` | CSV exportado con precisión completa |
| [success.csv](evidencias/success.csv) | `E4F85769B484E14E5B0AA3647921421060BBADAF66916DB60158F23C29419F76` | Entrada sintética del caso real K=2 |
| [invalid_reading_inf.csv](evidencias/invalid_reading_inf.csv) | `134D297C804FD77926E97A7A0B1E391F225A6A3D804EA8B963634EB51E5C30EF` | Fixture corregido de lectura inválida |

`success.csv` e `invalid_reading_inf.csv` son fixtures sintéticos; contienen IDs de prueba y el calendario, no datos del SGCC.

## 10. Cierre y limitaciones

- La verificación técnica reportada es favorable dentro de los casos documentados.
- No consta aprobación humana formal de la fase 5; cualquier aceptación debe registrarse por el responsable correspondiente.
- No se consultaron métricas de test ni se modificaron datos, particiones, artefacto, modelo o panel.
- La verificación de navegador se realizó con Playwright + Edge; no se añadió una dependencia de navegador al proyecto.
- No hay resultados faltantes de los casos incluidos en este informe.
