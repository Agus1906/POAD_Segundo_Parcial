"""Genera la documentación del examen desde métricas y capturas verificadas."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, Preformatted
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from PIL import Image as PILImage, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf'; OUT.mkdir(parents=True,exist_ok=True)
M=json.loads((ROOT/'reports/metricas_modelo.json').read_text(encoding='utf-8'))
A=json.loads((ROOT/'reports/auditoria_etl.json').read_text(encoding='utf-8'))
R=json.loads((ROOT/'reports/estadisticas.json').read_text(encoding='utf-8'))
X=json.loads((ROOT/'reports/metricas_xgboost.json').read_text(encoding='utf-8'))
fontdir=Path('C:/Windows/Fonts')
pdfmetrics.registerFont(TTFont('Arial',str(fontdir/'arial.ttf')))
pdfmetrics.registerFont(TTFont('Arial-Bold',str(fontdir/'arialbd.ttf')))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Body',fontName='Arial',fontSize=10,leading=15,spaceAfter=10,textColor=colors.HexColor('#292929')))
styles.add(ParagraphStyle(name='SmallBody',parent=styles['Body'],fontSize=8.4,leading=12,spaceAfter=6))
styles.add(ParagraphStyle(name='TitleCustom',fontName='Arial-Bold',fontSize=27,leading=34,textColor=colors.HexColor('#292929'),spaceAfter=20))
styles.add(ParagraphStyle(name='H1Custom',fontName='Arial-Bold',fontSize=19,leading=25,textColor=colors.HexColor('#573b3e'),spaceAfter=18))
styles.add(ParagraphStyle(name='H2Custom',fontName='Arial-Bold',fontSize=12,leading=18,textColor=colors.HexColor('#333333'),spaceBefore=10,spaceAfter=8))
S=[]
def p(t,small=False):S.append(Paragraph(t,styles['SmallBody' if small else 'Body']))
def h(t):S.append(Paragraph(t,styles['H2Custom']))
def page(t):
    if S:S.append(PageBreak())
    S.append(Paragraph(t,styles['H1Custom']))
def table(rows,widths):
    data=[[Paragraph(escape(str(c)).replace('\n','<br/>'),styles['SmallBody']) for c in row] for row in rows]
    t=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eeece8')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#bdb8b0')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    S.append(t); S.append(Spacer(1,12))
def img(name,maxh=430):
    path=ROOT/'reports/capturas'/name
    w,hh=PILImage.open(path).size; scale=min(491/w,maxh/hh)
    S.append(Image(str(path),width=w*scale,height=hh*scale));S.append(Spacer(1,10))
def code(t):S.append(Preformatted(t,ParagraphStyle('Code',fontName='Courier',fontSize=8,leading=12,backColor=colors.HexColor('#f3f2ef'),borderPadding=10,spaceAfter=12)))

def pipeline():
    d=Drawing(491,325)
    labels=[('1. Extracción','data/comercios.csv · UTF-8 estricto'),('2. Transformación · pandas','Esquema, nulos, calles, IDs y sectores'),('3. Análisis · NumPy / scikit-learn / XGBoost','Descripción + red neuronal + estimación por calle'),('4. Salida · Dash / Plotly','Filtros, KPIs, gráficos, sugerencias y CSV')]
    for i,(a,b) in enumerate(labels):
        y=250-i*77
        d.add(Rect(20,y,451,58,rx=8,fillColor=colors.HexColor('#f1efeb'),strokeColor=colors.HexColor('#8b8174')))
        d.add(String(37,y+35,a,fontName='Arial-Bold',fontSize=12,fillColor=colors.HexColor('#573b3e')))
        d.add(String(37,y+15,b,fontName='Arial',fontSize=10))
        if i<3:
            d.add(Line(245,y,245,y-15,strokeColor=colors.HexColor('#573b3e')))
            d.add(Polygon([240,y-11,250,y-11,245,y-18],fillColor=colors.HexColor('#573b3e')))
    return d

# Señalización de captura real, conservando el archivo sin anotaciones.
caps=ROOT/'reports/capturas'
if (caps/'01_resumen.png').exists():
    im=PILImage.open(caps/'01_resumen.png').convert('RGB');draw=ImageDraw.Draw(im)
    f=ImageFont.truetype(str(fontdir/'arialbd.ttf'),22)
    for numero,box in [(1,(45,279,1255,350)),(2,(45,363,1394,502)),(3,(45,556,1394,1011))]:
        draw.rectangle(box,outline='#79585b',width=4)
        x,y=box[:2];draw.rectangle((x,y,x+32,y+32),fill='#79585b');draw.text((x+9,y+2),str(numero),font=f,fill='white')
    im.save(caps/'01_anotada.png')

S.append(Spacer(1,40))
p('IES 9-008 MANUEL BELGRANO · SEDE GODOY CRUZ')
S.append(Spacer(1,18))
S.append(Paragraph('Análisis comercial<br/>de la Ciudad de Mendoza',styles['TitleCustom']))
p('<b>Examen parcial N.º 2 · Software analista de datos</b>')
p('Programación Orientada al Análisis de Datos<br/>Tecnicatura Superior en Ciencia de Datos e Inteligencia Artificial<br/>Curso: 2.º 4 · Ciclo lectivo 2026')
S.append(Spacer(1,28))
table([['Integrantes','Docente'],['Emiliano Gómez\nAgustina Irisarri\nMarisa Páez\nAlejandro Páscolo','Juan Caballero Gallar']],[300,191])
p('Fecha de presentación: <b>30/10/2026</b><br/>Preparación y verificación: 29/10/2026')
h('Continuidad del primer parcial')
p('Extensión del dashboard original mediante un backend de datos, estadística descriptiva, estimación de comercios por calle con XGBoost y una red neuronal multicapa aplicada a las descripciones de actividades comerciales.')
p('<b>Repositorio público del segundo parcial:</b><br/><link href="https://github.com/Agus1906/POAD_Segundo_Parcial" color="#6b4147">github.com/Agus1906/POAD_Segundo_Parcial</link><br/>Incluye código fuente, CSV, modelo entrenado, evidencia de verificación y este documento.',True)

page('1. Proyecto')
h('1.1. Resumen ejecutivo')
p('El registro de comercios contiene varias actividades para un mismo ID. Contar sus filas como si fueran locales independientes sobredimensiona el tejido comercial. Además, las descripciones y las calles necesitan normalización antes de comparar sectores y arterias.')
p('La solución amplía el dashboard del primer parcial para explorar comercios y actividades por calle y sector, resumir su distribución y sugerir una categoría para una descripción nueva. El público objetivo son analistas municipales, inspectores, cámaras de comercio y estudiantes que necesiten interpretar el registro.')
p('Los resultados describen la copia del CSV entregada por el equipo. No permiten estimar ventas, rentabilidad, crecimiento, demanda ni vigencia actual de las habilitaciones.')
h('1.2. Stack tecnológico')
table([['Capa','Tecnología y responsabilidad'],['Extracción y ETL','Python 3.14; pandas: CSV, esquema, nulos y normalización.'],['Análisis estadístico','NumPy: medidas descriptivas. XGBoost: estimación de comercios por calle, con R², RMSE y MAE.'],['Aprendizaje profundo','scikit-learn: TF-IDF y MLPClassifier con dos capas ocultas. Joblib: persistencia.'],['Visualización','Dash y Plotly: filtros, gráficos e inferencia. Matplotlib y Seaborn: vistas heredadas.'],['Verificación y PDF','Playwright + Edge; ReportLab; Poppler para revisión visual.']],[119,372])
h('1.3. Resultados globales')
p(f"La depuración deja <b>{A['filas_limpias']:,} actividades</b>, <b>{A['comercios']:,} IDs de comercio</b> y <b>{A['calles']} calles</b>. La media es {R['media']:.2f} actividades por comercio y la mediana es {R['mediana']:.0f}. El acuerdo de la red con etiquetas de reglas es {M['accuracy']:.2%}; el F1 macro es {M['f1_macro']:.3f}.")
p('La accuracy aislada oculta debilidad en sectores minoritarios. El modelo se entrega como asistencia experimental revisable, sin automatizar decisiones administrativas.')

page('2. Instalación y ejecución')
h('2.1. Preparar el entorno')
p('1. Instalar Python 3.14 para Windows. Extraer el ZIP en una carpeta propia y abrir PowerShell en la raíz del proyecto. Las versiones verificadas se fijan en requirements.txt.')
code('python -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt')
p('2. Los dos modelos entrenados ya se incluyen en models/. Para reproducir el análisis y reemplazar el modelo local, ejecutar:')
code('.\\.venv\\Scripts\\python.exe entrenar.py\n.\\.venv\\Scripts\\python.exe entrenar_xgboost.py')
p('3. Iniciar el servidor y abrir la dirección local en el navegador:')
code('.\\.venv\\Scripts\\python.exe app.py\nhttp://127.0.0.1:8050')
p('4. En la máquina preparada se puede abrir Abrir_Dashboard.cmd. El lanzador busca el entorno en la carpeta del proyecto o en su carpeta padre. Para detenerlo, cerrar la consola o presionar Ctrl+C.')
h('2.2. Requisitos operativos')
p('No requiere GPU ni acceso a una base remota. Tras instalar dependencias, la fuente, los gráficos y la inferencia se ejecutan localmente. El servidor se limita a 127.0.0.1. Si el puerto 8050 está ocupado, detener la otra instancia o modificar el puerto en app.py.')
h('2.3. Reproducir la verificación')
code('.\\.venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt\n.\\.venv\\Scripts\\python.exe scripts/verificar.py')
p('Mantener el servidor iniciado durante la prueba. El script usa Edge en su ruta estándar de Windows. Los resultados y las capturas se guardan en reports/. Las dependencias de desarrollo son opcionales para usar el tablero.')
p('Los errores de fuente ausente, esquema incompatible, ID inválido y registros conflictivos interrumpen la carga con un mensaje explícito. Los errores esperables de inferencia se presentan en el tablero; los inesperados se registran en el servidor.')

page('3. Documentación técnica: estructura')
code('parcial2/\n  app.py                    # inicio del servidor\n  entrenar.py               # entrenamiento de red neuronal\n  entrenar_xgboost.py        # regresion por calle\n  data_processing.py        # compatibilidad con P1\n  backend/\n    etl.py                  # carga, limpieza y filtros\n    normalizacion.py        # equivalencias de calles\n    estadistica.py          # resumen numerico\n    modelo.py               # carga e inferencia\n    estimacion.py           # agregacion y consulta XGBoost\n  view/\n    dashboard.py            # interfaz y callbacks\n    matplotlib_utils.py     # ranking original\n    seaborn_utils.py        # mapa original\n    plotly_utils.py         # dona original corregida\n  assets/style.css          # tema y adaptacion\n  data/comercios.csv         # fuente preservada\n  models/sector_mlp.joblib   # modelo entrenado\n  reports/                  # metricas, auditoria y capturas\n  scripts/                  # verificacion y generacion PDF\n  output/pdf/               # documentacion final\n  requirements.txt\n  requirements-dev.txt\n  README.md\n  PUBLICAR_GITHUB.md\n  Abrir_Dashboard.cmd')
h('Separación de responsabilidades')
p('La extracción y la lógica viven en backend/. La presentación consume sus funciones mediante callbacks. El entrenamiento se ejecuta una vez fuera del servidor; consultar un sector no vuelve a entrenar la red. La carga del modelo se mantiene en memoria mediante caché.')
p('data_processing.py conserva los nombres df y df_unicos para compatibilidad. schema/ y sources/ del repositorio inicial y la documentación DOCX se preservan como antecedentes; el flujo nuevo utiliza backend/etl.py.')
p('Se corrige la observación del primer parcial: dashboard.py y los tres módulos de gráficos pertenecen a view/, no al nivel raíz. Las rutas de datos y modelos se resuelven respecto del proyecto para evitar depender del directorio de la consola.')

page('4. Backend: pipeline de datos')
S.append(pipeline())
h('Flujo de ejecución')
p('1. app.py importa la vista. El backend lee la fuente y devuelve un DataFrame limpio junto con su auditoría.<br/>2. Los filtros intersectan calle y sector sobre las actividades limpias.<br/>3. Las tarjetas y los gráficos se recalculan sobre esa misma selección.<br/>4. La descripción escrita por el usuario pasa por el vectorizador guardado y la red entrenada.<br/>5. La exportación recupera las mismas filas seleccionadas, sin modificar la fuente.')
h('Flujo de entrenamiento independiente')
p('CSV limpio → catálogo de descripciones únicas → partición estratificada 80/20 → ajuste de TF-IDF exclusivamente en entrenamiento → ajuste de red → evaluación única en prueba → persistencia del modelo y métricas.')
p('Es como separar la cocina del mostrador: el entrenamiento prepara el modelo; la aplicación sirve las consultas con el modelo ya preparado. La evaluación de prueba se mantiene fija y no cambia al filtrar el dashboard.')

page('5. Modelo analítico: estadística')
p('La fuente tiene nueve columnas y ninguna fecha. Por ello se satisface la alternativa de <b>descripción estadística</b> de la consigna, sin fabricar un pronóstico. La unidad de observación del CSV es una actividad, y la unidad para las medidas siguientes es un ID de comercio.')
h('Variables y fórmulas')
p('Sea c<sub>i</sub> la cantidad de actividades del comercio i en el filtro, y N la cantidad de IDs distintos. La media es Σc<sub>i</sub>/N; la desviación poblacional es la raíz de Σ(c<sub>i</sub> - media)²/N. La mediana es el percentil 50 y los cuartiles son los percentiles 25 y 75, calculados con NumPy.')
table([['Medida global','Resultado','Interpretación'],['Media',f"{R['media']:.4f}",'Actividades por comercio.'],['Mediana',f"{R['mediana']:.0f}",'Valor central de la distribución.'],['Desviación poblacional',f"{R['desvio']:.4f}",'Dispersión de actividades por ID.'],['Cuartiles P25 / P75',f"{R['p25']:.0f} / {R['p75']:.0f}",'Mitad central entre estos valores.'],['Máximo',str(R['maximo']),'Mayor número de actividades por ID.'],['Concentración top 10 calles',f"{R['concentracion_top10']:.2%}",'Comercios en las diez calles con más IDs / total de IDs.']],[155,82,254])
h('Lectura y límites')
p('La media supera a la mediana: algunos comercios acumulan más actividades y elevan el promedio. El máximo no implica fraude ni error; puede corresponder a varias habilitaciones del mismo comercio. No se eliminan extremos sin evidencia.')
p('El histograma cuenta comercios por cantidad de actividades. La dona y el mapa cuentan actividades. El ranking cuenta IDs distintos por calle; en esta fuente no hay IDs asociados a varias calles después de limpiar. Si aparecieran, la atribución del ranking utilizaría la primera fila por ID_Registro dentro del filtro y la auditoría lo señalaría.')
p('No se construyen intervalos de confianza sobre un supuesto muestreo aleatorio: se describe la copia disponible del registro y su cobertura no garantiza representar la situación actual.')

page('6. Aprendizaje profundo: diseño')
h('6.1. Problema y objetivo')
p('Se propone una clasificación supervisada del texto de una actividad en seis sectores. Las etiquetas se obtienen con las mismas reglas de palabras clave del P1. Es una supervisión débil: la red aproxima esas reglas, cuyos errores también puede aprender. No se sostiene que descubra sectores verdaderos ni que supere un catálogo experto.')
h('6.2. Preparación sin fuga de información')
p(f"El CSV limpio tiene {M['descripciones_totales']} descripciones diferentes. Primero se elimina la repetición de textos; luego se separan {M['entrenamiento']} para entrenamiento y {M['prueba']} para prueba, con estratificación por sector y random_state=7. No hay descripciones compartidas entre ambas particiones. Separar filas repetidas al azar habría permitido evaluar textos ya vistos.")
p('TF-IDF utiliza fragmentos de caracteres de 3 a 5 posiciones dentro de palabras (char_wb), normalización de acentos y hasta 1.500 características. El vocabulario y los pesos IDF se aprenden solamente con entrenamiento. La prueba se transforma con ese mismo objeto guardado.')
h('6.3. Arquitectura y aprendizaje')
table([['Componente','Configuración real'],['Entrada','1.500 características TF-IDF.'],['Capas ocultas','64 neuronas ReLU → 32 neuronas ReLU.'],['Salida','6 clases; probabilidades normalizadas de clasificación multiclase.'],['Optimización','L-BFGS; entropía cruzada y penalización L2; alpha=0,01.'],['Reproducibilidad','Semilla 7; máximo 800 iteraciones; dos hilos en entrenamiento.'],['Convergencia observada',f"{M['iteraciones']} iteraciones; pérdida final {M['perdida']:.6f}; sin aviso de convergencia."]],[120,371])
p('Cada capa calcula una combinación de entradas, pesos y sesgos y aplica una activación. Las dos capas ocultas permiten composiciones no lineales; es una red multicapa implementada con scikit-learn, biblioteca admitida por la rúbrica. La red no es Random Forest ni un simple conjunto de reglas.')
p('No se ajustaron hiperparámetros usando el resultado de prueba. El modelo guardado es el mismo que fue evaluado; no se lo reentrena con los textos de prueba después de medirlo.')

page('7. Evaluación y uso responsable del modelo')
table([['Métrica en 46 descripciones','Red neuronal','Referencia mayoritaria'],['Accuracy / acuerdo',f"{M['accuracy']:.2%}",f"{M['baseline_accuracy']:.2%}"],['F1 macro',f"{M['f1_macro']:.3f}",f"{M['baseline_f1_macro']:.3f}"]],[255,118,118])
p('La red acierta 40 de 46 etiquetas de reglas. La referencia acierta 27 de 46 prediciendo siempre Comercio General / Minorista. El F1 macro promedia los seis F1 de clase con el mismo peso y permite observar el efecto del desbalance.')
rows=[['Sector','Casos','Precision','Recall','F1']]
for clase in M['clases']:
    x=M['reporte'][clase];rows.append([clase,int(x['support']),f"{x['precision']:.2f}",f"{x['recall']:.2f}",f"{x['f1-score']:.2f}"])
table(rows,[245,48,66,66,66])
p('<b>Limitación observada:</b> el modelo no acertó los ejemplos de Producción e Industria ni de Servicios y Administración en esta partición. Los pocos casos por sector impiden concluir que el rendimiento generalice. La mejora de accuracy no justifica uso autónomo.')
h('Inferencia')
p('1. Validar que el texto tenga de 4 a 300 caracteres.<br/>2. Aplicar el TF-IDF aprendido; si no hay vocabulario conocido, solicitar clasificación manual.<br/>3. Ejecutar predict_proba y devolver el sector de mayor puntaje.<br/>4. Marcar revisión prioritaria si el puntaje es menor a 0,70; siempre solicitar confirmación humana.')
p('El umbral 0,70 es una heurística de interfaz, no una garantía validada. Incluso un puntaje alto puede acompañar un error. Las probabilidades no están calibradas y no deben llamarse certeza ni probabilidad de acierto.')
h('Mejora futura')
p('Conseguir etiquetas revisadas por expertos, aumentar los ejemplos de sectores minoritarios, reservar una prueba externa y evaluar calibración y textos fuera de dominio antes de automatizar decisiones. En el dominio actual las reglas siguen siendo una referencia más transparente y no necesitan entrenamiento.')

page('8. Guía de estilo')
p('Se conserva el tema ejecutivo del P1: fondo claro, encabezado azul municipal, tarjetas blancas y acentos turquesa. La información se organiza en exploración, estadística, modelo y vistas heredadas.')
rows=[['Color','Uso','Muestra']]
for color,uso in [('#1e3d59','Encabezado, títulos y botones'),('#f4f6f9','Fondo de la página'),('#17a2b8','Acento de KPI y barras'),('#243746','Texto principal'),('#536779','Texto secundario y notas'),('#28a745','Referencia verde del tema P1'),('#ffc107','Referencia ámbar del tema P1')]:
    rows.append([color,uso,'████████'])
table(rows,[90,301,100])
# Color real en un muestrario vectorial.
d=Drawing(491,65)
for i,color in enumerate(['#1e3d59','#f4f6f9','#17a2b8','#243746','#536779','#28a745','#ffc107']):
    d.add(Rect(i*70,25,60,35,fillColor=colors.HexColor(color),strokeColor=colors.HexColor('#bdcbd5')))
    d.add(String(i*70,8,color,fontName='Arial',fontSize=8))
S.append(d)
h('Tipografía y jerarquía')
p('<b>Dashboard:</b> Segoe UI, con Tahoma y sans-serif de respaldo. Título 27 px; secciones 22 px; subtítulos 17 px; etiquetas 14 px; valores KPI 30 px. En el PDF se utiliza Arial incrustada para portabilidad.')
p('<b>Muestra de título: Análisis comercial</b><br/>Muestra de cuerpo: Actividades registradas por comercio.<br/><b>7.986 comercios</b> · 21.137 actividades · 262 calles')
h('Legibilidad e interacción')
p('Los gráficos incluyen texto, escalas y leyendas además del color. Las barras parten de cero; los sectores se ordenan de mayor a menor y los porcentajes aparecen fuera de la dona. Los controles tienen etiquetas visibles y foco de teclado. Por debajo de 900 px, los gráficos pasan a una columna y las tarjetas a dos columnas.')
p('La numeración de secciones ayuda a distinguir el alcance de filtros: las secciones 1 y 2 son filtrables; la evaluación del modelo y las imágenes del P1 son globales.')

page('9. Captura: filtros, KPI y gráficos')
p('Captura real del dashboard ejecutado en Edge. Las marcas señalan controles y resultados; la captura sin anotaciones también se conserva en reports/capturas/.')
img('01_anotada.png',425)
table([['Marca','Elemento y función'],['1','Filtros de calle y sector. Restablecer elimina ambas restricciones.'],['2','KPI: IDs únicos, actividades, calles y media de actividades por comercio.'],['3','Ranking de comercios por calle y dona de actividades por sector. El mapa de calor y la exportación continúan debajo.']],[50,441])
p('El estado global muestra 7.986 comercios, 21.137 actividades y 262 calles. El ranking ubica AV. SAN MARTÍN en primer lugar con 771 IDs. La dona usa actividades como denominador y no suma comercios multisectoriales como si fueran exclusivos.',True)

page('10. Capturas: estadística e inferencia')
img('02_estadisticas.png',225)
p('<b>A.</b> Tarjetas de mediana, desviación, cuartiles y máximo, con histograma de actividades por comercio. Se actualizan con los filtros de la primera sección.',True)
img('03_modelo.png',330)
p('<b>B.</b> Arriba: campo de actividad, botón y respuesta de la red. Centro: métricas fijas de evaluación. Abajo: matriz de confusión, con etiqueta de regla en filas y predicción en columnas. Los valores fuera de la diagonal son errores.',True)

page('11. Gobierno de datos: fuente y ETL')
h('11.1. Fuente y trazabilidad')
p('Se utiliza exclusivamente data/comercios.csv del repositorio público del equipo, sin mezclar los datasets de demostración de Iris, California, colores o figuras. Se preservan los bytes originales.')
p('La documentación del P1 atribuye la fuente al Portal de Datos Abiertos de la Ciudad de Mendoza, conjunto Comercios Habilitados, consultado en junio de 2026. Esta atribución es documental; no se verificó una descarga nueva ni la fecha de corte del registro.')
p('Repositorio base: <link href="https://github.com/AlejandroPascolo/parcial-poad-dash" color="#6b4147">github.com/AlejandroPascolo/parcial-poad-dash</link><br/>Commit base: 123e817ee6d3d54dd1f7f69cc5c7874e95933ef5',True)
p('SHA-256 del CSV:<br/>'+A['sha256'][:32]+'<br/>'+A['sha256'][32:],True)
h('11.2. Tubería de limpieza con pandas')
p('1. Leer con separador punto y coma y UTF-8 estricto, sin descartar silenciosamente caracteres.<br/>2. Verificar las nueve columnas esperadas y renombrarlas.<br/>3. Normalizar espacios y mayúsculas preservando nulos.<br/>4. Excluir filas sin calle, actividad o ID de comercio; validar IDs enteros positivos.<br/>5. Aplicar las equivalencias de calles del P1 y convertir la altura numérica con coma decimal; valores inválidos permanecen nulos.<br/>6. Asignar sectores por las reglas heredadas, cuyo orden de prioridad se conserva.<br/>7. Eliminar duplicados exactos y rechazar IDs de registro repetidos con contenido diferente.<br/>8. Ordenar por ID_Registro y producir la auditoría.')
table([['Control','Resultado'],['Filas originales','21.271'],['Nulos calle / actividad / número','5 / 130 / 46'],['Exclusiones esenciales (unión, sin sumar solapados)','134'],['Duplicados exactos eliminados','0'],['Filas finales / comercios / calles','21.137 / 7.986 / 262'],['Descripciones normalizadas distintas','226'],['IDs con más de una calle después de limpiar','0']],[345,146])
p('Las categorías son derivadas por el equipo; no son una clasificación oficial. El nombre y el ID de comercio se excluyen de la entrada neuronal. Las exportaciones permanecen locales; no se envían descripciones a un servicio de IA externo.',True)

page('12. Diccionario de datos')
rows=[['Campo final / origen','Tipo y significado','Regla / valores']]
for row in [
('ID_Registro / OBJECTID','int64; identificador de actividad registrada.','Entero positivo; único; no es una fecha.'),
('ID_Comercio / comercio_i','int64; identificador del comercio.','Puede repetirse entre actividades; unidad del KPI de comercios.'),
('Estado_Definitivo / definitivo','Texto; estado administrativo.','ALTA en esta copia; no confirma vigencia actual.'),
('Estado_Actual / estado','Texto; estado registrado.','ALTA en todas las filas originales.'),
('Nombre_Fantasia / nombre_fan','Texto normalizado; nombre declarado.','Puede contener marcadores como punto; no se usa para entrenar.'),
('Calle / calle','Texto; calle normalizada.','Obligatoria; mapa de equivalencias del P1.'),
('Numero / numero','Numérico nullable; altura.','Coma decimal convertida a punto; nulo si falta o no se interpreta.'),
('Tipo_Actividad / tipo_activ','Texto; código del trámite.','RUB en esta copia.'),
('Actividad / desc_full','Texto normalizado; descripción registrada.','Obligatoria; entrada para clasificación.'),
('Sector / derivado','Texto; una de seis categorías del equipo.','Publicidad; alimentos; motores; servicios; industria; comercio general.')]:rows.append(row)
table(rows,[145,179,167])
h('Medidas derivadas y unidad')
p('Comercios únicos = nunique(ID_Comercio). Actividades = cantidad de filas limpias. Calles = nunique(Calle). Actividades por comercio = cantidad de filas agrupadas por ID. El mismo ID puede participar en varios sectores; las cantidades de IDs por sector no son aditivas.')
p('El número de puerta no es una medida económica. Los IDs tampoco son variables explicativas de crecimiento ni ventas. Se excluyen del modelo para impedir que identidades administrativas se interpreten como señales del rubro.')

page('13. Guía de usuario')
h('13.1. Glosario de métricas y KPI')
table([['Término','Definición de uso'],['Comercios únicos','IDs diferentes con al menos una actividad dentro de la selección.'],['Actividades registradas','Filas limpias coincidentes con los filtros. Un ID puede aportar varias.'],['Calles con actividades','Nombres normalizados distintos presentes en el filtro.'],['Media / mediana','Promedio de actividades por ID / valor central de esa distribución.'],['Desviación / cuartiles','Dispersión poblacional / límites del 25% y 75%.'],['Accuracy / F1 macro','Acuerdo total con las reglas / equilibrio del desempeño entre sectores.'],['Puntaje de la red','Salida del clasificador para el sector sugerido; no garantiza exactitud.']],[140,351])
h('13.2. Navegación e interactividad')
p('1. Abrir el tablero y revisar el alcance de la fuente bajo el encabezado.<br/>2. Elegir una calle y/o sector; los filtros se intersectan y las tarjetas, ranking, dona, mapa y estadísticas cambian juntos.<br/>3. Pasar el cursor sobre un gráfico para consultar valores. En Plotly se puede exportar una imagen desde la barra de herramientas.<br/>4. Presionar Descargar actividades filtradas para obtener las mismas filas de la selección en CSV con separador punto y coma.<br/>5. Consultar el histograma y comparar media, mediana y cuartiles.<br/>6. En la sección del modelo, escribir una actividad y presionar Sugerir sector; interpretar el puntaje con revisión humana.<br/>7. Presionar Restablecer para volver a la población global. Las vistas del P1 y las métricas de ambos modelos son globales. En la sección 4 se consulta una calle de prueba y se descarga su evaluación con XGBoost.')
h('13.3. Preguntas frecuentes')
p('<b>¿Por qué hay más actividades que comercios?</b> Un ID puede registrar venta de productos, bebidas y cartelería como actividades distintas.<br/><b>¿La dona reparte comercios de manera exclusiva?</b> No. Cuenta actividades, cada una asignada a un sector.<br/><b>¿Por qué no hay pronóstico temporal?</b> El CSV no tiene fechas. XGBoost estima el número de comercios entre calles del registro; no proyecta períodos futuros.<br/><b>¿Un puntaje de 99% garantiza un sector correcto?</b> No. La red aprende reglas, no fue calibrada y puede fallar fuera de dominio.<br/><b>¿Qué significa Sin datos?</b> Ninguna actividad coincide con ambos filtros. Restablecer permite volver al total.')

page('14. Verificación, repositorio y referencias')
h('14.1. Comprobaciones realizadas')
p('Se verificaron los totales del ETL, la media mediante un cálculo independiente, la reconciliación de sectores, el filtro vacío y la ausencia de descripciones compartidas entre entrenamiento y prueba. La prueba de navegador comprueba carga de gráficos, inferencia, filtro de AV. SAN MARTÍN, exportación coincidente y restablecimiento. La evidencia se conserva en reports/.')
p('Las capturas documentan la ejecución real y la guía visual de filtros/KPI. El PDF se genera desde los JSON de auditoría y evaluación; no incorpora métricas inventadas ni resultados de los datasets de ejemplo del curso. Para XGBoost se verifican particiones por calle, métricas, carga del modelo guardado y descarga de las 53 calles de prueba.')
h('14.2. Repositorio público del segundo parcial')
p('<link href="https://github.com/Agus1906/POAD_Segundo_Parcial" color="#6b4147">https://github.com/Agus1906/POAD_Segundo_Parcial</link>')
p('El repositorio contiene la entrega del segundo parcial: backend/ con el ETL y la estadística, entrenar.py, el modelo guardado en models/, la aplicación Dash, los datos originales y la evidencia en reports/. El PDF se encuentra en output/pdf/. El README explica la instalación y enlaza la documentación y las capturas. El repositorio de AlejandroPascolo se conserva citado como antecedente del primer parcial.')
h('14.3. Relación con los materiales del curso')
p('Los ejemplos scikit del curso aportan la separación entrenamiento/prueba y la evaluación; los de TensorFlow aportan capas densas, activaciones y clasificación; los de PyTorch distinguen entrenamiento e inferencia y persistencia de pesos. Se adapta esa metodología al registro comercial. Los datos de Iris, viviendas, figuras y colores no se mezclan con los comercios.')
h('14.4. Bibliografía y referencias técnicas')
p('• Material de cátedra: Aprendizaje profundo.pdf y ejemplos Python suministrados en C:/POAD.<br/>• Consigna del segundo parcial y devolución del primer parcial del equipo.<br/>• Géron, A. Hands-on Machine Learning with Scikit-Learn, Keras &amp; TensorFlow. O’Reilly, 2.ª edición.<br/>• Nelli, F. Python Data Analytics. Apress, 3.ª edición.<br/>• Documentación del proyecto original: DOCUMENTACION DASH.docx.',True)
p('<link href="https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html" color="#6b4147">scikit-learn: MLPClassifier</link><br/><link href="https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html" color="#6b4147">scikit-learn: TfidfVectorizer</link><br/><link href="https://dash.plotly.com/basic-callbacks" color="#6b4147">Dash: callbacks e interactividad</link><br/><link href="https://datos.ciudaddemendoza.gob.ar/dataset/comercios-habilitados" color="#6b4147">Portal de datos atribuido por el P1: Comercios Habilitados</link>',True)


page('15. Estimación comercial con XGBoost')
p('Se añade un regresor para estimar el número de comercios por calle. La unidad de análisis es una calle normalizada y la variable objetivo es la cantidad de IDs distintos de comercio en esa calle. Se utiliza la misma fuente depurada, sin agregar datos simulados.')
h('15.1. Variables y preparación')
table([['Variable','Construcción con pandas'],['comercios (objetivo)','nunique(ID_Comercio) por calle.'],['carteleria_total','Cantidad de actividades del sector Publicidad y Cartelería en la calle.'],['diversidad_actividades','Cantidad de descripciones de actividad diferentes por calle.'],['diversidad_sectores','Cantidad de sectores diferentes presentes en todas sus actividades.']],[155,336])
p('Se agregan las 262 calles usando todas las actividades de cada una. No se asigna a cada comercio únicamente el sector de su primera actividad. La calle es un identificador para consultar resultados, no una entrada del modelo.')
h('15.2. Entrenamiento y separación')
p(f"La partición aleatoria reserva {X['prueba']} calles para prueba y {X['entrenamiento']} para entrenamiento, con semilla 7. Las calles de prueba no participan en el ajuste del modelo. XGBRegressor utiliza 100 árboles, profundidad máxima 4, learning_rate=0,08 y objetivo reg:squarederror. No se seleccionan hiperparámetros a partir de estos resultados de prueba.")
p('El modelo evaluado se guarda en models/comercios_xgboost.json sin reentrenarlo con prueba. Los valores predichos negativos, si aparecieran, se limitan a cero tanto al evaluar como al consultar. El script entrenar_xgboost.py reproduce la agregación, el ajuste y los reportes.')
h('15.3. Evaluación sobre las 53 calles reservadas')
table([['Métrica','XGBoost','Referencia: media'],['R²',f"{X['xgboost']['r2']:.4f}",f"{X['referencia_media']['r2']:.4f}"],['RMSE (comercios)',f"{X['xgboost']['rmse']:.2f}",f"{X['referencia_media']['rmse']:.2f}"],['MAE (comercios)',f"{X['xgboost']['mae']:.2f}",f"{X['referencia_media']['mae']:.2f}"]],[255,118,118])
p('R² = 1 - SSE/SST. RMSE es la raíz del promedio de los errores al cuadrado; penaliza errores grandes. MAE promedia el valor absoluto del error. La referencia predice para cada calle la media del objetivo en entrenamiento. Estos valores no son porcentajes de certeza. El tamaño de prueba es pequeño y una única partición no garantiza generalización.',True)

page('16. XGBoost: consulta, evidencia y límites')
img('06_xgboost.png',300)
p('<b>Captura real.</b> Arriba se muestran R², RMSE, MAE y MAE de referencia. La dispersión contiene exclusivamente las 53 calles de prueba y una recta ideal y = x, con la misma escala en ambos ejes. La importancia corresponde al uso de variables por los árboles. Abajo se elige una calle reservada para consultar observado, estimado, error e inputs.',True)
h('16.1. Uso del módulo')
p('1. Ir a la sección 4 del dashboard.<br/>2. Revisar los resultados globales de prueba, que no cambian con los filtros de actividad.<br/>3. Elegir una calle reservada. La consulta carga el modelo guardado y calcula su estimación a partir de sus tres variables.<br/>4. Descargar el CSV de evaluación: incluye Calle, comercios, las tres entradas, Estimacion, Referencia_media y Error (estimado menos observado).')
h('16.2. Qué permite concluir')
p('Es una estimación transversal basada en señales del mismo registro. La cartelería y la diversidad reflejan la actividad comercial ya existente, por lo que el modelo reconstruye asociaciones contemporáneas. Sus importancias no prueban causalidad. No estima demanda, rentabilidad, crecimiento futuro, superficie ocupada ni capacidad comercial disponible. Para una densidad se requieren longitud o superficie; para un pronóstico temporal, fechas e historia comparables.')
p('Reportes: reports/metricas_xgboost.json, entrenamiento_calles_xgboost.csv y prueba_calles_xgboost.csv. La verificación recalcula las métricas desde el modelo guardado, comprueba calles disjuntas y reconcilia el objetivo con los IDs del CSV limpio. Referencia técnica: <link href="https://xgboost.readthedocs.io/en/stable/python/python_api.html" color="#6b4147">Documentación oficial de XGBoost</link>.',True)

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#bdb8b0'));canvas.line(52,46,543,46)
    canvas.setFont('Arial',8);canvas.setFillColor(colors.HexColor('#68625c'))
    canvas.drawString(52,32,'POAD · Parcial 2 · Gómez / Irisarri / Páez / Páscolo')
    canvas.drawRightString(543,32,str(doc.page))
    if doc.page>1:
        canvas.setFont('Arial',8);canvas.drawString(52,810,'ANÁLISIS COMERCIAL DE MENDOZA · DOCUMENTACIÓN DEL PROYECTO')
path=OUT/'POAD_Parcial_2_Resuelto.pdf'
doc=SimpleDocTemplate(str(path),pagesize=A4,leftMargin=52,rightMargin=52,topMargin=55,bottomMargin=59,title='POAD - Segundo parcial - Análisis comercial de Mendoza',author='Gómez, Irisarri, Páez y Páscolo')
doc.build(S,onFirstPage=footer,onLaterPages=footer)
print(path)

