"""Vista Dash con estadística y red neuronal; los cálculos residen en backend."""
from pathlib import Path
import logging
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State
from backend.etl import cargar_datos, filtrar, comercios_representativos
from backend.estadistica import resumen
from backend.modelo import metricas, predecir
from backend.estimacion import cargar_resultados, cargar_prueba, estimar_calle, ETIQUETAS
from view.matplotlib_utils import top_calles_comerciales
from view.seaborn_utils import mapa_calor_calles_sectores

LOGGER = logging.getLogger(__name__)
df, auditoria = cargar_datos()
evaluacion = metricas()
evaluacion_xgb = cargar_resultados()
prueba_xgb = cargar_prueba()
app = Dash(__name__, assets_folder=str(Path(__file__).resolve().parents[1]/'assets'))
app.title = 'Mendoza | Análisis comercial'

def tarjeta(titulo, valor, nota=''):
    return html.Div([html.Div(titulo,className='kpi-label'),html.Strong(valor),html.Small(nota)],className='kpi')

def vacio():
    fig=go.Figure()
    fig.add_annotation(text='Sin datos para esta combinación de filtros',showarrow=False)
    fig.update_layout(template='plotly_white',height=360)
    return fig

def seccion(titulo, contenido):
    return html.Section([html.H2(titulo),*contenido],className='panel')

def graficos_xgboost():
    dispersion=px.scatter(prueba_xgb,x='comercios',y='Estimacion',hover_name='Calle',
        labels={'comercios':'Comercios observados','Estimacion':'Comercios estimados'},
        color_discrete_sequence=['#573b3e'])
    limite=float(prueba_xgb[['comercios','Estimacion']].max().max())*1.05
    dispersion.add_trace(go.Scatter(x=[0,limite],y=[0,limite],mode='lines',
        line=dict(color='#7c8174',dash='dash'),name='Estimación ideal: y = x',hoverinfo='skip'))
    dispersion.update_xaxes(range=[0,limite]);dispersion.update_yaxes(range=[0,limite])
    importancia=pd.DataFrame([{'Variable':ETIQUETAS[k],'Importancia':v}
        for k,v in evaluacion_xgb['importancias'].items()]).sort_values('Importancia')
    barras=px.bar(importancia,x='Importancia',y='Variable',orientation='h',
        text=importancia.Importancia.map(lambda x:f'{x:.1%}'),color_discrete_sequence=['#8b8174'])
    barras.update_xaxes(tickformat='.0%',range=[0,1.12])
    barras.update_traces(textposition='outside',textfont_color='#333333',cliponaxis=False)
    for fig in [dispersion,barras]:
        fig.update_layout(template='plotly_white',height=390,margin=dict(t=25,b=55,l=75,r=25),
            legend=dict(orientation='h',y=1.12),font=dict(family='Segoe UI, sans-serif'))
    barras.update_layout(margin=dict(l=160))
    return dispersion,barras

dispersion_xgb,importancia_xgb=graficos_xgboost()

