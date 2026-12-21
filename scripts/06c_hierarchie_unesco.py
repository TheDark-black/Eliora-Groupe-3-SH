#!/usr/bin/env python3
"""Étape 6c : requêtes SPARQL qui exploitent la hiérarchie du Thésaurus de l'UNESCO (en local).

Usage (depuis la racine du dépôt) :
    python scripts/06c_hierarchie_unesco.py graph thesaurus/unesco-thesaurus.ttl

Entrées : graph/eliora_g3_data.ttl, graph/eliora_g3_alignements.ttl, le fichier du thésaurus UNESCO
Sorties : graph/requetes/q11_*.rq et q12_*.rq, graph/resultats/q11_*.csv et q12_*.csv,
          graph/requetes_hierarchie_unesco.md

Aucun accès Internet n'est nécessaire. Le chargement du thésaurus prend une à deux minutes.
"""
import csv
import sys
from pathlib import Path

import rdflib

PREFIXES = """PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX progres: <http://example.org/eliora/g3/ontology#>
"""

QUERIES = [
    ("q11_publications_par_groupe_thematique_unesco",
     "Q11. Combien de publications par groupe thématique (microthésaurus) du Thésaurus de l'UNESCO ?",
     """# Les mots-clés du corpus sont alignés (exactMatch / closeMatch) sur des concepts UNESCO.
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
ORDER BY DESC(?nb_publications) ?groupe"""),

    ("q12_publications_par_concept_ancetre_unesco",
     "Q12. Quelles publications se rattachent, par la hiérarchie skos:broader de l'UNESCO, à un concept plus général ?",
     """# Montée dans la hiérarchie : skos:broader+ relie chaque concept aligné à ses ancêtres.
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
ORDER BY DESC(?nb_publications) ?ancetre"""),
]


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    graph_dir, unesco = Path(sys.argv[1]), Path(sys.argv[2])
    if not unesco.exists():
        raise SystemExit(f"Fichier introuvable : {unesco}")
    (graph_dir / "requetes").mkdir(exist_ok=True)
    (graph_dir / "resultats").mkdir(exist_ok=True)

    g = rdflib.Graph()
    g.parse(graph_dir / "eliora_g3_data.ttl", format="turtle")
    g.parse(graph_dir / "eliora_g3_alignements.ttl", format="turtle")
    print(f"Graphe ÉLIORA + alignements : {len(g)} triplets")
    print("Chargement du Thésaurus de l'UNESCO (une à deux minutes)...")
    g.parse(unesco, format="xml" if unesco.suffix == ".rdf" else "turtle")
    print(f"Graphe total : {len(g)} triplets")

    SKOS = rdflib.Namespace("http://www.w3.org/2004/02/skos/core#")
    print("Diagnostic : skos:broader =", sum(1 for _ in g.triples((None, SKOS.broader, None))),
          "| skos:member =", sum(1 for _ in g.triples((None, SKOS.member, None))))
    cibles = set(g.objects(None, SKOS.exactMatch)) | set(g.objects(None, SKOS.closeMatch))
    unesco_cibles = [c for c in cibles if str(c).startswith("http://vocabularies.unesco.org/thesaurus/")]
    trouves = [c for c in unesco_cibles if (c, SKOS.prefLabel, None) in g]
    print(f"Concepts UNESCO alignés : {len(unesco_cibles)} ; retrouvés dans le fichier du thésaurus : {len(trouves)}")

    md = ["# Requêtes sur la hiérarchie du Thésaurus de l'UNESCO (G3)\n",
          f"Fichier du thésaurus : `{unesco.name}`. Concepts UNESCO alignés : {len(unesco_cibles)}, "
          f"retrouvés dans le fichier : {len(trouves)}.\n"]
    for nom, question, corps in QUERIES:
        requete = PREFIXES + "\n" + corps + "\n"
        (graph_dir / "requetes" / f"{nom}.rq").write_text(requete, encoding="utf-8")
        try:
            res = g.query(requete)
            cols = [str(v) for v in res.vars]
            lignes = [[("" if x is None else str(x)) for x in row] for row in res]
        except Exception as e:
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
    (graph_dir / "requetes_hierarchie_unesco.md").write_text("".join(md), encoding="utf-8")
    print(f"Écrit : {graph_dir / 'requetes_hierarchie_unesco.md'}")


if __name__ == "__main__":
    main()
