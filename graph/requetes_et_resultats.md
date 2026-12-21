# Requêtes SPARQL et résultats (G3)
Graphe : `eliora_g3_data.ttl` (8461 triplets).
## Q1. Combien de publications par discipline et par année ?

Fichier : `requetes/q01_publications_par_discipline_et_annee.rq` ; résultat : `resultats/q01_publications_par_discipline_et_annee.csv` (15 ligne(s)).

```sparql
# Les disciplines sont celles de ProGRES ; elles seront remplacées par le schéma aligné sur OECD FORD.
SELECT ?discipline ?annee (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p progres:discipline ?d ;
     dcterms:issued ?annee .
  ?d skos:prefLabel ?discipline .
}
GROUP BY ?discipline ?annee
ORDER BY ?discipline ?annee
```
| discipline | annee | nb_publications |
| --- | --- | --- |
| Démographie | 2025 | 33 |
| Démographie | 2026 | 17 |
| Géographie | 2025 | 31 |
| Géographie | 2026 | 19 |
| Histoire & Archéologie | 2024 | 15 |
| Histoire & Archéologie | 2025 | 28 |
| Histoire & Archéologie | 2026 | 7 |
| Langues et littératures | 2025 | 28 |
| Langues et littératures | 2026 | 22 |
| Sciences de l'éducation | 2023 | 14 |

## Q2. Quelles publications portent sur la sécurité ou les conflits armés, par année ?

Fichier : `requetes/q02_securite_et_conflits.rq` ; résultat : `resultats/q02_securite_et_conflits.csv` (33 ligne(s)).

```sparql
# APPROXIMATION : filtre sur les libellés. Après alignement, remplacer le FILTER par :
#   ?c skos:broader* <concept UNESCO ou ELSST « conflits / sécurité »>
SELECT DISTINCT ?annee ?id ?titre ?mot_cle
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:issued ?annee ;
     dcterms:identifier ?id ;
     dcterms:title ?titre .
  FILTER(!STRSTARTS(STR(?id), "http"))
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "sécurit|terroris|conflit|guerre|violence|extrémis|insurrection|armé", "i"))
  # exclut les guerres historiques (faux positifs repérés dans les résultats)
  FILTER(!REGEX(STR(?mot_cle), "mondiale|grande guerre|violences? (faite|physique|sexuelle|émotionnelle)", "i"))
}
ORDER BY ?annee ?id
```
| annee | id | titre | mot_cle |
| --- | --- | --- | --- |
| 2024 | 10751 | Les P.D.I. dans la crise sécuritaire au Burkina Faso : évolution numérique, places et rôle | crise sécuritaire |
| 2024 | 10757 | Les zones frontalières du Burkina Faso : Fondements des mobilités des transfrontaliers et  | terrorisme |
| 2024 | 9131 | COMMENT ASSURER DE MANIERE EFFICACE LA CONTINUITE EDUCATIVE DANS LES ZONES A FORT DEFI SEC | zones à fort défi sécuritaire |
| 2024 | 9180 | Insécurité collective au Burkina Faso. Une crise sécuritaire ou une crise de société ? L’a | terrorisme |
| 2024 | 9180 | Insécurité collective au Burkina Faso. Une crise sécuritaire ou une crise de société ? L’a | insécurité |
| 2024 | 9832 | Analyse des défis de la scolarisation des élèves vivant dans des zones exposées à la viole | violence |
| 2025 | 11071 | La guerre chez les Moose de Waogdgo (Ouagadougou) Burkina Faso | guerre |
| 2025 | 11370 | ANALYSE DE LA RÉSILIENCE SCOLAIRE DES ÉTUDIANTS BURKINABÈ FACE À L’INSÉCURITÉ | crise sécuritaire |
| 2025 | 11608 | Émergence et discours du groupe terroriste Ansarul islam au Burkina Faso de 2012 à 2017 | terrorisme |
| 2025 | 11608 | Émergence et discours du groupe terroriste Ansarul islam au Burkina Faso de 2012 à 2017 | violence |

## Q3. Quelles publications traitent de migration (y compris déplacés internes, mobilité), par discipline ?

