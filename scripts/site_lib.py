"""Gabarit commun et convertisseur Markdown minimal pour le site repo-audit (sans dépendance)."""
import html
import re

GH = "https://github.com/atlasautomaton/repo-audit"
ISSUE = GH + "/issues/1"

# Traduction des intitulés fixes des rapports (le contenu des constats reste tel quel).
TR = {
    "Fichiers analysés :": "Files analysed:", "Licence détectée :": "Licence detected:", "Licence :": "Licence:",
    "Secrets potentiels dans le code :": "Possible secrets in code:", "Secrets potentiels dans l'historique :": "Possible secrets in history:",
    "Résultats à faible confiance écartés :": "Low-confidence results discarded:", "Historique git (lignes ajoutées, jusqu'à 200 commits)": "Git history (added lines, up to 200 commits)", "Historique git": "Git history",
    "Pas de dépôt git": "No git repository", "Aucun secret détecté dans l'historique": "No secret detected in history",
    "Hygiène": "Hygiene", "Dépendances": "Dependencies",
    "Secrets potentiels : code de production (à vérifier en priorité)": "Possible secrets: production code (check first)",
    "Faible confiance : tests, fixtures, docs": "Low confidence: tests, fixtures, docs",
    "Licence et épinglage": "Licence and pinning",
    "Historique git (lignes ajoutées, jusqu'à 200 commits)": "Git history (added lines, up to 200 commits)",
    "Aucun motif détecté": "No pattern detected", "Rien à signaler": "Nothing to report",
    "Aucun secret détecté dans le code de production": "No secret detected in production code",
    "Fichiers analysés": "Files analysed", "Licence détectée": "Licence detected",
    "Affectation de secret": "Secret assignment", "Clé hex 64 (possible clé privée)": "64-char hex key (possible private key)",
    "Clé AWS": "AWS key", "Clé privée PEM": "PEM private key", "Token GitHub": "GitHub token", "Token Slack": "Slack token",
    "[moyenne]": "[medium]", "[haute]": "[high]", "[basse]": "[low]",
    "Pas de lockfile : `npm audit` impossible, versions non reproductibles": "No lockfile: `npm audit` not possible, versions not reproducible",
    "Aucun manifeste détecté": "No manifest detected",
    "Faible confiance (tests/docs) :": "Low confidence (tests/docs):", "correspondance(s) non détaillées": "match(es), not detailed",
    "correspondance(s) dans des fichiers de test ou d'exemple, probablement des valeurs factices (non détaillées).": "match(es) in test or example files, probably dummy values (not detailed).",
    "Note : un secret retiré du code reste exposé dans l'historique tant qu'il n'a pas été révoqué.": "Note: a secret removed from the code stays exposed in git history until it is revoked.",
    "Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. Un détecteur à motifs peut se tromper : vérifier chaque point manuellement.": "Automated read-only report. Secret values are never shown. A pattern matcher can be wrong: verify every item manually.",
    "Aucune dépendance manifestement non figée (contrôle partiel : package.json et requirements.txt)":
        "No obviously unpinned dependency (partial check: package.json and requirements.txt)",
}


def sanitize(md):
    """Rapports publics sur des dépôts tiers : ni fichier ni ligne, seulement le type de constat (signalement privé aux mainteneurs)."""
    out = []
    for l in md.splitlines():
        m = re.match(r"(- \[(?:moyenne|haute|basse)\] [^:`]+?)\s*: `[^`]+`.*", l)
        if m:
            l = m.group(1) + " (location withheld: reported privately to maintainers)"
        out.append(l)
    return "\n".join(out)


def tr(s):
    for k, v in TR.items():
        s = s.replace(k, v)
    return re.sub(r"^(#* ?)Audit de ", r"\1Audit of ", s)


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w])_([^_]+)_(?![\w])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = s.replace("✅", '<span class="badge ok">OK</span>')
    s = s.replace("⚠️", '<span class="badge warn">check</span>')
    s = s.replace("❌", '<span class="badge bad">issue</span>')
    return s


def md_to_html(md):
    md = sanitize(re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S))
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
    c = re.search(r"Secrets potentiels dans le code : (\d+)", md)
    if c:
        n = int(c.group(1))
        return ("No secret found", "ok") if n == 0 else ("%d to review" % n, "warn")
    m = re.search(r"## Secrets potentiels : code de production.*?\n(.*?)(?=\n## )", md, flags=re.S)
    if not m:
        return "n/a", "warn"
    items = [l for l in m.group(1).splitlines() if l.startswith("- ") and "Aucun motif" not in l and "No pattern" not in l]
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
