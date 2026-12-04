# Informe para preparar la entrega de ElectroShield

Revisión documental del 3 de diciembre de 2026. Dirigida a Elvis y al equipo para coordinar el paquete final; no constituye una aprobación ni una solicitud enviada a otra persona. Se contrastaron el árbol actual y `entrega_y_revision/ElectroShield_demo.zip`, sin regenerar el ZIP ni ejecutar modelos.

## Requisitos y decisiones pendientes

La ficha «Proyecto Final (Grupal)» del curso exige presentar el producto en GitHub o Kaggle, al menos un modelo, secciones de reseña Markdown para el problema y el modelo, y documentación de impacto y viabilidad. El paquete principal de presentación debe seguir la plantilla proporcionada e incluir una demostración web o video y un escrito con enlaces al material fuente. El Writeup debe incorporarse al entorno de trabajo y tener **mínimo tres páginas**. La ficha no especifica que el Writeup deba ser PDF, Word o Markdown, ni exige que toda la documentación o la demo estén en un único ZIP. La declaración grupal indica que se documentará el uso de IA.

**El equipo debe confirmar:** plantilla realmente aplicable y pautas de arquitectura, formato de archivo del Writeup y modo de incorporación, hora de entrega y URL de GitHub/Kaggle con acceso comprobado. El Markdown actual no tiene paginación definitiva, de modo que todavía no puede certificarse el mínimo de tres páginas. Confirmar también cómo se entregarán y harán accesibles los documentos complementarios y la demo web o video. La presentación de Spaces se enlaza en [PRESENTACION.md](PRESENTACION.md); el acceso de terceros no se ha verificado.

## Lo que ya contiene el ZIP de demo

`ElectroShield_demo.zip` tiene el código de API, puntuador y panel; los dos archivos de requisitos; el modelo guardado `modelo_historico/seleccion.joblib`; `success.csv` y el CSV sintético de referencia; pruebas de API y panel; el informe de integración; y guías de etapa 7. Es un paquete mínimo de demostración, no una entrega integral ya verificada.

Las copias empaquetadas de `entrega_y_revision/GUION_PRESENTACION.md` y `entrega_y_revision/REVISION_FINAL.md` difieren de las del árbol. Tras las correcciones de atribución de esta revisión, también es necesario sustituir en el ZIP `entrega_y_revision/DEMO.md` y `entrega_y_revision/GUIA_DEMO_PRESENTACION.md` por las versiones actuales. Elvis debe regenerar o actualizar el paquete una vez acordado su contenido, o identificar una fuente canónica accesible para cada documento; esta revisión no lo ha modificado.

## Enlaces faltantes dentro del ZIP actual

El informe empaquetado `integracion_y_pruebas/INFORME_INTEGRACION.md` enlaza cuatro archivos presentes en el árbol pero ausentes del ZIP:

- `integracion_y_pruebas/evidencias/summary.json`
- `integracion_y_pruebas/evidencias/browser_result.json`
- `integracion_y_pruebas/evidencias/browser_extra_result.json`
- `integracion_y_pruebas/evidencias/invalid_reading_inf.csv`

Elvis puede incluirlos conservando esas rutas, o el equipo puede publicar una copia autorizada accesible y ajustar los enlaces. `success.csv` y `download_priorizacion_api.csv` sí están en el ZIP. Los cuatro enlaces del informe deben volver a comprobarse en el paquete actualizado.

## Material complementario para el Writeup

El ZIP no contiene el propio `docs/WRITEUP_3_PAGINAS.md`. Si se incorpora conservando sus enlaces relativos, además de los archivos ya presentes necesita estas rutas, agrupadas aquí sin repetir:

- `datos_y_procedencia/INFORME_DATOS.md`;
- `modelo_historico/corridas.json` y `modelo_historico/README.md`;
- `evaluacion_ranking/resultados/metricas.csv`, `evaluacion_ranking/README.md` y `evaluacion_ranking/BORRADOR_WRITEUP.md`;
- `impacto_y_arquitectura/resultados.csv`, `impacto_y_arquitectura/README.md`, `impacto_y_arquitectura/REVISION_ETAPA6.md`, `impacto_y_arquitectura/VISUALES.md`, `impacto_y_arquitectura/impacto_economico.png` y `impacto_y_arquitectura/arquitectura_implementada.png`;
- los tres JSON de evidencia de etapa 5 enumerados arriba;
- `docs/REGISTRO_FASES_1_A_5.md`.

El Writeup también enlaza el informe de etapa 5, los dos CSV sintéticos y `entrega_y_revision/DEMO.md`, ya presentes en el ZIP actual. `entrega_y_revision/PRESENTACION.md`, su guion, la guía de exposición y el gráfico de apoyo deben estar disponibles en el lugar acordado por el equipo; la presentación editable existe en Spaces, sin exportación PPTX local documentada. Si se publica en otra estructura, corregir los enlaces relativos y comprobarlos en el destino.

**Privacidad y distribución:** no copiar automáticamente el CSV SGCC original, particiones ni rankings individuales. Revisar también el contenido de `INFORME_DATOS.md` y otros documentos antes de compartir: pueden contener identificadores de suministros. Las condiciones de redistribución no están confirmadas. Si no se pueden compartir algunas evidencias, sustituirlas por referencias o versiones autorizadas que sostengan las afirmaciones y corregir los enlaces.

## Cifras y atribución

`corridas.json` registra LightGBM sin anomalía con AP 0,3263 y ROC-AUC 0,7882 en validation. `evaluacion_ranking/resultados/metricas.csv` registra para test K=100: 65/100 frente a 2/100, con AP 0,3367 y 0,0638; test tuvo una consulta previa y el desempate afecta el corte de la regla. `impacto_y_arquitectura/resultados.csv` respalda los seis importes del Writeup, expresados como simulaciones a 180 días. No se recalcularon métricas ni se ejecutaron modelos en esta revisión.

La demostración K=2 fue ejecutada por Codex a solicitud de Hector con `success.csv` sintético y el modelo guardado: Z001/Z002, VACIA excluido, curvas consultadas y CSV coincidente. La descripción anterior que atribuía a Hector la ejecución personal no está respaldada por la evidencia disponible; se corrigieron el Writeup y las dos guías del árbol. No consta aprobación humana formal.