app.layout = html.Main([
    html.Header([html.H1('Tablero de Análisis Comercial de la Ciudad de Mendoza'),
        html.P('Actividades registradas, distribución territorial y asistencia para clasificar rubros')]),
    html.P('Fuente: CSV del primer parcial. Fotografía sin fecha de corte declarada; no representa un seguimiento en tiempo real.',className='source-note'),
    seccion('1. Explorar comercios',[
        html.Div([
            html.Div([html.Label('Calle o avenida',htmlFor='filtro-calle'),dcc.Dropdown(id='filtro-calle',options=sorted(df.Calle.unique()),placeholder='Todas las calles',clearable=True)]),
            html.Div([html.Label('Sector de la actividad',htmlFor='filtro-sector'),dcc.Dropdown(id='filtro-sector',options=sorted(df.Sector.unique()),placeholder='Todos los sectores',clearable=True)]),
            html.Button('Restablecer',id='restablecer',n_clicks=0)],className='filters'),
        html.Div(id='kpis',className='kpis'),
        html.P(id='alcance',className='source-note'),
        html.Div([
            html.Div([html.H3('Comercios por calle'),dcc.Graph(id='ranking')]),
            html.Div([html.H3('Actividades por sector'),dcc.Graph(id='sectores')])],className='grid2'),
        html.H3('Actividades por calle y sector'),dcc.Graph(id='mapa'),
        html.Button('Descargar actividades filtradas (CSV)',id='exportar',n_clicks=0),dcc.Download(id='descarga')]),
    seccion('2. Descripción estadística',[
        html.P('Medidas de actividades por ID de comercio dentro del filtro actual. Desviación poblacional (ddof=0).'),
        html.Div(id='estadisticas',className='stats'),dcc.Graph(id='histograma'),
        html.P('Un comercio puede tener varios sectores. Los sectores se cuentan por actividad; sus comercios únicos no se suman entre sectores. No se pronostica porque no hay fechas en la fuente.',className='source-note')]),
    seccion('3. Clasificar una actividad con red neuronal',[
        html.P('Sugerencia experimental aprendida de las reglas del primer parcial. Requiere revisión humana; no determina habilitaciones ni sustituye un catálogo oficial.'),
        html.Label('Descripción de la actividad',htmlFor='actividad'),
        dcc.Input(id='actividad',type='text',value='VENTA DE ALIMENTOS Y BEBIDAS',maxLength=300,debounce=True,style={'width':'min(100%,620px)'}),
        html.Button('Sugerir sector',id='clasificar',n_clicks=0),
        html.Div('Escribí una descripción y presioná Sugerir sector.',id='prediccion',role='status',className='prediction'),
        html.H3('Evaluación fija del modelo'),
        html.P('La prueba usa descripciones distintas de las de entrenamiento. Estas métricas no cambian con los filtros del tablero.'),
        html.Div([
            tarjeta('Acuerdo en prueba',f"{evaluacion['accuracy']:.1%}",'Contra etiquetas de reglas'),
            tarjeta('F1 macro',f"{evaluacion['f1_macro']:.3f}",'Promedio entre seis sectores'),
            tarjeta('Baseline mayoritario',f"{evaluacion['baseline_accuracy']:.1%}",'Predice siempre la clase más frecuente'),
            tarjeta('Descripciones de prueba',str(evaluacion['prueba']),'Separación 80/20; semilla 7')],className='kpis') if evaluacion else html.P('Modelo pendiente: python entrenar.py'),
        dcc.Graph(id='confusion',figure=px.imshow(evaluacion['matriz'],x=evaluacion['clases'],y=evaluacion['clases'],text_auto=True,color_continuous_scale='Blues',labels={'x':'Sugerencia de la red','y':'Etiqueta de regla','color':'Descripciones'},aspect='auto').update_layout(height=550,margin=dict(l=230,b=150,t=20)) if evaluacion else vacio()),
        html.P('El puntaje de la red no está calibrado como probabilidad de acierto. Acuerdo con reglas no equivale a exactitud real municipal.',className='source-note')]),
    seccion('4. Estimación comercial con XGBoost',[
        html.P('Estimación del número de comercios por calle a partir de cartelería y diversidad de actividades. Se evalúa en 53 calles reservadas; esta sección es global y no cambia con los filtros anteriores.'),
        html.Div([
            tarjeta('R² en prueba',f"{evaluacion_xgb['xgboost']['r2']:.3f}",'Coeficiente de determinación'),
            tarjeta('RMSE',f"{evaluacion_xgb['xgboost']['rmse']:.2f}",'Comercios; penaliza errores grandes'),
            tarjeta('MAE',f"{evaluacion_xgb['xgboost']['mae']:.2f}",'Comercios de error absoluto medio'),
            tarjeta('MAE de referencia',f"{evaluacion_xgb['referencia_media']['mae']:.2f}",'Predice la media de entrenamiento')],className='kpis'),
        html.Div([
            html.Div([html.H3('Observados frente a estimados · solo prueba'),dcc.Graph(id='xgb-dispersion',figure=dispersion_xgb)]),
            html.Div([html.H3('Importancia de variables del modelo'),dcc.Graph(id='xgb-importancia',figure=importancia_xgb)])],className='grid2'),
        html.P('La importancia describe el uso de variables por los árboles; no demuestra causas. Las entradas provienen del mismo registro: no es un pronóstico de crecimiento, una medida por km² ni una estimación de capacidad disponible.',className='source-note'),
        html.Label('Consultar una calle reservada para prueba',htmlFor='calle-xgb'),
        dcc.Dropdown(id='calle-xgb',options=prueba_xgb.Calle.tolist(),value=prueba_xgb.Calle.iloc[0],clearable=False),
        html.Div(id='resultado-xgb',role='status',className='prediction'),
        html.Button('Descargar evaluación de las 53 calles (CSV)',id='exportar-xgb',n_clicks=0),
        dcc.Download(id='descarga-xgb')]),
    seccion('5. Vistas del primer parcial',[
        html.P('Referencia global sin filtros. Se conservan las visualizaciones Matplotlib y Seaborn del proyecto original.'),
        html.Div([
            html.Div([html.H3('Top 10 calles · Matplotlib'),html.Img(src='data:image/png;base64,'+top_calles_comerciales(comercios_representativos(df),'Calle'))]),
            html.Div([html.H3('Actividades por rubro · Seaborn'),html.Img(src='data:image/png;base64,'+mapa_calor_calles_sectores(df,'Calle','Sector'))])],className='grid2')]),
    html.Footer('POAD · Segundo parcial · Gómez, Irisarri, Páez y Páscolo · 2026')])

@app.callback(Output('filtro-calle','value'),Output('filtro-sector','value'),Input('restablecer','n_clicks'),prevent_initial_call=True)
def restablecer(_):
    return None,None

@app.callback(Output('kpis','children'),Output('alcance','children'),Output('ranking','figure'),
    Output('sectores','figure'),Output('mapa','figure'),Output('estadisticas','children'),
    Output('histograma','figure'),Input('filtro-calle','value'),Input('filtro-sector','value'))
