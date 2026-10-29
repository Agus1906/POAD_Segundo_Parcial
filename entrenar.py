"""Entrenamiento reproducible; separar DESCRIPCIONES antes de vectorizar evita fuga."""
import json
import warnings
import joblib
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
from backend.etl import cargar_datos, ROOT
from backend.estadistica import resumen

def entrenar():
    df, auditoria = cargar_datos()
    catalogo = df[['Actividad','Sector']].drop_duplicates('Actividad').sort_values('Actividad')
    train, test = train_test_split(catalogo, test_size=0.2, stratify=catalogo['Sector'],random_state=7)
    if set(train.Actividad) & set(test.Actividad):
        raise RuntimeError('Fuga entre entrenamiento y prueba')
    modelo = Pipeline([
        ('tfidf',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),max_features=1500,strip_accents='unicode')),
        ('red',MLPClassifier(hidden_layer_sizes=(64,32),activation='relu',solver='lbfgs',
            alpha=0.01,max_iter=800,random_state=7))])
    with warnings.catch_warnings(record=True) as avisos, threadpool_limits(limits=2):
        warnings.simplefilter('always', ConvergenceWarning)
        modelo.fit(train.Actividad,train.Sector)
    pred = modelo.predict(test.Actividad)
    baseline = DummyClassifier(strategy='most_frequent').fit(np.zeros((len(train),1)),train.Sector)
    base_pred = baseline.predict(np.zeros((len(test),1)))
    resultado = dict(semilla=7,entrenamiento=len(train),prueba=len(test),
        descripciones_totales=len(catalogo),accuracy=float(accuracy_score(test.Sector,pred)),
        f1_macro=float(f1_score(test.Sector,pred,average='macro',zero_division=0)),
        baseline_accuracy=float(accuracy_score(test.Sector,base_pred)),
        baseline_f1_macro=float(f1_score(test.Sector,base_pred,average='macro',zero_division=0)),
        clases=modelo.classes_.tolist(),matriz=confusion_matrix(test.Sector,pred,labels=modelo.classes_).tolist(),
        reporte=classification_report(test.Sector,pred,output_dict=True,zero_division=0),
        capas=[int(modelo.named_steps['red'].n_features_in_),64,32,len(modelo.classes_)],
        iteraciones=int(modelo.named_steps['red'].n_iter_),perdida=float(modelo.named_steps['red'].loss_),
        advertencias=[str(a.message) for a in avisos],
        limitacion='Etiquetas débiles de reglas del P1; mide acuerdo con esas reglas, no exactitud sectorial municipal.')
    for nombre in ['models','reports']:
        (ROOT/nombre).mkdir(exist_ok=True)
    joblib.dump(modelo,ROOT/'models/sector_mlp.joblib')
    for nombre,datos in [('metricas_modelo',resultado),('auditoria_etl',auditoria),('estadisticas',resumen(df))]:
        (ROOT/'reports'/f'{nombre}.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2),encoding='utf-8')
    salida=test.copy(); salida['Prediccion']=pred
    salida.to_csv(ROOT/'reports/prueba_descripciones.csv',index=False,encoding='utf-8-sig')
    train.to_csv(ROOT/'reports/entrenamiento_descripciones.csv',index=False,encoding='utf-8-sig')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))

if __name__=='__main__':
    entrenar()
