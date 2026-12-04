# Changelog

## Non publié
- `audit.py --help` affiche désormais l'aide et sort en code 0. Avant, il auditait un dossier nommé `--help` et produisait un rapport vide (« Fichiers analysés : 0 »). Test de non-régression : `test_cli.py::TestHelpFlag`.
- Ajout de `EXEMPLE-rapport-testrepo.md`, sortie réelle de `python3 cli.py testrepo --md`.

## Tests
- Lancer la suite : `python3 -m unittest discover` (pytest n'est pas requis).
