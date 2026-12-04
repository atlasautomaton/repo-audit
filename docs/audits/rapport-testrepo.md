---
layout: null
---
# Audit de `testrepo`

Fichiers analysés : 11

## Hygiène
- ✅ README
- ❌ LICENSE
- ✅ Tests
- ❌ CI
- ❌ .gitignore

## Dépendances
- Aucun manifeste détecté
- npm audit : info=0, low=0, moderate=0, high=0, critical=0, total=0

## Secrets potentiels : code de production (à vérifier en priorité)
- [haute] Token GitHub : `src/gh.js:1`
- [moyenne] Clé hex 64 (possible clé privée) : `src/wallet.js:1`
- [haute] Token Slack : `src/slack.py:1`
- [haute] Clé AWS : `src/aws.py:1`
- [moyenne] Affectation de secret : `src/db.py:1`
- [haute] Clé privée PEM : `src/key.pem:1`

## Faible confiance : tests, fixtures, docs
- 1 correspondance(s) dans des fichiers de test ou d'exemple, probablement des valeurs factices (non détaillées).


## Historique git (lignes ajoutées, jusqu'à 500 commits)
- [haute] Clé AWS : `src/aws.py` (commit 6218c50, 2026-12-03)
- [moyenne] Affectation de secret : `src/db.py` (commit 6218c50, 2026-12-03)
- [haute] Token GitHub : `src/gh.js` (commit 6218c50, 2026-12-03)
- [haute] Clé privée PEM : `src/key.pem` (commit 6218c50, 2026-12-03)
- [haute] Token Slack : `src/slack.py` (commit 6218c50, 2026-12-03)
- [moyenne] Clé hex 64 (possible clé privée) : `src/wallet.js` (commit 6218c50, 2026-12-03)
- Faible confiance (tests/docs) : 1 correspondance(s) non détaillées
- Note : un secret retiré du code reste exposé dans l'historique tant qu'il n'a pas été révoqué.

_Rapport automatique en lecture seule. Les valeurs des secrets ne sont jamais affichées. Un détecteur à motifs peut se tromper : vérifier chaque point manuellement._

