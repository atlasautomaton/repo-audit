#!/usr/bin/env python3
"""Scan de l'historique git (lignes ajoutées) à la recherche de secrets. Lecture seule.
Usage : history.py <repo> [max_commits]. Les valeurs ne sont jamais affichées."""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit import SECRETS, LOWCONF, is_fake, BINEXT, SKIP

def scan(repo, max_commits=500):
    cmd = ['git', '-C', repo, 'log', '--all', f'-n{max_commits}', '-p', '--no-color', '--unified=0',
           '--format=@@C %h %ad', '--date=short']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, errors='ignore')
    commit = date = path = None
    seen, hits = set(), []
    for line in p.stdout:
        if line.startswith('@@C '):
            _, commit, date = line.split()[:3]; path = None
        elif line.startswith('+++ b/'):
            path = line[6:].strip()
        elif line.startswith('+') and not line.startswith('+++') and path:
            if path.lower().endswith(BINEXT) or any(s in path.split('/') for s in SKIP) or len(line) > 2000:
                continue
            for label, (rx, conf) in SECRETS.items():
                m = rx.search(line)
                if not m: continue
                val = m.group(m.lastindex or 0)
                if is_fake(val, label): continue
                key = (label, path, val)
                if key in seen: continue
                seen.add(key)
                hits.append((label, conf, path, commit, date, bool(LOWCONF.search(path))))
    p.wait()
    return hits

def report(repo, max_commits=500):
    hits = scan(repo, max_commits)
    prod = [h for h in hits if not h[5]]; weak = [h for h in hits if h[5]]
    out = ["", "## Historique git (lignes ajoutées, jusqu'à %d commits)" % max_commits]
    out += [f"- [{c}] {l} : `{pa}` (commit {co}, {d})" for l, c, pa, co, d, _ in prod[:30]] or ["- Aucun secret détecté dans le code de production"]
    if len(prod) > 30: out.append(f"- … et {len(prod) - 30} autres")
    if weak: out.append(f"- Faible confiance (tests/docs) : {len(weak)} correspondance(s) non détaillées")
    out.append("- Note : un secret retiré du code reste exposé dans l'historique tant qu'il n'a pas été révoqué.")
    return "\n".join(out), len(prod)

if __name__ == '__main__':
    print(report(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 500)[0])
