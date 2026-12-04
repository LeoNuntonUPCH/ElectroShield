"""Prueba visual local opcional: requiere Playwright, Edge y API iniciada."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'datos_prueba/lcl_90d_exploratorio_v2/diario.csv'
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=EDGE)
    page = browser.new_page(accept_downloads=True)
    page.goto('http://127.0.0.1:18771/#mesa', wait_until='networkidle')
    page.locator('#routeMode').select_option('external90')
    for selector, value in {
        '#inicioVentana': '2012-11-01', '#finVentana': '2013-01-29',
        '#corte': '2013-01-29', '#zona': 'UTC',
        '#fuente_datos': 'LCL prefijo; GMT hipotético', '#apiK': '2',
    }.items():
        page.locator(selector).fill(value)
    page.locator('#apiFile').set_input_files(str(DATA))
    page.locator('#apiForm button').click()
    page.wait_for_function("document.querySelector('#apiRows').rows.length === 2", timeout=30000)
    first = page.locator('#apiCurveTitle').inner_text()
    page.locator('#apiRows button').nth(1).click()
    second = page.locator('#apiCurveTitle').inner_text()
    assert first != second, (first, second)
    assert 'no utilizar para decidir inspecciones' in page.locator('#windowResult').inner_text().lower()
    with page.expect_download() as event:
        page.locator('#apiExport').click()
    download = event.value
    content = Path(download.path()).read_text(encoding='utf-8')
    assert 'diario-90-externo-v3-exploratorio' in content
    assert 'MAC000002' in content and 'MAC000003' in content
    print('OK: archivo LCL, 2 resultados, cambio de curva y exportación experimental')
    browser.close()
