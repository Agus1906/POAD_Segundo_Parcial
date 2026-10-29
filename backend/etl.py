"""ETL explícito y auditable; una fila corresponde a una actividad registrada."""
from pathlib import Path
import hashlib
import pandas as pd
from backend.normalizacion import limpiar_calle

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / 'data' / 'comercios.csv'
RENOMBRES = dict(zip(
    ['OBJECTID','comercio_i','definitivo','estado','nombre_fan','calle','numero','tipo_activ','desc_full'],
    ['ID_Registro','ID_Comercio','Estado_Definitivo','Estado_Actual','Nombre_Fantasia','Calle','Numero','Tipo_Actividad','Actividad']))

def clasificar_sector(actividad):
    """Reglas heredadas del P1: etiquetas débiles, no verdad sectorial validada."""
    texto = str(actividad).upper()
    grupos = [
        ('Publicidad y Cartelería', ['LETRERO','CARTEL','INSPECCION','PLOTEADO']),
        ('Gastronomía y Alimentos', ['ALIM','BEBID','ALCOHOL','ALMACEN','COMIDA','REST','BAR','CONFIT','CAF','ROTIS','PANAD','FIAMB','CARNE','VERDU']),
        ('Motores y Maquinarias', ['ELECTROMOTOR','MOTOR','HP-','MAQUINA']),
        ('Servicios y Administración', ['SERV','PROFESIONAL','ADMINIST','MEDIC','CONSULTOR','ESTUDIO','PELUQ','INMOBIL','BANCO','COLEGIO','ENSEÑANZA']),
        ('Producción e Industria', ['PRODUC','FABRIC','TALLER','DEPOSI','MAYOR','INDUSTRIA','DISTRIB'])]
    return next((sector for sector,palabras in grupos if any(p in texto for p in palabras)), 'Comercio General / Minorista')

def cargar_datos(ruta=CSV):
    ruta = Path(ruta)
    if not ruta.is_file():
        raise FileNotFoundError(f'No se encontró la fuente: {ruta}')
    raw = pd.read_csv(ruta, sep=';', encoding='utf-8')
    faltantes = set(RENOMBRES) - set(raw.columns)
    if faltantes:
        raise ValueError(f'Columnas requeridas ausentes: {sorted(faltantes)}')
    auditoria = {'filas_originales':len(raw), 'sha256':hashlib.sha256(ruta.read_bytes()).hexdigest(),
                 'nulos_originales':{k:int(v) for k,v in raw.isna().sum().items()}}
    df = raw.rename(columns=RENOMBRES).copy()
    for col in ['Calle','Actividad','Nombre_Fantasia']:
        df[col] = df[col].astype('string').str.strip().str.upper().replace('', pd.NA)
    validos = df[['Calle','Actividad','ID_Comercio']].notna().all(axis=1)
    auditoria['excluidos_campos_esenciales'] = int((~validos).sum())
    df = df.loc[validos].copy()
    for col in ['ID_Registro','ID_Comercio']:
        numericos = pd.to_numeric(df[col], errors='raise')
        if (numericos <= 0).any() or (numericos % 1 != 0).any():
            raise ValueError(f'{col} debe contener enteros positivos')
        df[col] = numericos.astype('int64')
    df['Calle'] = df['Calle'].map(limpiar_calle)
    df['Numero'] = pd.to_numeric(df['Numero'].astype('string').str.replace(',', '.', regex=False), errors='coerce')
    df['Sector'] = df['Actividad'].map(clasificar_sector)
    antes = len(df)
    df = df.drop_duplicates()
    auditoria['duplicados_exactos'] = antes-len(df)
    if df['ID_Registro'].duplicated().any():
        raise ValueError('ID_Registro repetido con contenido diferente: revisar fuente')
    df = df.sort_values('ID_Registro').reset_index(drop=True)
    auditoria.update(filas_limpias=len(df), comercios=int(df['ID_Comercio'].nunique()),
        calles=int(df['Calle'].nunique()), descripciones=int(df['Actividad'].nunique()),
        comercios_multicalle=int((df.groupby('ID_Comercio')['Calle'].nunique()>1).sum()))
    return df, auditoria

def filtrar(df, calle=None, sector=None):
    salida = df
    if calle:
        salida = salida.loc[salida['Calle'].eq(calle)]
    if sector:
        salida = salida.loc[salida['Sector'].eq(sector)]
    return salida.copy()

def comercios_representativos(df):
    """Primera fila por ID: solo para atribuir una calle en el ranking de comercios."""
    return df.sort_values('ID_Registro').drop_duplicates('ID_Comercio')

