# ÉLIORA – Groupe G3 (Sciences humaines et sociales)

Mini-projet « vocabulaires et ontologies FAIR sur la base de ProGRES » (UJKZ, M2 ILSII).
Question de recherche : dans quelle mesure les vocabulaires et ontologies internationaux
couvrent-ils la production scientifique SHS d'une université sahélienne, selon la langue ?

Auteurs : BELEMBOULLI Massahouda, ZOUGMORE Hubertine, KABORE Moise.

Disciplines ProGRES du groupe : Sociologie, Géographie, Histoire et archéologie,
Langues et littératures, Sciences de l'éducation, Démographie (300 publications, 50 par discipline).

## Structure du dépôt

| Dossier | Contenu |
|---|---|
| `data/brut/` | CSV fournis par l'enseignant. **Non versionné** (peut contenir des noms d'auteurs). |
| `data/propre/` | Corpus nettoyé et anonymisé, statistiques, journal des corrections, questions de compétence. |
| `ontology/` | Ontologie d'application `eliora_g3.owl`, Livrable 2 corrigé, schéma du modèle, réutilisations et ajouts, formes SHACL (graphe et thésaurus). |
| `thesaurus/` | Alignements (`alignements.csv`), tableau d'alignement sur 100 mots-clés (`tableau_alignement_G3_final.csv`), feuilles d'annotation, thésaurus (export VocBench `eliora_g3_shs_vocbench.ttl`, version finale avec métadonnées `eliora_g3_shs_final.ttl`), rapports de contrôle (`rapport_thesaurus.txt`, `rapport_qskos.txt`). |
| `graph/` | Données RDF, alignements RDF, requêtes SPARQL et résultats, rapports. |
| `publication/` | Documentation WIDOCO de l'ontologie (`widoco/`), description DCAT (`dcat_eliora_g3.ttl`), métadonnées du thésaurus, exemples JSON-LD (`jsonld/`). |
| `livrables/` | Livrables Word par étape (Livrable 5 : alignement). |
| `paper/` | Article (docx, pdf) et support de soutenance. |
| `scripts/` | Scripts Python de chaque étape. |
| `outils/` | Outils téléchargés (qSKOS). **Non versionné.** |

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Java est nécessaire pour qSKOS et WIDOCO.

## Reproduire les résultats

Toutes les commandes se lancent depuis la racine du dépôt.

```bash
# Étape 1 : nettoyer et analyser le corpus
python scripts/01_nettoyage.py data/brut/corpus_G3.csv data/propre

# Étape 6a : produire le graphe RDF (graph/eliora_g3_data.ttl)
python scripts/06_rdf.py data/propre graph

# Étape 5 : transformer les alignements en triplets SKOS (graph/eliora_g3_alignements.ttl)
python scripts/05_alignements.py thesaurus/alignements.csv graph

# Étape 6b : requêtes SPARQL Q1 à Q10 (graph/requetes/, graph/resultats/)
python scripts/06b_sparql.py graph

# Étape 6c : requêtes Q11 et Q12 sur la hiérarchie du Thésaurus de l'UNESCO
# (télécharger d'abord https://vocabularies.unesco.org/exports/thesaurus/latest/unesco-thesaurus.ttl
#  dans thesaurus/ ; le fichier n'est pas versionné)
python scripts/06c_hierarchie_unesco.py graph thesaurus/unesco-thesaurus.ttl

# Étape 4 : enrichir l'export VocBench (libellés SKOS-XL -> skos:prefLabel, concepts alignés, métadonnées)
python scripts/04b_enrichir_thesaurus.py thesaurus/eliora_g3_shs.ttl thesaurus/alignements.csv thesaurus/eliora_g3_shs_enrichi.ttl

# Étape 5 : compléter le tableau d'alignement (100 mots-clés) par libellés exacts
python scripts/05b_completer_unesco.py thesaurus/tableau_alignement_G3_fusionne.csv thesaurus/unesco-thesaurus.ttl
python scripts/05e_completer_referentiel.py ELSST thesaurus/ELSST_R7.rdf     # fichier non versionné

# Étape 5 : validation manuelle (50 correspondances tirées au hasard) et accord entre annotateurs
python scripts/05c_feuille_annotation.py       # crée annotation_A.csv et annotation_B.csv
python scripts/05d_kappa.py                    # kappa de Cohen entre A et B

# Étape 7 : validation SHACL du graphe (graph/rapport_shacl.txt)
python scripts/07_shacl.py graph ontology/eliora_g3_shapes.ttl

# Étape 7 : contrôle SHACL et structure du thésaurus final (thesaurus/rapport_thesaurus.txt)
python scripts/07b_shacl_thesaurus.py thesaurus/eliora_g3_shs_final.ttl ontology/eliora_g3_thesaurus_shapes.ttl

# Étape 7 : qualité SKOS avec qSKOS (outils/ : jar téléchargé, non versionné)
java -jar "outils/qSKOS-cmd (1).jar" analyze -dc bl thesaurus/eliora_g3_shs_vocbench.ttl -o thesaurus/rapport_qskos.txt

# Étape 8 : aligner les fichiers de téléchargement WIDOCO sur l'ontologie
python scripts/08b_serialisations_widoco.py ontology/eliora_g3.owl publication/widoco
```

