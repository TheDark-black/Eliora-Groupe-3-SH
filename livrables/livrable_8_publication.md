# Livrable 8 : publication (groupe G3, SHS)

Livrable demandé : instance Skosmos fonctionnelle, documentation WIDOCO, exemples JSON-LD. Date de rédaction : 17/12/2026.

## 1. Métadonnées de publication du thésaurus (8a)

- Fichier ajouté : `thesaurus/eliora_g3_shs_metadata.ttl` ; script de fusion : `scripts/08a_fusion_metadonnees.py`.
- Le script fusionne l'export de VocBench (`eliora_g3_shs_vocbench.ttl`, 40 concepts, 319 triplets) avec les métadonnées, vérifie qu'aucun concept ne disparaît, et produit `thesaurus/eliora_g3_shs_final.ttl` (40 concepts, **362 triplets**, soit 43 triplets de métadonnées ajoutés).
- Métadonnées déclarées : licence CC BY 4.0, version 1.0.0, date de publication 2026-12-13, créateurs (3), éditeur (Université Joseph KI-ZERBO, département d'informatique), conformité à la norme SKOS (`dct:conformsTo`) et description DCAT (`dcat:Dataset` et `dcat:Distribution` en Turtle, lien vers le dépôt GitHub).
- Aucune adresse e-mail ni donnée personnelle autre que le nom des créateurs.

## 2. Publication dans Skosmos (8b)

- Installation locale avec Docker : trois conteneurs (Fuseki 6.2.0 avec index de recherche, cache Varnish, Skosmos), décrits dans `deployment/skosmos/README_deploiement_skosmos.md`. La configuration du thésaurus est dans `deployment/skosmos/config-docker-compose.ttl`.
- Le fichier `eliora_g3_shs_final.ttl` a été chargé dans le graphe `http://example.org/eliora/g3/vocab/shs/` : 362 triplets chargés (réponse de Fuseki : `"count" : 362`).
- L'instance répond à http://localhost:9090 et affiche le thésaurus avec ses concepts.
- Titre en français et en anglais ; langue par défaut : le français ; langues du contenu : français et anglais.
- Captures à joindre dans `livrables/captures_skosmos/` : page d'accueil, arbre déplié (Démographie), recherche (`migration`), un concept en français puis en anglais, fiche de Migration (définition et alignements).

## 3. Documentation de l'ontologie avec WIDOCO (8c)

- WIDOCO 1.4.26, Java 17.0.12 ; documentation générée dans `ontology/widoco/` (`index-fr.html`, `index-en.html`) ; commande et options dans `ontology/README_widoco.md`.
- La page s'affiche sans erreur.

## 4. Exemples JSON-LD schema.org (8d)

- Script : `scripts/08d_jsonld.py` ; sorties dans `graph/jsonld/` : `pub_13694.jsonld`, `pub_10750.jsonld`, `pub_9242.jsonld`, `pub_13193.jsonld`, `pub_13993.jsonld`, et la page d'exemple `page_progres_13694.html`.
- Chaque bloc décrit une publication (titre, résumé, langue, année, identifiants, auteurs anonymisés, mots-clés) et ses **sujets alignés** : un `DefinedTerm` par mot-clé qui correspond à un concept du thésaurus, avec les `sameAs` vers l'UNESCO, ELSST, RAMEAU et PACTOLS (`exactMatch`) et une propriété additionnelle pour les `closeMatch`.

| Publication | Discipline | Type | Sujets alignés |
|---|---|---|---|
| 13694 | Géographie | `Chapter` | Migration ; Crise sécuritaire (concept local) |
| 10750 | Histoire et archéologie | `ScholarlyArticle` | Colonisation ; Migration ; Haute-Volta |
| 9242 | Démographie | `ScholarlyArticle` (résumé en anglais) | Mortalité ; Mortalité des moins de 5 ans |
| 13193 | Langues et littératures | `ScholarlyArticle` | Éducation ; Ethnolinguistique |
| 13993 | Sociologie | `ScholarlyArticle` | Crise sécuritaire (concept local) ; Personnes déplacées internes |

Soit 11 sujets alignés pour 5 publications, dont 2 occurrences du concept local « Crise sécuritaire », sans équivalent externe.
- Validation : chaque bloc a été converti en triplets RDF par la bibliothèque `rdflib` pour vérifier qu'il est valide.
- Les identifiants d'auteurs sont les identifiants anonymes du corpus (aucun nom).
- Anomalie de données : le DOI de la publication 13193 (`10.64707/revstlsh.v41i2%20(1).2008`) contient un fragment `%20(1)` qui ressemble à une erreur de saisie dans ProGRES ; il est conservé tel quel.

## 5. Limites

- L'instance Skosmos est **locale** : elle n'est pas accessible sur internet.
- Les adresses du thésaurus (`example.org`) et de l'ontologie (`w3id.org/eliora/g3`, non enregistrée) ne se résolvent pas ; le thésaurus et l'ontologie n'utilisent pas le même espace de noms. L'enregistrement d'une adresse persistante et l'harmonisation sont prévus (livrable 7, plan d'amélioration).
- Le fichier publié dans Skosmos est celui de 362 triplets ; les améliorations préparées après l'évaluation FOOPS! (métadonnées répétées sur la ressource `owl:Ontology`, relations inverses `skos:narrower`) seront à appliquer, puis à recharger dans Skosmos (procédure « Mettre à jour le thésaurus » du README de déploiement).
- L'évaluation FOOPS! de la catégorie « Accessible » n'a pas pu être faite (fichier soumis) ; elle est à refaire sur une adresse publiée.
