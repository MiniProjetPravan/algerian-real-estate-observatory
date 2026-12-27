"""Real-browser tests against the existing MySQL-backed Flask application."""

import csv
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from urllib.parse import parse_qs, urlparse

import pytest
import requests

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / ".browser-tools").is_dir():
    sys.path.insert(0, str(ROOT / ".browser-tools"))
playwright = pytest.importorskip("playwright.sync_api")
expect = playwright.expect


@pytest.fixture(scope="module")
def server():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = os.environ.copy()
    env.update(APP_HOST="127.0.0.1", APP_PORT=str(port))
    log_dir = ROOT / "logs" / "browser"
    log_dir.mkdir(parents=True, exist_ok=True)
    with (log_dir / "server.log").open("w", encoding="utf-8") as log:
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        process = subprocess.Popen([sys.executable, "app.py"], cwd=ROOT, env=env, creationflags=flags, stdout=log, stderr=log)
        base = f"http://127.0.0.1:{port}"
        try:
            for _ in range(60):
                if process.poll() is not None:
                    pytest.fail("Flask failed to start; see logs/browser/server.log")
                try:
                    if requests.get(base + "/api/health", timeout=2).status_code == 200:
                        break
                except requests.RequestException:
                    pass
                time.sleep(.25)
            else:
                pytest.fail("MySQL-backed Flask health endpoint did not become ready")
            yield base
        finally:
            process.terminate()
            process.wait(timeout=15)


@pytest.fixture(scope="module")
def browser():
    paths = [os.getenv("PLAYWRIGHT_BROWSER_PATH"), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
    executable = next((path for path in paths if path and Path(path).is_file()), None)
    options = {"executable_path": executable} if executable else {}
    with playwright.sync_playwright() as pw:
        instance = pw.chromium.launch(headless=True, **options)
        yield instance
        instance.close()


@pytest.fixture
def page(browser, server, request):
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
    page = context.new_page()
    console_errors, js_errors = [], []
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda error: js_errors.append(str(error)))
    page.goto(server, wait_until="domcontentloaded")
    ready(page, "vue-ensemble")
    expect(page.locator("#api-status")).to_have_attribute("data-state", "ok")
    yield page
    context.close()
    assert not js_errors, js_errors
    # The intentionally simulated HTTP 503 may produce a Chromium network console message.
    if request.node.name == "test_loading_error_recovery_and_mobile":
        console_errors = [message for message in console_errors if "503" not in message]
    assert not console_errors, console_errors


def ready(page, section):
    try:
        expect(page.locator(f"#view-{section}")).to_have_attribute("data-state", "ready", timeout=30000)
    except AssertionError:
        print("View error:", page.locator("#status-message").inner_text())
        raise


def navigate(page, section):
    if section in {"superficies", "caracteristiques"}:
        page.locator('[data-nav="geographie"]').click()
        ready(page, "geographie")
        page.locator(f'[data-market-tab="{section}"]').click()
    else:
        page.locator(f'[data-nav="{section}"]').click()
    ready(page, section)


def database_total(server, transaction=None):
    params={"transaction_type":transaction} if transaction else {}
    return requests.get(server+"/api/statistics",params=params,timeout=20).json()["data"]["counts"]["observations"]


def total_is(page, number):
    page.wait_for_function("n => Number(document.querySelector('#kpi-total').textContent.replace(/[^0-9]/g,'')) === n", arg=number, timeout=30000)
    ready(page, "vue-ensemble")


def screenshot(page, name):
    page.screenshot(path=str(ROOT / "logs" / "browser" / name), full_page=True)