Fichier : `requetes/q03_migration.rq` ; résultat : `resultats/q03_migration.csv` (38 ligne(s)).

```sparql
# APPROXIMATION par libellés. Après alignement : ?c skos:broader* <concept « migration »>.
SELECT DISTINCT ?discipline ?id ?titre ?mot_cle
WHERE {
  ?p dcterms:subject ?c ;
     progres:discipline ?d ;
     dcterms:identifier ?id ;
     dcterms:title ?titre .
  FILTER(!STRSTARTS(STR(?id), "http"))
  ?d skos:prefLabel ?discipline .
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "migrat|déplacé|deplace|mobilit|réfugi|refugi|exode|diaspora", "i"))
}
ORDER BY ?discipline ?id
```
| discipline | id | titre | mot_cle |
| --- | --- | --- | --- |
| Démographie | 11606 | The migration experience and mental health in the context of insecurity: evidence from Bur | forced migration |
| Démographie | 11715 | Profil sociodémographique des personnes déplacées internes de Kaya et de Kongoussi (Burkin | personnes déplacées internes |
| Démographie | 13196 | L’immigration transfrontalière des femmes au Burkina Faso | burkina faso femme migration |
| Démographie | 14340 | Vivre au-delà d’ici: aperçu des connexions translocales de la migration au Burkina Faso | migration |
| Démographie | 14654 | LES INÉGALITÉS EN MATIÈRE DE TRANSFERTS DE FONDS ET LEURS RÉPERCUSSIONS SUR LES CONDITIONS | migration |
| Géographie | 12488 | AMENAGEMENT HYDRO-AGRICOLE ET DYNAMIQUE DU FRONT PIONNIER AGRICOLE DANS LE SOUS BASSIN VER | migration agricole |
| Géographie | 13102 | Aménagement hydro-agricole et dynamique du front pionnier agricole dans le sous bassin ver | migration agricole |
| Géographie | 13164 | La mobilité urbaine dans la ville de Pô au Burkina Faso | mobilité |
| Géographie | 13694 | Migration du Burkina Faso vers l’Europe dans un contexte de crise sécuritaire | migration |
| Géographie | 14637 | Urban resilience under pressure: Forced displacement, territorial reconfiguration and the  | urban mobility |

## Q4. Quelles publications abordent l'éducation (scolarisation, apprentissage…), par année ?

Fichier : `requetes/q04_education.rq` ; résultat : `resultats/q04_education.csv` (4 ligne(s)).

```sparql
# APPROXIMATION par libellés. Après alignement : ?c skos:broader* <concept UNESCO « Éducation »>.
SELECT ?annee (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:issued ?annee .
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "éducati|educati|enseignement|scolari|apprentissage|formation|élève|eleve|école|ecole|pédagog|pedagog", "i"))
}
GROUP BY ?annee
ORDER BY ?annee
```
| annee | nb_publications |
| --- | --- |
| 2023 | 8 |
| 2024 | 6 |
| 2025 | 20 |
| 2026 | 11 |

## Q5. Quelles publications portent sur le genre ou la santé de la reproduction ?

Fichier : `requetes/q05_genre_sante_reproductive.rq` ; résultat : `resultats/q05_genre_sante_reproductive.csv` (31 ligne(s)).

```sparql
SELECT DISTINCT ?id ?titre ?mot_cle
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:identifier ?id ;
     dcterms:title ?titre .
  FILTER(!STRSTARTS(STR(?id), "http"))
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "contracepti|planification familiale|family planning|genre|gender|femme|women|veuvage|mariage|fécondité|fertility|avortement|abortion|santé maternelle|mortalité maternelle", "i"))
  FILTER(!REGEX(STR(?mot_cle), "royaume|langue", "i"))  # exclut les faux positifs repérés
}
ORDER BY ?id
```
| id | titre | mot_cle |
| --- | --- | --- |
| 10691 | Longitudinal impact of past-year reproductive coercion on contraceptive use dynamics in Su | contraception |
| 10899 | Prévalence et corrélations de l'utilisation de la contraception chez les adolescents paren | utilisation de la contraception |
| 11714 | Perspectives of religious beliefs and family planning by religious leaders and young women | family planning |
| 11726 | LES DETERMINANTS DE L’EVOLUTION DE CARRIERE DES ENSEIGNANTES DE L’ENSEIGNEMENT TECHNIQUE T | femme enseignante |
| 12362 | Tendances et inégalités de contraception moderne au Burkina Faso : Une analyse à l’aune de | contraception moderne |
| 12363 | Réduction de la fécondité des adolescentes de 1993 à 2021 au Burkina Faso : les principaux | contraception |
| 12363 | Réduction de la fécondité des adolescentes de 1993 à 2021 au Burkina Faso : les principaux | fécondité |
| 12454 | « L’autonomie n’est pas le leadership » : négociation conjugale, représentations, et proje | genre et développement |
| 13103 | Ethnographier l’accès aux Produits Forestiers Non Ligneux (PFNL) : genre, tenure et négoci | genre |
| 13196 | L’immigration transfrontalière des femmes au Burkina Faso | burkina faso femme migration |

## Q6. Quelles publications portent sur une langue nationale ?

Fichier : `requetes/q06_langues_nationales.rq` ; résultat : `resultats/q06_langues_nationales.csv` (13 ligne(s)).

```sparql
# Liste de langues à compléter ; ensuite à relier à Glottolog / ISO 639-3.
SELECT DISTINCT ?id ?titre ?mot_cle
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:identifier ?id ;
     dcterms:title ?titre .
  FILTER(!STRSTARTS(STR(?id), "http"))
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  # Noms de langues reconnus en MOT ENTIER (pas de « bisa » dans « burkinabisation », ni de « dioula » dans « Dioulasso »)
  FILTER(REGEX(STR(?mot_cle), "(^|[^a-zà-ÿ])(mooré|moore|dioula|dyula|fulfulde|peul|bisa|bissa|gourmanchéma|gulmancema|dagara|lobiri|nĩnkãrɛ|ninkare|nuni|sàmo|samo|langue maternelle|langues nationales)([^a-zà-ÿ]|$)", "i"))
}
ORDER BY ?id
```
| id | titre | mot_cle |
| --- | --- | --- |
| 10581 | DU BRASSAGE DES LANGUES AU BRASSAGE DES COEURS : DYNAMIQUE DE L'EXOGAMIE LINGUISTIQUE A OU | langue maternelle |
| 11702 | Analyse morphologique des prénoms bisa | bisa |
| 12132 | L'intégration interculturelle des Gnera (Dagara-Dioula) aux Pougouli et Dagara | dagara |
| 12132 | L'intégration interculturelle des Gnera (Dagara-Dioula) aux Pougouli et Dagara | dagara-dioula |
| 12726 | « Complimenting in the Dioula Language: Linguistic Structures, Cultural Dynamics, and Soci | dioula language |
| 13186 | Vocabulaire de la généalogie en mooré | moore |
| 13187 | ANALYSE MORPHOLOGIQUE DES PRENOMS BISA | bisa |
| 13194 | Le sujet énonciateur dans le bara, genre oral chez les Dioula de Kong | dioula |
| 13308 | Langues nationales burkinabè et technologies linguistiques : les grand oubliées du Traitem | langues nationales |
| 13311 | La souveraineté linguistique au-delà des clivages idéologiques : la contribution des confe | promotion- langues nationales- structures confessionnelles |

## Q7. Quelles publications ont pour terrain un lieu donné (Ouagadougou, Perkoa, Côte d'Ivoire…) ?

Fichier : `requetes/q07_lieux_d_etude.rq` ; résultat : `resultats/q07_lieux_d_etude.csv` (10 ligne(s)).

```sparql
# APPROXIMATION : liste de lieux écrite à la main. Après alignement GeoNames, utiliser dcterms:spatial.
SELECT ?lieu (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c .
  ?c skos:prefLabel ?lieu .
  FILTER(REGEX(STR(?lieu), "^(ouagadougou|bobo-dioulasso|perkoa|côte d.ivoire|koudougou|kaya|koupéla|niger|mali|afrique de l.ouest|burkina faso)$", "i"))
}
GROUP BY ?lieu
ORDER BY DESC(?nb_publications)
```
| lieu | nb_publications |
| --- | --- |
| burkina faso | 87 |
| ouagadougou | 19 |
| côte d’ivoire | 5 |
| perkoa | 4 |
| kaya | 3 |
| koudougou | 3 |
| afrique de l’ouest | 2 |
| koupéla | 2 |
| niger | 2 |
| mali | 1 |

## Q8. Quels mots-clés sont partagés par des publications de disciplines différentes ?

Fichier : `requetes/q08_mots_cles_partages_entre_disciplines.rq` ; résultat : `resultats/q08_mots_cles_partages_entre_disciplines.csv` (64 ligne(s)).

```sparql
SELECT ?mot_cle (COUNT(DISTINCT ?d) AS ?nb_disciplines) (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c ;
     progres:discipline ?d .
  ?c skos:prefLabel ?mot_cle .
}
GROUP BY ?mot_cle
HAVING (COUNT(DISTINCT ?d) > 1)
ORDER BY DESC(?nb_disciplines) DESC(?nb_publications) ?mot_cle
```
| mot_cle | nb_disciplines | nb_publications |
| --- | --- | --- |
| burkina faso | 6 | 87 |
| crise sécuritaire | 6 | 9 |
| résilience | 5 | 5 |
| ouagadougou | 4 | 19 |
| éducation | 4 | 9 |
| insécurité | 4 | 7 |
| migration | 4 | 7 |
| gouvernance | 3 | 6 |
| terrorisme | 3 | 6 |
| mobilité | 3 | 4 |

## Q9. Quelle part des mots-clés est alignée sur chaque référentiel ?

Fichier : `requetes/q09_couverture_par_referentiel.rq` ; résultat : `resultats/q09_couverture_par_referentiel.csv` (4 ligne(s)).

```sparql
# NÉCESSITE les alignements de l'étape 5 (skos:exactMatch, closeMatch, broadMatch, narrowMatch).
# Tant qu'ils ne sont pas dans le graphe, cette requête renvoie 0 ligne.
SELECT ?referentiel (COUNT(DISTINCT ?c) AS ?mots_cles_alignes)
WHERE {
  ?c a skos:Concept ;
     skos:inScheme <http://example.org/eliora/g3/vocab/keyword> ;
     skos:exactMatch|skos:closeMatch|skos:broadMatch|skos:narrowMatch ?cible .
  BIND(REPLACE(STR(?cible), "^(https?://[^/]+/).*$", "$1") AS ?referentiel)
}
GROUP BY ?referentiel
ORDER BY DESC(?mots_cles_alignes)
```
| referentiel | mots_cles_alignes |
| --- | --- |
| http://vocabularies.unesco.org/ | 26 |
| https://data.bnf.fr/ | 25 |
| https://elsst.cessda.eu/ | 19 |
| https://ark.frantiq.fr/ | 16 |

## Q10. Quels mots-clés fréquents ne sont couverts par aucun référentiel ?

Fichier : `requetes/q10_mots_cles_non_couverts.rq` ; résultat : `resultats/q10_mots_cles_non_couverts.csv` (22 ligne(s)).

```sparql
# NÉCESSITE les alignements de l'étape 5 : avant eux, tous les mots-clés sont listés comme « non couverts ».
SELECT ?mot_cle (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c .
  ?c skos:prefLabel ?mot_cle .
  FILTER NOT EXISTS { ?c skos:exactMatch|skos:closeMatch|skos:broadMatch|skos:narrowMatch ?x }
}
GROUP BY ?mot_cle
HAVING (COUNT(DISTINCT ?p) >= 3)
ORDER BY DESC(?nb_publications) ?mot_cle
```
| mot_cle | nb_publications |
| --- | --- |
| burkina faso | 87 |
| ouagadougou | 19 |
| crise sécuritaire | 9 |
| sub-saharan africa | 7 |
| insécurité | 7 |
| gouvernance | 6 |
| terrorisme | 6 |
| côte d’ivoire | 5 |
| résilience | 5 |
| perkoa | 4 |

