# ElectroShield · paquete de demostración local

Incluye API, web, los modelos del equipo, Writeup y lotes sintéticos. No incluye los datos originales SGCC, particiones ni la muestra privada de Londres. Los archivos joblib deben cargarse solo si se confía en el origen del paquete.

Con Python 3.12 instale requirements-api.txt, ejecute `python -m uvicorn api:create_app --factory --host 127.0.0.1 --port 8000` y abra http://127.0.0.1:8000/. Para la ruta histórica seleccione `etapa5/evidencias/success.csv` y K=2. Para la demo sintética de 90 días use `demo_sintetica_90d.csv`, fechas 2015-10-03 a 2015-12-31, corte 2015-12-31, unidad kWh/día, zona UTC y fuente fixture sintético.

La ruta histórica y la ruta SGCC 90d fueron comprobadas por HTTP en el equipo original. La exploración externa se comprobó por HTTP y navegador con una muestra privada LCL no incluida; el usuario debe aportar sus datos preparados y respetar sus permisos. Repetir la demo en el equipo de exposición.

Los enlaces locales directos del Writeup se incluyen en el ZIP; los informes complementarios pueden enlazar datos privados no incluidos. Este paquete no acredita una publicación, acceso externo, plantilla oficial ni paginación. La puntuación no confirma hurto; el rendimiento externo no está validado y el impacto económico es simulado. Consulte ENTREGA_RAPIDA.md.


Documentación: [Writeup paginado](docs/WRITEUP_ELECTROSHIELD_PAGINADO.pdf) · [Writeup editable](docs/WRITEUP_3_PAGINAS.md) · [Guía de demostración](ENTREGA_RAPIDA.md) · [Presentación](etapa7/PRESENTACION.md).
