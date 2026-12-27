# Validation du bundle 1.1.45

Date : 27 décembre 2026. Base complète : `portail-entraide-opelgt-1.1.44.zip`, SHA-256 `71db00714bf12f13229ca25c1a9c8ca487e1720f080f9b667881cf308b250e6b`.

## Portée

Ajout du service « Numéros de série » : carte sur la liste des services, page membre `/series`, formulaire châssis / moteur / inscriptions de plaque, référentiel embarqué et analyse locale. Présentation commune, navigation, réglages d’affichage, session et pied de page avec les mêmes 46 badges. README, confidentialité, notices et versions actives actualisés.

Les 60 fichiers des collecteurs de pièces, du module d’annonces, des unités systemd et du script d’installation contrôlés par comparaison avec l’archive de base sont identiques octet pour octet. Dépendances et calendriers de collecte inchangés. Aucune nouvelle collecte réelle de petites annonces n’a été lancée pour cette version.

## Référentiel et fiabilité

Les correspondances sont accompagnées de leurs sources et de leur portée : documentation Opel, homologations FIA, identification et peinture Opel GT Source, palette Suselbeek et recherche spécialisée sur la sellerie. Cette dernière est identifiée comme une recherche de propriétaire et non comme un certificat constructeur.

Les tests couvrent les types 93 / 94 / 77 / 79 et le format américain 1973, les moteurs 11SR / 19S / 19US, les formats incomplets ou non reconnus, la plaque seule, les inscriptions contradictoires, les entrées vides ou trop longues, le balisage HTML et les codes peinture / sellerie. Le code peinture 451 (blanc brillant) reste distinct du code sellerie 451 (noir). Les seuils de millésime divergents pour 1969 / 1970 sont conservés comme incertitude. Les codes peinture anciens restent à confirmer selon marché et millésime.

Le référentiel décode les inscriptions déclarées. Il ne consulte pas de registre individuel de fabrication. Aucun moteur d’origine, aucune date précise, couleur depuis le seul châssis, phase globale ou authenticité du véhicule n’est certifié. Le type 79 seul ne suffit pas à identifier une GT/J. La confirmation des caractéristiques réellement montées en usine reste dépendante des documents et des archives disponibles.

## Tests exécutés

- **630 tests réussis, 14 tests système exclus**, avec `python -W error -m pytest -q`. Les 54 cas dédiés au décodage sont inclus dans ce total.
- Accès membre à `/series`, redirection sans session, cache désactivé sur la page, CSP conservée, pied de page commun et cohérence des versions.
- Ruff : `ruff check .` réussi.
- Bash : `bash -n run_server.sh` réussi. ShellCheck n’est pas installé dans cet environnement ; le script reste inchangé et ce contrôle demeure prévu dans la CI GitHub.
- Syntaxe de tous les scripts JavaScript / MJS vérifiée avec `node --check`.
- Empreintes des trois fichiers de dépendances verrouillées vérifiées par `sha256sum -c requirements.lock.sha256`.

Les 14 exclusions sont les tests de désinstallation / purge privilégiée, de sockets Unix et de desserte sur une adresse IPv4 autre que la boucle locale. Elles ne concernent pas le nouveau service. Aucune installation sur le serveur de l’utilisateur, exécution de systemd ou désinstallation réelle n’a été effectuée.

## Navigateur et confidentialité

Contrôle avec Chromium sans interface, sur le code local du bundle et des réponses de session simulées : saisie vide, combinaison des trois entrées, plaque seule, résultat, effacement, modification après analyse, texte de balisage et chargement des références. Le compteur de session et les réglages communs sont présents. Les contrôles côté serveur sont testés séparément avec FastAPI TestClient.

**54 configurations d’affichage vérifiées** : neuf largeurs de 320 à 1 920 pixels, trois tailles de texte et deux thèmes. Aucun débordement horizontal global ou découpage des champs et boutons contrôlés. Les références et les résultats sont déployés pendant ces contrôles ; l’en-tête et le pied de page ont aussi été examinés visuellement sur ordinateur et petit écran.

Les requêtes réseau et le stockage du navigateur ont été inspectés : aucun numéro de châssis ou moteur ni inscription de plaque envoyé dans les URL, corps de requête, stockage local ou stockage de session. Les liens documentaires ne contiennent pas les numéros saisis. Les saisies sont rendues comme du texte, sans interprétation HTML.

## Archive

Archive complète de 493 fichiers, avec un répertoire racine unique `portail-entraide-opelgt/`. Contrôles CRC, égalité de chaque fichier avec l’arborescence validée, conservation des permissions d’exécution et des fichiers cachés du dépôt. Aucun cache de test, environnement Python, navigateur de validation, secret réel, base, journal ou résultat de collecte inclus. Les dates de l’archive correspondent à sa création, sans horodatage futur artificiel.
