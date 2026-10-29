import plotly.express as px
import plotly.io as pio

pio.renderers.default = "iframe"

def distribucion_sectores_interactivo(df_unicos, sector_col: str):
    conteo = df_unicos[sector_col].value_counts().reset_index()
    conteo.columns = [sector_col, "Cantidad"]
    conteo = conteo.sort_values(by="Cantidad", ascending=False)
    
    fig = px.pie(
        conteo, 
        values="Cantidad", 
        names=sector_col, 
        hole=0.4,
        title="Proporción de Comercios por Sector Activo",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    
    fig.update_traces(textposition='outside', textinfo='percent+label', sort=False)
    
    fig.update_layout(
        title_x=0.5,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend_title="Sectores"
    )
    
    return fig
