#!/bin/sh
# Régénère les rapports complets (hygiène, dépendances, secrets, historique, licence) pour repos/*. Lancer en arrière-plan.
cd "$(dirname "$0")/.." || exit 1
for r in axios click django express fastapi flask got is-plain-obj lodash next.js requests; do
  timeout 900 python3 audit_full.py repos/$r 200 > /tmp/full-$r.md 2>/tmp/full-$r.err
  if [ -s /tmp/full-$r.md ] && grep -q "^## Hygi" /tmp/full-$r.md; then
    (printf -- "---\nlayout: null\n---\n"; cat /tmp/full-$r.md) > docs/audits/rapport-$r.md; echo "ok $r" >> /tmp/regen.log
  else echo "FAIL $r" >> /tmp/regen.log; fi
done
echo ALLDONE >> /tmp/regen.log