def test_navigation_modes_charts_and_hypotheses(page, server):
    expected = requests.get(server + "/api/statistics", timeout=10).json()["data"]
    total_is(page, expected["counts"]["observations"])
    assert page.locator('#analysis-mode').input_value()=='sale'
    median=next(row['median_dzd'] for row in expected['prices'] if row['transaction_type']=='sale' and row['basis']=='total_sale' and row['metric']=='advertised_dzd')
    expect(page.locator('#kpi-median')).to_contain_text(re.compile(r'[\s\u202f]*'.join(str(round(median)))))
    assert page.evaluate("!!Chart.getChart(document.getElementById('overview-geo')) && !!Chart.getChart(document.getElementById('overview-types')) && !!Chart.getChart(document.getElementById('overview-hist'))")
    assert page.evaluate("Chart.getChart('overview-geo').data.labels.every(x => !/n\\s*=/.test(x))")
    screenshot(page, "dashboard-desktop.png")
    page.evaluate("window.__spaMarker = 'phase6'")
    requests_seen = []
    page.on("request", lambda req: requests_seen.append(req.url))
    page.locator("#analysis-mode").select_option("rental")
    expect(page.locator('#kpi-median-label')).to_contain_text('loyer')
    expect(page.locator('#kpi-median')).to_contain_text(re.compile(r'150[\s\u202f]*000'))
    ready(page, "vue-ensemble")
    # The same data are reused when only the descriptive display mode changes.
    assert not any(url.endswith('/api/statistics') for url in requests_seen)
    page.locator("#analysis-mode").select_option("sale")
    ready(page, "vue-ensemble")
    navigate(page,"superficies")
    assert page.evaluate("!!Chart.getChart(document.getElementById('surface-scatter'))")
    surface=requests.get(server+'/api/analysis/surface',params={'population':'sale_total'},timeout=15).json()['data']
    expect(page.locator('#surface-regression-note')).to_contain_text(f"{surface['fit']['slope']:.4f}".replace('.',','))
    screenshot(page, "dashboard-surfaces.png")
    navigate(page,"caracteristiques")
    assert page.evaluate("!!Chart.getChart(document.getElementById('characteristic-box'))")
    page.locator('#view-caracteristiques .secondary-details summary').click()
    page.locator('#other-characteristic').select_option('has_parking')
    ready(page,"caracteristiques")
    navigate(page,"hypotheses")
    audited=requests.get(server+'/api/hypotheses',timeout=5).json()['data']
    assert page.locator('.hypothesis-card').count()==len(audited['tests'])==3
    expect(page.locator('#hypothesis-grid')).to_contain_text('superficie')
    expect(page.locator('#view-hypotheses .snapshot-banner')).to_contain_text('Ventes confirmées')
    page.locator('.hypothesis-card button').first.click()
    expect(page.locator('#figure-dialog')).to_be_visible()
    page.wait_for_function("document.getElementById('figure-img').naturalWidth > 0")
    page.locator('#figure-dialog button').click();screenshot(page,"dashboard-hypotheses.png")
    assert page.locator('[data-nav]').count() == 4
    assert page.locator('#view-explorateur, #view-sources').count() == 0
    expect(page.locator('.hypothesis-card .decision')).to_have_text(["H0 rejetée", "H0 non rejetée", "H0 rejetée"])
    expect(page.locator('.hypothesis-card .research-decision').nth(1)).to_contain_text('non confirmée')
    assert page.locator('.hypothesis-stats > div').count() == 9
    navigate(page,"estimation")
    assert page.evaluate("window.__spaMarker === 'phase6' && performance.getEntriesByType('navigation').length === 1")


def test_map_interactions_and_dependent_filters(page, server):
    navigate(page,"geographie")
    expect(page.locator('#algeria-map path[data-wilaya-id]')).to_have_count(58)
    page.locator('#map-metric').select_option('price');ready(page,"geographie")
    expect(page.locator('#map-legend')).to_contain_text(re.compile('prix', re.IGNORECASE))
    page.locator('.leaflet-control-zoom-in').click()
    page.locator('#algeria-map [data-wilaya-id="DZ016"]').dispatch_event('click')
    expect(page.locator('#filter-wilaya')).to_have_value('DZ016')
    expect(page.locator('#filter-commune')).to_be_enabled()
    ready(page,"geographie")
    page.locator('#geo-level').select_option('commune');ready(page,"geographie")
    expect(page.locator('#map-subtitle')).to_contain_text('Points de référence')
    assert page.locator('#algeria-map path.leaflet-interactive').count()>58
    screenshot(page,"dashboard-map-communes.png")
    page.locator('#reset-filters').click();ready(page,"geographie")
    page.locator('#geo-level').select_option('wilaya');ready(page,"geographie")
    screenshot(page,"dashboard-map.png")