def actualizar(calle,sector):
    datos=filtrar(df,calle,sector); r=resumen(datos)
    kpis=[tarjeta('Comercios únicos',f"{r['comercios']:,}",'ID distintos en el filtro'),
        tarjeta('Actividades registradas',f"{r['actividades']:,}",'Filas limpias en el filtro'),
        tarjeta('Calles con actividades',str(r['calles']),'Nombres normalizados'),
        tarjeta('Actividades por comercio',f"{r['media']:.2f}",'Media en el filtro')]
    alcance=f"Alcance: {calle or 'todas las calles'} · {sector or 'todos los sectores'}. Los gráficos de esta sección y las estadísticas comparten estos filtros."
    stats=[tarjeta('Mediana',f"{r['mediana']:.1f}"),tarjeta('Desviación',f"{r['desvio']:.2f}"),
        tarjeta('Cuartiles 25% / 75%',f"{r['p25']:.1f} / {r['p75']:.1f}"),tarjeta('Máximo',str(r['maximo']))]
    if datos.empty:
        return kpis,alcance,vacio(),vacio(),vacio(),stats,vacio()
    calles=comercios_representativos(datos).Calle.value_counts().head(10).rename_axis('Calle').reset_index(name='Comercios')
    rank=px.bar(calles,x='Comercios',y='Calle',orientation='h',text='Comercios',color_discrete_sequence=['#17a2b8'])
    rank.update_layout(yaxis={'autorange':'reversed'},height=410,margin=dict(l=190,t=15,b=35))
    conteo=datos.Sector.value_counts().rename_axis('Sector').reset_index(name='Actividades').sort_values('Actividades',ascending=False)
    pie=px.pie(conteo,names='Sector',values='Actividades',hole=.45,color_discrete_sequence=px.colors.qualitative.Safe)
    pie.update_traces(textposition='outside',textinfo='percent',sort=False)
    pie.update_layout(height=410,legend=dict(orientation='h',y=-.15),margin=dict(t=35,b=100,l=40,r=40))
    top=datos.Calle.value_counts().head(7).index
    cruce=pd.crosstab(datos.loc[datos.Calle.isin(top),'Calle'],datos.loc[datos.Calle.isin(top),'Sector'])
    mapa=px.imshow(cruce,text_auto=True,color_continuous_scale='Cividis',aspect='auto',labels={'color':'Actividades'})
    mapa.update_layout(height=440,margin=dict(l=195,b=120,t=15))
    hist=px.histogram(datos.groupby('ID_Comercio').size().rename('Actividades').reset_index(),x='Actividades',nbins=30,color_discrete_sequence=['#1e3d59'])
    hist.update_layout(yaxis_title='Comercios',xaxis_title='Actividades registradas por comercio',height=330,margin=dict(t=15))
    for fig in [rank,pie,mapa,hist]:
        fig.update_layout(template='plotly_white',font=dict(family='Segoe UI, sans-serif',size=12))
    return kpis,alcance,rank,pie,mapa,stats,hist

@app.callback(Output('prediccion','children'),Input('clasificar','n_clicks'),State('actividad','value'),prevent_initial_call=True)
def clasificar(_,texto):
    try:
        r=predecir(texto)
        aviso='Revisión prioritaria: puntaje inferior a 0,70.' if r['revisar'] else 'Confirmar con revisión humana.'
        return f"Sector sugerido: {r['sector']} · Puntaje de la red: {r['puntaje']:.1%}. {aviso}"
    except (ValueError,FileNotFoundError) as error:
        return str(error)
    except Exception:
        LOGGER.exception('Error durante inferencia')
        return 'No se pudo ejecutar el modelo. Revisá el registro del servidor.'

@app.callback(Output('descarga','data'),Input('exportar','n_clicks'),State('filtro-calle','value'),State('filtro-sector','value'),prevent_initial_call=True)
def exportar(_,calle,sector):
    return dcc.send_data_frame(filtrar(df,calle,sector).to_csv,'actividades_filtradas.csv',index=False,sep=';',encoding='utf-8-sig')

@app.callback(Output('resultado-xgb','children'),Input('calle-xgb','value'))
def consultar_xgboost(calle):
    try:
        r=estimar_calle(calle)
        entradas=' · '.join(f'{ETIQUETAS[k]}: {v}' for k,v in r['entradas'].items())
        return f"{calle}: {r['observado']} comercios observados · {r['estimado']:.1f} estimados · Error (estimado - observado): {r['error']:+.1f}. Entradas: {entradas}."
    except (ValueError,FileNotFoundError) as error:
        return str(error)
    except Exception:
        LOGGER.exception('Error en estimación XGBoost')
        return 'No se pudo consultar la estimación. Revisá el registro del servidor.'

@app.callback(Output('descarga-xgb','data'),Input('exportar-xgb','n_clicks'),prevent_initial_call=True)
def exportar_xgboost(_):
    return dcc.send_data_frame(prueba_xgb.to_csv,'evaluacion_xgboost_prueba.csv',index=False,sep=';',encoding='utf-8-sig')
