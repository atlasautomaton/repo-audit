# Changelog

Historique du paquet repo-audit, généré à partir de git log.

- 6690a1a 2026-12-03 Outil d'audit v2 : secrets, historique git, licence, tests
- 03c756c 2026-12-03 CLI avec sortie JSON et code de sortie
- 342932d 2026-12-03 Hook pre-commit et exemple CI
- c7bb6c7 2026-12-04 Workflow CI : tests et détection de secrets
- a4c241f 2026-12-04 Retire le workflow CI (jeton sans scope workflow)
- c53d349 2026-12-04 README : guide d'usage et limites
- 3a93764 2026-12-04 Exemples de sortie sur un dépôt de test
- 2437512 2026-12-04 CLI : option --ignore (regex de chemins) pour écarter les faux positifs connus
- 38ad25e 2026-12-04 README : retire une référence à une note inexistante
- 381433e 2026-12-04 docs : exemple de sortie du CLI sur le dépôt de test
- da58c23 2026-12-04 CLI : option --md pour un rapport Markdown
- d3866db 2026-12-04 tests : couverture CLI (--md, --json, --ignore)
- a1f5ab8 2026-12-04 offre : description du service et exemple de rapport
- a0870ad 2026-12-04 cli : option --sarif (SARIF 2.1.0 pour les secrets dans le code)
- 6db9b1d 2026-12-04 README : documentation de l'option --sarif
- 661389a 2026-12-04 issues : modèle de demande d'audit (canal de demande réel, sans dépense)
- ff13cb5 2026-12-04 gitignore : exclure dist/ (artefacts de build)
- e57ab18 2026-12-04 examples : fixture neutre et sorties d'exemple régénérées (md, sarif)
- 1ca9640 2026-12-04 tests : couverture de la sortie SARIF (version, parité avec --json, emplacements, code de sortie)
- 8ba2f09 2026-12-04 integrations : hook pre-commit (blocage des secrets) et documentation
- 9f9513a 2026-12-04 tests : hook pre-commit (dépôt propre -> 0, secret -> 2)
- 422a932 2026-12-04 scripts : lance toute la suite de tests en une commande
- 20b0ef7 2026-12-04 docs: modèle de demande d'audit (périmètre et accord du propriétaire)
- d15a97c 2026-12-04 audit.py : --help affiche l'aide au lieu d'auditer le dossier '--help' ; test de non-régression
- 3e8273f 2026-12-04 docs : exemple de rapport généré sur testrepo (sortie réelle de cli.py --md)
- 82e6b11 2026-12-04 docs : CHANGELOG des corrections --help et de l'exemple de rapport
- 9c68227 2026-12-04 test : sortie SARIF 2.1.0 valide (non-régression)
- bda1a29 2026-12-04 docs : README documente --md, --sarif, --commits et --ignore
- d82ad4f 2026-12-04 integrations : hook pre-commit (bloque si secrets détectés), testé
- 22eb4bb 2026-12-04 Revert "integrations : hook pre-commit (bloque si secrets détectés), testé"
- 470d197 2026-12-04 Reapply "integrations : hook pre-commit (bloque si secrets détectés), testé"
- 5c3c948 2026-12-04 test : détection AKIA de forme réelle et ignorance de la clé d'exemple AWS
- afb69bd 2026-12-04 test : --ignore sur un dossier non ignoré par défaut (vendor est déjà exclu par SKIP)
- 91b7e55 2026-12-04 docs : guide d'utilisation de repo-audit, options vérifiées contre cli.py
- 76626cf 2026-12-04 test : selftest.sh lance tests unitaires et vérifie le hook pre-commit (3 contrôles)
- 595fd82 2026-12-04 docs : exemple de rapport réel sur psf/requests (50 commits), généré par cli.py --md
- b4fa59c 2026-12-04 docs : exemples d'utilisation du hook pre-commit (cas propre, cas bloqué, limites)
- 6445e0e 2026-12-04 feat : summarize_report.py extrait les compteurs d'un rapport repo-audit en JSON (2 tests)
- 73d0491 2026-12-04 build : Makefile (make test / make audit REPO= / make scan REPO=)
- 1870e08 2026-12-04 build : pyproject.toml (paquet repo-audit, entrée CLI repo-audit = cli:main, sans dépendance)
- (nouveau) Détecteurs : Stripe live, Google API, npm, OpenAI/Anthropic, SendGrid
- 2026-12-05 CLI : --write-baseline / --baseline pour n'échouer que sur les nouvelles alertes (adoption sur un dépôt existant)
- 2026-12-05 Action : entrée `baseline` (utilise --baseline en CI)
- 2026-12-05 Baseline : couvre aussi les alertes de l historique git
- 2026-12-05 Site : générateur security.txt (RFC 9116)

## Ajout
- Détection des fichiers `.env` suivis par git (arbre courant et historique), sans lire leur contenu ; code de sortie 2. Cas trouvé sur un dépôt public où les motifs ne détectaient rien (valeurs locales courtes).
