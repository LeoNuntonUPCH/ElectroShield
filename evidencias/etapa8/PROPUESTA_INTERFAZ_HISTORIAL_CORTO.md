# Propuesta de interfaz · historiales de 90 o 365 días

**Estado: diseño para revisión.** En la Mesa actual, la única mención propuesta sería informativa: «Historial corto · en estudio. Estamos evaluando qué duración y cobertura permiten ordenar suministros. Esta opción aún no admite archivos». Sin botón de envío. Los textos de las pantallas siguientes ilustran una posible versión posterior a la aprobación del contrato.

## Entrada · ¿qué quieres hacer con tus lecturas?

| Opción | Texto para el analista |
|---|---|
| Histórica SGCC · disponible | «Ordena tu lote con el modelo entrenado en SGCC. Tu CSV debe tener las fechas exactas de su calendario». Enlace al calendario existente. |
| Otros periodos de 1.034 días · experimental disponible | «Usa el modelo SGCC con otra ventana de 1.034 días consecutivos. Revisa los requisitos de energía diaria, cobertura y procedencia». Mantener su formulario y contrato propios. |
| Historial corto · en estudio | «365 días es la duración principal del ensayo y 90 días es el comparador. La duración que admitirá el producto está pendiente de decisión». |
| Heurística local · demostración disponible | «Explora una serie con reglas que se ejecutan en el navegador. Esta demostración funciona sin LightGBM. Usa lecturas completas: la demostración puede tratar una celda vacía como cero». |

## Recorrido propuesto tras aprobar una versión

1. **Elegir el periodo.** Mostrar la duración admitida por la versión y pedir «Último día que puedes utilizar». Calcular y mostrar inicio y fin inclusivos. Ejemplo ilustrativo con corte el 31/12/2014: «Se necesitan columnas para los 90 días del 03/10/2014 al 31/12/2014». Para 365 días, el mismo corte comienza el 01/01/2014. Mostrar selección solo si se aprueban ambas duraciones. Si el archivo abarca más días, enseñar la ventana propuesta y pedir confirmación antes de usarla; el contrato deberá definir si admite esa selección.
2. **Identificar las lecturas.** Pedir el archivo con un identificador por suministro y fechas reales. «Fuente y versión: ¿de dónde provienen estas lecturas?». «Unidad original: ¿qué mide cada valor?». «Zona horaria: ¿en qué zona empieza y termina el día de consumo?». Mostrar la unidad admitida por el contrato junto a la declarada. Si el archivo contiene potencia en kW o intervalos sin agregar, solicitar una serie diaria preparada con un método documentado antes de aceptar equivalencia con energía. Mostrar la fecha de disponibilidad si es distinta del final del historial.
3. **Comprobar antes de ordenar.** Mostrar dos líneas distintas: «Periodo del archivo: {inicio} a {fin}» y «Periodo que se usará: {inicio_ventana} a {corte}». Por suministro, expresar cobertura con denominador: «Primera mitad: {observados}/{esperados} días con lectura. Segunda mitad: {observados}/{esperados}». Una lectura de cero cuenta como observada. Una celda vacía cuenta como ausente. Mostrar suministros recibidos, elegibles y excluidos con su motivo. Con elegibles, pedir «¿Cuántos suministros puedes revisar?» y ofrecer «Ver orden de revisión». Durante la transferencia, reutilizar el progreso medido y la cancelación de la Mesa; durante el análisis, indicador sin porcentaje.
4. **Leer el informe.** «Este orden te ayuda a decidir por dónde empezar dentro de este archivo y periodo. El primer puesto tiene la mayor prioridad del lote. La puntuación por sí sola no confirma hurto». Mostrar cupo solicitado y aplicado. Al seleccionar una fila, describir periodo, unidad, días observados y huecos. «Revisa la curva y los antecedentes antes de decidir si necesitas más información o una inspección». Una variación describe el consumo observado; la pantalla no dispone de evidencia para atribuirle la puntuación.
5. **Conservar el contexto.** Proponer que informe y descarga identifiquen fuente declarada, periodo, zona, unidad, contrato y versión del modelo. Mantener el aviso sobre evaluación externa junto al ranking, visible también cuando solo hay una fila.

