# Hoja para reunión · ventanas de 90 y 365 días

**Estado: propuesta para discusión; no hay duración, cohorte ni protocolo aprobados.** Los números siguientes describen disponibilidad de lecturas, no desempeño de un modelo.

## Objetivo de la reunión

ElectroShield busca ayudar a un analista de una distribuidora a decidir **qué suministros revisar primero** cuando las visitas son limitadas. La lista orienta una revisión humana: una alerta no confirma hurto. Propuesta de objetivo y desenlace: [OBJETIVO_Y_EVALUACION_PROPUESTA.md](OBJETIVO_Y_EVALUACION_PROPUESTA.md).

Una ventana de **90 días** usa aproximadamente tres meses de lecturas anteriores a una fecha de corte; una de **365 días** usa un año. Una ventana más corta podría ser útil cuando no existe mucho historial; la anual puede contener más estaciones. Ninguna es necesariamente mejor: falta experimentar. Para atribuir diferencias a la duración, proponemos comparar **los mismos suministros elegibles, con el mismo corte, etiqueta, cupo y criterios**, porque si cada ventana usa hogares diferentes, el resultado también puede cambiar por quiénes entraron en la comparación.

## Datos disponibles y elegibilidad

El [manifiesto y reporte corregidos](auditoria_ventanas_corregida/INFORME.md) revisan SGCC: 42.367 suministros con alguna lectura, tras excluir cinco completamente vacíos; nueve cortes y umbrales candidatos de 80 %, 90 % y 95 % de observaciones por mitad, con ambos extremos presentes. Esos umbrales **no están validados ni acordados como norma**. Se muestran ejemplos al 90 %; los totales incluyen train, validation y test solo como descripción. La intersección son los mismos suministros que cumplen ambas ventanas en el mismo corte.

La [revisión independiente de Hector](REVISION_AUDITORIA_VENTANAS.md) detectó que 12 campos de faltantes por fecha en las ventanas incompletas heredaban datos de la ventana anterior. La revisión recalculó independientemente **dos cortes completos** para ambas duraciones y los tres umbrales, y reprodujo los tres productos; **no recalculó independientemente todos los nueve cortes**. Los productos corregidos y la comparación exacta con los anteriores están en [auditoria_ventanas_corregida](auditoria_ventanas_corregida/COMPARACION_ANTERIOR.md); los anteriores se conservan. El campo por fecha ahora queda no disponible para una ventana de calendario incompleta. Sus cero elegibles significan que la regla no se puede evaluar sobre el calendario civil completo, no que se haya demostrado que no existan hogares con lecturas.

| Corte | 90 días: período y elegibles | 365 días: período y elegibles | Cohorte común |
|---|---|---|---:|
| 31/03/2015 | 01/01/2015–31/03/2015: **27.316** | 01/04/2014–31/03/2015: **19.974** | **19.330** |
| 31/12/2015 | 03/10/2015–31/12/2015: **23.544** | 01/01/2015–31/12/2015: **23.276** | **22.988** |
| 31/03/2016 | 02/01/2016–31/03/2016: **39.933** | 02/04/2015–31/03/2016: **22.927** | **22.299** |
| 30/06/2016 | 02/04/2016–30/06/2016: **40.296** | 02/07/2015–30/06/2016: **23.432** | **22.992** |

En el corte 31/12/2014 solo hay **9 elegibles** a 90 días frente a **19.760** a 365 días; la intersección es de **8**, insuficiente para un cupo de 50 o 100. Los cortes 30/09/2016 y 31/10/2016 atraviesan el 18/09/2016, fecha sin columna: **ambas ventanas son no auditables**. En esas filas cero elegibles no demuestra que no existan hogares con lecturas; el calendario completo no puede evaluarse. Los demás cortes y desgloses están en [resumen_elegibilidad.csv](auditoria_ventanas_corregida/resumen_elegibilidad.csv) y [comparacion_cohortes.csv](auditoria_ventanas_corregida/comparacion_cohortes.csv). La auditoría cubre nueve cortes, no todos los días posibles.

