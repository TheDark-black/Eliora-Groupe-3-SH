"""08b - Remplace les 4 fichiers d'ontologie du dossier WIDOCO par ceux de eliora_g3.owl (bon en-tête).
Usage (depuis la racine eliora-g3) :
  python scripts/08b_serialisations_widoco.py ontology/eliora_g3.owl publication/widoco
"""
import sys, shutil
from rdflib import Graph, RDF, OWL
src, dossier = sys.argv[1], sys.argv[2]
g = Graph(); g.parse(src)
onto = [str(s) for s in g.subjects(RDF.type, OWL.Ontology)]
print("IRI d'ontologie trouvée(s) :", onto)
if "https://w3id.org/eliora/g3" not in onto:
    sys.exit("ARRÊT : ce fichier n'a pas l'IRI https://w3id.org/eliora/g3 (mauvaise version de eliora_g3.owl).")
shutil.copy(src, f"{dossier}/ontology.owl")
for ext, fmt in [("ttl", "turtle"), ("nt", "nt"), ("jsonld", "json-ld")]:
    g.serialize(f"{dossier}/ontology.{ext}", format=fmt)
print("OK : ontology.owl, .ttl, .nt, .jsonld remplacés dans", dossier)