def test_all_global_filters_empty_and_reset(page, server):
    page.locator('#filter-wilaya').select_option('DZ016')
    expect(page.locator('#filter-commune')).to_be_enabled()
    page.locator('#filter-commune').select_option('DZ016_cheraga_ain-benian')
    page.locator('#filter-type').select_option('villa')
    page.locator('#filter-transaction').select_option('sale')
    page.locator('#advanced-filters summary').click()
    for name,value in {'min_price':'100000000','max_price':'130000000','min_surface':'300','max_surface':'400','rooms':'7'}.items():
        page.locator(f'#global-filters input[name="{name}"]').fill(value)
    for name,value in {'condition':'unknown','price_basis':'total_sale','source':'lkeria','geo_match_status':'commune_with_wilaya'}.items():
        page.locator(f'#global-filters select[name="{name}"]').select_option(value)
    page.locator('#global-filters button[type="submit"]').click();total_is(page,1)
    expect(page.locator('#active-filters .filter-chip')).to_have_count(13)
    expect(page.locator('#kpi-median')).to_contain_text(re.compile(r'120[\s\u202f]*000[\s\u202f]*000'))
    page.locator('[name="publication_from"]').fill('2026-01-01');page.locator('[name="publication_to"]').fill('2026-12-31')
    page.locator('#global-filters button[type="submit"]').click();total_is(page,0)
    expect(page.locator('#kpi-median')).to_have_text('—');expect(page.locator('#overview-geo + .chart-empty')).to_be_visible()
    page.locator('#reset-filters').click();total_is(page,database_total(server))
    expect(page.locator('#active-filters')).to_contain_text('Aucun filtre')


def test_removed_sections_and_preserved_rest_resources(page, server):
    for old_hash in ('explorateur', 'sources'):
        page.evaluate("(hash) => {location.hash = hash;}", old_hash)
        ready(page, 'vue-ensemble')
        expect(page).to_have_url(re.compile(r'#vue-ensemble$'))
    assert page.locator('[data-nav="explorateur"], [data-nav="sources"]').count() == 0
    assert page.locator('#view-explorateur, #view-sources').count() == 0
    listings = requests.get(server+'/api/properties',params={'page':1,'limit':10},timeout=10).json()['data']
    assert len(listings) == 10
    assert requests.get(server+'/api/sources',timeout=10).status_code == 200
    assert requests.get(server+'/api/context',timeout=10).status_code == 200


def test_loading_error_recovery_and_mobile(page, server):
    held=[]
    pattern='**/api/statistics?*'
    def hold(route):
        held.append('Actualisation' in (page.locator('#view-status').text_content() or ''))
        route.continue_()
    page.route(pattern,hold)
    page.locator('#filter-transaction').select_option('rental')
    total_is(page,7)
    assert held and all(held)
    page.unroute(pattern,hold)
    def fail(route):route.fulfill(status=503,content_type='application/json',body='{"data":null,"meta":{},"error":{"code":"database_unavailable"}}')
    page.route(pattern,fail)
    page.locator('#filter-transaction').select_option('sale')
    expect(page.locator('#view-status')).to_contain_text('temporairement indisponible')
    expect(page.locator('#retry-view')).to_be_visible()
    page.unroute(pattern,fail);page.locator('#retry-view').click();total_is(page,database_total(server,'sale'))
    page.locator('#reset-filters').click();total_is(page,database_total(server))
    page.set_viewport_size({'width':390,'height':844})
    expect(page.locator('#menu-toggle')).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1')
    screenshot(page,'dashboard-mobile.png')
    page.locator('#menu-toggle').click();expect(page.locator('body')).to_have_class('menu-open')
    navigate(page,'hypotheses');assert 'menu-open' not in (page.locator('body').get_attribute('class') or '')
    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1')
    page.emulate_media(reduced_motion='reduce')
    assert page.evaluate("parseFloat(getComputedStyle(document.querySelector('#view-hypotheses')).animationDuration) < .1")
    screenshot(page,'dashboard-mobile-hypotheses.png')


