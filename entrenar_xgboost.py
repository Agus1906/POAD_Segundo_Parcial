"""Entrena una vez; reserva calles completas antes de ajustar el regresor."""
import json
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from xgboost import XGBRegressor
from backend.etl import ROOT,cargar_datos
from backend.estimacion import FEATURES,agregar_calles

def evaluar(y,pred):
    return {'r2':float(r2_score(y,pred)),
            'rmse':float(np.sqrt(mean_squared_error(y,pred))),
            'mae':float(mean_absolute_error(y,pred))}

def entrenar():
    df,auditoria=cargar_datos()
    datos=agregar_calles(df)
    train,test=train_test_split(datos,test_size=.2,random_state=7)
    assert set(train.Calle).isdisjoint(test.Calle)
    modelo=XGBRegressor(n_estimators=100,learning_rate=.08,max_depth=4,
        objective='reg:squarederror',random_state=7,n_jobs=2)
    modelo.fit(train[FEATURES],train.comercios)
    pred=np.maximum(0.,modelo.predict(test[FEATURES]))
    referencia=DummyRegressor(strategy='mean').fit(train[FEATURES],train.comercios)
    base=referencia.predict(test[FEATURES])
    salida=test.copy();salida['Estimacion']=pred;salida['Referencia_media']=base
    salida['Error']=salida.Estimacion-salida.comercios
    metricas={'semilla':7,'calles_totales':len(datos),'entrenamiento':len(train),'prueba':len(test),
        'features':FEATURES,'xgboost':evaluar(test.comercios,pred),
        'referencia_media':evaluar(test.comercios,base),'media_entrenamiento':float(train.comercios.mean()),
        'importancias':{k:float(v) for k,v in zip(FEATURES,modelo.feature_importances_)},
        'rangos_entrenamiento':{f:[int(train[f].min()),int(train[f].max())] for f in FEATURES},
        'parametros':modelo.get_params(),'sha256_csv':auditoria['sha256'],
        'alcance':'Estimación transversal del número de comercios por calle a partir del mismo registro. No es pronóstico temporal, densidad por superficie, capacidad ni rentabilidad.',
        'evaluacion':'Métricas solo en calles reservadas. Sin ajuste de hiperparámetros con la prueba; modelo guardado sin reentrenar sobre prueba.'}
    (ROOT/'models').mkdir(exist_ok=True);(ROOT/'reports').mkdir(exist_ok=True)
    modelo.save_model(ROOT/'models/comercios_xgboost.json')
    (ROOT/'reports/metricas_xgboost.json').write_text(json.dumps(metricas,ensure_ascii=False,indent=2),encoding='utf-8')
    salida.sort_values('Calle').to_csv(ROOT/'reports/prueba_calles_xgboost.csv',index=False,encoding='utf-8-sig')
    train.sort_values('Calle').to_csv(ROOT/'reports/entrenamiento_calles_xgboost.csv',index=False,encoding='utf-8-sig')
    print(json.dumps({k:metricas[k] for k in ['entrenamiento','prueba','xgboost','referencia_media','importancias']},indent=2))

if __name__=='__main__':
    entrenar()
