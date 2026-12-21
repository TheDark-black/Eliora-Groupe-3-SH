# Livrable 3 : réutilisations et ajouts de l'ontologie ÉLIORA G3

Fichier : `ontology/eliora_g3.owl` (RDF/XML), IRI provisoire `http://example.org/eliora/g3/ontology`, version 0.1.
Raisonneur : HermiT, aucune incohérence détectée (2026-11-22).

## 1. Ontologies importées (owl:imports)

| Ressource | IRI importée | Rôle dans le projet | Licence |
|---|---|---|---|
| SKOS | http://www.w3.org/2004/02/skos/core | Concepts, schémas, libellés multilingues | © 2009 W3C. Spécification publiée par le W3C, donc sous la « Document License » du W3C d'après sa page de copyright (version non précisée ; la page de la spécification ne nomme pas la licence) |
| FOAF | http://xmlns.com/foaf/0.1/ | Agents (auteurs) | Creative Commons Attribution 1.0 (spécification FOAF) |
| W3C ORG | http://www.w3.org/ns/org | Laboratoires, UFR (optionnel, absent du corpus) | © W3C. Spécification publiée par le W3C, donc sous la « Document License » du W3C d'après sa page de copyright (version non précisée ; la page de la spécification ne nomme pas la licence) |
| PROV-O | http://www.w3.org/ns/prov-o | Provenance des alignements | © 2011-2013 W3C. Spécification publiée par le W3C, donc sous la « Document License » du W3C d'après sa page de copyright (version non précisée ; la page de la spécification ne nomme pas la licence) |
| FaBiO | http://purl.org/spar/fabio | Types de publications (article, communication), revue | Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/legalcode), version du 2026-11-09 (en-tête de la page de l'ontologie) |
| Dublin Core Terms | http://purl.org/dc/terms/ | Titre, résumé, date, créateur, sujet, langue, lieu | Creative Commons Attribution 4.0 (déclaration générale des documents DCMI, « sauf indication contraire ») |

Importée indirectement par FaBiO : FRBR (http://purl.org/spar/frbr).

Licences relevées sur les pages officielles le 2026-11-22. Pour SKOS, ORG et PROV-O, la page w3.org/copyright attribue la « Document License » aux documents du W3C ; elle ne précise pas la version, et les fichiers RDF du vocabulaire peuvent avoir une mention séparée (à vérifier dans l'en-tête du fichier si le rapport doit être précis). Reporter ce tableau dans le README.

## 2. Ajouts dans l'espace `progres:`

Principe du sujet : on ne crée une classe ou une propriété que si aucune ressource réutilisée ne convient.

| Ajout | Type | Justification |
|---|---|---|
| `progres:AuthorBlock` | Classe, sous-classe de `foaf:Agent` | L'identifiant du corpus (`auteur_bloc_…`) désigne un bloc d'auteurs anonymisé, pas une personne. `foaf:Person` serait inexact et poserait un risque de ré-identification. |
| `progres:discipline` | Propriété d'objet, image `skos:Concept` | Aucune propriété réutilisée ne distingue la discipline du sujet (`dcterms:subject`). Elle relie la publication au schéma de disciplines aligné sur OECD FORD. |

## 3. Limites et points à vérifier

- `progres:discipline` n'est pas déclarée sous-propriété de `dcterms:subject` : Dublin Core Terms n'est pas chargé comme propriété d'objet dans Protégé.
- Aucun domaine n'est déclaré pour `progres:discipline` : il sera contrôlé par les formes SHACL de l'étape 7.
- L'IRI de l'ontologie est provisoire et sera remplacée avant la publication (étape 8).
- Les liens `dcterms:spatial` (lieux) et `dcterms:language` (langues) sont utilisés dans les données, sans classe dédiée dans l'ontologie.
