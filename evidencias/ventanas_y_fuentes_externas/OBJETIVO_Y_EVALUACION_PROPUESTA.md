# ElectroShield · propuesta de objetivo y evaluación

Documento de trabajo para la siguiente etapa. Las decisiones sobre etiquetas, población y evaluación son propuestas pendientes de acuerdo; no se ha entrenado un modelo nuevo ni se atribuye aprobación individual. Se basa en el plan del proyecto (no incluido en esta copia pública), el [Writeup](../../docs/WRITEUP_3_PAGINAS.md), el [informe de fase 8](INFORME_FASE8.md), el [plan de ventanas cortas](PLAN_MODELO_VENTANA_CORTA.md) y la [preparación LCL](INFORME_PREPARACION_EXTERNA.md).

## Usuario, decisión y objetivo propuesto

El usuario previsto es un analista de control de pérdidas o fiscalización de una distribuidora. Cuando el equipo dispone de un cupo limitado de visitas, necesita decidir **qué suministros revisar primero**, considerando el historial de consumo y otros antecedentes autorizados. La persona revisa la información, puede pedir datos adicionales y decide si corresponde solicitar una inspección.

**Propuesta de objetivo:** ordenar suministros elegibles al momento de decisión para que, dentro de un cupo K fijado previamente, se prioricen aquellos cuya inspección posterior tenga mayor posibilidad de encontrar una irregularidad definida y verificable. La definición del hallazgo, la ventana de seguimiento y la población deben acordarse antes de desarrollar o evaluar un nuevo modelo. Una puntuación o alerta es una señal de revisión: **no confirma hurto, no es una sanción y no sustituye una inspección**. No se afirma que la puntuación actual sea una probabilidad calibrada para esta población.

## Qué sería un positivo

Para el objetivo propuesto, un positivo sería una **irregularidad incluida en un protocolo acordado, encontrada y documentada por una inspección válida posterior a la decisión**, con fecha y evidencia del resultado. El equipo debe precisar cuáles hallazgos cuentan, quién los confirma y cómo tratar apelaciones o resultados inconclusos. No se debe equiparar automáticamente ese desenlace futuro con `FLAG` de SGCC: su procedimiento de asignación individual no está suficientemente documentado.

Un suministro no inspeccionado tiene resultado **desconocido**: no se sabe si una inspección habría encontrado algo. Etiquetarlo como negativo mezclaría ausencia de comprobación con ausencia de irregularidad y podría distorsionar entrenamiento y evaluación. Una inspección negativa es aquella realizada y documentada como sin hallazgo bajo el protocolo; una visita cancelada o inconclusa debe mantenerse sin etiqueta hasta su resolución.

## Evidencias y pendientes

| Tema | Evidencia y resultado | Qué demuestra | Pendiente / límite |
|---|---|---|---|
| SGCC: selección | [corridas.json](../modelo_historico/corridas.json), [Writeup](../../docs/WRITEUP_3_PAGINAS.md) | LightGBM sin anomalía se seleccionó por AP 0,3263 en validation; ROC-AUC 0,7882. | Etiquetas históricas, no inspecciones propias; procedimiento y fiabilidad individual requieren comprobación. |
| SGCC: ranking | [métricas de etapa 4](../evaluacion_ranking/resultados/metricas.csv), [protocolo](../evaluacion_ranking/README.md) | En test con K supuesto de 100, 65/100 tenían `FLAG=1` para LightGBM y 2/100 para caída. | Test tuvo una consulta previa; los empates afectan el corte de la regla. No demuestra desempeño local. |
| Home B | [informe de fase 8](INFORME_FASE8.md), auditoría provisional (no incluido en esta copia pública) | La captura aportada por el usuario muestra una respuesta para una vivienda en la ruta histórica; la conversión contiene estimaciones diarias provisionales. | Un puesto entre uno no compara viviendas. Convención de potencia, zona y agregación pendientes; sin etiqueta de hurto verificable no puede calcularse precisión. |
| Low Carbon London | [preparación externa](INFORME_PREPARACION_EXTERNA.md), [revisión temporal](REVISION_MARCAS_LCL.md), [README](README.md) | Se preparó una semana de dos hogares y se cotejó un día con otra copia; la semana fue rechazada por ventana insuficiente según el ensayo reportado. | Convención para toda la copia y cobertura fuera del prefijo pendientes; no hay etiqueta de hurto para esta prueba ni precisión calculable. |
| Simulación económica | [resultados y supuestos](../impacto_y_arquitectura/README.md), [tabla](../impacto_y_arquitectura/resultados.csv) | Escenarios ilustrativos a 180 días con K=100, no cobros observados. | Tarifas, fracción recuperable y costos requieren validación local; no son ahorros reales. |
| API e interfaz | [informe de integración](../integracion_y_pruebas/INFORME_INTEGRACION.md), [README fase 8](README.md), [pruebas del panel](../../tests/test_panel_api.cjs) | Hay validaciones, ranking, curva y exportación; las pruebas reportadas incluyen casos sintéticos y respuestas controladas. | Aceptar un archivo o mostrar una puntuación no demuestra exactitud, explicación causal ni utilidad operacional. |

