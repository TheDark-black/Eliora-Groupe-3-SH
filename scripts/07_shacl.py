#!/usr/bin/env python3
"""Étape 7 : validation SHACL du graphe ÉLIORA G3 avec pySHACL.

Usage (depuis la racine du dépôt) :
    python scripts/07_shacl.py graph ontology/eliora_g3_shapes.ttl

Entrées : graph/eliora_g3_data.ttl, graph/eliora_g3_alignements.ttl, les formes SHACL
Sorties : graph/rapport_shacl.txt (données réelles + test sur un graphe volontairement faux)

Nécessite : pip install pyshacl rdflib
"""
import sys
from collections import Counter
from pathlib import Path

import rdflib
from pyshacl import validate

SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")

# Graphe de test avec des erreurs volontaires, pour montrer que les formes détectent les problèmes.
TEST_FAUX = """
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix fabio: <http://purl.org/spar/fabio/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix progres: <http://example.org/eliora/g3/ontology#> .
@prefix ex: <http://example.org/test/> .

ex:pub1 a fabio:JournalArticle ;               # sans titre, sans discipline
    dcterms:identifier "1" ;
    dcterms:issued "deux mille vingt" ;        # année non xsd:gYear
    dcterms:subject "terrorisme" ;             # sujet littéral au lieu d'un concept
    dcterms:language ex:francais .             # langue hors Lexvo

ex:concept1 a skos:Concept ;                   # sans prefLabel ni schéma
    skos:exactMatch "http://vocabularies.unesco.org/thesaurus/concept1" .   # littéral

ex:bloc1 a progres:AuthorBlock .               # IRI sans auteur_bloc_
"""


def resumer(results_graph):
    c = Counter()
    for r in results_graph.subjects(rdflib.RDF.type, SH.ValidationResult):
        c[(str(results_graph.value(r, SH.sourceShape) or ""), str(results_graph.value(r, SH.resultPath) or ""),
           str(results_graph.value(r, SH.resultMessage) or ""))] += 1
    return c


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    graph_dir, shapes_file = Path(sys.argv[1]), Path(sys.argv[2])

    shapes = rdflib.Graph().parse(shapes_file, format="turtle")
    data = rdflib.Graph()
    data.parse(graph_dir / "eliora_g3_data.ttl", format="turtle")
    align = graph_dir / "eliora_g3_alignements.ttl"
    if align.exists():
        data.parse(align, format="turtle")

    lignes = ["Rapport de validation SHACL (pySHACL)", "", f"Formes : {shapes_file}",
              f"Données : {len(data)} triplets", ""]

    conforme, rg, _ = validate(data, shacl_graph=shapes, inference="none")
    n = len(list(rg.subjects(rdflib.RDF.type, SH.ValidationResult)))
    lignes.append(f"1) Données réelles : conforme = {conforme} ; violations = {n}")
    for (forme, chemin, msg), k in resumer(rg).most_common():
        lignes.append(f"   {k:5d}  {chemin.split('/')[-1] or '-'}  {msg}")

    test = rdflib.Graph().parse(data=TEST_FAUX, format="turtle")
    conforme_t, rg_t, _ = validate(test, shacl_graph=shapes, inference="none")
    n_t = len(list(rg_t.subjects(rdflib.RDF.type, SH.ValidationResult)))
    lignes += ["", f"2) Graphe de test volontairement faux : conforme = {conforme_t} ; violations = {n_t}"]
    for (forme, chemin, msg), k in resumer(rg_t).most_common():
        lignes.append(f"   {k:5d}  {chemin.split('/')[-1] or '-'}  {msg}")

    texte = "\n".join(lignes)
    (graph_dir / "rapport_shacl.txt").write_text(texte + "\n", encoding="utf-8")
    print(texte)
    print(f"\nÉcrit : {graph_dir / 'rapport_shacl.txt'}")


if __name__ == "__main__":
    main()
