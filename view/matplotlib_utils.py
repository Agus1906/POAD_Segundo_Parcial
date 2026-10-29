import matplotlib.pyplot as plt
import io
import base64

def top_calles_comerciales(df_unicos, calle_col: str):
    plt.figure(figsize=(6, 4))
    
    top_calles = df_unicos[calle_col].value_counts().head(10)
    top_calles.plot(kind='barh', color='steelblue', edgecolor='black', alpha=0.85)
    
    plt.gca().invert_yaxis()  
    
    plt.title("Top 10 Calles con más Comercios", fontsize=12, fontweight='bold')
    plt.xlabel("Cantidad de Locales Únicos", fontsize=10)
    plt.ylabel("Calle / Avenida", fontsize=10)
    
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches='tight')
    buf.seek(0)
    matplotlib_img = base64.b64encode(buf.read()).decode("utf-8")
    plt.close()
    
    return matplotlib_img
