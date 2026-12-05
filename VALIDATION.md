# Validation du bundle 1.1.43

Date : 5 décembre 2026. Base : `portail-entraide-opelgt-1.1.41.zip`, SHA-256 `e78bc53fe4c96e39502b50454237bee3b907ab64ec544f927fcbdd66a96be8ec`.

## Périmètre

La taille du logo Entraide Opel GT est centralisée dans `static/common/responsive.css`, en reprenant le gabarit de la liste des services : largeur de 310 pixels au-dessus de 760 pixels ; jusqu’à 760 pixels, largeur de 8 rem limitée à 45 % de la largeur de la fenêtre. La hauteur suit les proportions de l’image, sans étirement lié à la hauteur de l’en-tête. Cette règle couvre la liste des services, les bulletins, le comparateur, les petites annonces, les couples de serrage et l’administration. Les bandeaux des deux formulaires de connexion restent indépendants et inchangés.

Le README décrit cette présentation commune et les sections de configuration présentes. Sa section de confidentialité distingue les identifiants des connexions membres, non conservés, du compte enregistré pour la collecte automatique des bulletins. Les versions actives, les références des ressources statiques et les assertions de version existantes sont alignées sur 1.1.43.

La base est exclusivement la 1.1.41. Le code des collecteurs de petites annonces et de pièces, les transports HTTP, les fonctions serveur, les calendriers, les dépendances verrouillées et les ressources documentaires ne sont pas modifiés. Le changement de transport Leboncoin de la 1.1.42 et les essais non publiés concernant Opelix Parts ne sont pas intégrés.

## Vérification de l’affichage

Mesures des gabarits HTML/CSS dans Chromium local, avec simulation de l’affichage connecté :

- neuf largeurs de fenêtre : 320, 390, 600, 760, 761, 820, 1024, 1440 et 1920 pixels ;
- trois tailles de texte et les thèmes clair et sombre ;
- mêmes largeur et hauteur de logo sur chacune des six pages concernées, pour chaque combinaison ;
- comparaison des deux bandeaux de connexion avec ceux de la 1.1.41 : dimensions et positions inchangées ;
- aucune largeur de document supérieure à celle de la fenêtre dans cette matrice ;
- inspection visuelle des en-têtes sur téléphone et grand écran.

La matrice comprend 540 mesures, comparaisons des connexions avant/après incluses. Elle valide la présentation et n’effectue aucune authentification auprès du club ou d’un fournisseur.

## Contrôles automatisés

- **553 tests réussis**, avec les avertissements traités comme des erreurs, sous Python 3.12.16.
- 14 tests système inchangés non exécutés : dix cas de désinstallation Cloudflare, purge privilégiée, deux échanges par socket Unix et accès IPv4 hors boucle locale. Ces tests restent fournis.
- Ruff, syntaxe Bash de `run_server.sh`, syntaxe des 12 fichiers JavaScript/modules applicatifs hors bibliothèques tierces et empreintes des trois verrous vérifiés.
- Liens locaux du README, correspondance des 46 badges avec les quatre pieds de page et propagation des versions vérifiés.

Les tests hors réseau sont exécutés avec l’environnement Python de validation dans le PATH et sans les variables de proxy propres à cette machine. La CI conserve sa cible Python 3.11. Les tests de collecte utilisent des réponses simulées ; aucune nouvelle collecte réelle ni validation des accès aux fournisseurs n’est annoncée pour cette modification d’affichage.

## Archive

Archive complète issue des 486 fichiers de la 1.1.41, avec le répertoire racine `portail-entraide-opelgt/`. La comparaison de chaque fichier permet de vérifier que seules la présentation demandée, la documentation et les références de version changent. Les ressources embarquées et les verrous de dépendances sont conservés à l’identique.

Les scripts shell sont exécutables et les dates de l’archive ne sont pas futures lors de sa création. L’archive exclut les caches et environnements Python, données d’exécution, secrets réels, journaux et fichiers des vérifications locales. L’intégrité ZIP et la concordance de chaque fichier avec l’arbre validé sont contrôlées avant livraison.
