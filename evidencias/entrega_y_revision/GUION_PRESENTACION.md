# ElectroShield · guion de presentación

Guion adaptable para el docente. La duración, plantilla y formato oficiales no están confirmados; el equipo debe comprobarlos. La distribución de intervenciones es una **propuesta**, no un registro de participación o aprobación.

## 1. Portada — Leo

**En pantalla:** ElectroShield. Priorización de suministros para inspección. Proyecto final de Machine Learning.

**Decir:** Presentaremos cómo el prototipo ayuda a un analista a ordenar una lista de posibles inspecciones y cuáles son sus límites.

## 2. Problema y propuesta — Leo

**En pantalla:** Un cupo de visitas exige decidir qué suministros revisar primero. El sistema devuelve prioridades y curvas; el analista decide.

**Decir:** Una puntuación orienta la revisión y no confirma por sí sola una conexión irregular. La inspección en campo es una decisión humana.

**Fuente:** `../../PLAN_ElectroShield.md`; `../docs/WRITEUP_3_PAGINAS.md`.

## 3. Datos y enfoque — Elvis

**En pantalla:** Lecturas históricas SGCC de China; etiquetas FLAG; separación por suministro. Cinco series totalmente vacías excluidas. Fechas validadas y ordenadas; imputación ajustada con entrenamiento.

**Decir:** Los resultados están vinculados a las etiquetas históricas disponibles. Es necesario verificar su significado y la transferencia a una distribuidora local.

**Fuente:** `../datos_y_procedencia/INFORME_DATOS.md`; `../modelo_historico/README.md`.

## 4. Comparación y selección — Elvis

**En pantalla:** Regla de caída, Isolation Forest, LightGBM e híbrido. LightGBM sin puntuación de anomalía: AP de validación **0,3263** y ROC-AUC **0,7882**.

**Decir:** La familia se seleccionó por AP de validación. La selección se hizo antes de la evaluación de ranking presentada después.

**Fuente:** `../modelo_historico/corridas.json`; `../modelo_historico/REVISION_ETAPA3.md`.

## 5. Resultado principal con K=100 — Hector

**En pantalla:** Test retrospectivo: 6 357 suministros elegibles, 542 positivos etiquetados. LightGBM: **65/100 = 65 %** de precisión, cobertura **65/542 = 11,99 %**. Regla de caída: **2/100 = 2 %**, cobertura **2/542 = 0,37 %**.

**Decir:** Precisión compara positivos entre los 100 priorizados; cobertura compara esos positivos con todos los positivos elegibles. Test había tenido una consulta previa y la regla tiene un empate en el corte, resuelto por CONS_NO ascendente. No son inspecciones confirmadas.

**Fuente:** `../evaluacion_ranking/resultados/metricas.csv`; `../evaluacion_ranking/README.md`; `../evaluacion_ranking/resultados/registro.json`.

## 6. Arquitectura e integración — Hector

**En pantalla:** Diagrama incorporado de `../impacto_y_arquitectura/arquitectura_implementada.png`: CSV, validación de API, modelo guardado, ranking por cupo, panel y exportación.

**Decir:** La API valida el calendario, excluye series totalmente vacías y aplica K. El panel muestra la respuesta y exporta las filas recibidas. La heurística y la simulación del panel son modos separados.

**Fuente:** `../integracion_y_pruebas/INFORME_INTEGRACION.md`; `../api.py`; `../panel_api.js`. La imagen se verificó visualmente en la presentación, pero sus textos pequeños deben comprobarse con el proyector de destino.

## 7. Demostración — Leo

**En pantalla:** Lote sintético `success.csv`, modelo guardado real, K=2. Entrada y resultados técnicos de prueba, no visitas de campo.

**Decir y hacer:** Seguir `GUIA_DEMO_PRESENTACION.md`: iniciar servidor, cargar el lote, solicitar el ranking, consultar ambas curvas y exportar. La comprobación anterior reportó cuatro recibidos, tres válidos, `VACIA` excluido y el orden Z001/Z002.

**Fuente:** `DEMO.md`; `../integracion_y_pruebas/INFORME_INTEGRACION.md`; `../integracion_y_pruebas/evidencias/success.csv`.

## 8. Impacto económico simulado — Yhonaiker

**En pantalla:** Beneficio neto estimado en soles, K=100 y horizonte de 180 días:

| Escenario | LightGBM | Regla de caída |
|---|---:|---:|
| Conservador | −S/ 10 437,00 | −S/ 14 859,60 |
| Base | S/ 1 689,00 | −S/ 11 578,80 |
| Optimista | S/ 18 378,00 | −S/ 8 157,60 |

**Decir:** Son escenarios construidos con supuestos ilustrativos de recuperación, energía, tarifa y costo de visita. No son ingresos observados ni una validación de campo. La diapositiva incorpora el gráfico de `../impacto_y_arquitectura/impacto_economico.png`; sus supuestos completos están en `../impacto_y_arquitectura/README.md`.

**Fuente:** `../impacto_y_arquitectura/resultados.csv`; `../impacto_y_arquitectura/README.md`; `../impacto_y_arquitectura/REVISION_ETAPA6.md`.

## 9. Escalabilidad y próximos pasos — Yhonaiker

**En pantalla:** Verificar procedencia y uso de datos; validar etiquetas, desempeño y costos con datos locales autorizados; diseñar un posible piloto; evaluar seguridad e integración antes de un despliegue.

**Decir:** Son propuestas futuras. No se presenta como existente un piloto, cliente, alianza ni despliegue.

**Fuente:** `../docs/WRITEUP_3_PAGINAS.md`; `../impacto_y_arquitectura/README.md`.

## Cierre y tareas del equipo

La distribución propuesta asigna dos secciones a cada integrante, además de la portada. El equipo puede reasignarlas y ajustar extensión al tiempo real del curso. Antes de presentar: confirmar formato y duración, ejecutar la demo en el equipo de destino, revisar legibilidad del diagrama y acordar quién responderá preguntas.
