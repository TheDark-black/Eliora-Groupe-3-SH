"""05c - Crée la feuille d'annotation (50 correspondances au hasard).
Usage : python scripts/05c_feuille_annotation.py
Entrée : thesaurus/tableau_alignement_G3_final.csv
Sorties : thesaurus/annotation_A.csv et thesaurus/annotation_B.csv (identiques, une par annotateur)
Remplir la colonne 'jugement' avec : correct / proche / faux
"""
import csv, random
rows = list(csv.DictReader(open("thesaurus/tableau_alignement_G3_final.csv", encoding="utf-8-sig")))
items = []
for r in rows:
    for ref in ["UNESCO", "ELSST", "RAMEAU", "PACTOLS"]:
        if r[ref + "_URI"].strip():
            items.append((r["mot_cle"], ref, r[ref + "_concept"], r[ref + "_URI"], r[ref + "_relation"]))
random.seed(42)
ech = random.sample(items, min(50, len(items)))
print(len(items), "correspondances au total ; échantillon :", len(ech))
for nom in ("A", "B"):
    w = csv.writer(open(f"thesaurus/annotation_{nom}.csv", "w", encoding="utf-8-sig", newline=""))
    w.writerow(["id", "mot_cle", "referentiel", "concept_propose", "uri", "relation_proposee", "jugement"])
    for i, e in enumerate(ech, 1):
        w.writerow([i, *e, ""])
