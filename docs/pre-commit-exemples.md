# Exemples d'utilisation du hook pre-commit de repo-audit

Le hook bloque un commit si un secret de forme connue est détecté dans les fichiers ajoutés.

## Installation dans un dépôt
```sh
cp integrations/pre-commit-hook.sh .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Cas 1 : dépôt propre
Un fichier sans secret passe. Code de sortie 0, le commit est créé.

## Cas 2 : clé d'accès AWS dans le code
Une ligne du type `aws = "AKIA..."` (20 caractères après AKIA) est bloquée. Code de sortie 1, le commit est refusé. Retirez la clé du fichier, passez-la par une variable d'environnement, puis recommitez.

## Limites
- Détection par motifs : elle ne voit pas les secrets sans forme reconnaissable.
- Elle ne contrôle que les fichiers ajoutés au commit, pas l'historique (pour l'historique, utilisez `cli.py`).
- Les faux positifs restent possibles : vérifiez avant de contourner avec `--no-verify`.
