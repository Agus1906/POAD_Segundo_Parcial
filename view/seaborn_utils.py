import matplotlib.pyplot as plt
import seaborn
import pandas as pd
import io
import base64

def mapa_calor_calles_sectores(df, calle_col: str, sector_col: str):
    plt.figure(figsize=(6, 4))
    
    top_5_calles = df[calle_col].value_counts().head(5).index
    df_filtered = df[df[calle_col].isin(top_5_calles)]
    
    ct = pd.crosstab(df_filtered[calle_col], df_filtered[sector_col])
    
    seaborn.heatmap(ct, annot=True, fmt="d", cmap="cividis", cbar=True, square=False)
    
    plt.title("Locales por Rubro en Principales Avenidas", fontsize=11, fontweight='bold')
    plt.xlabel("Sector Comercial", fontsize=9)
    plt.ylabel("Avenida / Calle", fontsize=9)
    
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.yticks(fontsize=8)
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches='tight')
    buf.seek(0)
    seaborn_img = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    return seaborn_img
