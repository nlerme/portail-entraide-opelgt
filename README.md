# Portail Entraide Opel GT

**Version 1.1.45 — Linux serveur**

**Langages et formats**

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-663399?style=flat-square&logo=css&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?style=flat-square)
![JSON](https://img.shields.io/badge/JSON-000000?style=flat-square&logo=json&logoColor=white)
![YAML](https://img.shields.io/badge/YAML-CB171E?style=flat-square&logo=yaml&logoColor=white)

**Application et collecte**

![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Starlette](https://img.shields.io/badge/Starlette-2D2D2D?style=flat-square)
![Uvicorn](https://img.shields.io/badge/Uvicorn-4051B5?style=flat-square)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)
![HTTPX](https://img.shields.io/badge/HTTPX-1C1C1C?style=flat-square)
![Requests](https://img.shields.io/badge/Requests-2A6F97?style=flat-square)
![urllib3](https://img.shields.io/badge/urllib3-2C3E50?style=flat-square)
![Beautiful Soup 4](https://img.shields.io/badge/Beautiful%20Soup%204-59666C?style=flat-square)
![Scrapling](https://img.shields.io/badge/Scrapling-276749?style=flat-square)
![curl-cffi](https://img.shields.io/badge/curl--cffi-073551?style=flat-square&logo=curl&logoColor=white)
![Argon2-cffi](https://img.shields.io/badge/Argon2--cffi-6C3483?style=flat-square)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?style=flat-square&logo=leaflet&logoColor=white)
![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-7EBC6F?style=flat-square&logo=openstreetmap&logoColor=black)

**Données, documents et OCR**

![SQLite FTS5](https://img.shields.io/badge/SQLite%20FTS5-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Tesseract OCR](https://img.shields.io/badge/Tesseract%20OCR-4285F4?style=flat-square)
![pytesseract](https://img.shields.io/badge/pytesseract-3776AB?style=flat-square&logo=python&logoColor=white)
![PyMuPDF](https://img.shields.io/badge/PyMuPDF-2E8B57?style=flat-square)
![PDF.js](https://img.shields.io/badge/PDF.js-6.4.299-F40F02?style=flat-square)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-3776AB?style=flat-square)

**Hébergement et notifications**

![Linux](https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black)
![Debian](https://img.shields.io/badge/Debian-A81D33?style=flat-square&logo=debian&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=flat-square&logo=ubuntu&logoColor=white)
![Raspberry Pi OS](https://img.shields.io/badge/Raspberry%20Pi%20OS-A22846?style=flat-square&logo=raspberrypi&logoColor=white)
![systemd](https://img.shields.io/badge/systemd-0C5D83?style=flat-square&logo=systemd&logoColor=white)
![Cloudflare Tunnel](https://img.shields.io/badge/Cloudflare%20Tunnel-F38020?style=flat-square&logo=cloudflare&logoColor=white)
![ntfy](https://img.shields.io/badge/ntfy-317F6F?style=flat-square&logo=ntfy&logoColor=white)

**Développement et validation**

![pip](https://img.shields.io/badge/pip-3775A9?style=flat-square&logo=pypi&logoColor=white)
![venv](https://img.shields.io/badge/venv-3776AB?style=flat-square&logo=python&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![Dependabot](https://img.shields.io/badge/Dependabot-025E8C?style=flat-square&logo=dependabot&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-5FA04E?style=flat-square&logo=nodedotjs&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![pytest-asyncio](https://img.shields.io/badge/pytest--asyncio-0A9EDC?style=flat-square)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?style=flat-square&logo=ruff&logoColor=black)
![ShellCheck](https://img.shields.io/badge/ShellCheck-4EAA25?style=flat-square&logo=gnubash&logoColor=white)

Portail web auto-hébergé réunissant sept services dans une interface commune : recherche dans les bulletins, comparaison de pièces, petites annonces d’Opel GT d’époque en France, couples de serrage avec localisation sur vues éclatées, décodage des numéros de série, fiche d’intervention et fiche d’inventaire.

Le portail est conçu pour fonctionner en permanence sur un Raspberry Pi ou un petit serveur Debian/Ubuntu. Il s’installe sans Docker, démarre automatiquement avec `systemd`, conserve ses données localement et n’ouvre aucun navigateur sur la machine hôte.

## Sommaire

- [Aperçu](#aperçu)
- [Services inclus](#services-inclus)
- [Matériel et système](#matériel-et-système)
- [Installation](#installation)
- [Notifications ntfy (facultatif)](#notifications-ntfy-facultatif)
- [Cloudflare Tunnel (facultatif)](#cloudflare-tunnel-facultatif)
- [Commandes de `run_server.sh`](#commandes-de-run_serversh)
- [Configuration](#configuration)
- [Mises à jour automatiques](#mises-à-jour-automatiques)
- [Sécurité et confidentialité](#sécurité-et-confidentialité)
- [Sauvegarde et restauration](#sauvegarde-et-restauration)
- [Structure du dépôt](#structure-du-dépôt)
- [Développement et validation](#développement-et-validation)
- [Licences](#licences)
- [Auteur](#auteur)

## Aperçu

### Connexion des membres

![Page de connexion membre](docs/screenshots/connexion-membres.png)

### Page de connexion administrateur

![Page de connexion administrateur](docs/screenshots/connexion-administration.png)

### Liste des services

![Liste des services](docs/screenshots/liste-services.png)

### Recherche dans les bulletins

![Recherche dans les bulletins](docs/screenshots/recherche-bulletins.png)

### Comparateur de pièces

![Comparateur de pièces](docs/screenshots/comparateur-pieces.png)

### Petites annonces

![Petites annonces](docs/screenshots/petites-annonces.png)

### Couples de serrage

![Couples de serrage](docs/screenshots/couples-serrage.png)

### Administration

![Page d’administration](docs/screenshots/administration.png)

Sur la sélection des services, les blocs s’empilent sur une seule colonne jusqu’à 760 pixels, puis occupent deux colonnes sur tablette et trois sur grand écran. Leur consultation sur téléphone utilise le défilement vertical de la page.

L’interface est responsive et partage sur toutes les pages :

- un logo PNG transparent, sans rectangle blanc en mode sombre ; hors pages de connexion, sa taille est commune à la liste des services, aux cinq pages de service et à l’administration : 310 pixels de large sur grand écran, 8 rem au maximum jusqu’à 760 pixels, avec les proportions conservées. Les trois éléments des bandeaux de connexion gardent leur propre taille adaptée à la largeur disponible ;
- des pages de connexion membre et administrateur harmonisées ;
- sur chaque connexion, un bandeau avec le logo Opel de 1964 sur fond blanc, le logo du club et un QR code de même hauteur, adaptés à la largeur disponible. Le QR code est calculé localement et reprend l’adresse du portail ouverte dans le navigateur : `/` pour les membres, `/admin` pour l’administration, sans paramètres ni identifiants. Le rendu est recalculé après redimensionnement ou zoom pour conserver des modules nets. Un clic agrandit le QR code sans quitter le formulaire ;
- le numéro de version en pied de toutes les pages, y compris les connexions, avec une séparation horizontale et un lien vers le dépôt GitHub accompagné de son icône locale ;
- un mode clair/sombre mémorisé dans le navigateur ;
- une taille de police ajustable et persistante ;
- un indicateur de connectivité calculé côté serveur ;
- un compte à rebours avant expiration de la session ;
- une navigation homogène entre les services et l’administration.

Les cinq pages de service (Bulletins, Comparateur de pièces, Petites annonces, Couples de serrage et Numéros de série) utilisent le même pied de page : 46 badges correspondant aux technologies listées ci-dessus, une séparation, le copyright et « Fait avec amour ❤️ ». Les badges SVG sont fournis localement dans le bundle et les styles sont centralisés dans `static/common/footer.css`.

Les huit pages web, les deux formulaires de connexion, les onglets d’administration et la visionneuse PDF sont adaptés aux petits écrans et au texte agrandi. Les tableaux, vues éclatées, éditeurs et navigations peuvent conserver un défilement local pour rester utilisables sans élargir toute la page.

## Services inclus

### Recherche dans les bulletins

- authentification avec le compte membre du site du club ;
- première récupération des PDF en arrière-plan dès `sudo ./run_server.sh install`, sans connexion au portail ;
- mises à jour incrémentales et indexation chaque dimanche à 02:00, heure de Paris ;
- OCR français et anglais avec Tesseract lorsque le PDF ne contient pas de texte exploitable ;
- index local SQLite FTS5 ;
- recherche plein texte avec filtres par année et numéro de bulletin ;
- consultation des PDF locaux dans une visionneuse intégrée PDF.js, avec défilement continu à la molette ou au doigt, zoom, ouverture à la page trouvée, surlignage configurable des passages trouvés (jaune par défaut) et boutons d’occurrence précédente/suivante ; les scripts, polices et décodeurs sont embarqués pour ordinateur et smartphone ;
- poursuite de la récupération et de l’indexation côté serveur lorsque le navigateur est fermé.

L’installation demande le compte membre Entraide Opel GT utilisé pour les collectes automatiques, avec saisie masquée du mot de passe. Ce compte est enregistré dans la section `bulletins` du fichier de secrets protégé, lisible par `root` et le groupe du service ; il n’est jamais renvoyé au navigateur ni écrit dans les journaux. Lors d’une nouvelle installation, les identifiants existants peuvent être conservés ou remplacés. Les connexions des utilisateurs au portail restent distinctes et ne déclenchent plus de collecte.

La visionneuse fait défiler toutes les pages du bulletin à la molette ou par glissement sur écran tactile. Depuis un résultat de recherche, les passages trouvés sont surlignés, en jaune par défaut ; les boutons ↑ et ↓ passent à l’occurrence précédente ou suivante dans le bulletin, avec retour à la dernière ou à la première occurrence. Le repérage fonctionne avec le texte natif et avec les scans : les positions OCR des pages concernées sont calculées à la première consultation, puis conservées dans le cache local. Les PDF d’origine et leur index ne sont pas modifiés. Les boutons de navigation deviennent utilisables dès qu’une première occurrence est repérée, pendant le traitement des autres pages. La couleur se règle dans « Administration → Configuration → Surlignage dans les bulletins PDF » : choisissez la couleur, puis cliquez sur « Enregistrer » et « Appliquer et redémarrer ». Le réglage JSON correspondant est `bulletins.viewer.highlight_color`, par exemple `"#ffff00"`. Dans les pages essentiellement scannées, le repérage suit les mots de l’image visible plutôt qu’une éventuelle couche texte invisible décalée. Les anciennes positions de surlignage sont recalculées automatiquement lors de leur prochaine consultation.

### Comparateur de pièces

Le comparateur travaille sur des catalogues locaux historisés. Les boutiques ne sont pas interrogées à chaque recherche utilisateur.

Fournisseurs pris en charge :

- Opelix Parts ;
- SplendidParts ;
- Edelschmiede ;
- GT Teile ;
- ATZ Online ;
- Opel GT Source ;
- Oldtimer Motorenteile ;
- TW-Oldtimerteile.

Fonctions principales :

- recherche multilingue avec normalisation des termes ;
- comparaison des prix et disponibilités ;
- historique des catalogues et indication des variations de prix ;
- filtres, tri, mémorisation des préférences et export CSV ;
- contrôle de cohérence avant remplacement d’un catalogue valide ;
- coordonnées des fournisseurs intégrées à la page.

Pour TW-Oldtimerteile, le scraper compte les catégories Opel GT, exclut la catégorie « J’en ai besoin, je le veux ! », parcourt uniquement les listes et leurs paginations, et n’ouvre pas les fiches individuelles.

La récupération Splendid Parts réutilise une session de boutique persistante et temporise les requêtes afin de ne pas confondre une protection anti-rafale avec une indisponibilité. La couche de contrôle de disponibilité ne contourne aucune restriction `robots.txt` : elle signale une limitation de l’automatisation sans présenter la boutique comme hors ligne.

Les fournisseurs cochés par défaut sont configurables avec `pieces.scraping.default_enabled_sites` :

```json
{
  "pieces": {
    "scraping": {
      "default_enabled_sites": [
        "opelix_parts",
        "splendid_parts",
        "edelschmiede",
        "pro_gt",
        "atz_online",
        "opel_gt_source",
        "oldtimer_motorenteile",
        "tw_oldtimerteile"
      ]
    }
  }
}
```

Retirer un identifiant de cette liste laisse le fournisseur disponible, mais décoché à l’ouverture du comparateur. La clé `disabled_sites` permet de désactiver complètement un fournisseur.

Les huit catalogues suivent la progression réelle de la collecte et des traductions. Les traductions en cache sont réutilisées ; si le traducteur est indisponible, les désignations originales peuvent être conservées pour les nouveaux noms. GT Teile traite les traductions par lots après la collecte, avec une durée totale limitée à 30 minutes ou au délai global configuré s’il est inférieur. Les contrôles d’intégrité précèdent toujours la publication ; un échec conserve le dernier catalogue valide.

### Petites annonces

Ce service recense les voitures proposées en France, par des particuliers et professionnels : Opel GT 1100, GT 1900 et GT/J d’époque. Les GT modernes, annonces de pièces et véhicules localisés à l’étranger sont exclus. Une GT d’époque dont la cylindrée n’est pas fournie reste libellée « Modèle non précisé ».

Les **onze sources utilisent Scrapling HTTP 0.5.2**, avec une session isolée par source : pages HTML et recherches JSON publiques, sans exécution JavaScript ni navigateur automatisé. Le tableau précise les données lues sur chaque site. Aucun compte, clé API ou abonnement à un service de scraping n’est nécessaire.

| Source | Périmètre | Collecte |
|---|---|---|
| [lesAnciennes](https://www.lesanciennes.com/annonces/voiture-collection/opel-gt/) | Annonces automobiles Opel GT, filtrées sur les véhicules d’époque situés en France | Lecture des données publiques des pages de résultats et de leur pagination. |
| Leboncoin | Voitures en France : Opel GT 1100, GT 1900 et GT/J d’époque, avec filtres Opel/GT et première immatriculation 1968–1976 | Scrapling HTTP : lecture des données publiques des pages de recherche, particuliers et professionnels réunis, filtres retournés et pagination contrôlés. |
| [Classic Number](https://www.classicnumber.com/opel-gt-collection-m-58-2648.html) | Opel GT d’époque ; seuls les véhicules situés en France sont conservés | Résultats publics et fiches des véhicules français pour la date originale et le lieu. |
| [Classic Trader](https://www.classic-trader.com/fr/voitures/recherche/opel/gt) | Opel GT ; filtrage strict sur le pays du véhicule et les modèles d’époque | Données structurées publiques Astro des résultats ; aucune consultation de profil vendeur. |
| [Car & Classic](https://www.carandclassic.com/fr/voitures/opel/gt) | Opel GT d’époque situées en France | Résultats et fiches publiques ; disponibilité, prix, date originale et pays contrôlés. |
| [Rétrocalage](https://www.retrocalage.com/annonces?q=Opel) | Offres de véhicules de collection Opel GT dans les départements français | Liste publique complète ; pièces et recherches de véhicules exclues. Lien vers la fiche publique de l’annonce. |
| [ParuVendu](https://www.paruvendu.fr/a/voiture-occasion/opel/gt/) | Opel GT d’époque localisées en France | Résultats paginés et fiches publiques ; exclusion des GT modernes et annonces étrangères. |
| [AutoScout24](https://www.autoscout24.fr/lst/opel/gt?atype=C&cy=F&fregfrom=1968&fregto=1976) | Opel GT 1968–1976 en France | Données structurées publiques des résultats, avec pays, année, prix et type de vendeur. |
| [CarJager](https://www.carjager.com/acheter/opel.html) | Opel GT d’époque dont l’emplacement de vente est en France | Catalogue et fiches publiques ; le pays d’origine du véhicule ne remplace pas son emplacement actuel. |
| [Pléthore Cars](https://www.plethorecars.fr/voiture-a-vendre) | Opel GT d’époque actives et situées en France | Recherche publique utilisée par le site, sans compte ni jeton privé ; annonces vendues exclues. |
| [Dyler](https://dyler.com/cars/opel) | Opel GT d’époque situées en France | Catalogue Opel public paginé, puis fiches des GT françaises ; devise affichée par la source conservée. |

Les sources cochées par défaut sont configurables avec `annonces.default_enabled_sources`, dans le fichier de configuration JSON ou dans l’onglet « Configuration » de l’administration :

```json
{
  "annonces": {
    "default_enabled_sources": [
      "lesanciennes",
      "leboncoin",
      "classicnumber",
      "classictrader",
      "carandclassic",
      "retrocalage",
      "paruvendu",
      "autoscout24",
      "carjager",
      "plethorecars",
      "dyler"
    ]
  }
}
```

Les onze sources sont cochées par défaut. La sélection standard des quatre sources de la version précédente est étendue aux onze sources lors de la mise à niveau ; une sélection personnalisée ou vide est conservée. Retirer un identifiant de cette liste laisse la source disponible, mais décochée à l’ouverture de la page ; une liste vide `[]` ne coche aucune source. Après modification, enregistrez la configuration puis utilisez « Appliquer et redémarrer ». Le bouton « Réinitialiser les filtres » rétablit cette sélection par défaut. Les cases filtrent uniquement l’affichage des annonces déjà enregistrées ; elles ne modifient ni les sources collectées ni la mise à jour automatique quotidienne à 2 h, heure de Paris.

Chaque source possède sa couleur dans les filtres, les cartes d’annonces et la carte géographique. Les prix restent dans leur devise d’origine. Une date de publication, un prix ou un type de vendeur absent de la source reste explicitement non précisé : la date d’immatriculation ou de collecte ne remplace pas la date de l’annonce. Une recherche complète sans véhicule correspondant est distinguée d’une erreur de collecte ; un refus d’accès ou une pagination incomplète conserve les données précédentes et signale le problème.

En bas de page, une carte OpenStreetMap rassemble et localise les petites annonces affichées, en suivant les filtres sélectionnés. Chaque repère reprend la couleur de la source et le numéro de l’annonce ; un clic affiche son récapitulatif (prix, modèle, année, lieu, date) et un lien vers l’annonce d’origine. Les positions correspondent au centre des communes, et les annonces dont le lieu n’a pas pu être résolu sont signalées sous la carte.

### Couples de serrage

- 61 valeurs issues du tableur embarqué ;
- filtrage par section et présence dans une vue ;
- correspondance bidirectionnelle entre la liste et les repères des vues éclatées ;
- trois vues nommées selon leur emplacement : suspension avant et direction (1), suspension avant et freins (2), direction (3) ;
- repères colorés par catégorie et mise en évidence du repère sélectionné ;
- volet « Pièces et couples » redimensionnable ou masquable ;
- téléchargement du PDF des couples, du fichier Excel et du PDF français de visserie ;
- conversion rappelée dans l’interface : `m·kg = N·m ÷ 9,80665`.

Les 61 valeurs restent inchangées. Les trois schémas disponibles ne couvrent pas toutes les pièces, notamment le moteur et la suspension arrière. Le bloc « Utilisation » décrit les correspondances et les commandes. La poignée placée sous les deux volets ajuste simultanément leur hauteur, à la souris ou au clavier ; ce réglage est mémorisé dans le navigateur. « Vue affichée » et « Pièces et couples » utilisent la même taille de titre.

### Numéros de série

Service accessible depuis la liste des services, avec le même en-tête, les mêmes commandes d’affichage, la même navigation et le même pied de page que les autres services. Il concerne les **Opel GT d’époque (1968–1973)**.

Le formulaire accepte le **numéro de châssis et/ou le numéro de moteur et/ou les inscriptions de la plaque constructeur**. Recopiez les préfixes et, pour la plaque, les lignes complètes avec leurs libellés. Les codes peinture et sellerie peuvent également être précisés dans deux champs séparés. Une plaque seule peut donc suffire si elle contient des indications exploitables. Aucun compte externe, abonnement, clé API ou téléchargement initial n’est nécessaire pour ce référentiel embarqué.

| Entrée | Informations exploitables | Limites |
|---|---|---|
| Châssis | Famille GT 1100 ou GT 1900, type 93 / 94 / 77 / 79, format américain 1973, destination lorsqu’elle est documentée et repères indicatifs de millésime pour certains types | Les seuils de millésime sont des estimations, parfois divergentes selon les sources. Le numéro ne donne ni les couleurs, ni une date de fabrication exacte ; le type 79 seul ne distingue pas une GT/J d’une GT/AL. |
| Moteur | Type 11SR / 19S / 19US, cylindrée, architecture et cohérence de famille avec le châssis | Une suite numérique sans préfixe n’identifie pas le moteur. Un type compatible ne prouve ni une provenance GT ni un montage d’origine sur ce véhicule. |
| Plaque constructeur | Châssis, type recopié et codes de peinture / sellerie identifiables ; vingt codes peinture et treize codes de sellerie documentés dans le référentiel | Les codes doivent être attribués à la bonne rubrique. Le code peinture **451 est blanc brillant**, tandis que le code sellerie **451 est noir**. Un numéro de plaque isolé ne permet pas de retrouver toutes les données d’usine. |

Le résultat distingue **code documenté, référence spécialiste, estimation, inscription recopiée, contradiction et information non déductible**, avec les sources correspondantes. Il ne valide pas l’authenticité d’une frappe, d’une plaque ou du véhicule. Les données incohérentes ne sont pas fusionnées silencieusement. Les couleurs décrivent les codes transcrits ; elles ne certifient pas l’état à la sortie d’usine ni l’état actuel après restauration. Les codes à deux lettres restent à confirmer selon le marché et le millésime. Aucune « phase » globale, date précise ou association d’origine moteur/châssis n’est inventée.

L’analyse s’effectue **dans le navigateur**, sans transmission des inscriptions au serveur, aux sources documentaires ou à une IA externe, sans stockage persistant ni historique des numéros. « Effacer les saisies et le résultat » remet le formulaire à zéro. L’accès à la page reste soumis à la session membre habituelle. Le référentiel est fourni dans `static/series/reference.json` et ne nécessite aucune tâche de synchronisation.

Les références consultables depuis la page comprennent la documentation Opel, les homologations FIA, les tableaux Opel GT Source et Suselbeek et une recherche spécialisée sur la sellerie (identifiée comme telle, avec ses limites). Pour une confirmation de peinture, sellerie, date ou moteur d’origine sur dossier, [Opel Classic propose des documents et certificats](https://www.opel-club-betreuung.de/clubeintrag/), selon les archives disponibles et dans le cadre d’une démarche distincte pouvant être payante. Le portail n’y envoie aucune demande.

### Fiche d’intervention

PDF A4 recto/verso à compléter, avec choix du véhicule 1900, 1100 ou GT/J, préparation de l’intervention, pièces utilisées, serrages appliqués et contrôles.

### Fiche d’inventaire

PDF A4 recto/verso de préparation du véhicule, des documents, de l’outillage, des pièces de rechange et du chargement avant déplacement.

### Administration

- édition contrôlée de `/etc/portail-entraide-opel-gt/config.json` ;
- éditeur JSON avec coloration syntaxique, numéros de ligne, ligne courante, parenthèses correspondantes et ascenseurs horizontal/vertical ;
- contrôle du serveur par socket Unix privilégié limité à une liste d’actions autorisées ;
- consultation des tâches de fond et des journaux ;
- état général avec badges bleus uniformes et statistiques avec couleurs sémantiques, pourcentages pertinents et drapeaux de pays ;
- graphique interactif de la RAM et de chaque cœur CPU détecté dans `/proc/cpuinfo` et `/proc/stat` ;
- fréquence de rafraîchissement du graphique réglable de 1 à 30 secondes ;
- onglet **Notifications** pour activer ntfy, régler ses identifiants et l’intervalle entre les envois.

## Matériel et système

### Minimum fonctionnel

- Linux 64 bits : Raspberry Pi OS, Debian ou Ubuntu Server ;
- architecture ARM64/AArch64 ou x86-64 ;
- processeur double cœur ;
- 4 Gio de RAM ;
- 16 Gio de stockage disponible ;
- accès Internet pour l’installation, l’authentification et les synchronisations.

### Configuration recommandée

- Raspberry Pi 5 avec 8 Gio de RAM et refroidissement actif ;
- SSD USB 3 ou NVMe de 64 Gio minimum plutôt qu’une carte microSD ;
- alimentation stable ;
- connexion Ethernet ;
- sauvegarde périodique avec `run_server.sh backup`.

Pour une indexation OCR plus rapide ou plusieurs utilisateurs simultanés, un mini-PC x86-64 avec quatre cœurs, 8 à 16 Gio de RAM et un SSD est préférable.

## Installation

```bash
unzip portail-entraide-opelgt-1.1.45.zip
cd portail-entraide-opelgt
chmod +x run_server.sh
sudo ./run_server.sh install
```

L’installation suit huit grandes étapes :

1. vérification de Linux et de l’architecture, puis saisie des réglages ntfy, du compte membre pour les bulletins et des options d’accès ;
2. préparation des paquets système ;
3. création du compte système non privilégié `opelgt` ;
4. installation des fichiers applicatifs ;
5. création des environnements Python et installation des dépendances verrouillées ;
6. installation de la configuration et des unités `systemd` ;
7. initialisation des données et des tâches de fond ;
8. définition du mot de passe administrateur et affichage des adresses d’accès.

La création des environnements Python peut prendre plusieurs minutes sur un Raspberry Pi.

À l’étape 7, les services lancent les collectes initiales en arrière-plan, y compris celle des bulletins. La fin du script n’attend pas la fin des téléchargements ni des OCR. Le terminal et le navigateur peuvent rester fermés ensuite ; les tâches se poursuivent côté serveur. Une mise à niveau conserve les PDF et les index déjà présents.

Lors de la copie vers `/opt`, les dates de modification situées dans le futur sont ramenées à l’heure courante du serveur pour éviter l’avertissement d’horodatage de `tar`. Les dates antérieures et les fichiers du répertoire source sont conservés.

Le nom du répertoire extrait et du dépôt public est `portail-entraide-opelgt`. Les chemins système installés sous `/opt`, `/etc` et `/var/lib` conservent le nom `portail-entraide-opel-gt` afin de préserver la compatibilité des installations existantes.

## Notifications ntfy (facultatif)

L’activation est proposée au début de `sudo ./run_server.sh install`. Les réglages restent modifiables dans **Administration → Notifications**, sans redémarrage.

| Réglage | Valeur à renseigner |
|---|---|
| Serveur | `https://ntfy.sh` par défaut, ou votre serveur ntfy HTTPS. |
| Sujet | Un nom long et imprévisible de votre choix, identique à l’abonnement créé dans l’application ntfy du téléphone. |
| Authentification | **Aucune** pour un sujet public ; sinon le jeton autorisé à publier, ou l’utilisateur et son mot de passe. |
| Intervalle entre deux envois | De **1 à 365 jours** ; `1` signifie au maximum un message toutes les 24 heures. |

Un sujet public ne nécessite pas de compte et n’est pas privé. Pour en contrôler l’accès, utilisez un sujet protégé avec les identifiants du serveur ntfy. Sur le téléphone, installez l’application ntfy, abonnez-vous au même serveur et au même sujet, puis autorisez ses notifications.

Le moniteur contrôle environ chaque minute la connexion Internet, le portail, les workers, le tunnel Cloudflare géré par le bundle et les erreurs des catalogues et des sources d’annonces. Il enregistre les incidents et leurs rétablissements, puis regroupe les événements en attente selon l’intervalle choisi. La file et la date du dernier envoi réussi persistent après redémarrage. Pendant une coupure Internet, les événements attendent le retour de la connexion ; une panne complète du serveur nécessite une surveillance externe.

Les champs de jeton et de mot de passe restent masqués et vides à l’ouverture. Pour conserver un secret, laissez son champ vide sans changer de mode d’authentification. Changer de mode retire l’ancien identifiant ; désactiver ntfy efface ses identifiants. Ils sont stockés dans le fichier de secrets protégé et ne sont jamais renvoyés au navigateur.

Les abonnements de la page Petites annonces ajoutent les nouveautés et baisses de favoris au même envoi regroupé. Ils sont désactivés par défaut et concernent les changements observés après l’abonnement. Le résumé attend la fin de la collecte, fusionne les changements en attente et n’est acquitté qu’après un envoi réussi. Sans changement, aucun résumé d’annonces n’est ajouté.

L’installation met un message de test en file. Pour en ajouter un manuellement :

```bash
sudo ./run_server.sh ntfy-test
```

Les tests respectent eux aussi la limite d’envoi. Un échec reste en attente. La désinstallation avec `--purge` arrête le moniteur et supprime ses réglages, ses secrets et sa file ; elle ne retire pas les messages déjà remis à ntfy ni les sauvegardes exportées.

Documentation : [ntfy — publication et authentification](https://docs.ntfy.sh/publish/).

## Cloudflare Tunnel (facultatif)

L’installateur peut publier le portail avec `cloudflared`, sans redirection de port sur le routeur. Dans le tableau de bord Cloudflare, ouvrez **Networking → Tunnels → votre tunnel → Overview → Add a replica → Linux**. Copiez le jeton de la commande `cloudflared service install` et saisissez-le dans l’installateur ; la saisie est masquée.

Configurez la route du tunnel vers `http://127.0.0.1:8080` et le CNAME proxifié du sous-domaine vers `<UUID-DU-TUNNEL>.cfargotunnel.com`. En cas d’erreur **1033**, vérifiez que cet UUID correspond au tunnel utilisé par `cloudflared`.

Le connecteur démarre avec la machine et utilise HTTP/2. Un contrôle indépendant chaque minute sonde le portail local et le connecteur ; après trois échecs consécutifs, il redémarre le service concerné, en respectant les arrêts volontaires. Lors d’une mise à niveau depuis une installation sans cette surveillance, répondez **oui** à l’option Cloudflare et saisissez le jeton existant.

La désinstallation arrête la surveillance puis le connecteur géré par le portail. Avec `--purge`, elle arrête et désactive également `cloudflared.service` pour les anciennes installations et signale explicitement tout échec. Le paquet et la définition globale du service restent installés.

## Commandes de `run_server.sh`

Chaque commande affiche un en-tête avec le nom du bundle, la version, l’auteur et l’action exécutée.

| Commande | Rôle |
|---|---|
| `sudo ./run_server.sh install` | Installe ou met à niveau le portail en conservant la configuration et les données existantes. |
| `sudo ./run_server.sh start` | Démarre les trois services applicatifs. |
| `sudo ./run_server.sh stop` | Arrête les services applicatifs. |
| `sudo ./run_server.sh restart` | Redémarre les services applicatifs. |
| `sudo ./run_server.sh status` | Affiche l’état des services, timers et du socket de contrôle. |
| `sudo ./run_server.sh health` | Interroge le point de santé `/api/health`. |
| `sudo ./run_server.sh ntfy-test` | Met un test ntfy en file, soumis à la limite d’envoi configurée. |
| `sudo ./run_server.sh logs [N]` | Suit les journaux locaux, avec éventuellement un nombre de lignes initiales. |
| `sudo ./run_server.sh set-admin-password` | Redéfinit le mot de passe administrateur et invalide les anciennes sessions. |
| `sudo ./run_server.sh retry-ocr` | Remet en file les PDF non indexés. |
| `sudo ./run_server.sh migrate` | Importe explicitement les données des anciens bundles. |
| `sudo ./run_server.sh backup [--output PATH]` | Sauvegarde les données, la configuration et les secrets. |
| `sudo ./run_server.sh restore ARCHIVE` | Restaure transactionnellement une sauvegarde complète. |
| `sudo ./run_server.sh cleanup` | Nettoie les fichiers temporaires et les anciens travaux. |
| `sudo ./run_server.sh apply-config` | Valide la configuration, actualise les timers puis redémarre le portail. |
| `sudo ./run_server.sh uninstall` | Désinstalle l’application en conservant configuration et données. |
| `sudo ./run_server.sh uninstall --purge` | Arrête et désactive aussi `cloudflared`, puis supprime l’application, les données, PDF, index, catalogues, caches, journaux, sauvegardes et le compte système. |

`system-update-execute` est une commande interne réservée à l’unité `systemd` de maintenance.

## Configuration

Fichier principal :

```text
/etc/portail-entraide-opel-gt/config.json
```

Secrets :

```text
/etc/portail-entraide-opel-gt/secrets.json
```

Données persistantes :

```text
/var/lib/portail-entraide-opel-gt/
```

Après une modification de la configuration principale, manuelle ou depuis l’administration :

```bash
sudo /opt/portail-entraide-opel-gt/run_server.sh apply-config
```

Sections principales :

- `server` : adresse d’écoute, port, URL publique et proxies de confiance ;
- `sessions` : durée avant déconnexion ;
- `authentication` : URLs du site membre, délais et limites de tentatives ;
- `admin` : activation, identifiant et taille des journaux ;
- `storage` : répertoire des données ;
- `bulletins` : OCR, réseau et taille maximale des PDF ;
- `pieces.scraping` : concurrence, limites réseau, fournisseurs désactivés et fournisseurs cochés par défaut ;
- `pieces.catalog_validation` : seuils de validation d’un nouveau catalogue ;
- `jobs` : concurrence et reprises des tâches de fond ;
- `annonces` : sources cochées par défaut et limites des collectes ;
- `maintenance` : fuseau, calendrier des catalogues, mises à jour système et nettoyage.

Un exemple complet est fourni dans `config.example.json`. Les secrets sont séparés dans `secrets.json` et ne doivent jamais être commités.

### Collecte des petites annonces avec Scrapling HTTP

Toutes les sources passent par le même client [Scrapling HTTP](https://scrapling.readthedocs.io/en/latest/fetching/static.html), version **0.5.2** verrouillée. Les collecteurs lisent leurs pages HTML, données structurées et recherches JSON publiques. Les sessions et cookies restent en mémoire pendant la collecte et sont fermés ensuite. Les requêtes vérifient les certificats HTTPS et restent sur l’hôte prévu ; les redirections externes et celles des recherches JSON sont refusées. Le client conserve la vérification de `robots.txt`, l’espacement des requêtes, les délais et la limite de taille des réponses. Les en-têtes sont générés par curl-cffi en cohérence avec le profil TLS, sans ajout d’un `Referer` Google artificiel. Le client conserve un profil stable pendant la collecte. Après un HTTP 403 sur une requête GET, il peut essayer successivement Chrome, Firefox 147 et Safari iOS 26.0, chacun dans une session isolée : trois profils au maximum par hôte et par collecte, sans recommencer les profils déjà refusés sur cet hôte. Le profil de la dernière collecte complète réussie est réutilisé en priorité lors des mises à jour suivantes. Les certificats HTTPS et les mêmes budgets de durée, de taille et de requêtes restent vérifiés lors des replis. Les refus 401/429, les requêtes POST et les réponses 403 accompagnées d’un en-tête `Retry-After` ne sont pas rejoués automatiquement. Une interdiction `robots.txt` arrête toujours la source.

Pour **Leboncoin**, Scrapling lit les données `__NEXT_DATA__` des pages publiques de recherche à la place du client `lbc` et de son API. Une recherche commune aux particuliers et professionnels combine les noms **Opel GT 1900**, **Opel GT 1100** et **Opel GT/J**, ainsi que GT-J, GTJ, GT J, GT Junior, GT1900, GT1100, 1.9/1,9 et 1.1/1,1. La catégorie voitures, la marque Opel, le modèle GT et la première immatriculation 1968–1976 sont contrôlés dans les filtres effectivement renvoyés par le site. Le filtrage local exclut les véhicules étrangers, GT modernes, autres modèles et pièces.

La pagination conserve ces filtres et suit le total de résultats et les pages réellement reçues, avec dédoublonnage des annonces. Les compteurs particuliers/professionnels et les anciens curseurs API ne servent pas à déterminer le nombre de pages. Les pages répétées, réponses inconnues et interruptions sont signalées ; les nouvelles observations et les anciennes annonces non revérifiées sont conservées. Seule une collecte complète actualise la date de dernière réussite. La collecte reste bornée en temps et en nombre de requêtes. `annonces.leboncoin.request_interval_seconds` espace les pages Leboncoin de deux secondes par défaut, avec une valeur autorisée de 2 à 30 secondes. Les anciennes options de configuration Leboncoin `impersonate` et `fallback_profiles` restent inutilisées ; le repli borné est partagé par les onze sources. L’intervalle Leboncoin s’applique aussi aux requêtes de repli.

Les dépendances Python sont installées automatiquement par `sudo ./run_server.sh install`. Le verrou inclut les bibliothèques nécessaires au transport HTTP de Scrapling, dont une dépendance d’import Patchright ; aucun navigateur n’est téléchargé ou lancé et aucune commande `scrapling install` ou `patchright install` n’est nécessaire. Ces paquets restent dans l’environnement Python du serveur et ne sont pas inclus dans le ZIP ou le dépôt GitHub.

La collecte fonctionne sans compte, sans service payant et sans intervention humaine. Un site peut néanmoins modifier son format ou refuser les requêtes de l’adresse IP du serveur : aucun client ne garantit un accès permanent à un site tiers. Le repli corrige les incompatibilités de profil HTTP ; il ne change pas l’adresse IP et ne franchit pas une authentification ou une interdiction de collecte. Ces échecs restent visibles et préservent les dernières données valides. Les journaux précisent le code HTTP réel, le chemin GET/POST refusé et le profil utilisé. Les signes de challenge Cloudflare ou de réponse DataDome sont signalés lorsqu’ils sont présents ; un simple 403 n’est pas assimilé à une preuve de blocage de l’adresse IP. Le fichier d’état de chaque source conserve aussi un bloc `transport` (profil, nombre de requêtes et de replis, dernière réponse), sans en-têtes, cookies, jetons, corps de réponse ou paramètres de requête. Le compte rendu exposé par le portail reprend ces métadonnées. L’API publique de recherche de Pléthore Cars partage les budgets de sa source. La consultation des annonces dans le portail, les sélections, la carte et la mise à jour quotidienne à 2 h restent identiques ; seul le clic sur une annonce ouvre sa fiche d’origine.

### Détection de la connexion Internet

L’indicateur commun aux pages est calculé côté serveur, et non à partir du seul état `navigator.onLine` du navigateur. Le contrôle combine :

- connexions TCP vers plusieurs destinations indépendantes ;
- résolution DNS de plusieurs domaines ;
- requêtes HTTPS légères ;
- `ping` ICMP lorsque la commande est disponible.

Une seule méthode réussie suffit à confirmer la connexion. Plusieurs échecs successifs sont nécessaires avant d’afficher un état hors ligne, et une courte période de grâce évite les faux négatifs provoqués par un délai DNS ou réseau transitoire.

## Mises à jour automatiques

### Bulletins

La première récupération est lancée par `sudo ./run_server.sh install`. Ensuite, la vérification des nouveautés a lieu **chaque dimanche à 02:00**, fuseau **Europe/Paris**, par les unités :

```text
portail-entraide-opel-gt-bulletins-update.service
portail-entraide-opel-gt-bulletins-update.timer
```

Le service utilise le compte membre saisi pendant l’installation. Les PDF absents ou modifiés sont téléchargés ; seuls les documents nouveaux, modifiés, non indexés ou nécessitant une nouvelle signature OCR sont mis en file d’indexation. Les autres PDF et leurs index sont réutilisés. Le worker OCR existant traite cette file indépendamment du navigateur.

Lors du passage à l’heure d’été, où 02:00 n’existe pas, la collecte du dimanche est rattrapée à 03:00. Le passage à l’heure d’hiver ne provoque pas de seconde collecte une fois l’échéance couverte.

Une nouvelle exécution de l’installation ne relance pas la collecte si une synchronisation réussie a déjà couvert l’échéance hebdomadaire. Un verrou empêche les collectes concurrentes. Le timer persistant rattrape une échéance manquée après un arrêt du serveur. Les connexions au portail ne modifient pas ce calendrier. L’état du traitement reste visible dans la liste des services et sur la page Bulletins.

```bash
systemctl list-timers portail-entraide-opel-gt-bulletins-update.timer
sudo journalctl -u portail-entraide-opel-gt-bulletins-update.service -n 100
```

Si l’authentification échoue, relancez `sudo ./run_server.sh install` pour remplacer les identifiants. La désinstallation arrête la collecte et désactive le timer. Avec `--purge`, les identifiants du compte de collecte, les PDF et leurs index sont supprimés ; les sauvegardes exportées restent à protéger séparément.

### Catalogues fournisseurs

Par défaut : lundi, mercredi et vendredi à 02:00, fuseau `Europe/Paris`.

```text
portail-entraide-opel-gt-catalog-update.timer
```

Une installation vierge met également en file une première récupération lorsqu’aucun catalogue exploitable n’est présent.

### Petites annonces

Tous les jours à **02:00**, fuseau **Europe/Paris**, par les unités :

```text
portail-entraide-opel-gt-annonces-update.timer
portail-entraide-opel-gt-annonces-update.service
```

Le timer est installé et activé par `sudo ./run_server.sh install`, y compris lors d’une mise à niveau. Cette commande lance également une collecte en arrière-plan, sans attendre sa fin. Les réglages de l’horaire des catalogues n’affectent pas celui des annonces. `Persistent=true` rattrape une échéance manquée après l’arrêt du serveur. Un verrou commun empêche deux collectes simultanées. La durée du service est limitée à quinze minutes et chaque source possède ses limites de requêtes et de durée.

Pour consulter la planification et les derniers résultats :

```bash
systemctl list-timers portail-entraide-opel-gt-annonces-update.timer
sudo journalctl -u portail-entraide-opel-gt-annonces-update.service -n 100
```

La désinstallation arrête la collecte éventuelle, désactive le timer et retire ses deux unités. Sans `--purge`, les annonces collectées sont conservées avec les autres données ; avec `--purge`, elles sont supprimées.

Les préférences par compte, numéros, historique des prix et cache des communes sont stockés dans le même répertoire de données des annonces : une mise à niveau les conserve et `uninstall --purge` les supprime. L’actualisation manuelle utilise le service systemd existant et le canal de contrôle installé ; en exécution autonome sans systemd, un processus séparé utilise le même verrou.

### Paquets système

Par défaut : mercredi à 00:00, puis redémarrage de la machine.

```json
{
  "maintenance": {
    "weekly_package_update_enabled": true,
    "weekly_package_update_day": "Wednesday",
    "weekly_package_update_time": "00:00"
  }
}
```

Le jour est écrit en anglais, de `Monday` à `Sunday`, et l’heure au format `HH:MM`. La planification est régénérée avec `apply-config`.

### Nettoyage

Le nettoyage quotidien est exécuté vers 03:30. Il supprime les fichiers temporaires et états obsolètes sans toucher aux catalogues valides ni aux PDF utiles.

## Sécurité et confidentialité

- services exécutés avec le compte système non privilégié `opelgt` ;
- configuration et secrets lisibles uniquement par `root` et le groupe de service ;
- mot de passe administrateur haché avec Argon2 ;
- politique de mot de passe : 16 caractères minimum, minuscule, majuscule, chiffre et caractère spécial ;
- cookies de session signés, durée configurable et révocation à la déconnexion ;
- protection CSRF sur les opérations d’écriture ;
- limitation des tentatives de connexion membre et administrateur ;
- accès HTTP membre limité au réseau local par défaut ;
- HTTPS requis depuis Internet ;
- en-têtes CSP, anti-framing, anti-MIME sniffing et `noindex` ;
- socket Unix privilégié limité aux commandes explicitement autorisées ;
- unités `systemd` renforcées ;
- les identifiants des connexions membres ne sont pas conservés ; seul le compte dédié aux collectes automatiques des bulletins est enregistré dans le fichier de secrets protégé ;
- exclusion des secrets, bases, journaux et données d’exécution par `.gitignore`.

Consultez également :

- [`SECURITY.md`](SECURITY.md) ;
- [`PRIVACY.md`](PRIVACY.md) ;
- [`docs/HTTPS.md`](docs/HTTPS.md) ;
- [`SCRAPING_POLICY.md`](SCRAPING_POLICY.md).

## Sauvegarde et restauration

Créer une sauvegarde :

```bash
sudo /opt/portail-entraide-opel-gt/run_server.sh backup
```

Choisir un fichier de destination :

```bash
sudo /opt/portail-entraide-opel-gt/run_server.sh backup --output /chemin/sauvegarde.tar.gz
```

Restaurer :

```bash
sudo /opt/portail-entraide-opel-gt/run_server.sh restore /chemin/sauvegarde.tar.gz
```

Les sauvegardes peuvent contenir des secrets. Elles doivent être conservées hors du dépôt GitHub et protégées par des permissions adaptées.

## Structure du dépôt

```text
portail-entraide-opelgt/
├── .github/                # CI GitHub Actions et Dependabot
├── app/                    # API, authentification, bulletins, catalogues, annonces et administration
├── docs/                   # documentation HTTPS et captures du README
├── resources/              # PDF, tableur et vues éclatées embarqués
├── scrapers/               # scrapers autonomes et harmonisés
├── static/                 # interfaces web ; series/ : formulaire et référentiel des numéros
├── systemd/                # services, socket et timers
├── tests/                  # tests automatisés
├── config.example.json
├── secrets.example.json
└── run_server.sh
```

## Développement et validation

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.lock
python -W error -m pytest -q
ruff check .
bash -n run_server.sh
```

La CI GitHub vérifie également :

- ShellCheck ;
- la syntaxe JavaScript avec Node.js ;
- les empreintes des dépendances verrouillées ;
- l’absence de secrets, bases et journaux d’exécution.

Les tests couvrent notamment l’authentification, les sessions, la configuration, les jobs, les catalogues, les scrapers, les annonces (modèles, France, pagination, tris, échecs et verrouillage), le déploiement, les documents embarqués et les interfaces communes. Les validations de cette version et les limites des essais réels sont détaillées dans [`VALIDATION.md`](VALIDATION.md).

## Licences

Le code du portail est distribué sous **GNU AGPL-3.0-only**. Voir [`LICENSE`](LICENSE).

Les principaux composants tiers et leurs licences sont recensés dans [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). PyMuPDF est distribué sous AGPL-3.0 ou licence commerciale Artifex ; la notice embarquée figure dans [`LICENSES/PyMuPDF.txt`](LICENSES/PyMuPDF.txt).

Le nom, le logo, les bulletins, les PDF, les photographies, les marques et les contenus éditoriaux restent la propriété de leurs titulaires respectifs et ne sont pas placés sous AGPL par la licence du code.

## Auteur

Nicolas Lermé — Entraide Opel GT — Copyright 2026 — Fabriqué avec amour ❤️
