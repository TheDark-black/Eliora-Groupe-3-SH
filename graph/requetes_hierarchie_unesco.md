# Requêtes sur la hiérarchie du Thésaurus de l'UNESCO (G3)
Fichier du thésaurus : `unesco-thesaurus.ttl`. Concepts UNESCO alignés : 26, retrouvés dans le fichier : 26.
## Q11. Combien de publications par groupe thématique (microthésaurus) du Thésaurus de l'UNESCO ?

Fichier : `requetes/q11_publications_par_groupe_thematique_unesco.rq` ; résultat : `resultats/q11_publications_par_groupe_thematique_unesco.csv` (15 ligne(s)).

```sparql
# Les mots-clés du corpus sont alignés (exactMatch / closeMatch) sur des concepts UNESCO.
# La hiérarchie vient du thésaurus : chaque concept est membre (skos:member) d'un groupe thématique.
SELECT ?groupe (COUNT(DISTINCT ?p) AS ?nb_publications) (COUNT(DISTINCT ?concept) AS ?nb_concepts)
WHERE {
  ?c skos:exactMatch|skos:closeMatch ?concept .
  FILTER(STRSTARTS(STR(?concept), "http://vocabularies.unesco.org/thesaurus/"))
  ?p dcterms:subject ?c .
  ?g skos:member ?concept ;
     skos:prefLabel ?groupe .
  FILTER(LANG(?groupe) = "fr")
}
GROUP BY ?groupe
ORDER BY DESC(?nb_publications) ?groupe
```
| groupe | nb_publications | nb_concepts |
| --- | --- | --- |
| Population | 14 | 4 |
| Sciences de l'éducation et milieu éducatif | 12 | 2 |
| Linguistique | 10 | 4 |
| Famille | 9 | 2 |
| Services | 6 | 2 |
| Politique et gouvernement | 5 | 2 |
| Afrique | 4 | 1 |
| Enseignement et formation | 3 | 1 |
| Etablissements humains et utilisation des terres | 3 | 1 |
| Génie civil, militaire et minier | 3 | 1 |

## Q12. Quelles publications se rattachent, par la hiérarchie skos:broader de l'UNESCO, à un concept plus général ?

Fichier : `requetes/q12_publications_par_concept_ancetre_unesco.rq` ; résultat : `resultats/q12_publications_par_concept_ancetre_unesco.csv` (24 ligne(s)).

```sparql
# Montée dans la hiérarchie : skos:broader+ relie chaque concept aligné à ses ancêtres.
SELECT ?ancetre (COUNT(DISTINCT ?p) AS ?nb_publications) (GROUP_CONCAT(DISTINCT ?mot_cle; separator=" | ") AS ?mots_cles)
WHERE {
  ?c skos:exactMatch|skos:closeMatch ?concept ;
     skos:prefLabel ?mot_cle .
  FILTER(STRSTARTS(STR(?concept), "http://vocabularies.unesco.org/thesaurus/"))
  ?p dcterms:subject ?c .
  ?concept skos:broader+ ?a .
  ?a skos:prefLabel ?ancetre .
  FILTER(LANG(?ancetre) = "fr")
}
GROUP BY ?ancetre
ORDER BY DESC(?nb_publications) ?ancetre
```
| ancetre | nb_publications | mots_cles |
| --- | --- | --- |
| Transport | 6 | mobilité / urban mobility |
| Pays colonial | 5 | colonisation / décolonisation |
| Planification de la famille | 5 | contraception |
| Régulation des naissances | 5 | contraception |
| Système politique | 5 | colonisation / décolonisation |
| Afrique de l'Ouest | 4 | haute-volta |
| Afrique francophone | 4 | haute-volta |
| Dynamique de la population | 4 | mortality / under-five mortality |
| Famille | 4 | ménage |
| Pays francophone | 4 | haute-volta |

