# Guía de usuario

ElectroShield ayuda a ordenar suministros para revisión; el responsable decide si solicita información o una inspección. Una puntuación no confirma hurto.

## Abrir la aplicación

Instala las dependencias e inicia la API siguiendo el [inicio rápido](../README.md#empezar). Abre `http://127.0.0.1:8000/` y entra en la Mesa de inspección. Para detener el servidor pulsa `Ctrl+C` en su terminal.

## Probar la ruta histórica

1. Selecciona «Histórica · calendario SGCC».
2. Carga [demo_historica.csv](../ejemplos/demo_historica.csv), un archivo sintético.
3. Indica un cupo de 2 y solicita el orden. Deben aparecer Z001 y Z002; la serie vacía se excluye.
4. Selecciona cada fila para consultar la curva y descarga la lista.

## Probar 90 días

Para la demo fija, selecciona «Demo experimental SGCC · 90 días fijos» y carga [demo_sintetica_90d.csv](../ejemplos/demo_sintetica_90d.csv). Usa el periodo del 03/10/2015 al 31/12/2015, con corte 31/12/2015, unidad `kWh/día`, zona `UTC` y fuente «Ejemplo sintético». Declara un cupo de 2.

La opción «Exploración externa · 90 días» admite otro periodo consecutivo de lecturas diarias con los requisitos de cobertura indicados por la interfaz. Su uso es **técnico y exploratorio**: el modelo proviene de SGCC y no está validado para decidir inspecciones en otra población. La muestra local de Londres es provisional y no se distribuye aquí.

## Entender el resultado

El puesto es relativo a los suministros elegibles del lote. Si solo hay uno, no hay comparación con otros. Revisa la curva, los huecos y los antecedentes; el sistema no demuestra qué causó un cambio ni confirma una irregularidad. Si el archivo es incompatible, revisa el periodo, el identificador, las unidades y el mensaje de la aplicación. No cambies fechas ni inventes valores para superar una validación.
