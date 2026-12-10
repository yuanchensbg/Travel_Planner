"""Prüft vor jedem Commit: JS-Syntax von index.html, doppelte Funktionsnamen, KEINE privaten Codes im Repo.
Aufruf:  python3 tools/check.py   (Exit-Code 1 = nicht committen)"""
import re, subprocess, sys, pathlib, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
s = open(ROOT / 'index.html', encoding='utf-8').read()
js = '\n'.join(re.findall(r'<script(?![^>]*src)[^>]*>(.*?)</script>', s, re.S))
tmp = pathlib.Path(tempfile.gettempdir()) / '_meridian_app.js'; tmp.write_text(js, encoding='utf-8')
r = subprocess.run(['node', '--check', str(tmp)], capture_output=True, text=True)
print('Syntax ok' if r.returncode == 0 else 'SYNTAXFEHLER\n' + r.stderr[:800])
names = re.findall(r'\bfunction ([A-Za-z_$][\w$]*)\s*\(', js)
dup = sorted({n for n in names if names.count(n) > 1})
print('Doppelte Funktionsnamen:', ', '.join(dup) if dup else 'keine')
pc = ROOT / '.private' / 'codes.txt'
codes = [l.strip() for l in pc.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')] if pc.exists() else []
if not codes: print('WARNUNG: .private/codes.txt fehlt – Code-Prüfung nicht möglich')
bad = []
for f in ROOT.rglob('*'):
    if f.is_file() and '.private' not in f.parts and '.git' not in f.parts and f.suffix in ('.html', '.json', '.js', '.py', '.md', '.txt', '.ics', '.webmanifest', '.toml'):
        t = f.read_text(encoding='utf-8', errors='ignore')
        bad += [f'{f.relative_to(ROOT)}: {c}' for c in codes if c in t]
print('Verbotene Codes:', '; '.join(bad) if bad else 'keine')
sys.exit(1 if (r.returncode or bad or dup) else 0)
