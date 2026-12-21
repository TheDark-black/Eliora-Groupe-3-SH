#!/usr/bin/env python3
"""Étape 6a : transformer le corpus nettoyé en graphe RDF (Turtle), selon l'ontologie ÉLIORA G3.

Usage (depuis la racine du dépôt) :
    python scripts/06_rdf.py data/propre graph

Entrées  (dossier data/propre) : publications_propres.csv, publications_mots_cles.csv
Sortie   (dossier graph)       : eliora_g3_data.ttl  et  rapport_rdf.txt

Aucune bibliothèque RDF n'est nécessaire pour produire le fichier (pandas suffit).
Si rdflib est installé, le fichier produit est relu pour vérifier qu'il est valide.
"""
import hashlib
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

# --- espaces de noms de DONNÉES (à remplacer avant publication, comme l'IRI de l'ontologie) ---
BASE = "http://example.org/eliora/g3/"
NS_PROGRES = BASE + "ontology#"
NS_PUB = BASE + "data/publication/"
NS_AUT = BASE + "data/author/"
NS_REV = BASE + "data/journal/"
NS_KW = BASE + "vocab/keyword/"
NS_DISC = BASE + "vocab/discipline/"
SCHEME_KW = BASE + "vocab/keyword"
SCHEME_DISC = BASE + "vocab/discipline"

LEXVO = {"fr": "http://lexvo.org/id/iso639-3/fra", "en": "http://lexvo.org/id/iso639-3/eng"}
TYPES = {"Article": "fabio:JournalArticle", "Communication": "fabio:ConferencePaper"}

PREFIXES = """@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix foaf: <http://xmlns.com/foaf/0.1/> .
@prefix fabio: <http://purl.org/spar/fabio/> .
@prefix progres: <%s> .
""" % NS_PROGRES


