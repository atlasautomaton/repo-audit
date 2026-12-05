#!/usr/bin/env python3
"""Génère docs/badge/<repo>.json (format shields.io endpoint) à partir des rapports publiés."""
import glob, json, os, re
os.makedirs('docs/badge', exist_ok=True)
for f in glob.glob('docs/audits/rapport-*.md'):
    name = os.path.basename(f)[8:-3]; md = open(f, encoding='utf-8').read()
    m = re.search(r"Secrets potentiels : code de production.*?\n(.*?)\n\n", md, re.S)
    body = m.group(1) if m else ''
    n = len(re.findall(r"^- \[", body, re.M))
    ok = ('Aucun motif' in body or 'No pattern' in body or n == 0) and bool(m)
    json.dump({'schemaVersion': 1, 'label': 'repo-audit',
               'message': 'no secret found' if ok else f'{n} to review',
               'color': 'brightgreen' if ok else 'orange'}, open(f'docs/badge/{name}.json', 'w'))
print('badges:', len(glob.glob('docs/badge/*.json')))
