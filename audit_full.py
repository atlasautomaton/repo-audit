#!/usr/bin/env python3
"""Audit complet en lecture seule : hygiène + dépendances + secrets + historique git.
Usage : audit_full.py <repo> [max_commits] > rapport.md"""
import io, os, sys, contextlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit, history, extras

def run(repo, max_commits=500):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        audit.main(repo)
    base = buf.getvalue().rstrip().split("\n_Rapport automatique")[0]
    t = time.time()
    hist, n_hist = history.report(repo, max_commits) if os.path.isdir(os.path.join(repo, '.git')) else ("\n## Historique git\n- Pas de dépôt git", 0)
    foot = "\n\n_Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. Un détecteur à motifs peut se tromper : vérifier chaque point manuellement._\n"
    return base + "\n" + extras.section(repo) + "\n" + hist + foot, n_hist, time.time() - t

if __name__ == '__main__':
    txt, n, dt = run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 500)
    print(txt)
