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
from backend.estimacion import FEATURES, cargar_resultados, cargar_prueba, cargar_modelo as cargar_xgb, estimar_calle
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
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
mx=cargar_resultados(); tx=cargar_prueba()
trx=pd.read_csv(ROOT/'reports/entrenamiento_calles_xgboost.csv')
assert len(tx)==53 and len(trx)==209
assert set(tx.Calle).isdisjoint(trx.Calle)
assert set(tx.Calle)|set(trx.Calle)==set(d.Calle)
observados=d.groupby('Calle').ID_Comercio.nunique()
assert np.array_equal(tx.comercios,observados.loc[tx.Calle])
pred=np.maximum(0.,cargar_xgb().predict(tx[FEATURES]))
assert np.allclose(pred,tx.Estimacion)
assert np.isclose(r2_score(tx.comercios,pred),mx['xgboost']['r2'])
assert np.isclose(mean_absolute_error(tx.comercios,pred),mx['xgboost']['mae'])
assert np.isclose(np.sqrt(mean_squared_error(tx.comercios,pred)),mx['xgboost']['rmse'])
assert mx['xgboost']['mae']<mx['referencia_media']['mae']
assert np.isclose(estimar_calle(tx.Calle.iloc[0])['estimado'],tx.Estimacion.iloc[0])
try: estimar_calle('INEXISTENTE')
except ValueError: pass
else: raise AssertionError('Calle inexistente aceptada')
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
    page.wait_for_function("document.querySelectorAll('#xgb-dispersion .scatterlayer .point').length === 53")
    calle_prueba=tx.Calle.iloc[1]
    page.locator('#calle-xgb').click()
    page.get_by_placeholder('Search',exact=True).fill(calle_prueba)
    page.get_by_role('option').get_by_text(calle_prueba,exact=True).click()
    page.wait_for_function('(c)=>document.querySelector("#resultado-xgb").textContent.includes(c)',arg=calle_prueba)
    esperado_xgb=estimar_calle(calle_prueba)
    assert f"{esperado_xgb['estimado']:.1f} estimados" in page.locator('#resultado-xgb').inner_text()
    page.locator('section').nth(3).screenshot(path=str(out/'06_xgboost.png'))
    with page.expect_download() as dlx:
        page.locator('#exportar-xgb').click()
    dlx.value.save_as(str(out/'evaluacion_xgboost_verificada.csv'))
    exportado_xgb=pd.read_csv(out/'evaluacion_xgboost_verificada.csv',sep=';')
    assert len(exportado_xgb)==53 and set(exportado_xgb.Calle)==set(tx.Calle)
    assert np.allclose(exportado_xgb.Estimacion,tx.Estimacion)
    page.set_viewport_size({'width':768,'height':1024})
    page.screenshot(path=str(out/'05_tablet.png'),full_page=True)
    assert not errors, errors
    browser.close()
(ROOT/'reports/verificacion.json').write_text(json.dumps({'resultado':'OK','backend':'Totales, estadística, filtros vacíos y partición sin fuga verificados','navegador':'Gráficos, inferencia, filtro real, reset y CSV verificados','xgboost':'Partición por calle, métricas recalculadas, persistencia, consulta y CSV verificados','errores_js':errors,'actividades_filtro_san_martin':esperado},ensure_ascii=False,indent=2),encoding='utf-8')
print('VERIFICACIÓN OK')





