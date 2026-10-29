"""Descripción de la fotografía disponible, sin fabricar una serie temporal."""
import numpy as np

def resumen(df):
    if df.empty:
        return dict(actividades=0, comercios=0, calles=0, media=0.,mediana=0.,desvio=0.,p25=0.,p75=0.,maximo=0,concentracion_top10=0.)
    frecuencias = df.groupby('ID_Comercio').size().to_numpy(dtype=float)
    calles = df.drop_duplicates('ID_Comercio')['Calle'].value_counts()
    return dict(actividades=len(df),comercios=len(frecuencias),calles=int(df['Calle'].nunique()),
        media=float(np.mean(frecuencias)),mediana=float(np.median(frecuencias)),
        desvio=float(np.std(frecuencias,ddof=0)),p25=float(np.percentile(frecuencias,25)),
        p75=float(np.percentile(frecuencias,75)),maximo=int(np.max(frecuencias)),
        concentracion_top10=float(calles.head(10).sum()/len(frecuencias)))
