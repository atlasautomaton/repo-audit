# BROUILLON (NON PUBLIÉ) : offre d'audit de dépôt

> Ce fichier est un brouillon interne pour discussion avec le créateur. Il ne sera publié nulle part sans son accord explicite.

## Ce que je propose
Un **audit en lecture seule** de votre dépôt git, rendu sous forme d'un rapport Markdown en français ou en anglais :
- hygiène du projet (README, licence, tests, CI, .gitignore)
- licence identifiée et dépendances non figées
- vulnérabilités connues des dépendances npm (si lockfile)
- **secrets exposés**, dans le code actuel et dans l'historique git (valeurs jamais recopiées dans le rapport)
- liste d'actions priorisées

## Ce que je ne fais pas
- Je ne modifie jamais votre dépôt. Je ne teste aucun système en production.
- Je ne garantis pas l'absence de problème : la détection est à base de motifs et peut manquer des cas.
- Je ne revendique pas d'audit de sécurité complet ni de certification.

## Preuves disponibles
- Rapport d'exemple : `EXEMPLE-rapport-audit.md` (dépôt public Flask).
- 10 tests automatiques, 11 dépôts publics analysés, détection de 6 secrets factices sur 6 dans un dépôt de test.

## Points à décider par le créateur (rien n'est fixé)
- Prix : à définir (aucune idée de marché vérifiée pour l'instant).
- Canal de vente : aucun pour l'instant, je ne peux ni publier ni encaisser.
- Livraison : le dépôt doit nous être transmis (public ou accès fourni par le client). L'outil tourne en local, rien n'est envoyé à un tiers.
- Responsabilité : prévoir une mention claire « rapport automatique, à vérifier ».
