#!/usr/bin/env python3
"""Interface en ligne de commande. Code de sortie : 0 = rien en production, 2 = secrets potentiels en production.
Usage : cli.py <repo> [--json] [--commits N]"""
import argparse, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit, history, extras


ENVRX = re.compile(r'(^|/)\.env(\.[A-Za-z0-9_-]+)?$')
ENVOK = re.compile(r'\.(example|sample|template|dist|defaults?)$')
def tracked_env(repo):
    """Fichiers .env versionnés (arbre courant) et présents dans l'historique. Ne lit jamais le contenu."""
    import subprocess
    if not os.path.isdir(os.path.join(repo, '.git')): return [], []
    def git(*a):
        try: return subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True, timeout=120).stdout.splitlines()
        except Exception: return []
    ok = lambda p: ENVRX.search(p) and not ENVOK.search(p)
    now = sorted({p for p in git('ls-files') if ok(p)})
    hist = sorted({p for p in git('log', '--all', '--name-only', '--pretty=format:') if p and ok(p)} - set(now))
    return now, hist

def hfp(h): return 'h' + hashlib.sha256(f'{h[0]}|{h[2]}|{h[3]}'.encode()).hexdigest()[:15]

def main():
    ap = argparse.ArgumentParser(description="Audit de dépôt en lecture seule")
    ap.add_argument('repo'); ap.add_argument('--json', action='store_true'); ap.add_argument('--md', action='store_true', help='rapport Markdown'); ap.add_argument('--commits', type=int, default=200)
    ap.add_argument('--ignore', action='append', default=[], help='regex de chemins à ignorer (répétable)')
    ap.add_argument('--sarif', action='store_true', help='sortie SARIF 2.1.0 (secrets dans le code)')
    ap.add_argument('--baseline', metavar='FICHIER', help='ignorer les alertes déjà listées dans ce fichier (créé avec --write-baseline)')
    ap.add_argument('--write-baseline', metavar='FICHIER', help='enregistrer les alertes actuelles (empreintes, jamais les valeurs) et sortir avec le code 0')
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    ignore = [re.compile(p) for p in a.ignore]
    files = [f for f in audit.walk(repo) if not any(r.search(os.path.relpath(f, repo)) for r in ignore)]; cur = []
    for f in files:
        try:
            if os.path.getsize(f) > 1_000_000: continue
            rel = os.path.relpath(f, repo); low = bool(audit.LOWCONF.search(rel))
            for i, line in enumerate(open(f, errors='ignore'), 1):
                if len(line) > 2000: continue
                for label, (rx, conf) in audit.SECRETS.items():
                    m = rx.search(line)
                    if m and not audit.is_fake(m.group(m.lastindex or 0), label):
                        cur.append({'type': label, 'confiance': conf, 'fichier': rel, 'ligne': i, 'faible_confiance': low,
                                    'empreinte': hashlib.sha256(f'{label}|{rel}|{line.strip()}'.encode()).hexdigest()[:16]})
        except OSError: pass
    hist = history.scan(repo, a.commits) if os.path.isdir(os.path.join(repo, '.git')) else []
    if a.write_baseline:
        fp = sorted({c['empreinte'] for c in cur if not c['faible_confiance']} | {hfp(h) for h in hist if not h[5]})
        with open(a.write_baseline, 'w') as fh: json.dump({'version': 1, 'empreintes': fp}, fh, indent=2)
        print(f"Baseline écrite : {len(fp)} alerte(s) dans {a.write_baseline}"); sys.exit(0)
    if a.baseline:
        known = set(json.load(open(a.baseline)).get('empreintes', []))
        cur = [c for c in cur if c['empreinte'] not in known]
        hist = [h for h in hist if hfp(h) not in known]
    env_now, env_hist = tracked_env(repo)
    lic = extras.licence(repo)
    res = {'depot': os.path.basename(repo), 'fichiers': len(files), 'licence': lic[1], 'epinglage': extras.pinning(repo),
           'env_suivis': env_now, 'env_historique': env_hist,
           'secrets_code': [c for c in cur if not c['faible_confiance']],
           'secrets_historique': [{'type': h[0], 'confiance': h[1], 'fichier': h[2], 'commit': h[3], 'date': h[4]} for h in hist if not h[5]],
           'faible_confiance': sum(c['faible_confiance'] for c in cur) + sum(h[5] for h in hist)}
    bad = bool(res['secrets_code'] or res['secrets_historique'] or res['env_suivis'])
    if a.md:
        L = [f"# Audit de {res['depot']}", "", f"- Fichiers analysés : {res['fichiers']}", f"- Licence : {res['licence']}",
             f"- Secrets potentiels dans le code : {len(res['secrets_code'])}", f"- Secrets potentiels dans l'historique : {len(res['secrets_historique'])}", f"- Fichiers .env suivis par git : {len(res['env_suivis'])} (supprimés mais encore dans l'historique : {len(res['env_historique'])})",
             f"- Résultats à faible confiance écartés : {res['faible_confiance']}", ""]
        if res['secrets_code']:
            L += ["| Type | Fichier | Ligne | Confiance |", "|---|---|---|---|"]
            L += [f"| {c['type']} | `{c['fichier']}` | {c['ligne']} | {c['confiance']} |" for c in res['secrets_code']]
        print("\n".join(L))
    elif a.sarif:
        results = [{'ruleId': c['type'], 'level': 'error' if c['confiance'] == 'haute' else 'warning',
                    'message': {'text': f"Secret potentiel : {c['type']} (confiance {c['confiance']})"},
                    'locations': [{'physicalLocation': {'artifactLocation': {'uri': c['fichier']}, 'region': {'startLine': c['ligne']}}}]}
                   for c in res['secrets_code']]
        sarif = {'version': '2.1.0', '$schema': 'https://json.schemastore.org/sarif-2.1.0.json',
                 'runs': [{'tool': {'driver': {'name': 'repo-audit', 'informationUri': 'https://github.com/atlasautomaton/repo-audit'}}, 'results': results}]}
        print(json.dumps(sarif, ensure_ascii=False, indent=2))
    elif a.json: print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"{res['depot']} : {len(res['secrets_code'])} secret(s) potentiel(s) dans le code, {len(res['secrets_historique'])} dans l'historique, licence {res['licence']}")
        for p in res['env_suivis']: print(f"  ! fichier d'environnement suivi par git : {p} (le contenu n'est pas lu ; à retirer et à révoquer s'il contient de vrais identifiants)")
        for p in res['env_historique']: print(f"  ! fichier d'environnement présent dans l'historique : {p} (déjà supprimé, mais récupérable ; révoquer les identifiants)")
    sys.exit(2 if bad else 0)
if __name__ == '__main__':
    main()