def test_prediction_on_original_data(page, server):
    navigate(page, "estimation")
    expect(page.locator("#page-title")).to_have_text("Estimation du prix immobilier")
    expect(page.locator("#global-filters")).to_be_hidden()
    page.locator("#prediction-scope").select_option("original");ready(page,"estimation")
    expect(page.locator("#prediction-status-title")).to_contain_text("Gradient Boosting")
    expect(page.locator("#prediction-metrics tr")).to_have_count(4)
    expect(page.locator("#prediction-total")).to_have_text("—")
    dropdown = page.locator('#prediction-form [name="type_code"]')
    for code, label in [("house_code_0", "Appartement"), ("house_code_1", "Duplex"), ("house_code_2", "Villa")]:
        expect(dropdown.locator(f'option[value="{code}"]')).to_have_text(re.compile(label))
    page.locator('#prediction-form [name="wilaya_id"]').select_option("DZ016")
    page.locator('#prediction-form [name="type_code"]').select_option("house_code_0")
    page.locator('#prediction-form [name="surface_m2"]').fill("120")
    page.locator('#prediction-form [name="rooms"]').fill("4")
    with page.expect_response(lambda response: "/api/predict?scope=original" in response.url) as pending:
        page.locator("#prediction-submit").click()
    assert pending.value.status == 200
    expect(page.locator("#prediction-total")).to_contain_text("DZD")
    assert page.evaluate("!!Chart.getChart(document.getElementById('prediction-importance'))")
    screenshot(page, "dashboard-estimation.png")
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    screenshot(page, "dashboard-estimation-mobile.png")


def test_original_source_modes_and_filters(page, server):
    total_is(page,database_total(server))
    page.locator("#analysis-mode").select_option("supplied");ready(page,"vue-ensemble")
    expect(page.locator("#analysis-mode")).to_have_value("supplied")
    expect(page.locator("#kpi-median")).to_contain_text(re.compile(r"20[\s\u202f]*405[\s\u202f]*000"))
    navigate(page,"superficies")
    expect(page.locator("#surface-rho")).to_have_text("0,7864")
    expect(page.locator("#surface-regression-note")).to_contain_text("1,1242")
    expect(page.locator("#scatter-note")).to_contain_text("population complète")
    navigate(page,"vue-ensemble")
    page.locator("#analysis-mode").select_option("raw")
    ready(page,"vue-ensemble")
    expect(page.locator("#kpi-median")).to_contain_text(re.compile(r"28[\s\u202f]*000[\s\u202f]*000"))
    expect(page.locator("#kpi-median")).to_contain_text("unité inconnue")
    page.locator("#advanced-filters summary").click()
    page.locator("#filter-source").select_option("real_estate")
    total_is(page,9863)
    navigate(page,"caracteristiques")
    page.locator("#view-caracteristiques .secondary-details summary").click()
    page.locator("#other-characteristic").select_option("price_type")
    ready(page,"caracteristiques")
    assert page.evaluate("!!Chart.getChart(document.getElementById('characteristic-other'))")
    navigate(page,"vue-ensemble")
    page.locator("#filter-transaction").select_option("unknown");total_is(page,3180)


def test_expanded_sale_prediction_and_linked_source(page,server):
    navigate(page,"estimation")
    expect(page.locator("#prediction-scope")).to_have_value("sale")
    page.locator('#prediction-form [name="wilaya_id"]').select_option("DZ016")
    page.locator('#prediction-form [name="type_code"]').select_option("apartment")
    page.locator('#prediction-form [name="surface_m2"]').fill("120")
    with page.expect_response(lambda response:"/api/predict?scope=sale" in response.url) as pending:
        page.locator("#prediction-submit").click()
    assert pending.value.status==200
    expect(page.locator("#prediction-total")).to_contain_text("DZD")
    assert page.evaluate("Chart.getChart(document.getElementById('prediction-importance')).data.datasets[0].data.length === 4")
    screenshot(page,"dashboard-estimation-sale.png")
    navigate(page,"vue-ensemble")
    page.locator("#advanced-filters summary").click()
    page.locator("#filter-source").select_option("annonces_kaggle")
    total_is(page,6683)
    assert len(requests.get(server+"/api/context",timeout=10).json()["data"]["communes"]) == 115