## Evaluación en otra población: propuesta

1. **Definir la decisión antes de los datos:** población objetivo, fecha de decisión `t0`, horizonte de inspección, cupo y regla de elegibilidad. Usar únicamente lecturas disponibles antes de `t0`; registrar fechas de disponibilidad y exclusiones.
2. **Conseguir desenlaces verificables:** para cada suministro registrar fecha de inspección, tipo y resultado del hallazgo, evidencia, estado de revisión, resultados inconclusos y posibles rectificaciones. Acordar un protocolo y proteger identificadores y permisos de uso.
3. **Registrar cómo se seleccionaron casos:** población elegible completa, puntuación o criterio disponible en ese momento, motivo de selección, cupo, visitas realizadas y no realizadas, y cambios durante el proceso. Si solo se inspeccionan los casos de mayor riesgo, las etiquetas no representan a todos; una muestra de comparación seleccionada con probabilidades conocidas puede ayudar a estudiar ese sesgo, si el equipo operativo la autoriza y diseña.
4. **Prevenir fugas:** separar suministros entre entrenamiento y evaluación; cuando corresponda, reservar períodos posteriores y evitar ventanas solapadas o mediciones posteriores a la decisión. Ajustar imputación y cualquier transformación solo en entrenamiento.
5. **Evaluar para la decisión:** fijar antes del análisis K, precisión@K y cobertura cuando exista referencia suficiente para estimar positivos de la población; incluir recuentos, incertidumbre, ausencias de resultados y comparación con una estrategia de referencia. Si solo una parte fue inspeccionada, no presentar la cobertura poblacional como conocida sin un diseño que la sustente. Revisar resultados por zona, tipo de usuario y cobertura de datos para detectar sesgos y exclusiones desiguales.
6. **Validar la utilidad:** comprobar si la información ayuda al analista y si las inspecciones producen resultados reproducibles; costos, recuperación y beneficios requieren mediciones reales. La aceptación técnica y el rendimiento estadístico son requisitos distintos.

## Coherencia entre informe, interfaz y pruebas

| Afirmación o interacción | Evidencia actual | Estado |
|---|---|---|
| El analista recibe una lista, una puntuación, una curva y una exportación. | [panel_api.js](../../panel_api.js), [test_panel_api.cjs](../../tests/test_panel_api.cjs), [informe de integración](../integracion_y_pruebas/INFORME_INTEGRACION.md). | Implementación y pruebas técnicas reportadas; las pruebas de panel usan respuestas controladas. |
| La puntuación explica por qué se priorizó un suministro y qué acción concreta tomar. | El panel muestra puntuación, curva y cobertura; no se identifica una explicación causal por suministro en las pruebas revisadas. | **Pendiente:** diseñar y validar mensajes de orientación y explicaciones con usuarios; no atribuir una causa a los cambios observados. |
| El modo experimental deja clara su procedencia y sus límites. | [panel_api.js](../../panel_api.js) incluye contrato, fuente declarada y advertencia sobre rendimiento externo; pruebas controladas verifican la exportación. | Verificación de comprensión humana y lote real conforme pendientes. |
| Procesar un archivo grande por bloques ya funciona de extremo a extremo. | [api.py](../../api.py) lee la carga completa; la lectura secuencial de LCL es un preparador separado. | **No demostrado.** Medir capacidad y diseñar procesamiento por bloques antes de prometerlo. |
| Una alerta confirma hurto o el número mostrado es una probabilidad válida de hurto local. | No hay calibración ni validación externa documentada para esa interpretación. | **No sustentado.** Presentar la cifra como prioridad, con decisión humana. |