El [diagnóstico anterior](DIAGNOSTICO_MODELO_CORTO_FUENTES.md) también documenta **19.488 elegibles** para los primeros 90 días de 2014 y **19.760** para el año 2014, ambos al 90 %. Esas dos ventanas tienen **cortes distintos**, por lo que no sustituyen una comparación sobre la misma cohorte y fecha. El diagnóstico reporta un recálculo independiente de esos primeros conteos. El alcance de la revisión independiente de Hector para esta auditoría está acotado y documentado en [REVISION_AUDITORIA_VENTANAS.md](REVISION_AUDITORIA_VENTANAS.md): recálculo completo de dos cortes (2014-12-31 y 2015-03-31) en 90/365 días y 80/90/95 %, más reproducción de los tres productos; no hubo recálculo independiente fila por fila de los otros siete cortes. La [revisión de marcas LCL](REVISION_MARCAS_LCL.md) documenta otra comprobación vinculada a Hector sobre un tema distinto.

- **FLAG de SGCC:** es una etiqueta retrospectiva; no hay fecha de inspección individual verificada ni detalle suficiente de asignación. Un ensayo con ella no demuestra que se prediga una inspección futura.
- **Home B:** una vivienda con datos de potencia de 2014–2016 y conversión diaria provisional; no hay etiqueta de hurto verificada y siguen pendientes semántica de potencia, zona y agregación. Una puntuación no mide precisión.
- **Londres:** muestra preparada de dos hogares durante siete días; se cotejó directamente un día y la convención para el resto del archivo sigue pendiente. No hay etiqueta de hurto y esa muestra no cubre 90 ni 365 días.

Preguntas abiertas tras las comprobaciones disponibles: ¿Por qué hay tan pocos elegibles en el primer corte? ¿Cómo cambian exclusiones y clases por estación, cobertura y grupo? ¿Qué hacer con la fecha ausente sin inventar lecturas? ¿Son suficientes los positivos en **train y validation** para el K acordado? La fecha del FLAG y su relación con cada corte siguen sin verificarse.

## Decisiones que el equipo debe registrar

1. **Duración:** ¿estudiar 365 días como candidato inicial y 90 como comparación, o ambas sin priorizar? El diagnóstico propone 365; no es una selección final.
2. **Cohorte, fechas y cobertura:** fijar cortes válidos por adelantado, usar la intersección por corte para comparar duración, acordar umbral y sensibilidad 80/90/95 %, y documentar exclusiones. Elegir y ajustar con **train/validation**, no por resultados de test; test histórico ya tuvo consultas previas.
3. **Cupo K:** acordar antes de medir qué capacidad supuesta o real representa. K=50/100 son candidatos del diagnóstico solo si la cohorte y los positivos permiten una comparación útil; no están aprobados para este nuevo ensayo.
4. **Comparador:** considerar la regla de caída `1 − media de la segunda mitad / (media de la primera mitad + 0,00001)`, con igual ventana, corte, cohortes y K; fijar desempate y tratamiento de faltantes antes de entrenar.
5. **Afirmaciones y evaluación:** predefinir métricas, incertidumbre y desgloses, y separar los tres alcances siguientes. Registrar las decisiones y quién las aprueba, sin anticipar una conclusión.

| Alcance | Qué puede afirmarse | Qué no puede afirmarse |
|---|---|---|
| **Experimento retrospectivo SGCC** | Asociación con el FLAG guardado y estabilidad entre cortes, si se ejecuta el protocolo acordado. | Predicción de una inspección futura o hallazgo confirmado; FLAG no tiene fecha de evento verificable. |
| **Prueba técnica externa** | Calidad de datos, aceptación/rechazo del archivo, ejecución y visualización, según lo realmente probado. | Precisión de hurto, transferencia o utilidad en campo sin etiquetas y validación apropiadas. |
| **Evaluación futura con inspecciones** | Podría medir utilidad con una población autorizada, resultados fechados y verificables y protocolo independiente. | No se ha realizado; no convertir los no inspeccionados en negativos ni ignorar cómo se seleccionaron los casos. |

**Nota:** no se entrenó, puntuó ni eligió un modelo nuevo para preparar esta hoja. Antes de iniciar cualquier ensayo, el equipo debe resolver las preguntas y documentar el protocolo.