## Estados y textos de recuperación

| Situación | Mensaje propuesto y acción |
|---|---|
| Historial demasiado corto | «Tu archivo abarca {n} días. Esta versión requiere {D} días consecutivos. Elige otro periodo con lecturas reales o abre la demostración local para explorar la serie». |
| Fecha imposible o repetida | «Revisa el encabezado {columna}: {motivo informado}. Corrige esa columna en el archivo de origen y vuelve a cargarlo». |
| Falta una columna de fecha en la ventana | «Faltan {n} fechas del calendario. Por ejemplo, {hasta tres fechas}. Comprueba la exportación original o elige una ventana completa». No crear columnas con ceros ni acortar el denominador. |
| Faltan lecturas individuales | «{id} tiene {n} días sin lectura. Puedes ver los huecos en la curva». Si incumple la regla aprobada, mostrar «Excluido por {motivo}; {observados}/{esperados} en la mitad afectada. Mínimo exigido: {mínimo}». |
| Unidad, zona o fuente insuficientemente documentadas | «Falta confirmar {campo}. Consulta la documentación de la fuente antes de enviar el archivo». Si la unidad es incompatible, mostrar la declarada y la exigida. |
| Solo uno elegible | «{id} aparece primero porque es el único suministro con datos suficientes. En este lote no hay otro con el que compararlo». Si solo se muestra uno por cupo, usar «Se muestra 1 de {válidos} por el cupo elegido». |
| Ninguno elegible | «Ningún suministro reúne los requisitos de esta ventana. Revisa los motivos de exclusión o elige otro periodo». Mostrar resumen y causas, sin tabla de puestos ni descarga de ranking. |
| Fuente sin evaluación documentada | **«La utilidad del modelo para esta fuente está pendiente de evaluación. Este orden es exploratorio. Revisa la procedencia, la cobertura y los antecedentes antes de considerar una visita».** Mostrar antes del envío y en el informe; una carga exitosa no acredita validación. |

Los totales y ejemplos de error procederían del validador. Presentar el resumen en texto junto al campo y anunciarlo al lector de pantalla. Permitir consultar el detalle sin desplegar cientos de fechas por defecto.

## Decisiones previas a implementar

- **Duración y elegibilidad.** Elvis auditó nueve cortes; siete tenían calendario completo para ambas duraciones. Dos cruzaban la columna ausente del 18/09/2016. Comparó coberturas candidatas del 80 %, 90 % y 95 % por mitad (45/45 o 182/183 días), con lecturas en ambos extremos. Son reglas del estudio. El contrato revisado debe fijar duración, cobertura, extremos, manejo de días adicionales y motivos de exclusión antes de convertirlos en mensajes obligatorios.
- **Medición y trazabilidad.** Acordar unidades admitidas, agregación diaria, cambios de hora, procedencia verificable y definición del corte. Nombrar responsable y evidencia para declarar una población evaluada. En ausencia de evidencia, mostrar el aviso exploratorio.
- **Objetivo y evidencia.** El estudio SGCC examina la etiqueta histórica FLAG. La elegibilidad cuenta historiales utilizables; no mide rendimiento. Para estimar utilidad de campo hacen falta resultados de inspección fechados, criterios acordados y evaluación independiente. La comparación interna de duraciones requiere protocolo y cohorte fijados antes del ajuste, sin seleccionar con el test histórico ya consultado.
- **Salida y comprensión.** Acordar cupo, desempate, esquema de exportación y política para fuentes sin evaluar (solo exploración o bloqueo). Probar el texto con analistas: pedirles que expliquen por qué una fila quedó fuera, qué significa un puesto único y qué comprobarían antes de programar una visita.

### Base revisada

[Mesa actual](../../index.html) · [Lógica del panel](../../panel_api.js) · [Diagnóstico de ventanas cortas](DIAGNOSTICO_MODELO_CORTO_FUENTES.md) · [Objetivo y evaluación](OBJETIVO_Y_EVALUACION_PROPUESTA.md) · [Auditoría de elegibilidad de Elvis](auditoria_ventanas/INFORME.md)
