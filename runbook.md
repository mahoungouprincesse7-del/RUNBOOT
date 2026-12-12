# Runbook RUN – Supply Chain (simulé)

## 1. Pool de connexions base de données saturé
- **Symptôme :** requêtes qui tournent dans le vide, erreurs « connection pool exhausted ».
- **Cause :** trop de connexions ouvertes en même temps, ou des connexions jamais refermées (fuite).
- **Correctif :** redémarrer le pool de connexions du service, puis vérifier les requêtes longues. Si ça revient, augmenter la taille du pool et corriger la fuite.

## 2. API d'un transporteur qui ne répond plus
- **Symptôme :** « Timeout API <transporteur> », suivi des colis absent.
- **Cause :** panne ou lenteur côté transporteur (hors ADEO).
- **Correctif :** basculer sur le transporteur de secours (GeoFret), ouvrir un ticket chez le transporteur, prévenir le service client.

## 3. Disque plein
- **Symptôme :** « No space left on device », traitements interrompus.
- **Cause :** fichiers temporaires non nettoyés dans /data/tmp.
- **Correctif :** purger /data/tmp, relancer le traitement, mettre en place une purge automatique et une alerte à 80 %.

## 4. Données d'entrée manquantes (job amont en échec)
- **Symptôme :** résultats « pas à jour », WARN « no new input ».
- **Cause :** le job qui produit les données (dans un autre service) a échoué.
- **Correctif :** corriger et relancer le job amont, puis relancer le traitement aval.

## 5. Quota d'API dépassé (HTTP 429)
- **Symptôme :** lenteurs fortes, « rate limited (HTTP 429) ».
- **Cause :** trop d'appels vers l'API externe, quota horaire atteint.
- **Correctif :** regrouper les appels (batch), mettre en cache, demander une hausse de quota au fournisseur.

## 6. Job lancé deux fois
- **Symptôme :** résultats en double.
- **Cause :** relance automatique (retry) du planificateur alors que le premier job tournait encore.
- **Correctif :** annuler le second lot envoyé, augmenter le délai avant retry, empêcher deux exécutions simultanées (verrou).
