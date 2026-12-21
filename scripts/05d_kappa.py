"""05d - Calcule le kappa de Cohen entre annotation_A.csv et annotation_B.csv.
Usage : python scripts/05d_kappa.py
"""
import csv, collections
def lire(f):
    return {r["id"]: r["jugement"].strip().lower() for r in csv.DictReader(open(f, encoding="utf-8-sig"))}
A, B = lire("thesaurus/annotation_A.csv"), lire("thesaurus/annotation_B.csv")
ids = [i for i in A if A[i] and B.get(i)]
n = len(ids)
po = sum(A[i] == B[i] for i in ids) / n
cats = set(A[i] for i in ids) | set(B[i] for i in ids)
ca, cb = collections.Counter(A[i] for i in ids), collections.Counter(B[i] for i in ids)
pe = sum(ca[c] / n * cb[c] / n for c in cats)
k = (po - pe) / (1 - pe) if pe < 1 else 1
print(f"items annotés par les deux : {n}")
print(f"accord observé : {po:.2%}")
print(f"kappa de Cohen : {k:.3f}")
print("désaccords :", [i for i in ids if A[i] != B[i]])
