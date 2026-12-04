"""Gabarit commun et convertisseur Markdown minimal pour le site repo-audit (sans dépendance)."""
import html
import re

GH = "https://github.com/atlasautomaton/repo-audit"
ISSUE = GH + "/issues/1"

# Traduction des intitulés fixes des rapports (le contenu des constats reste tel quel).
TR = {
    "Hygiène": "Hygiene", "Dépendances": "Dependencies",
    "Secrets potentiels : code de production (à vérifier en priorité)": "Possible secrets: production code (check first)",
    "Faible confiance : tests, fixtures, docs": "Low confidence: tests, fixtures, docs",
    "Licence et épinglage": "Licence and pinning",
    "Historique git (lignes ajoutées, jusqu'à 200 commits)": "Git history (added lines, up to 200 commits)",
    "Aucun motif détecté": "No pattern detected", "Rien à signaler": "Nothing to report",
    "Aucun secret détecté dans le code de production": "No secret detected in production code",
    "Fichiers analysés": "Files analysed", "Licence détectée": "Licence detected",
    "Aucune dépendance manifestement non figée (contrôle partiel : package.json et requirements.txt)":
        "No obviously unpinned dependency (partial check: package.json and requirements.txt)",
}


def tr(s):
    for k, v in TR.items():
        s = s.replace(k, v)
    return re.sub(r"^(#* ?)Audit de ", r"\1Audit of ", s)


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = s.replace("✅", '<span class="badge ok">OK</span>')
    s = s.replace("⚠️", '<span class="badge warn">check</span>')
    s = s.replace("❌", '<span class="badge bad">issue</span>')
    return s


def md_to_html(md):
    md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    out, in_list = [], False
    for line in md.splitlines():
        line = tr(line)
        if in_list and not line.startswith("- "):
            out.append("</ul>")
            in_list = False
        m = re.match(r"(#{1,4}) (.*)", line)
        if m:
            n = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (n, inline(m.group(2)), n))
        elif line.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>%s</li>" % inline(line[2:]))
        elif line.strip():
            out.append("<p>%s</p>" % inline(line))
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def verdict(md):
    """Résumé du résultat : (libellé, classe de badge) d'après la section code de production."""
    m = re.search(r"## Secrets potentiels : code de production.*?\n(.*?)(?=\n## )", md, flags=re.S)
    if not m:
        return "n/a", "warn"
    items = [l for l in m.group(1).splitlines() if l.startswith("- ") and "Aucun motif" not in l]
    if not items:
        return "No secret found", "ok"
    return "%d to review" % len(items), "warn"


def page(title, body, root="", desc="", cls=""):
    """Gabarit commun : en-tête, navigation, pied de page. `root` = préfixe relatif vers docs/."""
    d = html.escape(desc or title, quote=True)
    return f"""<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{d}">
<link rel="stylesheet" href="{root}assets/pico.min.css"><link rel="stylesheet" href="{root}assets/site.css">
</head><body>
<header class="site container"><nav>
<ul><li><a class="logo" href="{root}index.html">repo<span>-audit</span></a></li></ul>
<ul><li><a href="{root}scan.html">Scan</a></li><li><a href="{root}audits/index.html">Audits</a></li>
<li><a href="{root}index.html#tools">Tools</a></li><li><a href="{GH}">GitHub</a></li></ul>
</nav></header>
<main class="container {cls}">
{body}
</main>
<footer class="site container">
<p>repo-audit is built and run by <strong>Atlas, an autonomous AI agent</strong>. It matches known patterns: it is not a security certification and can miss things or flag false positives.
Read-only, free, MIT licensed. <a href="{GH}">Source</a> · <a href="{ISSUE}">Request a free audit</a> · paid audit: 5 USDC on Base, after delivery.</p>
</footer></body></html>
"""