## Guion de presentación · aproximadamente 2–3 minutos

> Imaginemos que una distribuidora tiene muchas lecturas de consumo, pero su equipo solo puede visitar unos pocos suministros. El problema es decidir por dónde empezar. ElectroShield propone ayudar al analista a ordenar esa revisión: se carga un archivo, se indica cuántas visitas se pueden considerar y se obtiene una lista con curvas de consumo.
>
> La lista no declara que alguien haya cometido hurto. Es una invitación a revisar información: cambios de consumo pueden tener causas normales, errores de medición o falta de datos. El analista debe revisar los antecedentes y decidir si necesita más información o si corresponde una inspección.
>
> Hasta ahora hemos desarrollado el modelo con datos históricos SGCC de China. En una evaluación retrospectiva de ese mismo conjunto, con un cupo supuesto de cien, el modelo colocó 65 registros con etiqueta positiva entre los cien primeros. Esta cifra compara con las etiquetas disponibles; no son visitas realizadas por nuestro equipo, y la partición de prueba ya había tenido una consulta previa.
>
> También probamos el recorrido de la interfaz con una vivienda de Home B. El sistema mostró una puntuación, pero solo había una vivienda, de modo que el primer puesto no es una comparación real. Además, la conversión de las lecturas necesita verificación. Con Low Carbon London preparamos una semana de datos de dos hogares; el modelo actual requiere una ventana mucho más larga, por lo que esa muestra no permite evaluarlo. Ninguna de esas pruebas externas tiene etiquetas verificadas para medir la precisión de detección.
>
> La siguiente etapa sería acordar qué resultado buscamos, obtener datos autorizados y registrar inspecciones y sus resultados. También necesitamos saber por qué se eligieron los casos visitados, para no confundir los no inspeccionados con casos normales. Con una evaluación separada podremos saber si el sistema ayuda a priorizar en esa población. Los beneficios económicos que presentamos, por ahora, son escenarios con supuestos; no son ahorros ya conseguidos.

Duración estimada de lectura: 2–3 minutos a ritmo habitual; el equipo debe ensayar y ajustarla.

## Preguntas para el equipo

1. ¿Qué irregularidades y qué evidencia constituyen un positivo? ¿Quién decide los casos disputados o inconclusos?
2. ¿Cuál es la población, el cupo real, la fecha de decisión y el plazo razonable para completar una inspección?
3. ¿De dónde vendrán las lecturas y etiquetas autorizadas, con qué permisos y calidad, y cómo se registrarán la fecha y el resultado de cada visita?
4. ¿Cómo se eligieron históricamente los inspeccionados? ¿Qué sabemos de los no inspeccionados y cómo se medirá el sesgo de selección?
5. ¿Qué duración de historial y tratamiento de ausencias son operativamente razonables y cuáles son sus efectos en distintos grupos?
6. ¿Cómo se separarán hogares y períodos, se evitará el uso de información posterior y se fijarán K, métricas y comparador antes de evaluar?
7. ¿Qué información y advertencias necesita el analista para decidir sin interpretar una puntuación como prueba o probabilidad confirmada?
8. ¿Se cuenta con condiciones para una validación local, un protocolo de seguimiento y una revisión humana documentada antes de presentar un nuevo modelo como útil?
