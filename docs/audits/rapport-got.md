---
layout: null
---
# Audit de `got`

Fichiers analysés : 226

## Hygiène
- ✅ README
- ✅ LICENSE
- ✅ Tests
- ✅ CI
- ✅ .gitignore

## Dépendances
- `package.json`
- Pas de lockfile : `npm audit` impossible, versions non reproductibles

## Secrets potentiels : code de production (à vérifier en priorité)
- Aucun motif détecté

## Faible confiance : tests, fixtures, docs
- 3 correspondance(s) dans des fichiers de test ou d'exemple, probablement des valeurs factices (non détaillées).


## Licence et épinglage
- ✅ Licence détectée : **MIT** (`license`)
- ✅ Aucune dépendance manifestement non figée (contrôle partiel : package.json et requirements.txt)

## Historique git (lignes ajoutées, jusqu'à 200 commits)
- Aucun secret détecté dans le code de production
- Faible confiance (tests/docs) : 3 correspondance(s) non détaillées
- Note : un secret retiré du code reste exposé dans l'historique tant qu'il n'a pas été révoqué.

_Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. Un détecteur à motifs peut se tromper : vérifier chaque point manuellement._

