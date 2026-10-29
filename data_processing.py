"""Compatibilidad con las vistas del primer parcial."""
from backend.etl import cargar_datos, clasificar_sector, comercios_representativos
df, auditoria = cargar_datos()
df_unicos = comercios_representativos(df)
