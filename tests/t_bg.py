import pathlib
APP = (pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri()
"""Test: Bulgarien-Reise – alle Tage, Karte, Mehr, Farben, keine Fehler."""
from playwright.sync_api import sync_playwright
BLOCK = ['router.project-osrm.org', 'commons.wikimedia.org', 'open.er-api.com', 'api.open-meteo.com', 'api.unsplash.com', 'raw.githubusercontent.com', 'cdn.jsdelivr.net', 'api.aviationstack.com', 'api.jsonbin.io', 'api.github.com', 'wikipedia.org']
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    c = b.new_context(viewport={'width': 390, 'height': 844})
    for h in BLOCK: c.route(f'https://{h}/**', lambda r: r.abort()); c.route(f'https://*.{h}/**', lambda r: r.abort())
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(APP + '#trip=bulgarien'); pg.wait_for_timeout(2500)
    print('Reise:', pg.evaluate("() => T.name"), '| Klassen:', pg.evaluate("() => document.documentElement.className"))
    print('Farben:', pg.evaluate("() => { const g = getComputedStyle(document.documentElement); return ['--cenote','--flamingo','--eA','--eB','--eC','--eD'].map(k => k + ' ' + g.getPropertyValue(k).trim()).join(' · '); }"))
    pg.screenshot(path='/tmp/bg_home.png')
    for d in ['g01','g02','g03','g04','g05']:
        pg.evaluate(f"() => openDay('{d}')"); pg.wait_for_timeout(300)
        print(d, '|', pg.evaluate("() => (document.querySelector('#sheet-in h2')||{}).textContent"))
    pg.evaluate("() => openDay('g03')"); pg.wait_for_timeout(400); pg.screenshot(path='/tmp/bg_day.png', full_page=False)
    pg.evaluate("() => { const x = document.querySelector('#sheet .phx, #sheet [data-close]'); if (x) x.click(); }"); pg.wait_for_timeout(300)
    for v in ['map', 'more', 'money', 'saved']:
        pg.evaluate(f"() => {{ const t = document.querySelector('.tab[data-v=\"{v}\"]'); if (t) t.click(); }}"); pg.wait_for_timeout(700)
        if v == 'map': pg.screenshot(path='/tmp/bg_map.png')
        if v == 'more': print('Mehr: Sprachführer weg:', not pg.evaluate("() => /Sprachführer|Übersetzer/.test(document.body.textContent)"), '| Notruf 112:', pg.evaluate("() => document.body.textContent.includes('112')"))
    print('Fehler Bulgarien:', errs or 'keine')
    pg2 = c.new_page(); e2 = []; pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.goto(APP + '#trip=asien-winter'); pg2.wait_for_timeout(2000)
    print('Asien weiterhin:', pg2.evaluate("() => document.documentElement.className"), pg2.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--cenote').trim()"), '| Fehler:', e2 or 'keine')
    b.close()
