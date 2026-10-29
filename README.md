# Segundo parcial POAD - Dashboard analítico de comercios de Mendoza

Continuación de https://github.com/AlejandroPascolo/parcial-poad-dash
Base de código: commit 123e817ee6d3d54dd1f7f69cc5c7874e95933ef5.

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

## Publicación del segundo parcial
El repositorio público enlazado contiene la base del P1. La conexión disponible al preparar esta entrega tiene permisos de lectura, sin push. El código del P2 se entrega localmente y en ZIP; debe subirse al repositorio por un integrante con permiso antes de presentar. No se afirma que esta versión ya esté publicada.
Se incluye `PUBLICAR_GITHUB.md` con pasos concretos.

## Fuentes
CSV versionado del repositorio del equipo. La documentación original atribuye la fuente a https://datos.ciudaddemendoza.gob.ar/dataset/comercios-habilitados (junio 2026); no se descargó una versión nueva ni se verificó su fecha de actualización.
Apoyo del curso: ejemplos scikit, tensorflow y pytorch y Aprendizaje profundo.pdf en C:/POAD.
Documentación oficial: https://scikit-learn.org/stable/modules/neural_networks_supervised.html y https://dash.plotly.com/basic-callbacks

La documentación DOCX del P1 y los módulos originales de esquema/fuente se mantienen como historial; la ejecución del P2 utiliza backend/etl.py.
