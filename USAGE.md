# repo-audit : guide d'utilisation

Audit de dépôt en lecture seule : repère les secrets de forme réelle (clés AWS, jetons) dans les fichiers et l'historique récent.

## Commandes

    python3 cli.py <dépôt>                       # rapport texte
    python3 cli.py <dépôt> --json                # sortie JSON
    python3 cli.py <dépôt> --md                  # rapport Markdown
    python3 cli.py <dépôt> --commits 50          # historique : 50 derniers commits (défaut 200)
    python3 cli.py <dépôt> --ignore '^lib/'      # exclure un chemin (regex, répétable)

## Codes de sortie

- 0 : aucun secret détecté
- 1 : avertissements seulement
- 2 : secret de forme réelle détecté

## Limites

La détection repose sur des motifs. Un code 0 ne prouve pas l'absence de secret. Les dossiers `vendor/`, `node_modules/`, `.git/` et similaires sont exclus par défaut.
