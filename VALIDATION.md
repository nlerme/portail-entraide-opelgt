# Validation du bundle 1.1.44

Date : 10 décembre 2026. Base complète : `portail-entraide-opelgt-1.1.43.zip`, SHA-256 `3b16de29465c9aa8118d20b6eee42328152fbfd26ea4a0cc7b516518085f8f05`.

## Diagnostic et portée du correctif

Les erreurs rapportées sur le serveur utilisateur sont bien des HTTP 403, pour Leboncoin, Classic Trader et Car & Classic. Un HTTP 200 observé depuis le réseau de validation ne remplace pas ce constat et ne démontre pas que l’accès fonctionne depuis le serveur utilisateur.

La 1.1.43 reprend le client HTTP de la 1.1.41 : Scrapling peut alors ajouter les en-têtes automatiques et le Referer Google par défaut. Le réglage sans ces en-têtes de la 1.1.42 n’y figurait pas. Les essais transmis par l’utilisateur le 2 décembre avaient obtenu cinq annonces Leboncoin sans ce Referer. Une comparaison limitée du 10 décembre a aussi reproduit un 403 Classic Trader avec les en-têtes automatiques, puis un 200 sans eux, depuis le réseau de validation. Cela justifie le correctif des en-têtes ; cela ne prouve pas une cause unique pour tous les refus du serveur utilisateur.

Le code des onze sources utilise désormais des en-têtes cohérents avec son profil TLS, sans Referer Google artificiel. Un GET refusé avec HTTP 403 peut sélectionner un autre profil dans une session isolée : Chrome, Firefox 147 et Safari iOS 26.0, au maximum une fois chacun par hôte et par collecte. Un profil de collecte complète réussie est réutilisé en priorité lors des mises à jour suivantes. Il n’y a ni rotation d’adresses IP, ni proxy payant, ni navigateur supplémentaire, ni intervention humaine dans ce mécanisme.

Les limites de durée, de taille et de requêtes, les contrôles d’hôte HTTPS, de certificats, de redirection et de robots.txt restent appliqués. L’espacement Leboncoin s’applique aussi aux replis. Les POST, les 401/429 et les 403 accompagnés de Retry-After ne sont pas rejoués automatiquement. L’API publique Pléthore Cars partage les budgets de sa source.

Les diagnostics conservent le code HTTP réel, le profil, le chemin demandé et les indices de challenge Cloudflare ou de réponse DataDome lorsqu’ils sont présents. Un 403 générique reste de cause non déterminée ; il n’est pas transformé en preuve de blocage IP. Les métadonnées excluent paramètres de requête, en-têtes, cookies, jetons et corps de réponse. Une collecte incomplète garde les données antérieures et n’actualise pas la date de réussite complète.

**Limite de validation : aucun accès au serveur utilisateur n’a été utilisé.** Les essais réels ci-dessous partent du réseau de validation, qui utilise un proxy de plateforme. Ils ne reproduisent pas l’adresse IP, le chemin réseau et toutes les conditions de connexion du serveur utilisateur. L’acceptation permanente de cette adresse par des services tiers ne peut pas être garantie par ce ZIP.

## Collectes réelles complètes

Une collecte complète par source avec le code de la 1.1.44, filtres Opel GT d’époque et France conservés, sans compte ni cache d’annonces injecté :

| Source | Résultat | Annonces françaises retenues | Requêtes |
|---|---|---:|---:|
| lesAnciennes | Réussite complète | 5 | 2 |
| Leboncoin | Réussite complète | 4 | 2 |
| Classic Number | Réussite complète | 0 | 2 |
| Classic Trader | Réussite complète | 0 | 2 |
| Car & Classic | Réussite complète | 5 | 7 |
| Rétrocalage | Réussite complète | 0 | 2 |
| ParuVendu | Réussite complète | 0 | 2 |
| AutoScout24 | Réussite complète | 2 | 2 |
| CarJager | Réussite complète | 1 | 4 |
| Pléthore Cars | Réussite complète | 0 | 2 |
| Dyler | Réussite complète | 0 | 9 |

Total : **17 annonces**, **36 requêtes**, environ **67 secondes**. Les zéros correspondent à une recherche complète sans véhicule français correspondant, et non à un refus d’accès. Les nombres sont ceux des offres observées lors de cet essai. Aucun résultat de collecte, photographie ou cookie de cet essai n’est livré dans l’archive.

## Vérification des replis

Des refus initiaux ont été injectés de façon contrôlée pour exercer le chemin de récupération. Les refus injectés sont simulés ; les requêtes des profils de repli, la lecture des résultats, les fiches et les contrôles de pagination suivants sont réels :

| Source | Refus initiaux simulés | Profil de repli réellement utilisé | Résultat complet |
|---|---|---|---:|
| Leboncoin | Chrome | Firefox 147 | 4 annonces |
| Classic Trader | Chrome | Firefox 147 | 0 annonce française |
| Car & Classic | Chrome | Firefox 147 | 5 annonces |
| Leboncoin | Chrome et Firefox 147 | Safari iOS 26.0 | 4 annonces |

Ces essais valident le fonctionnement du repli sur le réseau de validation. Ils ne constituent pas une reproduction des trois blocages sur le serveur utilisateur.

## Tests automatisés et vérifications

- **576 tests réussis**, avertissements traités comme erreurs, sous Python 3.12.16.
- Cas ajoutés : récupération après GET 403, profils et cookies isolés, session fonctionnelle conservée pour la suite, refus persistant limité, absence de rejeu POST/401/429/Retry-After, espacement Leboncoin pendant le repli, budgets partagés avec l’API publique, robots.txt interdit, redirection externe refusée, profil mémorisé et cache conservé après échec.
- Diagnostics testés sur challenge Cloudflare, réponse DataDome et refus de cause inconnue ; aucun jeton de test n’est persisté.
- 14 tests système inchangés non exécutés : dix cas de désinstallation Cloudflare, purge privilégiée, deux échanges par socket Unix et accès IPv4 hors boucle locale. Ces tests restent dans le bundle.
- Ruff, syntaxe Bash, syntaxe JavaScript applicative et empreintes des trois verrous vérifiées. Les tests hors réseau sont lancés sans les variables de proxy de l’environnement de validation. La cible Python de la CI reste 3.11.
- Versions actives et références statiques alignées sur 1.1.44. README, politique de collecte et historique actualisés. Aucune dépendance supplémentaire.

## Périmètre conservé et archive

L’interface, les logos de la 1.1.43, les formulaires de connexion, la carte, les préférences, l’historique des prix, les notifications, l’horaire quotidien à 02:00 et tous les autres services sont conservés. Les ressources embarquées, bibliothèques tierces et verrous de dépendances sont inchangés.

Archive complète avec le répertoire racine `portail-entraide-opelgt/`, scripts shell exécutables et horodatages sans date future lors de sa création. Vérification CRC ZIP et comparaison des fichiers avec l’arbre validé avant livraison. Sont exclus les environnements Python, caches, données d’exécution, secrets réels, journaux et fichiers des essais locaux.

Référence de détection Cloudflare : https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/ .
