import pathlib
APP = (pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri()
import json, base64
from playwright.sync_api import sync_playwright
BLOCK = ['router.project-osrm.org', 'commons.wikimedia.org', 'open.er-api.com', 'api.open-meteo.com', 'api.unsplash.com', 'raw.githubusercontent.com', 'cdn.jsdelivr.net', 'api.aviationstack.com', 'api.jsonbin.io', 'api.github.com', 'wikipedia.org']
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    c = b.new_context(viewport={'width': 1280, 'height': 900})
    for h in BLOCK: c.route(f'https://{h}/**', lambda r: r.abort()); c.route(f'https://*.{h}/**', lambda r: r.abort())
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(APP + '#trip=asien-winter'); pg.wait_for_timeout(2500)
    n = pg.evaluate("() => { let k = 0; for (const d of T.days) { openDay(d.id); k++; } return k; }")
    print('Alle Tage geöffnet:', n)
    for id in ['a21', 'a22', 'a23', 'a24', 'a25', 'a26', 'a27']:
        pg.evaluate(f"() => openDay('{id}')"); pg.wait_for_timeout(250)
        r = pg.evaluate("() => { const s = document.querySelector('#sheet-in'); const t = s.textContent; return [(s.querySelector('h2')||{}).textContent, (t.match(/Alternative: Moalboal[^.]{0,30}/)||[''])[0], (t.match(/Tagesroute[^\\d]{0,30}\\d+ von \\d+/)||[''])[0]]; }")
        print(id, '|', r[0], '|', r[1] or '-', '|', r[2])
    for id in ['a21', 'a24', 'a26']:
        r = pg.evaluate(f"() => {{ HUB_DAY = '{id}'; const w = document.createElement('div'); w.innerHTML = hubDay(); const h = w.querySelector('.staytip'); return h ? h.textContent.replace(/\\s+/g, ' ').slice(0, 140) : '(kein Hotel-Tipp)'; }}")
        print('Hotel-Tipp', id, '→', r)
    print('Buchungen PH:', pg.evaluate("() => T.bookings.filter(b => ['b17','b18','b29'].includes(b.id)).map(b => b.what).join(' | ')"))
    print('Fehler Hauptansicht:', errs or 'keine')
    v = base64.b64encode(json.dumps({'b': 'x' * 24, 'k': 'k', 'h': 1, 'n': 'Mama', 'l': 'zh'}).encode()).decode()
    pg2 = c.new_page(); errs2 = []; pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.goto(APP + '#trip=asien-winter&view=' + v); pg2.wait_for_timeout(2500)
    pg2.evaluate("() => { const i = document.querySelector('#ng-name'); if (i) { i.value = 'Mama'; document.querySelector('#ng-go').click(); } }"); pg2.wait_for_timeout(600)
    for id in ['a23', 'a25']:
        pg2.evaluate(f"() => openDay('{id}')"); pg2.wait_for_timeout(300)
        print('zh', id, '→', pg2.evaluate("() => document.querySelector('#sheet-in').textContent.replace(/\\s+/g, ' ').slice(0, 90)"))
    print('Fehler Zuschauer:', errs2 or 'keine')
    b.close()
