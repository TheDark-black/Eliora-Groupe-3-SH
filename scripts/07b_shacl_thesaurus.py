#!/usr/bin/env python3
"""Étapes 4 et 7 : contrôle SHACL et contrôles de structure du thésaurus SHS.

Usage (depuis la racine du dépôt) :
    python scripts/07b_shacl_thesaurus.py thesaurus/eliora_g3_shs_enrichi.ttl ontology/eliora_g3_thesaurus_shapes.ttl

Sortie : thesaurus/rapport_thesaurus.txt
Nécessite : pip install pyshacl rdflib
"""
import sys
from collections import Counter
from pathlib import Path

import rdflib
from pyshacl import validate
from rdflib.namespace import RDF, SKOS

SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")

TEST_FAUX = """
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix ex: <http://example.org/test/> .
ex:c1 a skos:Concept ; skos:prefLabel "seulement fr"@fr .             # pas d'anglais, pas de schéma, pas de parent
ex:c2 a skos:Concept ; skos:prefLabel "a"@fr , "b"@fr , "c"@en ;     # deux libellés fr
    skos:inScheme ex:s ; skos:broader ex:c2 ;
    skos:exactMatch "http://vocabularies.unesco.org/thesaurus/concept1" .   # littéral
ex:s a skos:ConceptScheme .                                          # sans titre, créateur, date, licence
"""


def resumer(rg):
    c = Counter()
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        c[(str(rg.value(r, SH.resultPath) or ""), str(rg.value(r, SH.resultMessage) or ""))] += 1
    return c


def controles(g):
    """Contrôles que SHACL ne fait pas simplement : cycles, parents manquants, doublons de libellés."""
    out = []
    concepts = set(g.subjects(RDF.type, SKOS.Concept))
    out.append(f"   concepts : {len(concepts)}")
    tops = set(g.subjects(SKOS.topConceptOf, None))
    out.append(f"   concepts de tête : {len(tops)}")
    sans_parent = [c for c in concepts if c not in tops and not list(g.objects(c, SKOS.broader))]
    out.append(f"   concepts sans parent (hors têtes) : {len(sans_parent)}")
    cassés = [(c, b) for c in concepts for b in g.objects(c, SKOS.broader) if b not in concepts]
    out.append(f"   skos:broader vers un concept absent : {len(cassés)}")

    cycles = []
    for c in concepts:
        vus, pile = set(), list(g.objects(c, SKOS.broader))
        while pile:
            x = pile.pop()
            if x == c:
                cycles.append(c)
                break
            if x in vus:
                continue
            vus.add(x)
            pile.extend(g.objects(x, SKOS.broader))
    out.append(f"   concepts pris dans un cycle de broader : {len(cycles)}")

    def profondeur(c, vus=()):
        parents = [b for b in g.objects(c, SKOS.broader) if b not in vus]
        return 0 if not parents else 1 + max(profondeur(p, vus + (c,)) for p in parents)
    prof = max((profondeur(c) for c in concepts), default=0)
    out.append(f"   profondeur maximale de la hiérarchie : {prof} niveau(x) sous les têtes")

    labels = Counter((str(l), l.language) for c in concepts for l in g.objects(c, SKOS.prefLabel))
    dup = [k for k, v in labels.items() if v > 1]
    out.append(f"   libellés préférés en double : {len(dup)}")
    avec_def = sum(1 for c in concepts if list(g.objects(c, SKOS.definition)))
    out.append(f"   concepts avec définition : {avec_def}")
    for p in ("exactMatch", "closeMatch", "broadMatch", "narrowMatch"):
        out.append(f"   skos:{p} : {len(list(g.subject_objects(SKOS[p])))}")
    return out


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    ttl, shapes_file = Path(sys.argv[1]), Path(sys.argv[2])
    data = rdflib.Graph().parse(ttl, format="turtle")
    shapes = rdflib.Graph().parse(shapes_file, format="turtle")
    lignes = ["Rapport de contrôle du thésaurus SHS (pySHACL)", "", f"Thésaurus : {ttl} ({len(data)} triplets)",
              f"Formes : {shapes_file}", ""]

    ok, rg, _ = validate(data, shacl_graph=shapes, inference="none")
    n = len(list(rg.subjects(RDF.type, SH.ValidationResult)))
    lignes.append(f"1) SHACL, thésaurus réel : conforme = {ok} ; violations = {n}")
    for (chemin, msg), k in resumer(rg).most_common():
        lignes.append(f"   {k:4d}  {chemin.split('#')[-1].split('/')[-1] or '-'}  {msg}")

    lignes += ["", "2) Contrôles de structure :"] + controles(data)

    test = rdflib.Graph().parse(data=TEST_FAUX, format="turtle")
    ok_t, rg_t, _ = validate(test, shacl_graph=shapes, inference="none")
    n_t = len(list(rg_t.subjects(RDF.type, SH.ValidationResult)))
    lignes += ["", f"3) Graphe de test volontairement faux : conforme = {ok_t} ; violations = {n_t}"]
    for (chemin, msg), k in resumer(rg_t).most_common():
        lignes.append(f"   {k:4d}  {chemin.split('#')[-1].split('/')[-1] or '-'}  {msg}")

    texte = "\n".join(lignes)
    sortie = ttl.parent / "rapport_thesaurus.txt"
    sortie.write_text(texte + "\n", encoding="utf-8")
    print(texte)
    print(f"\nÉcrit : {sortie}")


if __name__ == "__main__":
    main()
