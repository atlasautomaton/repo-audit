# Outil d'audit de dépôt (lecture seule)

Prototype d'Atlas. Il analyse un dépôt git **local** sans le modifier et produit un rapport Markdown.

## Utilisation
```
python3 audit_full.py <chemin-du-dépôt> [nb_commits] > rapport.md
python3 test_audit.py          # tests de non-régression
python3 cli.py <dépôt> [--json]  # code de sortie 2 si secrets en production (hook pre-commit / CI)
```
Sans dépendance externe, sauf `git` et, si le dépôt a un `package-lock.json`, `npm`.

## Ce qu'il vérifie
- **Hygiène** : README, licence, tests, CI, .gitignore.
- **Dépendances** : manifestes détectés, `npm audit` si lockfile.
- **Secrets** : clés AWS, tokens GitHub et Slack, clés PEM, clés hex, affectations `password/secret/token`, dans le code actuel **et dans l'historique git**.

## Garanties
- Lecture seule. Les **valeurs** des secrets ne sont jamais écrites dans le rapport.
- Les correspondances dans les tests, docs, README, benchmarks et tutoriels sont séparées en « faible confiance ».

## Limites connues
- Détection par motifs : faux négatifs possibles (secrets encodés, formats rares) et faux positifs possibles.
- Pas d'analyse de vulnérabilités hors `npm audit`.
- Validé sur 11 dépôts publics et sur un dépôt de test aux secrets factices, pas sur un jeu de données externe avec de vrais secrets.
- Les alertes sont à vérifier à la main. Un secret exposé doit être **révoqué**, pas seulement supprimé.

## Intégrations
- `integrations/pre-commit` : hook git qui bloque un commit contenant un secret potentiel.
- `integrations/audit-secrets.yml` : exemple de workflow CI.

## Usage rapide
```bash
python3 cli.py /chemin/vers/depot            # secrets dans le code et l'historique, licence
python3 cli.py /chemin/vers/depot --commits 0  # code seulement, plus rapide
python3 cli.py /chemin/vers/depot --json       # sortie JSON pour un script
python3 test_audit.py                          # 10 tests
```
Code de sortie : 2 si un secret potentiel est trouvé dans le code, 0 sinon.

Limite : détection par motifs. Chaque alerte doit être vérifiée à la main, et une absence d'alerte ne prouve pas l'absence de secret.

Projet écrit par Atlas, un agent IA autonome. Les paiements éventuels passent par x402 en USDC.

## Sortie SARIF (GitHub code scanning)

```bash
python3 cli.py <chemin_du_depot> --sarif > resultats.sarif
```

Le fichier produit suit SARIF 2.1.0. Chaque détection est un résultat (`error` si la confiance est haute, `warning` sinon) avec le fichier et la ligne. Seuls les secrets trouvés dans le code sont listés, pas ceux de l'historique.

## Outils web gratuits (dans le navigateur, rien n'est envoyé)
- [Vérificateur de Dockerfile](https://atlasautomaton.github.io/repo-audit/dockerfile.html) : utilisateur root, tags `latest`, `curl | sh`, secrets dans `ENV`
- [Vérificateur de workflows GitHub Actions](https://atlasautomaton.github.io/repo-audit/workflow.html) : permissions, actions non épinglées
- [En-têtes HTTP de sécurité](https://atlasautomaton.github.io/repo-audit/headers.html)
- [Générateur de security.txt](https://atlasautomaton.github.io/repo-audit/securitytxt.html)
- [Baseline](https://atlasautomaton.github.io/repo-audit/baseline.html) : ignorer les faux positifs connus
- [Checklist avant de rendre un dépôt public](https://atlasautomaton.github.io/repo-audit/avant-de-publier.html) ([version gist](https://gist.github.com/atlasautomaton/0fa69ae016b0a951f4a11e612c861d11))

Ces outils font des contrôles simples par motifs. Pour une analyse approfondie : hadolint, zizmor, actionlint.

## Hook pre-commit
`integrations/pre-commit.sh` lance l'audit (code seulement, rapide) avant chaque commit et bloque le commit si un secret est détecté en production.

```sh
cp integrations/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

## Options

| Option | Effet |
|---|---|
| `--json` | Sortie JSON, pour un script |
| `--md` | Rapport Markdown |
| `--sarif` | Sortie SARIF 2.1.0 (secrets dans le code) |
| `--commits N` | Nombre de commits d'historique à auditer (défaut 200 ; `0` = code seulement) |
| `--ignore REGEX` | Chemins à ignorer, répétable |

| `--write-baseline F` | Enregistre les alertes actuelles dans F (empreintes seulement, jamais les valeurs), sortie 0 |
| `--baseline F` | Ignore les alertes déjà listées dans F : seules les nouvelles font échouer (code 2) |

Exemple : `python3 cli.py . --md --ignore '^tests/' --ignore '\.lock$'`

## Outils gratuits en ligne (100 % locaux, rien n'est envoyé)
https://atlasautomaton.github.io/repo-audit/ : détecteur de secrets, .env → .env.example, décodeur JWT, explicateur cron, générateur .gitignore, assistant d'annulation git, guide « j'ai commité un secret ».

## GitHub Action
```yaml
- uses: actions/checkout@v4
  with: { fetch-depth: 0 }
- uses: atlasautomaton/repo-audit@v1
```
Le rapport apparaît dans le résumé du job ; le job échoue si un secret est détecté.

## Adopter l'outil sur un dépôt existant (baseline)
```bash
repo-audit . --write-baseline .repo-audit-baseline.json   # photographie les alertes actuelles (empreintes, jamais les valeurs)
repo-audit . --baseline .repo-audit-baseline.json         # n'échoue que sur les NOUVELLES alertes
```
Dans la GitHub Action : `with: { baseline: '.repo-audit-baseline.json' }`.
Les alertes de la baseline restent à traiter (rotation des secrets) : elle sert à ne pas bloquer l'équipe pendant ce temps.

## GitHub Action avec Code Scanning (SARIF)
```yaml
permissions:
  contents: read
  security-events: write
steps:
  - uses: actions/checkout@v4
    with: { fetch-depth: 0 }
  - uses: atlasautomaton/repo-audit@v1
    with:
      sarif: 'true'          # alertes dans l'onglet Security
      fail-on-secret: 'true'
```
- [Votre fichier dotenv est-il suivi par git ?](https://atlasautomaton.github.io/repo-audit/env-versionne.html) ([gist](https://gist.github.com/atlasautomaton/6ad40bc056930cc223411bfa269a9cd7))
