import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, mean_squared_error, r2_score

RUTA_PROYECTO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RUTA_PROYECTO))

from backend.etl import cargar_datos, filtrar
from backend.estadistica import resumen
from backend.estimacion import FEATURES, cargar_modelo as cargar_regresor, cargar_resultados
from backend.modelo import cargar_modelo as cargar_clasificador, metricas, predecir


def verificar_defensa():
    actividades, auditoria = cargar_datos()
    estadisticas = resumen(actividades)
    entrenamiento_textos = pd.read_csv(RUTA_PROYECTO / 'reports/entrenamiento_descripciones.csv')
    prueba_textos = pd.read_csv(RUTA_PROYECTO / 'reports/prueba_descripciones.csv')
    entrenamiento_calles = pd.read_csv(RUTA_PROYECTO / 'reports/entrenamiento_calles_xgboost.csv')
    prueba_calles = pd.read_csv(RUTA_PROYECTO / 'reports/prueba_calles_xgboost.csv')
    metricas_clasificador = metricas()
    metricas_regresor = cargar_resultados()

    if metricas_clasificador is None:
        raise FileNotFoundError('Falta reports/metricas_modelo.json.')
    if auditoria['sha256'] != metricas_regresor['sha256_csv']:
        raise ValueError('El CSV actual difiere de la fuente usada para entrenar XGBoost.')
    if set(entrenamiento_textos.Actividad) & set(prueba_textos.Actividad):
        raise ValueError('Se repiten descripciones entre entrenamiento y prueba.')
    if set(entrenamiento_calles.Calle) & set(prueba_calles.Calle):
        raise ValueError('Se repiten calles entre entrenamiento y prueba.')
    if set(entrenamiento_textos.Actividad) | set(prueba_textos.Actividad) != set(actividades.Actividad):
        raise ValueError('Las particiones de texto no cubren el catálogo actual.')
    if set(entrenamiento_calles.Calle) | set(prueba_calles.Calle) != set(actividades.Calle):
        raise ValueError('Las particiones por calle no cubren el registro actual.')

    sectores_estimados = cargar_clasificador().predict(prueba_textos.Actividad)
    acuerdo = accuracy_score(prueba_textos.Sector, sectores_estimados)
    f1_macro = f1_score(prueba_textos.Sector, sectores_estimados, average='macro', zero_division=0)
    if not np.allclose([acuerdo, f1_macro], [metricas_clasificador['accuracy'], metricas_clasificador['f1_macro']]):
        raise ValueError('Las métricas neuronales no coinciden con el modelo guardado.')

    comercios_observados = actividades.groupby('Calle').ID_Comercio.nunique().reindex(prueba_calles.Calle)
    if not np.array_equal(comercios_observados.to_numpy(), prueba_calles.comercios.to_numpy()):
        raise ValueError('El objetivo de prueba no coincide con los IDs del registro.')
    comercios_estimados = np.maximum(0, cargar_regresor().predict(prueba_calles[FEATURES]))
    r2_calles = r2_score(prueba_calles.comercios, comercios_estimados)
    rmse_calles = np.sqrt(mean_squared_error(prueba_calles.comercios, comercios_estimados))
    mae_calles = mean_absolute_error(prueba_calles.comercios, comercios_estimados)
    if not np.allclose(
        [r2_calles, rmse_calles, mae_calles],
        [metricas_regresor['xgboost'][nombre_metrica] for nombre_metrica in ['r2', 'rmse', 'mae']],
    ):
        raise ValueError('Las métricas de XGBoost no coinciden con el modelo guardado.')
    if not np.allclose(comercios_estimados, prueba_calles.Estimacion):
        raise ValueError('El CSV de evaluación difiere de las predicciones actuales.')

    actividades_san_martin = filtrar(actividades, 'AV. SAN MARTÍN')
    if actividades_san_martin.empty or not filtrar(actividades, '__CALLE_INEXISTENTE__').empty:
        raise ValueError('Los filtros no producen los resultados esperados para la defensa.')

    comprobacion = {
        'estado': 'OK',
        'verificado_en': datetime.now().astimezone().isoformat(timespec='seconds'),
        'auditoria': auditoria,
        'estadisticas': estadisticas,
        'red_neuronal': {
            'acuerdo_con_reglas': float(acuerdo),
            'f1_macro': float(f1_macro),
            'entrenamiento': len(entrenamiento_textos),
            'prueba': len(prueba_textos),
            'ejemplo_defensa': predecir('VENTA DE ALIMENTOS Y BEBIDAS'),
        },
        'xgboost': {
            'r2': float(r2_calles), 'rmse': float(rmse_calles), 'mae': float(mae_calles),
            'entrenamiento': len(entrenamiento_calles), 'prueba': len(prueba_calles),
            'mae_referencia': metricas_regresor['referencia_media']['mae'],
        },
        'filtro_san_martin': {
            'actividades': len(actividades_san_martin),
            'comercios': int(actividades_san_martin.ID_Comercio.nunique()),
        },
    }
    ruta_comprobacion = Path(__file__).resolve().parent / 'verificacion/estado_defensa.json'
    ruta_comprobacion.parent.mkdir(exist_ok=True)
    ruta_comprobacion.write_text(json.dumps(comprobacion, ensure_ascii=False, indent=2), encoding='utf-8')
    return comprobacion


if __name__ == '__main__':
    print(json.dumps(verificar_defensa(), ensure_ascii=False, indent=2))
