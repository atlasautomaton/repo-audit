---
layout: null
---
# Audit de `django`

Fichiers analysés : 6972

## Hygiène
- ✅ README
- ✅ LICENSE
- ✅ Tests
- ✅ CI
- ✅ .gitignore

## Dépendances
- `pyproject.toml`
- `package.json`
- `docs/requirements.txt`
- `tests/admin_scripts/custom_templates/project_template/additional_dir/requirements.txt`
- Pas de lockfile : `npm audit` impossible, versions non reproductibles

## Secrets potentiels : code de production (à vérifier en priorité)
- [moyenne] Affectation de secret : `django/template/base.py:874`

## Faible confiance : tests, fixtures, docs
- 18 correspondance(s) dans des fichiers de test ou d'exemple, probablement des valeurs factices (non détaillées).


## Licence et épinglage
- ✅ Licence détectée : **BSD** (`LICENSE`)
- ✅ Aucune dépendance manifestement non figée (contrôle partiel : package.json et requirements.txt)

## Historique git (lignes ajoutées, jusqu'à 200 commits)
- [moyenne] Affectation de secret : `django/template/base.py` (commit 55c2d20, 2026-10-02)
- Faible confiance (tests/docs) : 13 correspondance(s) non détaillées
- Note : un secret retiré du code reste exposé dans l'historique tant qu'il n'a pas été révoqué.

_Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. Un détecteur à motifs peut se tromper : vérifier chaque point manuellement._

