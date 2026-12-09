import ast
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

root = Path(__file__).resolve().parents[1]
failures = []

def check(name, cond, detail=''):
    if not cond:
        failures.append((name, detail))
    print(('ok' if cond else 'FAIL'), name, detail)

required = [
    'README.md', 'index.html', 'RESEARCH_DOSSIER.md', 'LICENSE.md', 'CITATION.cff',
    '.zenodo.json', 'requirements.txt', 'paper/RESEARCH_NOTE.md', 'paper/rotation-geometry-note.pdf',
    'paper/SUBMISSION_PACKAGE.md', 'paper/eprint-abstract.txt', 'paper/pandoc-style.tex',
    'artifacts/ARTIFACT_INDEX.md', 'artifacts/SHA256SUMS.txt',
    'figures/rotation-explainer.html', 'figures/hero-rotation.svg',
    'figures/exact-toy-results.svg', 'figures/attack-scale-comparison.svg',
    'figures/autocorrelation-mechanism.svg', 'figures/research-scorecard.svg',
    'figures/animated-rotation.svg'
]
for rel in required:
    check(f'required-{rel}', (root / rel).is_file())

for path in sorted((root / 'data').glob('*.json')):
    try:
        json.load(open(path))
        ok = True
    except Exception as exc:
        ok = False
        detail = str(exc)
    check(f'json-{path.name}', ok, detail if not ok else '')

for path in sorted((root / 'figures').glob('*.svg')):
    try:
        ET.parse(path)
        ok = True
    except Exception as exc:
        ok = False
        detail = str(exc)
    check(f'svg-{path.name}', ok, detail if not ok else '')

class Parser(HTMLParser):
    pass

for rel in ['index.html', 'figures/rotation-explainer.html']:
    try:
        parser = Parser()
        parser.feed((root / rel).read_text())
        ok = True
    except Exception as exc:
        ok = False
        detail = str(exc)
    check(f'html-{rel}', ok, detail if not ok else '')

for path in sorted((root / 'code').glob('*.py')) + [root / 'figures/generate_figures.py']:
    try:
        ast.parse(path.read_text())
        ok = True
    except Exception as exc:
        ok = False
        detail = str(exc)
    check(f'python-syntax-{path.name}', ok, detail if not ok else '')

pdf = root / 'paper/rotation-geometry-note.pdf'
check('pdf-header', pdf.read_bytes().startswith(b'%PDF-'))
check('pdf-nontrivial-size', pdf.stat().st_size > 20000, str(pdf.stat().st_size))

for md in ['README.md', 'RESEARCH_DOSSIER.md', 'paper/RESEARCH_NOTE.md', 'artifacts/ARTIFACT_INDEX.md']:
    text = (root / md).read_text()
    missing = []
    for target in re.findall(r'\[[^]]+\]\(([^)]+)\)', text):
        if '://' in target or target.startswith('#') or target.startswith('mailto:'):
            continue
        target = target.split('#', 1)[0]
        if target and not (root / target).exists():
            missing.append(target)
    check(f'markdown-links-{md}', not missing, ','.join(missing))

for html in ['index.html']:
    text = (root / html).read_text()
    missing = []
    for target in re.findall(r'(?:href|src)="([^"]+)"', text):
        if '://' in target or target.startswith('#'):
            continue
        target = target.split('#', 1)[0]
        if target and not (root / target).exists():
            missing.append(target)
    check(f'html-links-{html}', not missing, ','.join(missing))

hash_lines = (root / 'artifacts/SHA256SUMS.txt').read_text().splitlines()
hash_bad = []
for line in hash_lines:
    digest, rel = line.split('  ', 1)
    path = root / rel
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        hash_bad.append(rel)
check('sha256-manifest', not hash_bad, ','.join(hash_bad[:5]))
check('sha256-entry-count', len(hash_lines) >= 50, str(len(hash_lines)))

text = (root / 'README.md').read_text().lower()
check('responsible-not-a-break-disclaimer', 'not a break of ml-kem' in text)
check('negative-result-present', 'already close to optimal' in text)

if failures:
    print('FAILURES', failures)
    raise SystemExit(1)
print('release verification passed')
