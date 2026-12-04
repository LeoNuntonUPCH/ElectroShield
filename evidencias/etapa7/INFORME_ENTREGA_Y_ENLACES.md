# Informe para preparar la entrega de ElectroShield

Revisión documental del 3 de diciembre de 2026. Dirigida a Elvis y al equipo para coordinar el paquete final; no constituye una aprobación ni una solicitud enviada a otra persona. Se contrastaron el árbol actual y `etapa7/ElectroShield_demo.zip`, sin regenerar el ZIP ni ejecutar modelos.

## Requisitos y decisiones pendientes

La ficha «Proyecto Final (Grupal)» del curso exige presentar el producto en GitHub o Kaggle, al menos un modelo, secciones de reseña Markdown para el problema y el modelo, y documentación de impacto y viabilidad. El paquete principal de presentación debe seguir la plantilla proporcionada e incluir una demostración web o video y un escrito con enlaces al material fuente. El Writeup debe incorporarse al entorno de trabajo y tener **mínimo tres páginas**. La ficha no especifica que el Writeup deba ser PDF, Word o Markdown, ni exige que toda la documentación o la demo estén en un único ZIP. La declaración grupal indica que se documentará el uso de IA.

**El equipo debe confirmar:** plantilla realmente aplicable y pautas de arquitectura, formato de archivo del Writeup y modo de incorporación, hora de entrega y URL de GitHub/Kaggle con acceso comprobado. El Markdown actual no tiene paginación definitiva, de modo que todavía no puede certificarse el mínimo de tres páginas. Confirmar también cómo se entregarán y harán accesibles los documentos complementarios y la demo web o video. La presentación de Spaces se enlaza en [PRESENTACION.md](PRESENTACION.md); el acceso de terceros no se ha verificado.

## Lo que ya contiene el ZIP de demo

`ElectroShield_demo.zip` tiene el código de API, puntuador y panel; los dos archivos de requisitos; el modelo guardado `etapa3/seleccion.joblib`; `success.csv` y el CSV sintético de referencia; pruebas de API y panel; el informe de integración; y guías de etapa 7. Es un paquete mínimo de demostración, no una entrega integral ya verificada.

Las copias empaquetadas de `etapa7/GUION_PRESENTACION.md` y `etapa7/REVISION_FINAL.md` difieren de las del árbol. Tras las correcciones de atribución de esta revisión, también es necesario sustituir en el ZIP `etapa7/DEMO.md` y `etapa7/GUIA_DEMO_PRESENTACION.md` por las versiones actuales. Elvis debe regenerar o actualizar el paquete una vez acordado su contenido, o identificar una fuente canónica accesible para cada documento; esta revisión no lo ha modificado.

## Enlaces faltantes dentro del ZIP actual

El informe empaquetado `etapa5/INFORME_INTEGRACION.md` enlaza cuatro archivos presentes en el árbol pero ausentes del ZIP:

- `etapa5/evidencias/summary.json`
- `etapa5/evidencias/browser_result.json`
- `etapa5/evidencias/browser_extra_result.json`
- `etapa5/evidencias/invalid_reading_inf.csv`

Elvis puede incluirlos conservando esas rutas, o el equipo puede publicar una copia autorizada accesible y ajustar los enlaces. `success.csv` y `download_priorizacion_api.csv` sí están en el ZIP. Los cuatro enlaces del informe deben volver a comprobarse en el paquete actualizado.

## Material complementario para el Writeup

El ZIP no contiene el propio `docs/WRITEUP_3_PAGINAS.md`. Si se incorpora conservando sus enlaces relativos, además de los archivos ya presentes necesita estas rutas, agrupadas aquí sin repetir:

- `data_analysis/INFORME_DATOS.md`;
- `etapa3/corridas.json` y `etapa3/README.md`;
- `etapa4/resultados/metricas.csv`, `etapa4/README.md` y `etapa4/BORRADOR_WRITEUP.md`;
- `etapa6/resultados.csv`, `etapa6/README.md`, `etapa6/REVISION_ETAPA6.md`, `etapa6/VISUALES.md`, `etapa6/impacto_economico.png` y `etapa6/arquitectura_implementada.png`;
- los tres JSON de evidencia de etapa 5 enumerados arriba;
- `docs/REGISTRO_FASES_1_A_5.md`.

El Writeup también enlaza el informe de etapa 5, los dos CSV sintéticos y `etapa7/DEMO.md`, ya presentes en el ZIP actual. `etapa7/PRESENTACION.md`, su guion, la guía de exposición y el gráfico de apoyo deben estar disponibles en el lugar acordado por el equipo; la presentación editable existe en Spaces, sin exportación PPTX local documentada. Si se publica en otra estructura, corregir los enlaces relativos y comprobarlos en el destino.

**Privacidad y distribución:** no copiar automáticamente el CSV SGCC original, particiones ni rankings individuales. Revisar también el contenido de `INFORME_DATOS.md` y otros documentos antes de compartir: pueden contener identificadores de suministros. Las condiciones de redistribución no están confirmadas. Si no se pueden compartir algunas evidencias, sustituirlas por referencias o versiones autorizadas que sostengan las afirmaciones y corregir los enlaces.

## Cifras y atribución

`corridas.json` registra LightGBM sin anomalía con AP 0,3263 y ROC-AUC 0,7882 en validation. `etapa4/resultados/metricas.csv` registra para test K=100: 65/100 frente a 2/100, con AP 0,3367 y 0,0638; test tuvo una consulta previa y el desempate afecta el corte de la regla. `etapa6/resultados.csv` respalda los seis importes del Writeup, expresados como simulaciones a 180 días. No se recalcularon métricas ni se ejecutaron modelos en esta revisión.

La demostración K=2 fue ejecutada por Codex a solicitud de Hector con `success.csv` sintético y el modelo guardado: Z001/Z002, VACIA excluido, curvas consultadas y CSV coincidente. La descripción anterior que atribuía a Hector la ejecución personal no está respaldada por la evidencia disponible; se corrigieron el Writeup y las dos guías del árbol. No consta aprobación humana formal.
