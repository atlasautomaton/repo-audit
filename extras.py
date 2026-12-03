#!/usr/bin/env python3
"""Contrôles complémentaires, lecture seule : licence identifiée et épinglage des dépendances."""
import os, re, json

LICENSES = [
    ('MIT', r'permission is hereby granted, free of charge'),
    ('Apache-2.0', r'apache license.{0,40}version 2\.0'),
    ('GPL-3.0', r'gnu general public license.{0,40}version 3'),
    ('GPL-2.0', r'gnu general public license.{0,40}version 2'),
    ('LGPL', r'gnu (lesser|library) general public license'),
    ('AGPL-3.0', r'gnu affero general public license'),
    ('BSD', r'redistribution and use in source and binary forms'),
    ('ISC', r'permission to use, copy, modify, and/or distribute this software'),
    ('MPL-2.0', r'mozilla public license.{0,20}2\.0'),
    ('Unlicense', r'this is free and unencumbered software'),
]
COPYLEFT = {'GPL-3.0', 'GPL-2.0', 'AGPL-3.0', 'LGPL', 'MPL-2.0'}

def licence(root):
    for n in sorted(os.listdir(root)):
        if n.lower().startswith(('license', 'licence', 'copying')):
            p = os.path.join(root, n)
            if os.path.isfile(p):
                txt = re.sub(r'\s+', ' ', open(p, errors='ignore').read(20000).lower())
                for name, rx in LICENSES:
                    if re.search(rx, txt):
                        return n, name
                return n, None
    return None, None

def pinning(root):
    """Retourne une liste de (fichier, message)."""
    res = []
    pj = os.path.join(root, 'package.json')
    if os.path.isfile(pj):
        try:
            d = json.load(open(pj))
            loose = [k for sec in ('dependencies', 'devDependencies') for k, v in (d.get(sec) or {}).items()
                     if v.strip() in ('*', 'latest', '') or v.startswith(('git', 'http'))]
            if loose: res.append(('package.json', f"{len(loose)} dépendance(s) non figée(s) (`*`, `latest`, git/http) : {', '.join(loose[:5])}"))
        except Exception:
            res.append(('package.json', 'JSON illisible'))
    rq = os.path.join(root, 'requirements.txt')
    if os.path.isfile(rq):
        lines = [l.strip() for l in open(rq, errors='ignore') if l.strip() and not l.startswith(('#', '-'))]
        unpinned = [re.split(r'[<>=!~\[; ]', l)[0] for l in lines if '==' not in l and not l.startswith(('git+', 'http'))]
        if unpinned: res.append(('requirements.txt', f"{len(unpinned)}/{len(lines)} dépendance(s) sans version exacte (`==`)"))
    return res

def section(root):
    out = ["", "## Licence et épinglage"]
    f, name = licence(root)
    if not f: out.append("- ❌ Aucun fichier de licence : sans licence, la réutilisation n'est légalement pas autorisée")
    elif not name: out.append(f"- ⚠️ `{f}` présent mais licence non reconnue automatiquement : à lire")
    else:
        out.append(f"- ✅ Licence détectée : **{name}** (`{f}`)")
        if name in COPYLEFT: out.append("- ℹ️ Licence à copyleft : obligations de partage du code dérivé")
    pins = pinning(root)
    out += [f"- ⚠️ `{p}` : {m}" for p, m in pins] or ["- ✅ Aucune dépendance manifestement non figée (contrôle partiel : package.json et requirements.txt)"]
    return "\n".join(out)

if __name__ == '__main__':
    import sys; print(section(sys.argv[1]))
