import pathlib
APP = (pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri()
"""Test: private Buchungsdaten pro Flug (nur lokal), Bestand nach Neuladen, nicht in Cloud-Daten, nicht im Zuschauer."""
import json, base64
from playwright.sync_api import sync_playwright
BLOCK = ['router.project-osrm.org', 'commons.wikimedia.org', 'open.er-api.com', 'api.open-meteo.com', 'api.unsplash.com', 'raw.githubusercontent.com', 'cdn.jsdelivr.net', 'api.aviationstack.com', 'api.jsonbin.io', 'api.github.com', 'wikipedia.org']
URL = APP + '#trip=asien-winter'
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    c = b.new_context(viewport={'width': 390, 'height': 844})
    for h in BLOCK: c.route(f'https://{h}/**', lambda r: r.abort()); c.route(f'https://*.{h}/**', lambda r: r.abort())
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(2500)
    pg.evaluate("() => openDay('a01')"); pg.wait_for_timeout(400)
    t = pg.evaluate("() => document.querySelector('#sheet-in').textContent")
    print('Tag 1 zeigt TK1890/TK328:', 'TK1890' in t and 'TK328' in t, '| HU790 weg:', 'HU790' not in t)
    print('Privat-Knöpfe Tag 1:', pg.evaluate("() => document.querySelectorAll('#sheet-in [data-prv]').length"))
    pg.click('#sheet-in [data-prv="TK1890|2026-12-16"]'); pg.wait_for_timeout(300)
    pg.fill('#pv-pnr', 'TESTPNR'); pg.fill('#pv-tix', 'Yuan 111 · Yara 222'); pg.fill('#pv-log', '04.12.2026 – Test Eintrag 1\n05.12.2026 – Test Eintrag 2')
    pg.click('[data-px="save"]'); pg.wait_for_timeout(400)
    t = pg.evaluate("() => document.querySelector('#sheet-in').textContent")
    print('Nach Speichern sichtbar:', 'TESTPNR' in t, '| beide Flüge:', t.count('TESTPNR') == 2, '| Verlauf:', 'Test Eintrag 2' in t)
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("() => openDay('a01')"); pg.wait_for_timeout(400)
    t = pg.evaluate("() => document.querySelector('#sheet-in').textContent")
    print('Nach Neuladen noch da:', 'TESTPNR' in t and 'Yuan 111' in t)
    print('Nicht in S (Cloud-Daten):', pg.evaluate("() => !JSON.stringify(S).includes('TESTPNR')"))
    # Import
    imp = json.dumps({'meridianPriv': 1, 'trip': 'asien-winter', 'data': {'KE197|2026-12-30': {'pnr': 'IMPTEST', 'log': 'a\nb'}}})
    pg.evaluate("() => { const t = document.querySelector('.tab[data-v=\"more\"]'); if (t) t.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { const d = document.getElementById('m-priv'); if (d) d.open = true; }")
    has = pg.evaluate("() => !!document.getElementById('prv-io')")
    print('Mehr → Private Buchungsdaten vorhanden:', has)
    if has:
        pg.evaluate(f"() => {{ document.getElementById('prv-io').value = {json.dumps(imp)}; document.querySelector('[data-prvio=\"imp\"]').click(); }}"); pg.wait_for_timeout(300)
        print('Import ok:', pg.evaluate("() => JSON.stringify(prvAll()).includes('IMPTEST')"))
    print('Fehler:', errs or 'keine')
    # Zuschauer
    v = base64.b64encode(json.dumps({'b': 'x' * 24, 'k': 'k', 'h': 1, 'n': 'Mama', 'l': 'zh'}).encode()).decode()
    pg2 = c.new_page(); e2 = []; pg2.on('pageerror', lambda e: e2.append(str(e)))
    pg2.goto(URL + '&view=' + v); pg2.wait_for_timeout(2500)
    pg2.evaluate("() => { const i = document.querySelector('#ng-name'); if (i) { i.value = 'Mama'; document.querySelector('#ng-go').click(); } }"); pg2.wait_for_timeout(600)
    pg2.evaluate("() => openDay('a01')"); pg2.wait_for_timeout(400)
    t2 = pg2.evaluate("() => document.body.textContent")
    print('Zuschauer sieht nichts Privates:', 'TESTPNR' not in t2 and 'IMPTEST' not in t2 and not pg2.evaluate("() => document.querySelectorAll('[data-prv]').length"))
    print('Zuschauer zh Tag 1:', pg2.evaluate("() => document.querySelector('#sheet-in').textContent.replace(/\\s+/g, ' ').slice(0, 120)"))
    pg2.evaluate("() => openDay('a02')"); pg2.wait_for_timeout(300)
    print('Zuschauer zh Tag 2:', pg2.evaluate("() => document.querySelector('#sheet-in').textContent.replace(/\\s+/g, ' ').slice(0, 120)"))
    print('Fehler Zuschauer:', e2 or 'keine')
    pg.screenshot(path='/tmp/priv_more.png')
    pg.evaluate("() => openDay('a01')"); pg.wait_for_timeout(400)
    pg.evaluate("() => { const e = document.querySelector('#sheet-in [data-prv]'); e && e.scrollIntoView({block:'center'}); }"); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/priv_day.png')
    b.close()
