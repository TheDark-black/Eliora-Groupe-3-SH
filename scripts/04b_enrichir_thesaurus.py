#!/usr/bin/env python3
"""Étape 4 (G3) : enrichit l'export VocBench du thésaurus SHS.

Usage :
    python scripts/04b_enrichir_thesaurus.py thesaurus/eliora_g3_shs.ttl thesaurus/alignements.csv thesaurus/eliora_g3_shs_enrichi.ttl

Ce que fait le script (sans toucher à VocBench) :
  1. convertit les libellés SKOS-XL (skosxl:prefLabel) en skos:prefLabel simples ;
  2. garde les 6 disciplines et les 2 concepts locaux de l'export d'origine (mêmes identifiants) ;
  3. ajoute les concepts de thesaurus/alignements.csv (mots-clés testés) sous leur discipline,
     avec skos:exactMatch / skos:closeMatch vers UNESCO, ELSST, RAMEAU, PACTOLS ;
  4. ajoute 5 concepts locaux (brouillon à valider par le binôme dans VocBench) ;
  5. relie chaque discipline à celle du graphe (skos:exactMatch) ;
  6. ajoute les métadonnées du schéma (titre, créateurs, date, licence).

Le fichier produit est une PROPOSITION : le binôme l'importe dans VocBench, relit, valide
(un étudiant propose, l'autre valide) puis fait l'export final.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

NS = "http://example.org/eliora/g3/vocab/shs/"
GRAPH_DISC = "http://example.org/eliora/g3/vocab/discipline/"

# discipline du CSV d'alignements -> (id du concept dans l'export d'origine, URI de la discipline du graphe)
DISCIPLINES = {
    "Sociologie": ("c_5dd6c14b", "sociologie-e0e465"),
    "Géographie": ("c_6829928f", "geographie-161990"),
    "Langues et littératures": ("c_f2c8474d", "langues-et-litteratures-b10ffd"),
    "Histoire et Archéologie": ("c_33b29cef", "histoire-archeologie-4eea00"),
    "Sciences de l’éducation": ("c_eb62f44d", "sciences-de-l-education-dd3965"),
    "Démographie": ("c_4c43dea2", "demographie-68a84a"),
}

# libellés français / anglais des mots-clés alignés (traductions usuelles, à relire)
# mot-clé du CSV -> (libellé fr, libellé en)
LABELS = {
    "ménage": ("Ménage", "Household"),
    "déplacés internes": ("Déplacés internes", "Internally displaced persons"),
    "industrie minière": ("Industrie minière", "Mining industry"),
    "Climate change": ("Changement climatique", "Climate change"),
    "urbanisation": ("Urbanisation", "Urbanization"),
    "mobilité": ("Mobilité", "Mobility"),
    "urban mobility": ("Mobilité urbaine", "Urban mobility"),
    "étalement urbain": ("Étalement urbain", "Urban sprawl"),
    "Colonisation": ("Colonisation", "Colonization"),
    "Haute-Volta": ("Haute-Volta", "Upper Volta"),
    "décolonisation": ("Décolonisation", "Decolonization"),
    "médersa": ("Médersa", "Madrasa"),
    "Sociolinguistics": ("Sociolinguistique", "Sociolinguistics"),
    "langue": ("Langue", "Language"),
    "stylistique": ("Stylistique", "Stylistics"),
    "littérature burkinabè": ("Littérature burkinabè", "Burkinabè literature"),
    "ethnolinguistique": ("Ethnolinguistique", "Ethnolinguistics"),
    "Éducation": ("Éducation", "Education"),
    "enseignement": ("Enseignement", "Teaching"),
    "apprentissage": ("Apprentissage", "Learning"),
    "scolarisation": ("Scolarisation", "Schooling"),
    "lecture": ("Lecture", "Reading"),
    "Migration": ("Migration", "Migration"),
    "contraception": ("Contraception", "Contraception"),
    "mortality": ("Mortalité", "Mortality"),
    "under-five mortality": ("Mortalité des moins de cinq ans", "Under-five mortality"),
    "langue maternelle": ("Langue maternelle", "Mother tongue"),
}
# « histoire » est la discipline elle-même : pas de concept en double
IGNORER = {"histoire"}

# concepts locaux ajoutés (brouillon à valider) : id, fr, en, définition fr, parent
LOCAUX = [
    ("c_migration_agricole", "Migration agricole", "Agricultural migration",
     "Déplacement de populations, souvent rurales, vers d'autres zones du pays ou de la sous-région pour des raisons liées à l'accès à la terre ou aux revenus agricoles.",
     "k_migration"),
    ("c_cantine_scolaire", "Cantine scolaire", "School canteen",
     "Dispositif de restauration des élèves dans les établissements scolaires, mis en place notamment pour favoriser la fréquentation de l'école.",
     "k_scolarisation"),
    ("c_perkoa", "Perkoa", "Perkoa",
     "Site minier de zinc situé au Burkina Faso, objet de publications sur l'activité minière.",
     "k_industrie_miniere"),
    ("c_femmes_maraicheres", "Femmes maraîchères", "Women market gardeners",
     "Femmes pratiquant le maraîchage, c'est-à-dire la culture de légumes, comme source de revenus et d'alimentation.",
     "c_5dd6c14b"),
    ("c_ressource_pastorale", "Ressource pastorale", "Pastoral resource",
     "Pâturages, points d'eau et autres ressources dont dépend l'élevage extensif.",
     "c_024a76b4"),
]

CREATEURS = ["BELEMBOULLI Massahouda", "ZOUGMORE Hubertine", "KABORE Moise"]


def slug(texte):
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")


def esc(t):
    return t.replace("\\", "\\\\").replace('"', '\\"')


def lire_export(chemin):
    """Lit l'export VocBench (SKOS-XL) : concepts, libellés, définitions, broader."""
    texte = Path(chemin).read_text(encoding="utf-8")
    xl = {}
    for ident, valeur, lang in re.findall(
            r':(xl_[a-z]+_[0-9a-f]+) a skosxl:Label;\s*skosxl:literalForm "((?:[^"\\]|\\.)*)"@(\w+)', texte):
        xl[ident] = (valeur, lang)
    concepts = {}
    for bloc in re.split(r"\n\n", texte):
        m = re.match(r"\s*:(c_[0-9a-f]+) a skos:Concept;", bloc)
        if not m:
            continue
        cid = m.group(1)
        labels = re.search(r"skosxl:prefLabel ([^;]+);", bloc).group(1)
        refs = [r.strip().lstrip(":") for r in labels.split(",")]
        pref = {}
        for r in refs:
            if r in xl:
                valeur, lang = xl[r]
                pref[lang] = valeur
        d = re.search(r'skos:definition "((?:[^"\\]|\\.)*)"@fr', bloc)
        b = re.search(r"skos:broader :(c_[0-9a-f]+)", bloc)
        concepts[cid] = {"pref": pref, "def": d.group(1) if d else None,
                         "broader": b.group(1) if b else None,
                         "top": "skos:topConceptOf" in bloc}
    return concepts


