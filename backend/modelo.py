"""Red neuronal multicapa: asistencia para categorizar actividades, no habilitaciones."""
from functools import lru_cache
import json
import joblib
from backend.etl import ROOT

MODELO = ROOT / 'models' / 'sector_mlp.joblib'
METRICAS = ROOT / 'reports' / 'metricas_modelo.json'

@lru_cache(maxsize=1)
def cargar_modelo():
    if not MODELO.is_file():
        raise FileNotFoundError('Modelo ausente. Ejecutá: python entrenar.py')
    return joblib.load(MODELO)  # Solo cargar el artefacto local confiable de este proyecto.

def metricas():
    return json.loads(METRICAS.read_text(encoding='utf-8')) if METRICAS.is_file() else None

def predecir(texto):
    texto = (texto or '').strip().upper()
    if len(texto)<4 or len(texto)>300:
        raise ValueError('Ingresá una actividad de entre 4 y 300 caracteres.')
    modelo = cargar_modelo()
    vector = modelo.named_steps['tfidf'].transform([texto])
    if vector.nnz == 0:
        raise ValueError('Texto sin vocabulario conocido. Requiere clasificación manual.')
    probabilidades = modelo.named_steps['red'].predict_proba(vector)[0]
    indice = int(probabilidades.argmax())
    return {'sector':str(modelo.classes_[indice]),'puntaje':float(probabilidades[indice]),
        'revisar': bool(probabilidades[indice]<0.70)}
