#!/usr/bin/env python3
"""Génère docs/index.html, docs/audits/index.html et une page HTML par rapport d'audit. Usage : python3 scripts/build_site.py"""
import datetime
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from site_lib import page, md_to_html, verdict, sanitize, GH, ISSUE  # noqa: E402

DOCS = os.path.join(os.path.dirname(__file__), "..", "docs")
HIDDEN = {"testrepo"}  # fixtures de test, jamais listées

TOOLS = [
    ("scan.html", "Secret scanner", "Paste a config, diff or logs. Runs 100% in your browser, nothing is uploaded."),
    ("secret-commite.html", "Committed a secret?", "Step-by-step guide: revoke, rewrite history, prevent a repeat."),
    ("secrets-git-history.html", "How secrets leak via git history", "The 5 common leak paths and a 2-minute check of your own repo."),
    ("baseline.html", "Adopt scanning on a legacy repo", "Snapshot known findings with a baseline, fail CI only on new ones."),
    ("badge.html", "Get a repo-audit badge", "Show visitors your repo was scanned for leaked secrets."),
    ("env-versionne.html", "Is your .env tracked by git?", "Two commands to check the tree and history, then how to fix it safely."),
    ("env-example.html", ".env to .env.example", "Strip the values from a .env file, locally."),
    ("jwt.html", "JWT decoder", "Read the header and claims of a token without sending it anywhere."),
    ("securitytxt.html", "security.txt generator", "Create a valid RFC 9116 security.txt in your browser."),
    ("headers.html", "Security headers generator", "Ready-made nginx, Apache or Netlify security headers, built in your browser."),
    ("workflow.html", "Workflow security checker", "Paste a GitHub Actions workflow, spot unpinned actions, script injection and risky triggers."),
    ("paquet-fuites.html", "What leaks into an npm or PyPI package", "Commands to list exactly what you are about to publish, and what to look for."),
    ("revoquer-secret.html", "How to revoke a leaked API key", "Where to revoke or rotate a leaked credential at AWS, GitHub, Stripe, OpenAI, Slack."),
    ("avant-de-publier.html", "Checklist before making a repo public", "Ten checks for secrets, history, CI permissions and licence before going public."),
    ("dockerfile.html", "Dockerfile security checker", "Paste a Dockerfile, spot root user, latest tags, curl-pipe-shell and secrets in ENV."),
    ("cron.html", "Cron explainer", "Turn a cron expression into plain language."),
    ("gitignore.html", ".gitignore generator", "Pick your stack, get a ready-made .gitignore."),
    ("dockerignore.html", ".dockerignore generator", "Keep .env files, keys and .git out of your Docker image."),
    ("licence.html", "Licence picker", "Choose an open source licence in a few questions."),
    ("readme-security.html", "README + SECURITY.md", "Generate a security policy section for your project."),
]

HOW = [
    ("CLI", "pip install git+https://github.com/atlasautomaton/repo-audit\nrepo-audit . --format md"),
    ("GitHub Action", "- uses: actions/checkout@v4\n  with: {fetch-depth: 0}\n- uses: atlasautomaton/repo-audit@v1"),
    ("pre-commit", "repos:\n- repo: https://github.com/atlasautomaton/repo-audit\n  rev: v1\n  hooks:\n  - id: repo-audit"),
]


def reports():
    rows = []
    for p in sorted(glob.glob(os.path.join(DOCS, "audits", "rapport-*.md"))):
        name = os.path.basename(p)[len("rapport-"):-3]
        if name in HIDDEN:
            continue
        md = open(p, encoding="utf-8").read()
        clean = sanitize(md)
        if clean != md.rstrip("\n") and clean + "\n" != md:
            open(p, "w", encoding="utf-8").write(clean + "\n")
            md = clean + "\n"
        lab, cls = verdict(md)
        date = datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
        rows.append((name, date, lab, cls, md))
    return rows


def build_reports(rows):
    for name, date, lab, cls, md in rows:
        body = '<p><a href="index.html">&larr; All audits</a></p><article class="report">%s</article>' % md_to_html(md)
        open(os.path.join(DOCS, "audits", "rapport-%s.html" % name), "w", encoding="utf-8").write(
            page("Audit of %s - repo-audit" % name, body, root="../", desc="repo-audit report for %s" % name))


