# Materiales visuales · etapa 6

- **`impacto_economico.png`**: comparación del beneficio neto simulado para K=100 en los tres escenarios, en soles y con horizonte de 180 días. Abrir la imagen con cualquier visor de imágenes.
- **`arquitectura_implementada.png`**: diagrama del flujo implementado de consulta y exportación, desde el CSV hasta la revisión del analista. Abrir con cualquier visor de imágenes. La heurística local y la simulación son modos separados del flujo de API; el diagrama no propone una integración futura como si estuviera implementada.
- **`crear_visuales.py`**: generador de los PNG. Desde la carpeta `ElectroShield`, con Python y Pillow instalados en Windows: `..\.venv-stage3\Scripts\python.exe -B impacto_y_arquitectura\crear_visuales.py`. Lee `resultados.csv` y sobrescribe solo los dos PNG de esta carpeta; no ejecuta `simular.py` ni altera el CSV.

## Fuentes y alcance

Los seis importes y supuestos del gráfico proceden de `resultados.csv` y `README.md` de esta etapa. `REVISION_ETAPA6.md` documenta su contraste técnico, sin atribuir aprobación humana. Los positivos son etiquetas históricas SGCC; las fracciones recuperables, energía, tarifa y costos son supuestos ilustrativos, no ingresos ni inspecciones observadas. Los datos provienen de China y requieren validación local antes de extrapolar a Perú. El test ya había sido consultado previamente y el resultado de la regla depende del desempate por CONS_NO documentado en etapa 4.

El diagrama se contrastó con `../integracion_y_pruebas/INFORME_INTEGRACION.md`, `../api.py`, `../modelado.py`, `../index.html` y `../panel_api.js`. La integración tiene verificación técnica reportada, no aprobación humana formal. No se calcularon métricas de test ni se modificaron datos, particiones, modelo o cálculos para estos materiales.

Los archivos `AGENTS.md` e `INFORME_CONTEXTO_CONTINUACION.md` se leyeron desde el ZIP de continuación disponible en la raíz del espacio de trabajo; no estaban extraídos en el árbol activo. Material preparado con Codex; no se atribuye revisión ni aprobación personal adicional.
