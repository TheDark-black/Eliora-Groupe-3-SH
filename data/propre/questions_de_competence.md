# Questions de compétence – G3 SHS (livrable 1)

Chaque question doit pouvoir être traduite en requête SPARQL à l'étape 6.
Type : **M** = métadonnée simple, **T** = thématique, **H** = exploite la hiérarchie
d'un référentiel externe (UNESCO, ELSST, Glottolog, FORD…), **C** = mesure de couverture
(répond à la question de recherche).

| N° | Question | Type | Données nécessaires |
|---|---|---|---|
| 1 | Combien de publications par discipline et par année, selon le schéma de disciplines aligné sur OECD FORD ? | M | discipline, année, schéma FORD |
| 2 | Quelles publications portent sur la sécurité ou les conflits armés (crise sécuritaire, terrorisme, insécurité) au Burkina Faso, par année ? | H | mots-clés alignés, hiérarchie « conflits / sécurité » |
| 3 | Quelles publications traitent de migration, y compris ses sous-notions (déplacés internes, mobilité), et dans quelles disciplines ? | H | mots-clés alignés, hiérarchie « migration » |
| 4 | Quelles publications abordent l'éducation (scolarisation, décrochage, apprentissage), et comment leur nombre évolue-t-il par année ? | H | mots-clés alignés, hiérarchie « éducation » |
| 5 | Quelles publications portent sur le genre ou la santé de la reproduction (contraception, mariage, veuvage) ? | T | mots-clés alignés |
| 6 | Quelles publications portent sur une langue nationale (mooré, dioula, fulfulde, nĩnkãrɛ…) et laquelle ? | T | langue (Glottolog / ISO 639-3) |
| 7 | Quelles publications ont pour terrain d'étude un lieu donné (Ouagadougou, Perkoa, Côte d'Ivoire…) ? | T | lieux (GeoNames) |
| 8 | Quels mots-clés sont partagés par des publications de disciplines différentes ? | T | mots-clés, disciplines |
| 9 | Quelle part des mots-clés est alignée sur chaque référentiel (UNESCO, ELSST, RAMEAU, Pactols, Wikidata), selon la langue du mot-clé (français, anglais, langue nationale) ? | C | alignements, langue |
| 10 | Quels mots-clés fréquents ne sont couverts par aucun référentiel international ? | C | alignements, fréquences |

## Remarques sur la version du binôme (3_Questions_de_Compétences.docx)

- Les questions 1, 3, 8 sont de simples lectures de métadonnées (« publications d'une discipline », « mots-clés d'une publication », « publications d'une année ») : elles ne justifient pas un graphe sémantique. Elles sont regroupées dans la question 1 ci-dessus.
- Aucune question n'exploite la hiérarchie d'un référentiel externe, alors que l'étape 6 exige au moins deux requêtes de ce type : d'où les questions 2, 3 et 4.
- Aucune question ne porte sur la couverture par les référentiels ni sur la langue, qui est pourtant la question de recherche du projet : d'où les questions 9 et 10.
- La question 7 (« quels auteurs sont associés à une publication ») est peu utile : dans `corpus_G3.csv`, chaque fiche n'a qu'un seul identifiant `auteur_bloc_…`, qui désigne un bloc d'auteurs et non une personne.
- La question 9 (« publications qui abordent un même thème ») est trop vague pour devenir une requête.
