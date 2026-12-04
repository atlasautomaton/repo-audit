#!/usr/bin/env python3
"""Extrait les compteurs d'un rapport repo-audit (Markdown) en JSON.
Usage : python3 summarize_report.py rapport.md
"""
import json, re, sys

PATTERNS = {
    "fichiers_analyses": r"Fichiers analysés\s*:\s*(\d+)",
    "secrets_code": r"Secrets potentiels dans le code\s*:\s*(\d+)",
    "secrets_historique": r"Secrets potentiels dans l'historique\s*:\s*(\d+)",
    "faible_confiance_ecartes": r"Résultats à faible confiance écartés\s*:\s*(\d+)",
}

def summarize(text):
    out = {}
    for key, pat in PATTERNS.items():
        m = re.search(pat, text)
        out[key] = int(m.group(1)) if m else None
    lic = re.search(r"Licence\s*:\s*(.+)", text)
    out["licence"] = lic.group(1).strip() if lic else None
    return out

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: summarize_report.py rapport.md")
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(summarize(f.read()), ensure_ascii=False, indent=2))
