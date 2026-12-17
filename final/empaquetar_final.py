import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from pypdf import PdfReader

RUTA_PROYECTO = Path(__file__).resolve().parents[1]
RUTA_ENTREGA = RUTA_PROYECTO.parent / 'Preparacion_Final_POAD.zip'


def empaquetar_final():
    ruta_guia = RUTA_PROYECTO / 'final/output/pdf/Guia_Defensa_Final_POAD.pdf'
    paginas_guia = PdfReader(ruta_guia).pages
    comprobacion_defensa = json.loads(
        (RUTA_PROYECTO / 'final/verificacion/estado_defensa.json').read_text(encoding='utf-8')
    )
    comprobacion_navegador = json.loads(
        (RUTA_PROYECTO / 'reports/verificacion.json').read_text(encoding='utf-8')
    )
    if len(paginas_guia) != 14 or comprobacion_defensa['estado'] != 'OK':
        raise ValueError('La guía o la comprobación del final están incompletas.')
    if comprobacion_navegador['resultado'] != 'OK' or comprobacion_navegador['errores_js']:
        raise ValueError('La última comprobación del navegador no es satisfactoria.')
    with ZipFile(RUTA_ENTREGA, 'w', ZIP_DEFLATED) as entrega_final:
        for ruta_archivo in sorted(RUTA_PROYECTO.rglob('*')):
            ruta_relativa = ruta_archivo.relative_to(RUTA_PROYECTO)
            if not ruta_archivo.is_file():
                continue
            if any(carpeta in {'.git', '.venv', '__pycache__'} for carpeta in ruta_relativa.parts):
                continue
            if ruta_archivo.suffix in {'.pyc', '.log'} or ruta_archivo.name.startswith('debug_'):
                continue
            if ruta_relativa.parent in {Path('reports'), Path('final/verificacion')} and ruta_archivo.suffix == '.png':
                continue
            entrega_final.write(ruta_archivo, Path('parcial2') / ruta_relativa)
    with ZipFile(RUTA_ENTREGA) as entrega_final:
        archivo_danado = entrega_final.testzip()
        if archivo_danado:
            raise ValueError(f'Archivo dañado dentro del ZIP: {archivo_danado}')
        archivos_requeridos = [
            'app.py', 'data/comercios.csv', 'models/sector_mlp.joblib',
            'models/comercios_xgboost.json', 'final/verificar_defensa.py',
            'final/ensayar_demostracion.py', 'final/output/pdf/Guia_Defensa_Final_POAD.pdf',
        ]
        for archivo_requerido in archivos_requeridos:
            if f'parcial2/{archivo_requerido}' not in entrega_final.namelist():
                raise FileNotFoundError(archivo_requerido)
    return RUTA_ENTREGA


if __name__ == '__main__':
    print(empaquetar_final())
