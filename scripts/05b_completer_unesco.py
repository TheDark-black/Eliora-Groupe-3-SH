"""05b - Complète la colonne UNESCO du tableau fusionné (libellés exacts fr/en).
Usage (depuis la racine eliora-g3) :
  python scripts/05b_completer_unesco.py thesaurus/tableau_alignement_G3_fusionne.csv thesaurus/unesco-thesaurus.ttl
Sortie : thesaurus/tableau_alignement_G3_final.csv
"""
import csv, sys, unicodedata, re, collections
from rdflib import Graph, Namespace
from rdflib.namespace import SKOS

def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return " ".join(w[:-1] if len(w) > 3 and w.endswith("s") else w for w in s.split())

src, ttl = sys.argv[1], sys.argv[2]
out = "thesaurus/tableau_alignement_G3_final.csv"
g = Graph(); g.parse(ttl)
idx = collections.defaultdict(set)
for p in (SKOS.prefLabel, SKOS.altLabel):
    for s, _, o in g.triples((None, p, None)):
        if getattr(o, "language", None) in ("fr", "en"):
            idx[norm(o)].add((str(s), str(o)))
print("libellés UNESCO indexés :", len(idx))

rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
R = ["UNESCO", "ELSST", "RAMEAU", "PACTOLS"]
ajouts = 0
for r in rows:
    if not r["UNESCO_URI"].strip():
        hit = idx.get(norm(r["mot_cle"]))
        if hit and len({u for u, _ in hit}) == 1:
            u, lab = sorted(hit)[0]
            r["UNESCO_concept"], r["UNESCO_URI"] = lab, u
            r["UNESCO_relation"] = "skos:exactMatch"
            r["UNESCO_validation"] = "Automatique (libellé exact) - à valider"
            ajouts += 1
    r["nombre_referentiels"] = sum(1 for k in R if r[k + "_URI"].strip())
print("nouveaux alignements UNESCO :", ajouts)

w = csv.DictWriter(open(out, "w", encoding="utf-8-sig", newline=""), fieldnames=rows[0].keys())
w.writeheader(); w.writerows(rows)
for k in R:
    print(k, sum(1 for r in rows if r[k + "_URI"].strip()), "/", len(rows))
print("répartition :", sorted(collections.Counter(r["nombre_referentiels"] for r in rows).items()))
print("écrit :", out)