def ecrire_concept(out, cid, pref, broader=None, top=False, definition=None,
                   exact=(), close=(), alt=(), note=None, graph_match=None):
    out.append(f":{cid} a skos:Concept ;")
    for lang in ("fr", "en"):
        if lang in pref:
            out.append(f'    skos:prefLabel "{esc(pref[lang])}"@{lang} ;')
    for a, lang in alt:
        out.append(f'    skos:altLabel "{esc(a)}"@{lang} ;')
    if definition:
        out.append(f'    skos:definition "{esc(definition)}"@fr ;')
    out.append("    skos:inScheme :schema_shs ;")
    if top:
        out.append("    skos:topConceptOf :schema_shs ;")
    if broader:
        out.append(f"    skos:broader :{broader} ;")
    if graph_match:
        out.append(f"    skos:exactMatch <{graph_match}> ;")
    for u in exact:
        out.append(f"    skos:exactMatch <{u}> ;")
    for u in close:
        out.append(f"    skos:closeMatch <{u}> ;")
    if note:
        out.append(f'    skos:scopeNote "{esc(note)}"@fr ;')
    out[-1] = out[-1][:-1] + "."
    out.append("")


def main(src, csv_path, dest):
    anciens = lire_export(src)
    # alignements groupés par mot-clé
    groupes = {}
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            g = groupes.setdefault(r["mot_cle"], {"disc": r["discipline_test"], "exact": [], "close": []})
            (g["exact"] if r["relation"] == "exactMatch" else g["close"]).append(r["uri_cible"])

    out = []
    out += [
        f"@prefix : <{NS}> .",
        "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .",
        "@prefix dct: <http://purl.org/dc/terms/> .",
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        f"<{NS}> a owl:Ontology ;",
        '    dct:title "Thésaurus SHS ÉLIORA G3"@fr ;',
        "    dct:license <https://creativecommons.org/licenses/by/4.0/> .",
        "",
    ]

    # schéma + métadonnées
    tops = [v[0] for v in DISCIPLINES.values()]
    out.append(":schema_shs a skos:ConceptScheme ;")
    out.append('    skos:prefLabel "Sciences humaines et sociales"@fr ;')
    out.append('    skos:prefLabel "Humanities and Social Sciences"@en ;')
    out.append('    dct:title "Thésaurus SHS ÉLIORA G3"@fr ;')
    out.append('    dct:title "ELIORA G3 SHS thesaurus"@en ;')
    out.append('    dct:description "Thésaurus des sciences humaines et sociales du groupe G3 : 6 disciplines, mots-clés alignés sur UNESCO, ELSST, RAMEAU et PACTOLS, et notions locales de la recherche burkinabè."@fr ;')
    for c in CREATEURS:
        out.append(f'    dct:creator "{c}" ;')
    out.append('    dct:created "2026-12-10"^^xsd:date ;')
    out.append("    dct:license <https://creativecommons.org/licenses/by/4.0/> ;")
    out.append("    dct:language <http://id.loc.gov/vocabulary/iso639-1/fr> , <http://id.loc.gov/vocabulary/iso639-1/en> ;")
    out.append("    skos:hasTopConcept " + " , ".join(f":{t}" for t in tops) + " .")
    out.append("")

    # disciplines (identifiants d'origine)
    for nom, (cid, gslug) in DISCIPLINES.items():
        pref = dict(anciens[cid]["pref"])
        alt = []
        if nom == "Histoire et Archéologie":
            alt = [("Histoire & Archéologie", "fr")]
        ecrire_concept(out, cid, pref, top=True, alt=alt, graph_match=GRAPH_DISC + gslug)

    # concepts locaux d'origine (définitions conservées)
    for cid in ("c_eb969d01", "c_024a76b4"):
        a = anciens[cid]
        ecrire_concept(out, cid, a["pref"], broader=a["broader"], definition=a["def"])

    # concepts issus des alignements
    ids = {}
    deja = set()
    for mot, g in groupes.items():
        if mot in IGNORER or mot not in LABELS:
            continue
        cid = "k_" + slug(LABELS[mot][0])
        if cid in deja:
            continue
        deja.add(cid)
        ids[mot] = cid
        fr, en = LABELS[mot]
        parent = DISCIPLINES[g["disc"]][0]
        ecrire_concept(out, cid, {"fr": fr, "en": en}, broader=parent,
                       exact=sorted(set(g["exact"])), close=sorted(set(g["close"])))
    # concepts locaux ajoutés
    for cid, fr, en, d, parent in LOCAUX:
        ecrire_concept(out, cid, {"fr": fr, "en": en}, broader=parent, definition=d)

    Path(dest).write_text("\n".join(out) + "\n", encoding="utf-8")
    n_conc = sum(1 for l in out if l.endswith("a skos:Concept ;"))
    print(f"Écrit : {dest} ({n_conc} concepts)")
    try:
        from rdflib import Graph
        g = Graph().parse(dest, format="turtle")
        print(f"rdflib : fichier valide, {len(g)} triplets")
    except ImportError:
        print("rdflib absent : vérification de syntaxe non faite")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
