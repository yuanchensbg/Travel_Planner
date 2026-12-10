"""Baut die Meridian-App: src/app_shell.html + src/app_data_full.json → index.html (+ Kalender-Dateien).
Aufruf aus dem Repo-Ordner:  python3 tools/build.py"""
import json, datetime as dt, os, shutil, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
# statische Dateien nur kopieren, wenn sie im Repo-Stamm fehlen (sw.js etc. sind dort die gültige Version)
for f in ('sw.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png'):
    if not (ROOT / f).exists(): shutil.copy(SRC / 'static' / f, ROOT / f)
data = json.load(open(SRC / 'app_data_full.json', encoding='utf-8'))
ver = (dt.datetime.utcnow() + dt.timedelta(hours=1)).strftime('%Y.%m.%d-%H%M')
html = open(SRC / 'app_shell.html', encoding='utf-8').read().replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')), 1).replace('__VERSION__', ver, 1)
open(ROOT / 'index.html', 'w', encoding='utf-8').write(html)
print(f'gebaut {len(html)//1024} KB, Version {ver}')

# ---------- Abo-Kalender Ostasien (ohne Buchungscodes) ----------
CODES = []
pc = ROOT / '.private' / 'codes.txt'
if pc.exists(): CODES = [l.strip() for l in pc.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')]
A = next((t for t in data['trips'] if t['id'] == 'asien-winter'), None)
def mask(t):
    t = str(t or '')
    for c in CODES: t = t.replace(c, '(Code privat)')
    return t
def esc(t): return mask(t).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
def fold(line):
    out, cur = [], b''
    for ch in line:
        e = ch.encode('utf-8')
        if len(cur) + len(e) > (75 if not out else 74): out.append(cur.decode('utf-8')); cur = b''
        cur += e
    out.append(cur.decode('utf-8')); return '\r\n '.join(out)
def cal(name, color, ev):
    L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Meridian//Ostasien//DE', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', f'X-WR-CALNAME:{name}', f'X-APPLE-CALENDAR-COLOR:{color}', 'REFRESH-INTERVAL;VALUE=DURATION:PT6H', 'X-PUBLISHED-TTL:PT6H'] + ev + ['END:VCALENDAR']
    return '\r\n'.join(fold(x) for x in L) + '\r\n'
if A:
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'); ev = []
    for r in A.get('reminders', []):
        ev += ['BEGIN:VEVENT', f"UID:{r['id']}@meridian-asien", f'DTSTAMP:{stamp}', f"DTSTART:{r['utc']}", 'DURATION:PT15M', f"SUMMARY:⏰ {esc(r['title'])}",
               *([f"URL:{r['url']}"] if r.get('url') else []), f"DESCRIPTION:{esc(chr(10).join(filter(None, [r.get('text'), r.get('url')])))}",
               'BEGIN:VALARM', 'TRIGGER:PT0M', 'ACTION:DISPLAY', f"DESCRIPTION:{esc(r['title'])}", 'END:VALARM', 'END:VEVENT']
    open(ROOT / 'meridian_asien_erinnerungen.ics', 'w', encoding='utf-8', newline='').write(cal('Meridian · Ostasien – Erinnerungen', '#B83A2E', ev))
    ev = []
    for d in A['days']:
        dd, mm, yy = d['date'].split('.'); day = dt.date(int(yy), int(mm), int(dd)).strftime('%Y%m%d')
        ev += ['BEGIN:VEVENT', f"UID:{d['id']}-tag@meridian-asien", f'DTSTAMP:{stamp}', f'DTSTART;VALUE=DATE:{day}', f"SUMMARY:Tag {d['t']}: {esc(d['title'])}", f"DESCRIPTION:{esc(d.get('intro', ''))}", 'TRANSP:TRANSPARENT', 'END:VEVENT']
    open(ROOT / 'meridian_asien_programm.ics', 'w', encoding='utf-8', newline='').write(cal('Meridian · Ostasien – Programm', '#22314F', ev))
    print('Kalender gebaut')
