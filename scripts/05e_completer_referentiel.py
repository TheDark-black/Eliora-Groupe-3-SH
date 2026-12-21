"""05e - Complète la colonne d'un référentiel (ELSST, PACTOLS ou RAMEAU) par libellés exacts fr/en.
Usage (depuis la racine eliora-g3) :
  python scripts/05e_completer_referentiel.py ELSST thesaurus/elsst-7.ttl
  python scripts/05e_completer_referentiel.py PACTOLS thesaurus/pactols.rdf
Entrée/sortie : thesaurus/tableau_alignement_G3_final.csv (une copie de sauvegarde est faite avant).
Règles : libellé préféré identique -> skos:exactMatch ; libellé alternatif identique -> skos:closeMatch ;
seulement si le libellé désigne UN SEUL concept ; les cases déjà remplies ne sont pas touchées.
"""
import csv, sys, shutil, unicodedata, re, collections
from rdflib import Graph, URIRef, Namespace
from rdflib.namespace import SKOS

OWL = Namespace("http://www.w3.org/2002/07/owl#")
ref, fichier = sys.argv[1].upper(), sys.argv[2]
assert ref in ("UNESCO", "ELSST", "RAMEAU", "PACTOLS"), "référentiel inconnu"
table = "thesaurus/tableau_alignement_G3_final.csv"

def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return " ".join(w[:-1] if len(w) > 3 and w.endswith("s") else w for w in s.split())

print("Lecture de", fichier, "(patience, le fichier est lourd)...")
g = Graph(); g.parse(fichier)
obsoletes = {s for s in g.subjects(OWL.deprecated, None)}
pref = collections.defaultdict(set); alt = collections.defaultdict(set)
for p, d in ((SKOS.prefLabel, pref), (SKOS.altLabel, alt)):
    for s, _, o in g.triples((None, p, None)):
        if isinstance(s, URIRef) and s not in obsoletes and getattr(o, "language", None) in ("fr", "en"):
            d[norm(o)].add((str(s), str(o)))
print("libellés préférés :", len(pref), "| alternatifs :", len(alt))

shutil.copy(table, table.replace(".csv", f"_avant_{ref}.csv"))
rows = list(csv.DictReader(open(table, encoding="utf-8-sig")))
ajouts = []
for r in rows:
    if r[ref + "_URI"].strip():
        continue
    k = norm(r["mot_cle"])
    for d, rel in ((pref, "skos:exactMatch"), (alt, "skos:closeMatch")):
        hit = d.get(k)
        if hit and len({u for u, _ in hit}) == 1:
            u, lab = sorted(hit)[0]
            r[ref + "_concept"], r[ref + "_URI"], r[ref + "_relation"] = lab, u, rel
            r[ref + "_validation"] = "Automatique (libellé identique) - à valider"
            ajouts.append((r["mot_cle"], lab, rel))
            break
for r in rows:
    r["nombre_referentiels"] = sum(1 for k in ("UNESCO", "ELSST", "RAMEAU", "PACTOLS") if r[k + "_URI"].strip())
w = csv.DictWriter(open(table, "w", encoding="utf-8-sig", newline=""), fieldnames=rows[0].keys())
w.writeheader(); w.writerows(rows)

print(f"\nnouveaux alignements {ref} : {len(ajouts)}")
for a in ajouts[:15]: print("  ", a)
print()
for k in ("UNESCO", "ELSST", "RAMEAU", "PACTOLS"):
    print(k, sum(1 for r in rows if r[k + "_URI"].strip()), "/", len(rows))
print("répartition :", sorted(collections.Counter(r["nombre_referentiels"] for r in rows).items()))
