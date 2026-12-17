# Segundo parcial POAD - Dashboard analítico de comercios de Mendoza

Repositorio de entrega: https://github.com/Agus1906/POAD_Segundo_Parcial

**[Abrir el informe del segundo parcial (PDF)](output/pdf/POAD_Parcial_2_Resuelto.pdf)**

![Vista del dashboard](reports/capturas/01_resumen.png)

Continuación de https://github.com/AlejandroPascolo/parcial-poad-dash
Base de código: commit 123e817ee6d3d54dd1f7f69cc5c7874e95933ef5.

## Preparación del examen final

- [Guía de defensa oral para los cuatro integrantes (PDF, 14 páginas)](final/output/pdf/Guia_Defensa_Final_POAD.pdf)
- [Guion y temario editables](final/guia_defensa.json)
- [Comprobación de datos, particiones y modelos](final/verificar_defensa.py)
- [Ensayo automático de la demostración](final/ensayar_demostracion.py)
- [Generador del PDF de preparación](final/generar_guia.py)
- [Empaquetado de la preparación](final/empaquetar_final.py)

La guía distribuye ETL, visualización, estadística/XGBoost y red neuronal entre los cuatro integrantes, e incluye demostración, preguntas y repaso teórico. El reparto y los tiempos son propuestas de ensayo.

Desde la raíz del proyecto, usando el Python del entorno con las dependencias instaladas:

```powershell
python -X utf8 final/verificar_defensa.py
```

Para ensayar las interacciones, iniciar primero el dashboard con `python app.py` y luego ejecutar en otra consola:

```powershell
python -X utf8 final/ensayar_demostracion.py
```

El ensayo de navegador requiere las dependencias de `requirements-dev.txt` y Microsoft Edge en Windows. El PDF puede consultarse directamente en GitHub sin instalar Python. `final/verificacion/estado_defensa.json` conserva la comprobación del 8 de diciembre de 2026.

