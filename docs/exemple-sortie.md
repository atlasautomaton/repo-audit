# Exemple de sortie de repo-audit

Généré par `python3 cli.py testrepo --commits 0 --json` sur le dépôt de test fourni.

- Dépôt : `testrepo`
- Fichiers analysés : 11
- Licence : None
- Secrets potentiels dans le code : 6
- Secrets potentiels dans l'historique : 0
- Résultats à faible confiance écartés : 1

| Type | Fichier | Ligne | Confiance |
|---|---|---|---|
| Token GitHub | `src/gh.js` | 1 | haute |
| Clé hex 64 (possible clé privée) | `src/wallet.js` | 1 | moyenne |
| Token Slack | `src/slack.py` | 1 | haute |
| Clé AWS | `src/aws.py` | 1 | haute |
| Affectation de secret | `src/db.py` | 1 | moyenne |
| Clé privée PEM | `src/key.pem` | 1 | haute |

Le fichier JSON complet est dans `exemple-sortie.json`. Pour écarter des chemins connus : `--ignore 'examples/'`.