Pour consulter la documentation WIDOCO en local :
`cd publication/widoco`, puis `python -m http.server 8000`, puis ouvrir `http://localhost:8000/index-en.html`.

Ordre à respecter : 1, puis 6a, puis 5, puis 6b, 6c et 7 ; l'étape 4 (04b, 07b) vient après l'export VocBench.

## Résultats principaux

| Indicateur | Valeur |
|---|---|
| Publications | 300 |
| Couples publication–mot-clé | 1 386 |
| Mots-clés distincts | 1 068 (930 n'apparaissent qu'une fois) |
| Triplets du graphe (données) | 8 375 |
| Alignements dans le graphe | 86 (30 mots-clés testés ; couverture UNESCO / RAMEAU / ELSST / PACTOLS : 26/30, 25/30, 19/30, 16/30) |
| Alignement étendu (100 mots-clés les plus fréquents) | UNESCO 52 %, ELSST 38 %, RAMEAU 36 %, PACTOLS 26 % ; 66 mots-clés avec au moins une correspondance, 13 dans les quatre référentiels, 34 sans correspondance |
| Contrôle manuel (50 correspondances au hasard, 2 annotateurs) | accord 96 %, kappa de Cohen 0,83 ; annotateur A : 44 correctes, 6 proches ; annotateur B : 43 correctes, 6 proches, 1 fausse |
| Violations SHACL sur les données réelles | 0 |
| Thésaurus SHS (version finale) | 40 concepts (6 disciplines, 27 mots-clés alignés, 7 concepts locaux), 362 triplets, 77 `exactMatch`, 11 `closeMatch`, 8 définitions, 2 niveaux de hiérarchie, 0 violation SHACL |
| qSKOS (thésaurus) | 26 contrôles sur 28 réussis (voir limites) |
| Score FOOPS! de l'ontologie `eliora_g3.owl` | 90 % (Findable 2,83/4, Interoperable 3/3, Reusable 7,67/8, Accessible 0) |
| Publication | WIDOCO (licence CC BY 4.0), DCAT, 5 exemples JSON-LD, thésaurus consultable dans Skosmos |

## Règles du projet

- Aucune donnée personnelle publiée : seuls les identifiants anonymes d'auteurs (`auteur_bloc_…`) sont conservés.
- Les licences des vocabulaires réutilisés sont vérifiées et citées (tableau ci-dessous).
- L'IRI de l'ontologie est `https://w3id.org/eliora/g3` (version `/0.1`), format reconnu comme persistant mais non enregistré ; les termes et les données gardent les IRI provisoires `http://example.org/eliora/g3/…`, à remplacer avant publication.

## Ressources réutilisées et licences

Relevées sur les pages officielles le 2026-11-22.

