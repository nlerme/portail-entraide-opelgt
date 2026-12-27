# Composants tiers

Le bundle installe les versions verrouillées dans `requirements-web.lock` et `requirements-ocr.lock`.

| Composant | Version | Licence principale |
|---|---:|---|
| FastAPI | 0.128.2 | MIT |
| Starlette | 0.50.0 | BSD-3-Clause |
| Uvicorn | 0.48.0 | BSD-3-Clause |
| Pydantic | 2.13.4 | MIT |
| Scrapling | 0.5.2 | BSD-3-Clause |
| BrowserForge | 1.2.4 | Apache-2.0 |
| Apify Fingerprint Datapoints | 0.17.0 | Apache-2.0 |
| Patchright (dépendance d’import, aucun navigateur utilisé) | 1.64.4 | Apache-2.0 |
| lxml | 6.2.1 | BSD-3-Clause et licences de ses composants |
| cssselect | 1.6.0 | BSD-3-Clause |
| orjson | 3.13.0 | MPL-2.0 AND (Apache-2.0 OR MIT) |
| tld | 0.13.2 | MPL-1.1 OR GPL-2.0-only OR LGPL-2.1-or-later |
| w3lib | 2.6.0 | BSD-3-Clause |
| pyee | 14.0.0 | MIT |
| greenlet | 3.5.6 | MIT AND PSF-2.0 |
| frostwork | 0.2.2 | Apache-2.0 |
| curl-cffi | 0.17.0 | MIT (composants embarqués sous leurs licences respectives) |
| Requests | 2.32.5 | Apache-2.0 |
| Beautiful Soup | 4.14.3 | MIT |
| Argon2-cffi | 25.1.0 | MIT |
| PyMuPDF | 1.26.7 | AGPL-3.0 ou licence commerciale Artifex |
| PDF.js (`pdfjs-dist`, build legacy) | 6.4.299 | Apache-2.0 |
| Leaflet | 1.9.4 | BSD-2-Clause |
| pytesseract | 0.3.13 | Apache-2.0 |
| Pillow | 12.2.0 | HPND |
| OpenCV Python Headless | 4.13.0.92 | Apache-2.0 |
| NumPy | 2.3.5 | BSD-3-Clause |
| QR Code generator library (Project Nayuki, JavaScript embarqué) | empreinte dans `UPSTREAM.json` | MIT |

Tesseract OCR et ses données linguistiques sont installés par le gestionnaire de paquets du système et conservent leurs propres licences.

La carte des petites annonces embarque [Leaflet 1.9.4](https://leafletjs.com/) dans `static/vendor/leaflet-1.9.4/`, avec sa licence BSD-2-Clause. `UPSTREAM.json` conserve la provenance npm, l’intégrité SHA-512 du paquet et les SHA-256 des fichiers distribués. Les tuiles visibles proviennent d’[OpenStreetMap](https://www.openstreetmap.org/copyright), avec attribution et licence ODbL des données ; elles ne sont ni préchargées ni distribuées dans le bundle. La localisation des communes utilise l’API publique Découpage administratif, distincte du service Nominatim.

La correspondance entre noms et codes des départements, utilisée pour les nouvelles sources d’annonces, provient de l’[API publique Découpage administratif](https://geo.api.gouv.fr/decoupage-administratif), sous Licence Ouverte 2.0. Le fichier `resources/annonces/marketplace_departments.json` indique l’URL de la réponse et sa date de consultation. Les photos et textes des annonces restent sur les sites de leurs titulaires ; aucune archive d’annonces ni donnée de contact n’est distribuée.

Ce tableau est informatif. Les métadonnées et textes de licence fournis par chaque paquet restent la référence. Le fichier `LICENSES/PyMuPDF.txt` reproduit la mention de licence distribuée avec PyMuPDF.

Les onze collecteurs de petites annonces utilisent [Scrapling](https://github.com/D4Vinci/Scrapling), copyright Karim Shoair, installé depuis PyPI avec ses dépendances HTTP verrouillées. Leur code et leurs paquets ne sont pas recopiés dans cette archive. Patchright est requis à l’import par cette version de Scrapling ; aucune collecte ne lance de navigateur. Les textes de licence installés avec ces paquets restent applicables.

La visionneuse des bulletins embarque [PDF.js](https://mozilla.github.io/pdf.js/), version `pdfjs-dist` 6.4.299, dans `static/vendor/pdfjs-6.4.299/`. Le fichier `LICENSE` de ce répertoire contient sa licence Apache-2.0. Les notices des polices, CMaps et décodeurs sont conservées dans leurs sous-répertoires. `UPSTREAM.json` indique la source npm, son intégrité SHA-512 et les empreintes SHA-256 des fichiers distribués. Aucune ressource PDF.js ne provient d’un CDN pendant la consultation.

Les QR codes des connexions utilisent la [bibliothèque de Project Nayuki](https://www.nayuki.io/page/qr-code-generator-library), distribuée avec sa notice MIT en tête de `static/vendor/qrcodegen/qrcodegen.js`. `UPSTREAM.json` conserve son URL et son SHA-256. Aucune adresse n’est transmise à un générateur externe.

Le logo Opel historique est une reproduction vectorielle du modèle de 1964, vérifié contre l’image des [archives Opel](https://www.opelpost.com/03/2019/opel-signs-of-the-times/). Le fichier `static/common/opel-classic.source.json` précise la provenance de la reproduction et son empreinte. Le dessin géométrique et le nom Opel restent associés à la marque de leur titulaire.

## Référentiel des numéros de série

`static/series/reference.json` contient des correspondances factuelles de types et de codes Opel GT, avec pour chaque entrée ses références documentaires. Les liens renvoient à des documents Opel, homologations FIA, tableaux de spécialistes et à une recherche de propriétaire sur la sellerie. Leurs auteurs et titulaires conservent leurs droits sur les documents, photographies et textes ; ceux-ci ne sont pas redistribués dans ce nouveau service. Le code de décodage local est propre au portail. Les correspondances de sellerie issues de recherches de spécialistes sont identifiées et ne sont pas présentées comme un certificat constructeur.
