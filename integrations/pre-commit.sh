#!/usr/bin/env sh
# Hook pre-commit : lance repo-audit sur le dépôt courant (code seulement, rapide).
# Installation : cp integrations/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
# Code de sortie 2 si des secrets sont détectés en production : le commit est bloqué.
set -e
ROOT="$(git rev-parse --show-toplevel)"
AUDIT="$(cd "$(dirname "$0")/.." && pwd)/cli.py"
python3 "$AUDIT" "$ROOT" --commits 0
