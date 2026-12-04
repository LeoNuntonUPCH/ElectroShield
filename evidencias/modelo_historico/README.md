# ElectroShield · Modelado

Desde la raíz que contiene ElectroShield, usar Python 3.12 y ejecutar:

```powershell
python -m pip install -r ElectroShield/modelo_historico/requirements.txt
python -B ElectroShield/modelado.py
```

La ejecución vuelve a generar los productos de esta carpeta. El registro corridas.json contiene los hashes de entrada y código, versiones, responsable, semilla y ensayos. Los ensayos internos comparan 100 y 150 árboles con una reserva estratificada del 20 % de train. Se maximiza la precisión promedio (AP) interna por familia. En el híbrido se fija el bosque auxiliar en 100 árboles. La regla usa 1 menos la razón entre consumo medio final e inicial. Luego se reajusta cada configuración en train y se selecciona la familia con mayor AP en validation.

Las cinco curvas vacías se excluyen antes de crear características. Se ordenan las fechas y se usan solo lecturas observadas, incluidos los ceros reales. Las características indefinidas reciben la mediana de las filas de ajuste correspondientes a cada ensayo. El bosque auxiliar y el clasificador usan esas mismas filas. La prevalencia de FLAG 1 en validación es 542/6354. El alcance de la comparación es la etiqueta del archivo.

Para puntuar, cargar seleccion.joblib con joblib.load y llamar a modelado.score(artefacto, lecturas). Cada fila representa un suministro y el DataFrame contiene exclusivamente lecturas numéricas o NaN con columnas AAAA/M/D. Se admiten ceros iniciales en mes y día. Se exige exactamente el calendario del artefacto, una vez por fecha. El orden de llegada es libre. Las fechas imposibles, duplicadas, adicionales o ausentes y las series completamente vacías producen ValueError. La salida conserva el orden de las filas. La extracción de características ocurre dentro de score.