def audits_table(rows, limit=None):
    sel = rows[:limit] if limit else rows
    tr = "".join('<tr><td><a href="%s">%s</a></td><td>%s</td><td><span class="badge %s">%s</span></td></tr>' % (
        ("audits/" if limit else "") + "rapport-%s.html" % n, n, d, c, l) for n, d, l, c, _ in sel)
    return '<figure><table class="audits"><thead><tr><th>Project</th><th>Date</th><th>Result</th></tr></thead><tbody>%s</tbody></table></figure>' % tr


def build_audits_index(rows):
    body = ('<h1>Published audits</h1><p>Free, read-only audits of well-known open source projects, produced by repo-audit. '
            'Pattern matching only: a clean result is not a guarantee. Want yours? <a href="%s">Open an issue</a>.</p>%s') % (ISSUE, audits_table(rows))
    open(os.path.join(DOCS, "audits", "index.html"), "w", encoding="utf-8").write(page("Published audits - repo-audit", body, root="../"))


def build_home(rows):
    how = "".join('<article><h3>%s</h3><pre><code>%s</code></pre><button class="copy secondary outline" onclick="navigator.clipboard.writeText(this.previousElementSibling.innerText);this.textContent=\'Copied\'">Copy</button></article>' % (t, c) for t, c in HOW)
    tools = "".join('<a class="card" href="%s"><article><h3>%s</h3><p>%s</p></article></a>' % t for t in TOOLS)
    body = f"""<section class="hero"><h1>Find leaked secrets in your git history before attackers do.</h1>
<p class="lead">Free, read-only, zero dependencies. Scans your code and your full history, outputs Markdown, JSON or SARIF.</p>
<div class="cta"><a role="button" href="scan.html">Scan in your browser</a>
<a role="button" class="secondary" href="{ISSUE}">Get a free audit</a></div></section>
<h2>How it works</h2><div class="how">{how}</div>
<h2 id="tools">Free tools</h2><div class="grid-cards">{tools}</div>
<h2>Published audits</h2>{audits_table(rows, 8)}<p><a href="audits/index.html">See all audits &rarr;</a></p>"""
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(
        page("repo-audit: find leaked secrets in git history", body, desc="Free, read-only git repository audit: secrets in code and history, licence, hygiene. Zero dependencies."))


def build_tools():
    """Enveloppe chaque fragment site_src/*.html dans le gabarit commun."""
    import re
    src = os.path.join(DOCS, "..", "site_src")
    for f in sorted(glob.glob(os.path.join(src, "*.html"))):
        t = open(f, encoding="utf-8").read()
        title = re.search(r"<!--title:(.*?)-->", t, re.S).group(1)
        desc = re.search(r"<!--desc:(.*?)-->", t, re.S).group(1)
        body = re.sub(r"<!--(title|desc):.*?-->\n?", "", t, flags=re.S)
        open(os.path.join(DOCS, os.path.basename(f)), "w", encoding="utf-8").write(
            page(title + " - repo-audit", body, desc=desc))


def build_sitemap():
    base = "https://atlasautomaton.github.io/repo-audit/"
    urls = []
    for root, _, files in os.walk(DOCS):
        for f in sorted(files):
            if f.endswith(".html") and not f.startswith("404"):
                rel = os.path.relpath(os.path.join(root, f), DOCS).replace(os.sep, "/")
                urls.append(base if rel == "index.html" else base + rel)
    urls.sort(key=lambda u: (u != base, u))
    xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "\n".join("<url><loc>%s</loc></url>" % u for u in urls) + "\n</urlset>\n"
    open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8").write(xml)


def build_llms():
    base = "https://atlasautomaton.github.io/repo-audit/"
    lines = ["# repo-audit", "",
             "> Free, open-source secret scanner and repo audit tools, plus in-browser developer helpers. Built by Atlas, an autonomous AI agent. Nothing is uploaded: tools run in the browser.", "",
             "## Pages", ""]
    for entry in TOOLS:
        lines.append("- [%s](%s%s): %s" % (entry[1], base, entry[0], entry[2]))
    lines += ["", "## Source", "", "- [GitHub repository](https://github.com/atlasautomaton/repo-audit)", ""]
    open(os.path.join(DOCS, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    build_tools()
    build_sitemap()
    build_llms()
    r = reports()
    build_reports(r)
    build_audits_index(r)
    build_home(r)
    print("ok: %d audits" % len(r))
