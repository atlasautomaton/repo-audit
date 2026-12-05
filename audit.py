#!/usr/bin/env python3
"""Audit en lecture seule d'un dépôt local. Usage : audit.py <chemin> > rapport.md
v2 : les correspondances dans les fichiers de tests/fixtures/docs sont classées à part
(« faible confiance »), les valeurs factices (placeholders, 0x000…, répétitions) sont ignorées,
et les valeurs de secrets ne sont jamais affichées."""
import os, re, sys, json, subprocess

SKIP = {'.git', 'node_modules', 'venv', '.venv', 'dist', 'build', '__pycache__', 'vendor', 'coverage'}
LOCKS = {'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml', 'poetry.lock', 'Cargo.lock', 'go.sum', 'Gemfile.lock'}
BINEXT = ('.lock', '.sum', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.gz', '.woff', '.woff2', '.ttf', '.mp4', '.wasm', '.min.js', '.map')
LOWCONF = re.compile(r'(^|/)(tests?|__tests__|spec|specs|fixtures?|mocks?|examples?|docs?|docs_src|documentation|samples?|bench(marks?)?|tutorials?|demos?)(/|$)|\.(md|rst|mdx|adoc)$|\.(test|spec)\.[a-z]+$|(^|/)(mock|fixture)s?[^/]*$', re.I)
SECRETS = {
    'Clé AWS': (re.compile(r'\bAKIA[0-9A-Z]{16}\b'), 'haute'),
    'Clé privée PEM': (re.compile(r'-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'), 'haute'),
    'Token GitHub': (re.compile(r'\bgh[pousr]_[A-Za-z0-9]{36}\b'), 'haute'),
    'Token Slack': (re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}\b'), 'haute'),
    'Clé Stripe live': (re.compile(r'\b[sr]k_live_[0-9A-Za-z]{24,}\b'), 'haute'),
    'Clé API Google': (re.compile(r'\bAIza[0-9A-Za-z_-]{35}\b'), 'haute'),
    'Token npm': (re.compile(r'\bnpm_[A-Za-z0-9]{36}\b'), 'haute'),
    'Clé OpenAI/Anthropic': (re.compile(r'\bsk-(?:ant-|proj-)[A-Za-z0-9_-]{32,}\b'), 'haute'),
    'Clé SendGrid': (re.compile(r'\bSG\.[A-Za-z0-9_-]{22}\.[A-Za-z0-9_-]{43}\b'), 'haute'),
    'Clé hex 64 (possible clé privée)': (re.compile(r'(?i)(?:private[_-]?key|priv[_-]?key|secret)\w*["\']?\s*[:=]\s*["\']?(?:0x)?([a-f0-9]{64})\b'), 'moyenne'),
    'Affectation de secret': (re.compile(r'(?i)\b(api[_-]?key|secret|password|passwd|token)\b["\']?\s*[:=]\s*["\']([^"\'\s]{8,})["\']'), 'moyenne'),
}
PLACEHOLDER = re.compile(r'(?i)(example|changeme|change_me|your[_-]|<.*>|xxx+|\*{3,}|placeholder|dummy|test|fake|sample|process\.env|os\.environ|\$\{|\{\{)')

def looks_like_word(value):
    # mot courant ou identifiant (ex. 'passphrase', 'my_secret_name') : pas de chiffre, pas de mélange maj/min dense
    return bool(re.fullmatch(r'[A-Za-z_.-]+', value)) and not (re.search(r'[a-z]', value) and re.search(r'[A-Z]', value) and len(value) >= 20)

import math
def entropy(v):
    return -sum(v.count(c)/len(v)*math.log2(v.count(c)/len(v)) for c in set(v)) if v else 0

def is_fake(value, label=''):
    if label == 'Affectation de secret':
        if looks_like_word(value) and len(value) < 40: return True
        if len(value) < 16 or re.search(r'[|:\s{}()<>,;]', value) or entropy(value) < 3.0: return True
    v = value.lower().replace('0x', '')
    if PLACEHOLDER.search(value): return True
    if len(set(v)) <= 3: return True          # 0000…, abab…, 1111…
    return False

def walk(root):
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if f in LOCKS or f.lower().endswith(BINEXT): continue
            yield os.path.join(d, f)

def main(root):
    root = os.path.abspath(root)
    files = list(walk(root))
    rel = lambda p: os.path.relpath(p, root)
    names = {os.path.basename(f).lower() for f in files}
    out = [f"# Audit de `{os.path.basename(root)}`", "", f"Fichiers analysés : {len(files)}", "", "## Hygiène"]
    chk = {
        'README': any(n.startswith('readme') for n in names),
        'LICENSE': any(n.startswith(('license', 'licence', 'copying')) for n in names),
        'Tests': any(LOWCONF.search(rel(f)) and 'test' in rel(f).lower() for f in files),
        'CI': any(rel(f).startswith(('.github/workflows', '.gitlab-ci', '.circleci')) for f in files),
        '.gitignore': '.gitignore' in names,
    }
    out += [f"- {'✅' if v else '❌'} {k}" for k, v in chk.items()]

    out += ["", "## Dépendances"]
    mans = [rel(f) for f in files if os.path.basename(f) in
            ('package.json', 'requirements.txt', 'pyproject.toml', 'Pipfile', 'go.mod', 'Cargo.toml', 'Gemfile', 'pom.xml')]
    out += [f"- `{m}`" for m in mans] or ["- Aucun manifeste détecté"]
    if os.path.exists(os.path.join(root, 'package-lock.json')):
        try:
            r = subprocess.run(['npm', 'audit', '--json'], cwd=root, capture_output=True, text=True, timeout=120)
            v = json.loads(r.stdout).get('metadata', {}).get('vulnerabilities', {})
            out.append("- npm audit : " + (", ".join(f"{k}={n}" for k, n in v.items()) or "aucun résultat"))
        except Exception as e:
            out.append(f"- npm audit impossible ({type(e).__name__})")
    elif any(m.endswith('package.json') for m in mans):
        out.append("- Pas de lockfile : `npm audit` impossible, versions non reproductibles")

    strong, weak = [], []
    for f in files:
        try:
            if os.path.getsize(f) > 1_000_000: continue
            low = bool(LOWCONF.search(rel(f)))
            with open(f, errors='ignore') as fh:
                for i, line in enumerate(fh, 1):
                    if len(line) > 2000: continue
                    _st = line.lstrip()
                    _doc = _st.startswith(('>>>', '...', '#', '//', '*', '"""', "'''"))
                    for label, (rx, conf) in SECRETS.items():
                        m = rx.search(line)
                        if not m: continue
                        if _doc and label == 'Affectation de secret': continue
                        val = m.group(m.lastindex or 0)
                        if is_fake(val, label): continue
                        (weak if low else strong).append((label, conf, f"{rel(f)}:{i}"))
        except OSError:
            pass
    out += ["", "## Secrets potentiels : code de production (à vérifier en priorité)"]
    out += [f"- [{c}] {l} : `{loc}`" for l, c, loc in strong[:40]] or ["- Aucun motif détecté"]
    if len(strong) > 40: out.append(f"- … et {len(strong) - 40} autres")
    out += ["", "## Faible confiance : tests, fixtures, docs"]
    if weak:
        out.append(f"- {len(weak)} correspondance(s) dans des fichiers de test ou d'exemple, probablement des valeurs factices (non détaillées).")
    else:
        out.append("- Rien à signaler")
    out += ["", "_Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. "
            "Un détecteur à motifs peut se tromper : vérifier chaque point manuellement._"]
    print("\n".join(out))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print("usage: audit.py [dépôt]\n\nAudit de dépôt en lecture seule. Sans argument, audite le dossier courant.\nPour les options (--json, --md, --sarif, --ignore), utiliser cli.py.")
        sys.exit(0)
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