| Ressource | IRI importée | Rôle dans le projet | Licence |
|---|---|---|---|
| SKOS | http://www.w3.org/2004/02/skos/core | Concepts, schémas, libellés multilingues | Licence des documents du W3C (version non précisée par la page du vocabulaire) |
| FOAF | http://xmlns.com/foaf/0.1/ | Agents (auteurs) | Creative Commons Attribution 1.0 |
| W3C ORG | http://www.w3.org/ns/org | Laboratoires, UFR (optionnel) | Licence des documents du W3C (version non précisée) |
| PROV-O | http://www.w3.org/ns/prov-o | Provenance des alignements | Licence des documents du W3C (version non précisée) |
| FaBiO | http://purl.org/spar/fabio | Types de publications, revue | Creative Commons Attribution 4.0 |
| Dublin Core Terms | http://purl.org/dc/terms/ | Titre, résumé, date, sujet, langue | Creative Commons Attribution 4.0 |

Référentiels de mots-clés testés (étape 2) :

| Référentiel | Licence | Remarque |
|---|---|---|
| Thésaurus de l'UNESCO | CC BY-SA 3.0 IGO | Utilisé pour la hiérarchie (Q11, Q12) |
| ELSST | CC BY-SA 4.0 | Version 7 (septembre 2026), fichier RDF/XML téléchargé |
| RAMEAU (BnF) | Licence Ouverte | |
| PACTOLS (Frantiq) | ODbL | Licence à vérifier |

## Limites connues

- Le graphe et le thésaurus reposent sur 30 mots-clés alignés (86 alignements). L'extension à 100 mots-clés est mesurée dans le tableau d'alignement, mais n'est pas encore versée dans le graphe.
- Validation : seul un échantillon de 50 correspondances est validé par deux annotateurs (kappa 0,83) ; 28 correspondances ajoutées automatiquement (UNESCO, ELSST) restent à valider. Le sujet demande 200 mots-clés ; nous en avons 100.
- ELSST, RAMEAU et PACTOLS : taux possiblement sous-estimés (RAMEAU et PACTOLS complétés seulement par les alignements déjà vérifiés ; pas de fichier PACTOLS ni RAMEAU téléchargé).
- Les requêtes Q2 à Q7 filtrent les libellés par expression régulière et peuvent contenir des faux positifs.
- Thésaurus : 40 concepts, 8 définitions, aucun libellé en langue nationale ; les définitions et traductions sont une proposition non validée par des experts.
- qSKOS : deux contrôles échouent. « Unidirectionally Related Concepts » (34 `skos:broader` sans `skos:narrower` et correspondances externes, soit 122 alertes) : limite assumée, un script optionnel `04c_ajouter_narrower.py` existe. « No Common Languages » : cause non identifiée.
- FOOPS! : le volet « Accessible » vaut 0, car l'ontologie n'est pas publiée en ligne.
- IRI des termes et des données provisoires (`example.org`).
- Docker n'est pas installé sur nos machines ; les outils fondés sur des conteneurs ne sont pas déployés par nous.

## Avancement

- [x] Étape 0 : dépôt et environnement
- [x] Étape 1 : analyser le corpus
- [x] Étape 2 : inventorier et choisir les ressources
- [x] Étape 3 : ontologie d'application (Protégé)
- [x] Étape 4 : thésaurus SKOS de 40 concepts (VocBench), contrôlé par SHACL ; libellés en langues nationales non faits
- [x] Étape 5 : alignement sur 100 mots-clés ; 50 correspondances validées par deux annotateurs (kappa 0,83) ; validation des 200 mots-clés du sujet non faite
- [x] Étape 6 : graphe RDF et SPARQL
- [x] Étape 7 : SHACL (graphe et thésaurus), FOOPS! (90 %), qSKOS (26/28)
- [x] Étape 8 : WIDOCO, DCAT, JSON-LD, Skosmos
- [~] Étape 9 : article de 8 pages rédigé ; support de soutenance à préparer
