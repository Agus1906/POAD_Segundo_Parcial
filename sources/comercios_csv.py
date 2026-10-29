import os
import pandas
from schema.comercio import Comercio

base_dir = os.path.dirname(os.path.dirname(__file__))
csv_path = os.path.join(base_dir, "data", "comercios.csv")

df_csv = pandas.read_csv(csv_path, sep=';', encoding='utf-8', encoding_errors='ignore')

df_csv = df_csv.rename(columns={
    "OBJECTID": Comercio.COL_REGISTRO_ID,
    "comercio_i": Comercio.COL_COMERCIO_ID,
    "definitivo": Comercio.COL_ESTADO_DEF,
    "estado": Comercio.COL_ESTADO_ACT,
    "nombre_fan": Comercio.COL_NOMBRE_FANTASIA,
    "calle": Comercio.COL_CALLE,
    "numero": Comercio.COL_NUMERO,
    "tipo_activ": Comercio.COL_TIPO_ACTIVIDAD,
    "desc_full": Comercio.COL_ACTIVIDAD
})

df_csv = df_csv.dropna(subset=[Comercio.COL_CALLE, Comercio.COL_ACTIVIDAD])

def limpiar_calle(calle):
    c = str(calle).upper().strip()
    reemplazos = {
        "ESPAA": "AV. ESPAÑA",
        "ESPAÑA": "AV. ESPAÑA",
        "COLON": "AV. COLÓN",
        "AV COLON": "AV. COLÓN",
        "AV. COLON": "AV. COLÓN",
        "SAN MARTIN": "AV. SAN MARTÍN",
        "AV SAN MARTIN": "AV. SAN MARTÍN",
        "AV. SAN MARTIN": "AV. SAN MARTÍN",
        "9 DE JULIO": "AV. 9 DE JULIO",
        "AV 9 DE JULIO": "AV. 9 DE JULIO",
        "AV. 9 DE JULIO": "AV. 9 DE JULIO",
        "LAS HERAS": "AV. LAS HERAS",
        "AV LAS HERAS": "AV. LAS HERAS",
        "AV. LAS HERAS": "AV. LAS HERAS",
        "ARISTIDES VILLANUEVA": "AV. ARÍSTIDES VILLANUEVA",
        "ARISTIDES": "AV. ARÍSTIDES VILLANUEVA",
        "AV B MITRE": "AV. BARTOLOMÉ MITRE",
        "B MITRE": "AV. BARTOLOMÉ MITRE",
        "AV. BARTOLOME MITRE": "AV. BARTOLOMÉ MITRE",
        "SAN JUAN": "CALLE SAN JUAN",
        "RIOJA": "CALLE LA RIOJA",
        "LA RIOJA": "CALLE LA RIOJA",
        "PATRICIAS MENDOCINAS": "CALLE PATRICIAS MENDOCINAS"
    }
    return reemplazos.get(c, c)

df_csv[Comercio.COL_CALLE] = df_csv[Comercio.COL_CALLE].map(limpiar_calle)
df_csv[Comercio.COL_NOMBRE_FANTASIA] = df_csv[Comercio.COL_NOMBRE_FANTASIA].map(lambda x: str(x).upper().strip())
df_csv[Comercio.COL_ACTIVIDAD] = df_csv[Comercio.COL_ACTIVIDAD].map(lambda x: str(x).upper().strip())
