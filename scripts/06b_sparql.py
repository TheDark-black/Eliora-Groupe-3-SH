#!/usr/bin/env python3
"""Étape 6b : requêtes SPARQL sur le graphe ÉLIORA G3 (une par question de compétence).

Usage (depuis la racine du dépôt) :
    python scripts/06b_sparql.py graph

Entrée  : graph/eliora_g3_data.ttl
Sorties : graph/requetes/*.rq             une requête par fichier
          graph/resultats/*.csv           le résultat de chaque requête
          graph/requetes_et_resultats.md  requêtes + 10 premières lignes de résultat

Nécessite : pip install rdflib
Les questions 2 à 7 utilisent pour l'instant des expressions régulières sur les libellés des
mots-clés. Elles seront remplacées par la hiérarchie skos:broader des référentiels externes
quand les alignements de l'étape 5 seront chargés (voir le commentaire de chaque requête).
Les questions 9 et 10 (couverture) ont besoin de ces alignements : elles sont écrites mais
renvoient 0 ligne tant que les skos:exactMatch / closeMatch ne sont pas dans le graphe.
"""
import csv
import sys
from pathlib import Path

import rdflib

PREFIXES = """PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX fabio: <http://purl.org/spar/fabio/>
PREFIX progres: <http://example.org/eliora/g3/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

# (nom de fichier, question, requête sans les préfixes)
QUERIES = [
    ("q01_publications_par_discipline_et_annee",
     "Q1. Combien de publications par discipline et par année ?",
     """# Les disciplines sont celles de ProGRES ; elles seront remplacées par le schéma aligné sur OECD FORD.
SELECT ?discipline ?annee (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p progres:discipline ?d ;
     dcterms:issued ?annee .
  ?d skos:prefLabel ?discipline .
}
GROUP BY ?discipline ?annee
ORDER BY ?discipline ?annee"""),

    ("q02_securite_et_conflits",
     "Q2. Quelles publications portent sur la sécurité ou les conflits armés, par année ?",
     """# APPROXIMATION : filtre sur les libellés. Après alignement, remplacer le FILTER par :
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
ORDER BY ?annee ?id"""),

    ("q03_migration",
     "Q3. Quelles publications traitent de migration (y compris déplacés internes, mobilité), par discipline ?",
     """# APPROXIMATION par libellés. Après alignement : ?c skos:broader* <concept « migration »>.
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
ORDER BY ?discipline ?id"""),

    ("q04_education",
     "Q4. Quelles publications abordent l'éducation (scolarisation, apprentissage…), par année ?",
     """# APPROXIMATION par libellés. Après alignement : ?c skos:broader* <concept UNESCO « Éducation »>.
SELECT ?annee (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:issued ?annee .
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "éducati|educati|enseignement|scolari|apprentissage|formation|élève|eleve|école|ecole|pédagog|pedagog", "i"))
}
GROUP BY ?annee
ORDER BY ?annee"""),

    ("q05_genre_sante_reproductive",
     "Q5. Quelles publications portent sur le genre ou la santé de la reproduction ?",
     """SELECT DISTINCT ?id ?titre ?mot_cle
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:identifier ?id ;
     dcterms:title ?titre .
  FILTER(!STRSTARTS(STR(?id), "http"))
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "contracepti|planification familiale|family planning|genre|gender|femme|women|veuvage|mariage|fécondité|fertility|avortement|abortion|maternel", "i"))
}
ORDER BY ?id"""),

    ("q06_langues_nationales",
     "Q6. Quelles publications portent sur une langue nationale ?",
     """# Liste de langues à compléter ; ensuite à relier à Glottolog / ISO 639-3.
SELECT DISTINCT ?id ?titre ?mot_cle
WHERE {
  ?p dcterms:subject ?c ;
     dcterms:identifier ?id ;
     dcterms:title ?titre .
  FILTER(!STRSTARTS(STR(?id), "http"))
  ?c skos:prefLabel|skos:altLabel ?mot_cle .
  FILTER(REGEX(STR(?mot_cle), "mooré|moore|dioula|dyula|fulfulde|peul|bisa|bissa|gourmanchéma|gulmancema|dagara|lobiri|bobo|nĩnkãrɛ|ninkare|nuni|sàmo|samo|langue maternelle|langues nationales", "i"))
}
ORDER BY ?id"""),

    ("q07_lieux_d_etude",
     "Q7. Quelles publications ont pour terrain un lieu donné (Ouagadougou, Perkoa, Côte d'Ivoire…) ?",
     """# APPROXIMATION : liste de lieux écrite à la main. Après alignement GeoNames, utiliser dcterms:spatial.
SELECT ?lieu (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c .
  ?c skos:prefLabel ?lieu .
  FILTER(REGEX(STR(?lieu), "^(ouagadougou|bobo-dioulasso|perkoa|côte d.ivoire|koudougou|kaya|koupéla|niger|mali|afrique de l.ouest|burkina faso)$", "i"))
}
GROUP BY ?lieu
ORDER BY DESC(?nb_publications)"""),

    ("q08_mots_cles_partages_entre_disciplines",
     "Q8. Quels mots-clés sont partagés par des publications de disciplines différentes ?",
     """SELECT ?mot_cle (COUNT(DISTINCT ?d) AS ?nb_disciplines) (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c ;
     progres:discipline ?d .
  ?c skos:prefLabel ?mot_cle .
}
GROUP BY ?mot_cle
HAVING (COUNT(DISTINCT ?d) > 1)
ORDER BY DESC(?nb_disciplines) DESC(?nb_publications) ?mot_cle"""),

    ("q09_couverture_par_referentiel",
     "Q9. Quelle part des mots-clés est alignée sur chaque référentiel ?",
     """# NÉCESSITE les alignements de l'étape 5 (skos:exactMatch, closeMatch, broadMatch, narrowMatch).
