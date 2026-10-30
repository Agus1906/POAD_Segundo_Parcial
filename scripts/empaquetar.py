from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from pypdf import PdfReader
import json
root=Path(__file__).resolve().parents[1]
assert json.loads((root/'reports/verificacion.json').read_text(encoding='utf-8'))['resultado']=='OK'
pdf=root/'output/pdf/POAD_Parcial_2_Resuelto.pdf'
r=PdfReader(pdf)
assert len(r.pages)==17
assert all(len(p.extract_text())>100 for p in r.pages)
assert '86.96%' in '\n'.join(p.extract_text() for p in r.pages)
out=root.parent/'Entrega_POAD_Parcial_2.zip'
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for path in sorted(root.rglob('*')):
        if not path.is_file():continue
        rel=path.relative_to(root)
        if any(p in {'.git','__pycache__','.venv'} for p in rel.parts):continue
        if path.suffix in {'.pyc','.log'}:continue
        if rel.parts[0]=='reports' and len(rel.parts)==2 and path.suffix=='.png':continue
        if path.name.startswith('debug_'):continue
        z.write(path,Path('parcial2')/rel)
with ZipFile(out) as z:
    assert z.testzip() is None
    for f in ['data/comercios.csv','models/sector_mlp.joblib','backend/etl.py','output/pdf/POAD_Parcial_2_Resuelto.pdf','reports/verificacion.json']:
        assert 'parcial2/'+f in z.namelist()
print(f'ZIP verificado: {out} ({out.stat().st_size:,} bytes)')
print('PDF: 17 páginas; texto y resultados verificados.')