def fold(s):
    """Clé de regroupement : sans accents ni casse, mais en gardant les lettres comme ɛ."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.casefold()).strip()


def slug(key):
    ascii_ = unicodedata.normalize("NFKD", key).encode("ascii", "ignore").decode()
    ascii_ = re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")[:60]
    h = hashlib.md5(key.encode("utf-8")).hexdigest()[:6]
    # le hachage garantit l'unicité même si deux clés donnent le même texte ASCII
    return f"{ascii_}-{h}" if ascii_ else h


def lit(s, lang=None):
    s = (s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
          .replace("\r", "\\r").replace("\t", "\\t"))
    return f'"{s}"@{lang}' if lang else f'"{s}"'


def iri(u):
    return "<" + u.replace(">", "%3E").replace(" ", "%20") + ">"


class Writer:
    def __init__(self, f):
        self.f = f
        self.triples = 0

    def node(self, subject, po):
        """po : liste de (prédicat, objet déjà formaté en Turtle)."""
        po = [(p, o) for p, o in po if o is not None]
        self.triples += len(po)
        lines = [f"{subject}"]
        for i, (p, o) in enumerate(po):
            end = " ." if i == len(po) - 1 else " ;"
            lines.append(f"    {p} {o}{end}")
        self.f.write("\n".join(lines) + "\n\n")


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    pubs = pd.read_csv(src / "publications_propres.csv", dtype=str, keep_default_na=False)
    kws = pd.read_csv(src / "publications_mots_cles.csv", dtype=str, keep_default_na=False)

    # --- concepts mots-clés : un concept par clé repliée (éducation / education fusionnés) ---
    kw_forms = {}      # clé -> {forme brute minuscule: (nb, langue)}
    for _, r in kws.iterrows():
        k = fold(r["mot_cle"])
        if not k:
            continue
        lg = r["langue_probable"] if r["langue_probable"] in ("fr", "en") else ""
        d = kw_forms.setdefault(k, {})
        nb, _ = d.get(r["mot_cle"], (0, lg))
        d[r["mot_cle"]] = (nb + 1, lg)
    fusions = sum(1 for d in kw_forms.values() if len(d) > 1)

    disciplines = sorted(set(pubs["discipline"]) - {""})
    auteurs = sorted(set(pubs["ids_auteurs_anonymes"]) - {""})
    revues = {}
    for name in pubs["revue_ou_reference"]:
        if name.strip():
            revues[fold(name)] = name.strip()

    path = out / "eliora_g3_data.ttl"
    with open(path, "w", encoding="utf-8") as f:
        f.write(PREFIXES + "\n")
        w = Writer(f)

        w.node(iri(SCHEME_DISC), [("a", "skos:ConceptScheme"),
                                  ("dcterms:title", lit("Disciplines ProGRES (G3, SHS)", "fr"))])
        w.node(iri(SCHEME_KW), [("a", "skos:ConceptScheme"),
                                ("dcterms:title", lit("Mots-clés du corpus ProGRES G3 (non alignés)", "fr"))])

        for d in disciplines:
            w.node(iri(NS_DISC + slug(fold(d))), [
                ("a", "skos:Concept"), ("skos:inScheme", iri(SCHEME_DISC)),
                ("skos:prefLabel", lit(d, "fr"))])

        for k in sorted(kw_forms):
            formes = sorted(kw_forms[k].items(), key=lambda kv: (-kv[1][0], kv[0]))
            pref, (_, lg_pref) = formes[0]
            po = [("a", "skos:Concept"), ("skos:inScheme", iri(SCHEME_KW)),
                  ("skos:prefLabel", lit(pref, lg_pref or None))]
            for alt, (_, lg) in formes[1:]:
                po.append(("skos:altLabel", lit(alt, lg or None)))
            w.node(iri(NS_KW + slug(k)), po)

        for a in auteurs:
            w.node(iri(NS_AUT + a), [("a", "progres:AuthorBlock")])

        for k, name in sorted(revues.items()):
            w.node(iri(NS_REV + slug(k)), [("a", "fabio:Journal"), ("dcterms:title", lit(name))])

        # mots-clés par publication
        par_pub = {}
        for _, r in kws.iterrows():
            k = fold(r["mot_cle"])
            if k:
                par_pub.setdefault(r["id_publication"], []).append(k)

        for _, r in pubs.iterrows():
            pid = r["id_publication"]
            po = [("a", TYPES.get(r["type"], "fabio:Expression")),
                  ("dcterms:identifier", lit(pid)),
                  ("dcterms:title", lit(r["titre"]))]
            if r["resume"]:
                lg = r["langue_resume"] if r["langue_resume"] in ("fr", "en") else None
                po.append(("dcterms:abstract", lit(r["resume"], lg)))
            if r["annee"]:
                po.append(("dcterms:issued", f'"{r["annee"]}"^^xsd:gYear'))
            if r["doi"]:
                po.append(("dcterms:identifier", iri("https://doi.org/" + r["doi"])))
            if r["langue_resume"] in LEXVO:
                po.append(("dcterms:language", iri(LEXVO[r["langue_resume"]])))
            if r["url_source"]:
                po.append(("rdfs:seeAlso", iri(r["url_source"])))
            if r["ids_auteurs_anonymes"]:
                po.append(("dcterms:creator", iri(NS_AUT + r["ids_auteurs_anonymes"])))
            if r["revue_ou_reference"].strip():
                po.append(("dcterms:isPartOf", iri(NS_REV + slug(fold(r["revue_ou_reference"])))))
            if r["discipline"]:
                po.append(("progres:discipline", iri(NS_DISC + slug(fold(r["discipline"])))))
            for k in sorted(set(par_pub.get(pid, []))):
                po.append(("dcterms:subject", iri(NS_KW + slug(k))))
            w.node(iri(NS_PUB + pid), po)

    n_sujets = sum(len(set(v)) for v in par_pub.values())
    rapport = [
        f"Fichier produit : {path}",
        f"Publications : {len(pubs)}",
        f"Concepts de disciplines : {len(disciplines)}",
        f"Concepts de mots-clés : {len(kw_forms)} (dont {fusions} fusionnant plusieurs graphies)",
        f"Blocs d'auteurs : {len(auteurs)}",
        f"Revues : {len(revues)}",
        f"Liens dcterms:subject : {n_sujets}",
        f"Triplets écrits (comptés par le script) : {w.triples}",
    ]
    try:
        import rdflib
        g = rdflib.Graph()
        g.parse(path, format="turtle")
        rapport.append(f"Vérification rdflib : fichier valide, {len(g)} triplets lus")
        if len(g) != w.triples:
            rapport.append("ATTENTION : le nombre de triplets lus diffère du nombre écrit")
    except ImportError:
        rapport.append("Vérification rdflib : non faite (rdflib n'est pas installé : pip install rdflib)")
    texte = "\n".join(rapport)
    (out / "rapport_rdf.txt").write_text(texte + "\n", encoding="utf-8")
    print(texte)


if __name__ == "__main__":
    main()
