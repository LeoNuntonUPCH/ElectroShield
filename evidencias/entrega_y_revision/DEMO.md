# Demostración de ElectroShield desde una instalación limpia

Abra una terminal en la carpeta que contiene `api.py`. El recorrido carga un lote sintético de cuatro suministros y utiliza el LightGBM guardado. La puntuación sirve para ordenar una revisión humana.

## Instalar y arrancar

Se necesita Python 3.12 de 64 bits con pip y venv, acceso al índice de paquetes para la instalación y un navegador. Para las pruebas del panel se necesita además Node.js (versión usada en el proyecto: 24). Conserve la estructura relativa indicada en el inventario.

En Windows PowerShell:

Si el lanzador `py` no está instalado, compruebe `python --version`. Con Python 3.12 de 64 bits, puede sustituir la primera línea por `python -m venv .venv`.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

En Linux o macOS, con bash o zsh:

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
~~~

Con el entorno activado, ejecute desde la misma carpeta:

~~~sh
python -m pip install -r requirements-api.txt
python -m pip check
python -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000
~~~

Si PowerShell impide la activación, sustituya `python` en estos comandos y en las pruebas por `.\.venv\Scripts\python.exe`. Mantenga abierta la terminal del servidor. Abra [el panel local](http://127.0.0.1:8000/) en el mismo equipo. Si el puerto está ocupado, cambie el puerto tanto en el comando como en la URL. Ctrl+C detiene el servidor.

## Guion de la demo

1. En el formulario de priorización por API, cargue [success.csv](../integracion_y_pruebas/evidencias/success.csv). Es el lote sintético de integración, con cuatro IDs y las 1034 columnas de fechas del modelo.
2. Introduzca **K = 2** y pulse **Ver qué suministros revisar primero**. Se abrirá el informe del archivo en `/graficas`. Compruebe los cuatro registros recibidos, tres válidos y dos priorizados. La serie `VACIA` queda excluida por falta de lecturas. En la tabla aparecen `Z001` y `Z002`, en ese orden.
3. Pulse **Ver consumo** junto a cada suministro. Compare los promedios mensuales del año seleccionado y despliegue **Ver lecturas diarias**. Compruebe que cambia el identificador de la curva y que la escala temporal sigue el calendario. Una lectura ausente se representa como hueco.
4. Pulse **Descargar lista de suministros** y abra el CSV descargado. Compare IDs, posiciones, puntuaciones completas y versión con la [exportación de referencia](../integracion_y_pruebas/evidencias/download_priorizacion_api.csv). La pantalla redondea la puntuación. La heurística local y su exportación se encuentran en [Demostraciones](http://127.0.0.1:8000/demostraciones).

Para otro lote, use CSV UTF-8 separado por comas, un `CONS_NO` único por fila y una columna por cada fecha de [modelo/calendario](http://127.0.0.1:8000/modelo/calendario), escrita como AAAA/M/D. Deje vacías las lecturas ausentes. La API ignora `FLAG` si está presente. K debe ser un entero positivo y se reduce al número de suministros válidos cuando corresponda.

## Inventario para quien prepara la entrega

| Estado | Archivos o material | Uso |
|---|---|---|
| Existe · ejecución | `api.py`, `modelado.py`, `train_model.py` | API, puntuador y funciones importadas de preparación de características. El arranque importa estos módulos. |
| Existe · ejecución | `index.html`, `panel_api.js`, `demostraciones.html` | Panel servido por la misma API. |
| Existe · ejecución | `modelo_historico/seleccion.joblib` | Modelo, transformaciones y calendario. Use la copia de confianza del equipo. SHA-256 esperado: `c2f816c894f8bd8592876100f094bb01a8e9d6fe2ab901c9dce5f8a5a973fed9`. |
| Existe · instalación | `requirements-api.txt`, `modelo_historico/requirements.txt` | El primero incluye el segundo mediante una ruta relativa. El host y el puerto se configuran en el comando. La demo local funciona sin credenciales ni archivo .env. |
| Existe · demostración | `integracion_y_pruebas/evidencias/success.csv`, `integracion_y_pruebas/evidencias/download_priorizacion_api.csv` | Entrada sintética y salida de referencia para el cotejo. |
| Existe · pruebas y guía | `tests/test_api.py`, `tests/test_panel_api.cjs`, `README.md`, `docs/PANEL_API.md`, `entrega_y_revision/DEMO.md` | Pruebas portables y pasos de ejecución. |
| Existe · material para exponer | `docs/WRITEUP_3_PAGINAS.md`, `docs/REGISTRO_FASES_1_A_5.md`, `integracion_y_pruebas/INFORME_INTEGRACION.md`, `impacto_y_arquitectura/README.md`, `impacto_y_arquitectura/simular.py`, `impacto_y_arquitectura/resultados.csv`, `impacto_y_arquitectura/REVISION_ETAPA6.md` | Borrador, trazabilidad, evidencia técnica e impacto económico simulado. Revisar el formato y la extensión finales con la plantilla del curso. |
| Pendiente del equipo | Versión final de la presentación y del Writeup en la plantilla, demo web o video para el docente, URL de entrega verificada, ensayo grupal y fecha/hora confirmadas | Revisar permisos y accesos antes de compartir. |

**Datos y distribución.** La demo funciona con el lote sintético. La documentación del proyecto identifica como fuente del SGCC a Zheng et al. y deja pendiente el permiso de redistribución. Mantenga fuera del paquete de demostración el CSV histórico, muestras reales, particiones, rankings individuales y el ZIP privado de continuación. Verifique las condiciones aplicables antes de distribuir datos o derivados. [Fuente del dataset](https://github.com/henryRDlab/ElectricityTheftDetection)

## Pruebas del paquete de demostración

**Si el arranque tarda:** espere a que Uvicorn anuncie la dirección de escucha. Desde otra terminal PowerShell, ejecute `(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/modelo/calendario).StatusCode`; el resultado esperado es 200. Si el proceso termina, revise el primer error en la terminal del servidor. Si sigue activo, compruebe que el puerto de la URL coincide con el anunciado y que el entorno permite conexiones locales.

**Si falla la instalación:** desde un entorno recién creado en el equipo de presentación, ejecute `python -m pip install --no-cache-dir -r requirements-api.txt` y, cuando termine correctamente, `python -m pip check`. Registre la versión de Python, el primer error y el código de salida. Si aparece un fallo de resolución DNS, revise la conexión al índice configurado o el proxy y repita la descarga. Si el índice responde pero no ofrece una distribución compatible, compruebe la versión de Python, la arquitectura y la disponibilidad del paquete fijado en ese índice.

Con el servidor detenido, desde la carpeta de la API y con el entorno activado:

~~~sh
python -B -m unittest discover -s tests -p test_api.py -v
node tests/test_panel_api.cjs
~~~

La prueba Python incluye el artefacto real con entradas sintéticas. La prueba Node usa respuestas controladas para comprobar el panel y la exportación. La suite completa del repositorio incluye comprobaciones con archivos de investigación que quedan fuera de este inventario mínimo.

## Verificación del 3 de diciembre de 2026

En la comprobación posterior a la [revisión de Hector](REVISION_FINAL.md), el primer GET al panel devolvió HTTP 200 a los **8,33 segundos** desde la creación del proceso Uvicorn en el puerto 8000, con el entorno existente y reintentos del cliente durante el arranque. Un primer intento de medición había terminado al vencer una conexión individual de dos segundos. El informe de Hector registra una espera de 20 segundos en el puerto 18765. La causa exacta de aquel intento sigue indeterminada. El JavaScript, el calendario y la priorización del lote sintético también respondieron con HTTP 200.

Codex arrancó Uvicorn desde una copia temporal con los módulos, el panel, el modelo y el lote sintético, usando el entorno instalado de Windows con Python 3.12.14. Las versiones declaradas en ambos archivos de requisitos coincidieron con las instaladas y `pip check` terminó correctamente.

El panel, el JavaScript, el calendario y el envío del lote por HTTP local respondieron con 200. Con K=2 se reprodujeron Z001 (0,8371357766061602) y Z002 (0,8347416975352367), con 1034 posiciones por curva. Los IDs, posiciones y puntuaciones coincidieron con el CSV de referencia. Pasaron las siete pruebas Python de API y la prueba Node del panel. Starlette emitió un aviso de deprecación del cliente de pruebas.

**Instalación limpia reportada, pendiente de evidencia independiente.** El intento inicial falló al resolver por DNS el índice de paquetes. Se reportó una repetición con acceso al índice y un entorno temporal vacío Python 3.12, en la que `pip install` y `pip check` terminaron con código 0; [REVISION_FINAL.md](REVISION_FINAL.md) no localizó la salida o un registro independiente de esa repetición. La medición de arranque y el envío del lote se realizaron con el entorno preexistente. Aportar la evidencia y comprobar la instalación en el equipo de exposición.

**Demostración ejecutada por Codex a solicitud de Hector.** Con el modelo guardado, el lote sintético y K=2 se obtuvieron Z001 y Z002, se excluyó VACIA, ambas curvas respondieron y el CSV descargado coincidió con la referencia, como registra [REVISION_FINAL.md](REVISION_FINAL.md). No consta una ejecución personal de Hector ni una aprobación humana formal. Compruebe el mismo recorrido en el equipo de exposición.


## Progreso del envío

La Mesa muestra el porcentaje de los bytes de la solicitud multipart enviados cuando el navegador comunica el total. Al terminar la transferencia, la barra pasa a modo indeterminado mientras FastAPI valida el CSV, calcula el ranking y devuelve el informe.

El límite del navegador pasó de 30 segundos a 10 minutos en total, incluida la transferencia. Cancelar o agotar ese plazo detiene la espera del navegador. Un análisis iniciado en el servidor puede continuar. La API lee el archivo completo en memoria y el procesamiento requiere memoria adicional. La barra no amplía esa capacidad ni garantiza que se pueda procesar un CSV de 8,54 GB. Si se envían lotes más pequeños, cada informe ordena solo los suministros de ese lote.
