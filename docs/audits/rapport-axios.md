---
layout: null
---
# Audit de `axios`

Fichiers analysés : 513

## Hygiène
- ✅ README
- ✅ LICENSE
- ✅ Tests
- ✅ CI
- ✅ .gitignore

## Dépendances
- `package.json`
- `docs/package.json`
- `tests/module/cjs/package.json`
- `tests/module/esm/package.json`
- `tests/smoke/bun/package.json`
- `tests/smoke/cjs/package.json`
- `tests/smoke/esm/package.json`
- npm audit : info=0, low=0, moderate=1, high=0, critical=1, total=2

## Secrets potentiels : code de production (à vérifier en priorité)
- Aucun motif détecté

## Faible confiance : tests, fixtures, docs
- 21 correspondance(s) dans des fichiers de test ou d'exemple, probablement des valeurs factices (non détaillées).


## Licence et épinglage
- ✅ Licence détectée : **MIT** (`LICENSE`)
- ✅ Aucune dépendance manifestement non figée (contrôle partiel : package.json et requirements.txt)

## Historique git (lignes ajoutées, jusqu'à 200 commits)
- Aucun secret détecté dans le code de production
- Faible confiance (tests/docs) : 17 correspondance(s) non détaillées
- Note : un secret retiré du code reste exposé dans l'historique tant qu'il n'a pas été révoqué.

_Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. Un détecteur à motifs peut se tromper : vérifier chaque point manuellement._

