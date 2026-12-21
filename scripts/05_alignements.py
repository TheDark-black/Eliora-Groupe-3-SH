#!/usr/bin/env python3
"""Étape 5 : transformer les alignements validés en triplets SKOS.

Usage (depuis la racine du dépôt) :
    python scripts/05_alignements.py thesaurus/alignements.csv graph

Entrée : thesaurus/alignements.csv (referentiel, discipline_test, mot_cle, libelle_referentiel,
         relation, uri_cible, remarque)
Sortie : graph/eliora_g3_alignements.ttl et graph/rapport_alignements.txt

Le concept du corpus est retrouvé avec la même clé que dans 06_rdf.py (accents et casse repliés).
"""
import csv
import hashlib
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

BASE = "http://example.org/eliora/g3/"
NS_KW = BASE + "vocab/keyword/"
RELATIONS = {"exactMatch", "closeMatch", "broadMatch", "narrowMatch"}


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s.casefold()).strip()


def slug(key):  # identique à 06_rdf.py
    ascii_ = unicodedata.normalize("NFKD", key).encode("ascii", "ignore").decode()
    ascii_ = re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")[:60]
    h = hashlib.md5(key.encode("utf-8")).hexdigest()[:6]
    return f"{ascii_}-{h}" if ascii_ else h


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    ttl = Path(out) / "eliora_g3_alignements.ttl"
    n = 0
    stats = Counter()
    with open(ttl, "w", encoding="utf-8") as f:
        f.write("@prefix skos: <http://www.w3.org/2004/02/skos/core#> .\n\n")
        for r in rows:
            rel = r["relation"].strip()
            if rel not in RELATIONS:
                raise SystemExit(f"Relation inconnue : {rel!r} (mot-clé {r['mot_cle']})")
            sujet = NS_KW + slug(fold(r["mot_cle"]))
            cible = r["uri_cible"].strip().replace(" ", "%20")
            f.write(f"<{sujet}> skos:{rel} <{cible}> .\n")
            n += 1
            stats[(r["referentiel"], rel)] += 1
    rapport = [f"Fichier produit : {ttl}", f"Alignements : {n}"]
    for (ref, rel), k in sorted(stats.items()):
        rapport.append(f"  {ref:8s} {rel:11s} {k}")
    texte = "\n".join(rapport)
    (out / "rapport_alignements.txt").write_text(texte + "\n", encoding="utf-8")
    print(texte)


if __name__ == "__main__":
    main()
