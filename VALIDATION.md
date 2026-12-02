# Validation du bundle 1.1.41

Date : 2 décembre 2026. Base : `portail-entraide-opelgt-1.1.40.zip`, SHA-256 `c7c505268e9d4d0262a487868390aeaf36eeb1fa4b04e7f2d5003a246a638a8b`.

## Périmètre

Les onze sources de petites annonces utilisent le transport HTTP de Scrapling 0.5.2. Les recherches structurées publiques de Dyler et Pléthore Cars utilisent aussi ce client. Leboncoin lit désormais les données structurées des pages HTML de recherche, avec contrôle des filtres retournés, à la place du client `lbc` et de son API.

Les filtres France et Opel GT 1100, 1900 et GT/J d’époque, les traitements propres aux autres sites, l’horaire quotidien, les données déjà enregistrées, la carte, les favoris et les autres services sont conservés. Le client commun garde les contrôles d’hôte HTTPS, de certificats, de robots.txt, de redirection, de taille, de durée et de nombre de requêtes. Les refus 401/403/429 arrêtent la source sans répétition automatique ; les erreurs conservent les annonces précédentes selon la politique existante.

Version, références statiques, README, badges communs, configuration d’exemple, notices et verrous de dépendances alignés sur 1.1.41. Les anciennes options de profils et le code du client `lbc` sont retirés des paramètres livrés et du chemin de collecte.

## Tests automatisés

- **553 tests réussis**, avertissements traités comme erreurs ; dont **131 cas ciblés** sur les annonces et leur transport HTTP.
- Cas Leboncoin : filtres exacts et conservés entre les pages, particuliers/professionnels, données manquantes, prix, GT modernes et pays étrangers exclus, doublons, plus de vingt pages, pages répétées, compteurs obsolètes, limite de collecte, réponse vide explicite et format inconnu. Interruption après une première page, cache partiel et reprise complète avec conservation des numéros, coordonnées et préférences.
- Client partagé testé sur les onze sources : fermeture des sessions, certificats activés, absence de tentatives automatiques sur refus, redirections contrôlées, requêtes JSON non redirigées, octets JSON originaux préservés, arrêt pendant le transfert au-delà de 8 Mio, budgets de temps et de requêtes, robots.txt absent ou en erreur.
- 14 tests système inchangés non exécutés : dix cas de désinstallation Cloudflare, purge privilégiée, deux échanges par socket Unix et accès IPv4 hors boucle locale. Ces tests restent inclus pour une exécution dans un environnement système approprié.
- Ruff, syntaxe Bash, syntaxe des 19 fichiers JavaScript/modules et empreintes des trois verrous vérifiés. ShellCheck absent de cet environnement ; son contrôle reste configuré dans la CI.

Exécution sous Python 3.12.16. Les tests hors réseau ont été lancés avec cet environnement Python dans le PATH et sans les variables de proxy propres à la machine de validation. La CI du dépôt conserve sa cible Python 3.11.

## Dépendances

Installation du verrou web dans un environnement Python neuf : 42 paquets, cohérence des dépendances vérifiée. Installation du verrou de développement et exécution des tests dans ce même environnement. Aucun paquet `lbc` ou `playwright` nécessaire ; aucune installation ni exécution de navigateur pour les collectes.

La version de Scrapling utilisée importe des types de Patchright même pour son moteur HTTP : cette dépendance Python est donc verrouillée, avec BrowserForge et curl-cffi. Aucun binaire Chromium/Firefox, environnement Python ou paquet téléchargé n’est distribué dans l’archive. Les empreintes de dépendances sont recalculées.

## Collectes réelles

Une collecte complète par source avec le **code modifié du bundle**, le 2 décembre 2026, sans compte ni intervention humaine. Les onze collectes se sont terminées sans erreur en environ 63 secondes au total :

| Source | Résultat complet | Annonces françaises retenues |
|---|---|---:|
| lesAnciennes | Réussite | 5 |
| Leboncoin | Réussite | 5 |
| Classic Number | Réussite, aucune offre correspondante | 0 |
| Classic Trader | Réussite, aucune offre correspondante | 0 |
| Car & Classic | Réussite | 5 |
| Rétrocalage | Réussite, aucune offre correspondante | 0 |
| ParuVendu | Réussite, aucune offre correspondante | 0 |
| AutoScout24 | Réussite | 2 |
| CarJager | Réussite | 1 |
| Pléthore Cars | Réussite, recherche publique sans résultat Opel | 0 |
| Dyler | Réussite, catalogue Opel paginé puis filtré | 0 |

Ces 18 annonces correspondent aux stocks et aux accès observés depuis ce réseau. Le passage à Scrapling HTTP ne garantit pas l’acceptation future des requêtes ni les mêmes résultats depuis une autre adresse IP. Les refus et collectes incomplètes restent signalés et ne remplacent pas le cache par un faux succès vide.

## Archive

Archive complète avec un répertoire racine `portail-entraide-opelgt/`, ressources et scripts d’installation conservés, scripts exécutables et horodatages sans date future lors de sa création. Versions actives et intégrité des fichiers contrôlées. Aucun secret, compte de test, cookie, page brute collectée, résultat d’essai, environnement Python, cache ou donnée d’exécution distribué.