def test_centime_prices_and_land(page, server):
    formats = page.evaluate('''async () => {
      const {priceShort} = await import('/static/js/utils.js');
      return [10000,100000,1000000,10000000,25000000].map(v=>priceShort(v));
    }''')
    assert formats == ["1 million de centimes", "10 millions de centimes",
                       "100 millions de centimes", "1 milliard de centimes",
                       "2,5 milliards de centimes"]
    assert page.locator(".kpi-grid .kpi:visible").count() == 4
    assert page.evaluate("Chart.getChart('overview-types').data.labels.includes('Terrain')")
    page.locator("#filter-type").select_option("land")
    expected = requests.get(server+"/api/statistics",params={"property_type":"land"},timeout=15).json()["data"]["counts"]["observations"]
    total_is(page, expected)
    assert expected == 2105
    page.locator("#advanced-filters summary").click()
    page.locator('[name="min_price"]').fill("10")
    page.locator('[name="price_input_unit"]').select_option("million")
    page.locator('#global-filters button[type="submit"]').click()
    expected = requests.get(server+"/api/statistics",params={"property_type":"land","min_price":100000},timeout=15).json()["data"]["counts"]["observations"]
    total_is(page, expected)
    page.locator('[name="price_input_unit"]').select_option("milliard")
    page.locator('[name="min_price"]').fill("1")
    page.locator('#global-filters button[type="submit"]').click()
    expected = requests.get(server+"/api/statistics",params={"property_type":"land","min_price":10000000},timeout=15).json()["data"]["counts"]["observations"]
    total_is(page, expected)


def test_visual_motion_and_accents(page, server):
    total_is(page, database_total(server))
    accents = page.evaluate("""() => [...document.querySelectorAll('.kpi')].map(card =>
      getComputedStyle(card).borderTopColor)""")
    assert len(set(accents)) == 4
    colors = page.evaluate("Chart.getChart('overview-types').data.datasets[0].backgroundColor")
    assert len(set(colors)) >= 4
    assert page.evaluate("Chart.getChart('overview-types').config.options.animation.duration") == 480
    page.wait_for_function("""() => ['overview-types','overview-geo'].every(id => {
      const chart = Chart.getChart(id);
      const bar = chart.getDatasetMeta(0).data[0];
      return Math.abs(bar.x-bar.base)>10 &&
        Math.abs(bar.x-chart.scales.x.getPixelForValue(chart.data.datasets[0].data[0]))<1;
    })""")
    page.screenshot(path=str(ROOT / "logs" / "browser" / "dashboard-visual-polish.png"))

    # Observe an intermediate counter value during a real filtered refresh.
    page.evaluate("""() => {
      window.counterValues = [];
      const node = document.querySelector('#kpi-total');
      new MutationObserver(() => window.counterValues.push(Number(node.textContent.replace(/[^0-9]/g,''))))
        .observe(node, {childList:true,subtree:true,characterData:true});
    }""")
    page.locator("#filter-type").select_option("land")
    total_is(page, 2105)
    assert page.evaluate("window.counterValues.some(v => v > 2105 && v < 20393)")
    # Reduced motion settles immediately and disables native Chart.js animation.
    page.emulate_media(reduced_motion="reduce")
    page.locator("#reset-filters").click()
    total_is(page, database_total(server))
    assert page.evaluate("Chart.getChart('overview-types').config.options.animation === false")
    assert page.evaluate("getComputedStyle(document.querySelector('.view:not([hidden])')).animationName === 'none'")
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    screenshot(page, "dashboard-visual-polish-mobile.png")