## Inicio en Windows
1. Instalar Python 3.14 (versión verificada).
2. Abrir PowerShell en esta carpeta.
3. `python -m venv .venv`
4. `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
5. `.\.venv\Scripts\python.exe app.py`
6. Abrir http://127.0.0.1:8050

Se incluye el modelo entrenado. Para reproducir el entrenamiento:
`.\.venv\Scripts\python.exe entrenar.py`

En la máquina de preparación también se puede usar `Abrir_Dashboard.cmd`.
El servidor es local; cerrar su consola para detenerlo. No requiere GPU.

## Estimación comercial con XGBoost

La sección 4 estima el número de comercios por calle usando actividades de cartelería, descripciones de actividad diferentes y sectores diferentes. Se entrenó en 209 calles y se reservó un conjunto de 53 calles (semilla 7). Los filtros por actividad no cambian esta evaluación global.

Resultados de prueba: R² = 0,8484; RMSE = 23,22 comercios; MAE = 7,90 comercios. La referencia que predice la media de entrenamiento obtuvo MAE = 36,27. Las métricas completas y ambas particiones están en reports/.

- [Entrenamiento reproducible](entrenar_xgboost.py)
- [Métricas y parámetros](reports/metricas_xgboost.json)
- [Predicciones de las 53 calles de prueba](reports/prueba_calles_xgboost.csv)
- [Captura del módulo](reports/capturas/06_xgboost.png)

Para reproducir: `python entrenar_xgboost.py`. Se incluye `models/comercios_xgboost.json`; consultar una calle carga el modelo y ejecuta inferencia, sin reentrenar. El gráfico de dispersión y el CSV usan solo calles de prueba.

El módulo estima asociaciones del registro existente. No predice crecimiento futuro, densidad por km², rentabilidad ni capacidad disponible. Las variables se calculan de la misma fotografía de datos y su importancia no es causal. No se presentan las calles de entrenamiento como prueba del rendimiento.

## Funcionalidad
- ETL estricto con pandas y reporte de auditoría.
- Filtros por calle y sector; KPIs, ranking, dona, mapa e histograma.
- Media, mediana, desviación poblacional, cuartiles y máximo con NumPy.
- Red neuronal MLP con dos capas ocultas (64,32), TF-IDF y scikit-learn.
- Partición estratificada 80/20 por descripción distinta, previa a vectorización.
- Métricas reales frente a baseline, matriz de confusión y CSV de prueba.
- Inferencia desde el dashboard y exportación CSV del filtro actual.
- Vistas globales Matplotlib y Seaborn del P1 conservadas.

## Alcance y limitaciones
La fuente no tiene fechas ni coordenadas. No se presenta como información en tiempo real ni como un pronóstico. Un ID puede tener varias actividades. Las categorías son reglas heredadas del P1; la red aprende etiquetas débiles, no categorías municipales validadas. Las probabilidades no están calibradas. El F1 macro y los errores por clase deben acompañar la accuracy; no usar para decisiones administrativas automáticas.

El gráfico de sectores cuenta actividades (cada fila en un sector), evitando asignar arbitrariamente el sector de la primera actividad a todo un comercio. El ranking por calle cuenta un ID una vez; si se incorporan IDs multicalle, usa la primera fila por ID_Registro dentro del filtro. La auditoría registra esta situación.

## Arquitectura
- `backend/etl.py`: extracción, validación, transformación y filtros.
- `backend/normalizacion.py`: equivalencias de calles del P1.
- `backend/estadistica.py`: descripción con NumPy.
- `backend/modelo.py`: carga e inferencia, sin entrenamiento en callbacks.
- `entrenar.py`: entrenamiento offline reproducible.
- `view/dashboard.py`: presentación Dash y callbacks.
- `view/*_utils.py`: visualizaciones heredadas.
- `assets/style.css`: estilo y adaptación de pantalla.
- `data/comercios.csv`: fuente original conservada.
- `models/sector_mlp.joblib`: artefacto local confiable; no cargar joblib ajenos.
- `reports/*.json`: auditoría, resultados y verificación.
- `reports/*descripciones.csv`: particiones recuperables.
- `reports/capturas/`: evidencia de funcionamiento.
- `scripts/verificar.py`: comprobaciones de datos y navegador (Edge Windows).
- `scripts/generar_informe.py`: genera el PDF de documentación.

## Verificación opcional del navegador
`python -m pip install -r requirements-dev.txt`
Con el servidor iniciado, ejecutar `python scripts/verificar.py`.
El script usa Microsoft Edge instalado en la ruta estándar de Windows.

## Entrega para revisión docente

- [Informe completo en PDF](output/pdf/POAD_Parcial_2_Resuelto.pdf)
- [Backend y ETL](backend/etl.py)
- [Entrenamiento de la red neuronal](entrenar.py)
- [Métricas del modelo](reports/metricas_modelo.json)
- [Verificación de funcionamiento](reports/verificacion.json)
- [Captura de la clasificación](reports/capturas/03_modelo.png)

El repositorio incluye el CSV y el modelo entrenado. GitHub permite revisar código y documentación; para usar los filtros y ejecutar inferencias hay que iniciar la aplicación localmente con las instrucciones anteriores.

## Fuentes
CSV versionado del repositorio del equipo. La documentación original atribuye la fuente a https://datos.ciudaddemendoza.gob.ar/dataset/comercios-habilitados (junio 2026); no se descargó una versión nueva ni se verificó su fecha de actualización.
Apoyo del curso: ejemplos scikit, tensorflow y pytorch y Aprendizaje profundo.pdf en C:/POAD.
Documentación oficial: https://scikit-learn.org/stable/modules/neural_networks_supervised.html , https://dash.plotly.com/basic-callbacks y https://xgboost.readthedocs.io/en/stable/python/python_api.html

La documentación DOCX del P1 y los módulos originales de esquema/fuente se mantienen como historial; la ejecución del P2 utiliza backend/etl.py.
