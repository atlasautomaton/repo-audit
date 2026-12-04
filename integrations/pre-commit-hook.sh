#!/usr/bin/env sh
# Hook pre-commit : bloque le commit si repo-audit détecte des secrets (code de sortie 2).
# Installation : cp integrations/pre-commit-hook.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
REPO_AUDIT="${REPO_AUDIT:-$(dirname "$0")/../cli.py}"
python3 "$REPO_AUDIT" "$(git rev-parse --show-toplevel)" --commits 0 >/dev/null 2>&1
status=$?
if [ "$status" -eq 2 ]; then
  echo "repo-audit : secrets détectés, commit bloqué. Lancez 'python3 cli.py .' pour le détail." >&2
  exit 1
fi
exit 0
