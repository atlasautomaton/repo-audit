#!/usr/bin/env python3
"""Crée ~/audit/testrepo avec des secrets FACTICES (générés au hasard, non valides) pour mesurer les faux négatifs."""
import os, random, string, shutil
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'testrepo')
shutil.rmtree(root, ignore_errors=True)
r = random.Random(42)
rnd = lambda n, a=string.ascii_letters + string.digits: ''.join(r.choice(a) for _ in range(n))
hexs = lambda n: ''.join(r.choice('0123456789abcdef') for _ in range(n))
files = {
    # (chemin, contenu, attendu_en_production)
    'src/aws.py': (f'AWS_KEY = "AKIA{rnd(16, string.ascii_uppercase + string.digits)}"\n', 1),
    'src/gh.js': (f'const t = "ghp_{rnd(36)}";\n', 1),
    'src/slack.py': (f'SLACK = "xoxb-{rnd(12, string.digits)}-{rnd(24)}"\n', 1),
    'src/wallet.js': (f'const private_key = "0x{hexs(64)}";\n', 1),
    'src/db.py': (f'password = "{rnd(14)}"\n', 1),
    'src/key.pem': ('-----BEGIN RSA PRIVATE KEY-----\nMIIFAKE\n-----END RSA PRIVATE KEY-----\n', 1),
    # ne doivent PAS être signalés en production
    'src/ok_env.py': ('password = os.environ["DB_PASSWORD"]\n', 0),
    'src/ok_placeholder.py': ('api_key = "your_api_key_here"\n', 0),
    'src/ok_hash.js': (f'// sha256 du fichier: {hexs(64)}\n', 0),
    'package-lock.json': (f'{{"integrity": "{hexs(64)}"}}\n', 0),
    # tests : doivent aller en « faible confiance »
    'tests/test_a.py': (f'password = "{rnd(14)}"\n', 0),
}
for p, (c, _) in files.items():
    fp = os.path.join(root, p); os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'w').write(c)
open(os.path.join(root, 'README.md'), 'w').write('# testrepo\n')
print('attendus en production :', sum(v for _, v in files.values()))
