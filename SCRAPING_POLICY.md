# Politique de collecte des catalogues

Le comparateur interroge uniquement les fournisseurs explicitement configurés pour les pièces Opel GT.

Principes appliqués :

- User-Agent identifiable ;
- respect de `robots.txt` lorsqu’il est pertinent ;
- limitation du débit, du parallélisme, des tentatives et des délais ;
- arrêt contrôlé en cas de maintenance, congés ou indisponibilité ;
- absence de contournement d’un mécanisme d’accès ;
- conservation du dernier catalogue valide lors d’un échec ;
- archivage des snapshots acceptés pour l’historique des prix ;
- liens vers les pages fournisseurs plutôt que redistribution de leurs contenus complets.

Le portail n’est affilié ni à Opel ni aux fournisseurs référencés. Les prix, disponibilités, textes, photographies et marques appartiennent à leurs titulaires et doivent être vérifiés sur le site marchand avant achat.

## Petites annonces

Les onze sources utilisent le transport HTTP de Scrapling, sans exécution JavaScript. Les pages et recherches JSON publiques restent propres à chaque site, avec filtrage des Opel GT d’époque en France, contrôles de pagination et de liens, sessions isolées, limites de débit, de taille et de durée. Les contrôles `robots.txt` du client public sont conservés. Les refus HTTP arrêtent la source ; une collecte incomplète préserve les annonces déjà connues et n’est pas annoncée comme une réussite complète.