# Tant qu'ils ne sont pas dans le graphe, cette requête renvoie 0 ligne.
SELECT ?referentiel (COUNT(DISTINCT ?c) AS ?mots_cles_alignes)
WHERE {
  ?c a skos:Concept ;
     skos:inScheme <http://example.org/eliora/g3/vocab/keyword> ;
     skos:exactMatch|skos:closeMatch|skos:broadMatch|skos:narrowMatch ?cible .
  BIND(REPLACE(STR(?cible), "^(https?://[^/]+/).*$", "$1") AS ?referentiel)
}
GROUP BY ?referentiel
ORDER BY DESC(?mots_cles_alignes)"""),

    ("q10_mots_cles_non_couverts",
     "Q10. Quels mots-clés fréquents ne sont couverts par aucun référentiel ?",
     """# NÉCESSITE les alignements de l'étape 5 : avant eux, tous les mots-clés sont listés comme « non couverts ».
SELECT ?mot_cle (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?p dcterms:subject ?c .
  ?c skos:prefLabel ?mot_cle .
  FILTER NOT EXISTS { ?c skos:exactMatch|skos:closeMatch|skos:broadMatch|skos:narrowMatch ?x }
}
GROUP BY ?mot_cle
HAVING (COUNT(DISTINCT ?p) >= 3)
ORDER BY DESC(?nb_publications) ?mot_cle"""),

    ("q11_education_hierarchie_unesco",
     "Q11. Quelles publications portent sur un concept situé sous « Éducation » dans la hiérarchie du Thésaurus de l'UNESCO ?",
     """# REQUÊTE FÉDÉRÉE : la hiérarchie skos:broader vient du point SPARQL de l'UNESCO (accès Internet requis).
# unesco:concept2 = « Éducation » (URI relevée à l'étape 2).
SELECT ?mot_cle ?concept_unesco (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?c skos:exactMatch|skos:closeMatch ?concept_unesco .
  FILTER(STRSTARTS(STR(?concept_unesco), "http://vocabularies.unesco.org/thesaurus/"))
  ?c skos:prefLabel ?mot_cle .
  ?p dcterms:subject ?c .
  SERVICE <https://vocabularies.unesco.org/sparql> {
    ?concept_unesco skos:broader* <http://vocabularies.unesco.org/thesaurus/concept2> .
  }
}
GROUP BY ?mot_cle ?concept_unesco
ORDER BY DESC(?nb_publications)"""),

    ("q12_migration_hierarchie_unesco",
     "Q12. Quelles publications portent sur un concept situé sous « Migration » dans la hiérarchie du Thésaurus de l'UNESCO ?",
     """# REQUÊTE FÉDÉRÉE (accès Internet requis). unesco:concept427 = « Migration » (URI relevée à l'étape 2).
SELECT ?mot_cle ?concept_unesco (COUNT(DISTINCT ?p) AS ?nb_publications)
WHERE {
  ?c skos:exactMatch|skos:closeMatch ?concept_unesco .
  FILTER(STRSTARTS(STR(?concept_unesco), "http://vocabularies.unesco.org/thesaurus/"))
  ?c skos:prefLabel ?mot_cle .
  ?p dcterms:subject ?c .
  SERVICE <https://vocabularies.unesco.org/sparql> {
    ?concept_unesco skos:broader* <http://vocabularies.unesco.org/thesaurus/concept427> .
  }
}
GROUP BY ?mot_cle ?concept_unesco
ORDER BY DESC(?nb_publications)"""),
]


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    graph_dir = Path(sys.argv[1])
    ttl = graph_dir / "eliora_g3_data.ttl"
    (graph_dir / "requetes").mkdir(exist_ok=True)
    (graph_dir / "resultats").mkdir(exist_ok=True)

    g = rdflib.Graph()
    g.parse(ttl, format="turtle")
    align = graph_dir / "eliora_g3_alignements.ttl"
    if align.exists():  # alignements de l'étape 5
        g.parse(align, format="turtle")
    print(f"Graphe chargé : {len(g)} triplets" + (" (avec alignements)" if align.exists() else ""))

    md = ["# Requêtes SPARQL et résultats (G3)\n",
          f"Graphe : `{ttl.name}` ({len(g)} triplets).\n"]
    for nom, question, corps in QUERIES:
        requete = PREFIXES + "\n" + corps + "\n"
        (graph_dir / "requetes" / f"{nom}.rq").write_text(requete, encoding="utf-8")
        try:
            res = g.query(requete)
            cols = [str(v) for v in res.vars]
            lignes = [[("" if x is None else str(x)) for x in row] for row in res]
        except Exception as e:  # on continue avec les autres requêtes
            print(f"  ERREUR {nom} : {e}")
            md.append(f"## {question}\n\nERREUR : {e}\n")
            continue
        with open(graph_dir / "resultats" / f"{nom}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(lignes)
        print(f"  {nom} : {len(lignes)} ligne(s)")
        md.append(f"## {question}\n\nFichier : `requetes/{nom}.rq` ; résultat : `resultats/{nom}.csv` "
                  f"({len(lignes)} ligne(s)).\n\n```sparql\n{corps}\n```\n")
        if lignes:
            md.append("| " + " | ".join(cols) + " |\n| " + " | ".join("---" for _ in cols) + " |\n")
            for row in lignes[:10]:
                md.append("| " + " | ".join(x.replace("|", "/")[:90] for x in row) + " |\n")
            md.append("\n")
    (graph_dir / "requetes_et_resultats.md").write_text("".join(md), encoding="utf-8")
    print(f"Écrit : {graph_dir / 'requetes_et_resultats.md'}")


if __name__ == "__main__":
    main()
