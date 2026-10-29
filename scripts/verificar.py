"""Verificación de backend y capturas reales del navegador local."""
import sys, json, io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from backend.etl import cargar_datos, filtrar
from backend.estadistica import resumen
from backend.modelo import predecir
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'reports/capturas';out.mkdir(parents=True,exist_ok=True)
d,a=cargar_datos(); r=resumen(d)
assert len(d)==21137 and d.ID_Comercio.nunique()==7986
conteos=d.groupby('ID_Comercio').size()
assert np.isclose(r['media'],sum(conteos)/len(conteos))
assert sum(d.Sector.value_counts())==len(d)
assert resumen(filtrar(d,'CALLE INEXISTENTE'))['actividades']==0
train=pd.read_csv(ROOT/'reports/entrenamiento_descripciones.csv')
test=pd.read_csv(ROOT/'reports/prueba_descripciones.csv')
assert not set(train.Actividad)&set(test.Actividad)
assert predecir('VENTA DE ALIMENTOS Y BEBIDAS')['sector']=='Gastronomía y Alimentos'
for texto in ['', '123']:
    try: predecir(texto)
    except ValueError: pass
    else: raise AssertionError('Entrada inválida aceptada')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1040},device_scale_factor=1)
    page.set_default_timeout(10000)
    print('Navegador iniciado',flush=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8050',wait_until='networkidle')
    page.wait_for_selector('#ranking .barlayer path')
    page.screenshot(path=str(out/'01_dashboard.png'),full_page=True)
    assert '7,986' in page.locator('#kpis').inner_text()
    page.locator('#clasificar').click()
    page.wait_for_function("document.querySelector('#prediccion').textContent.includes('Sector sugerido:')")
    page.locator('section').nth(2).screenshot(path=str(out/'03_modelo.png'))
    page.locator('section').nth(1).screenshot(path=str(out/'02_estadisticas.png'))
    # Selección por teclado: interacción real con dropdown Dash.
    page.locator('#filtro-calle').click()
    print('Selector abierto',flush=True)
    
    campo=page.get_by_placeholder('Search',exact=True)
    print('Seleccionando filtro',flush=True)
    campo.fill('AV. SAN MARTÍN')
    page.get_by_role('option').get_by_text('AV. SAN MARTÍN',exact=True).click(timeout=10000)
    print('Filtro seleccionado',flush=True)
    page.wait_for_function("document.querySelector('#alcance').textContent.includes('AV. SAN MARTÍN')")
    esperado=len(d.loc[d.Calle.eq('AV. SAN MARTÍN')])
    page.wait_for_function('(n)=>document.querySelector("#kpis").textContent.includes(n)',arg=f'{esperado:,}')
    page.locator('section').nth(0).screenshot(path=str(out/'04_filtro.png'))
    with page.expect_download() as dl:
        page.locator('#exportar').click()
    download=dl.value;download.save_as(str(out/'exportacion_verificada.csv'))
    descargado=pd.read_csv(out/'exportacion_verificada.csv',sep=';')
    assert len(descargado)==esperado and descargado.Calle.eq('AV. SAN MARTÍN').all()
    page.locator('#restablecer').click()
    page.wait_for_function("document.querySelector('#kpis').textContent.includes('21,137')")
    page.set_viewport_size({'width':768,'height':1024})
    page.screenshot(path=str(out/'05_tablet.png'),full_page=True)
    assert not errors, errors
    browser.close()
(ROOT/'reports/verificacion.json').write_text(json.dumps({'resultado':'OK','backend':'Totales, estadística, filtros vacíos y partición sin fuga verificados','navegador':'Gráficos, inferencia, filtro real, reset y CSV verificados','errores_js':errors,'actividades_filtro_san_martin':esperado},ensure_ascii=False,indent=2),encoding='utf-8')
print('VERIFICACIÓN OK')




