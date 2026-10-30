"""Estimación transversal por calle: no extrapola crecimiento ni capacidad urbana."""
from functools import lru_cache
import json
import numpy as np
import pandas as pd
from xgboost import XGBRegressor
from backend.etl import ROOT

FEATURES = ['carteleria_total', 'diversidad_actividades', 'diversidad_sectores']
ETIQUETAS = {'carteleria_total':'Actividades de cartelería',
             'diversidad_actividades':'Actividades diferentes',
             'diversidad_sectores':'Sectores diferentes'}

def agregar_calles(df):
    """Una observación por calle; contar todos los rubros de cada comercio."""
    if df.empty:
        raise ValueError('No hay actividades para construir el conjunto por calle.')
    tabla = df.groupby('Calle').agg(
        comercios=('ID_Comercio','nunique'),
        diversidad_actividades=('Actividad','nunique'),
        diversidad_sectores=('Sector','nunique'))
    publicidad = df.loc[df.Sector.eq('Publicidad y Cartelería')].groupby('Calle').size()
    tabla['carteleria_total'] = publicidad.reindex(tabla.index,fill_value=0)
    return tabla.reset_index().sort_values('Calle').reset_index(drop=True)

def cargar_resultados():
    ruta=ROOT/'reports/metricas_xgboost.json'
    if not ruta.exists():
        raise FileNotFoundError('Falta entrenar XGBoost: python entrenar_xgboost.py')
    return json.loads(ruta.read_text(encoding='utf-8'))

def cargar_prueba():
    return pd.read_csv(ROOT/'reports/prueba_calles_xgboost.csv',encoding='utf-8-sig')

@lru_cache(maxsize=1)
def cargar_modelo():
    modelo=XGBRegressor()
    modelo.load_model(ROOT/'models/comercios_xgboost.json')
    return modelo

def estimar_calle(calle):
    fila=cargar_prueba().loc[lambda d:d.Calle.eq(calle)]
    if len(fila)!=1:
        raise ValueError('Seleccioná una calle del conjunto de prueba.')
    observado=int(fila.iloc[0]['comercios'])
    estimado=max(0.,float(cargar_modelo().predict(fila[FEATURES])[0]))
    return {'calle':calle,'observado':observado,'estimado':estimado,
            'error':estimado-observado,'entradas':{f:int(fila.iloc[0][f]) for f in FEATURES}}
