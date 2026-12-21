#!/usr/bin/env python3
"""Étape 1 : nettoyage et analyse du corpus ProGRES (groupe G3, SHS).

Usage :
    python3 scripts/01_nettoyage.py data/brut/corpus_G3.csv data/propre

Entrée : CSV fourni par l'enseignant (colonnes : id_publication, url_source, type, titre,
resume, annee, reference_bibliographique, lien_article, doi, discipline, mots_cles,
ids_auteurs_anonymes). L'ancien format de l'échantillon (id_progres, ...) est aussi accepté.

Sorties (dossier de sortie) :
    publications_propres.csv    une ligne par publication
    publications_mots_cles.csv  une ligne par couple publication - mot-clé (+ langue)
    top_mots_cles.csv           fréquences des mots-clés, top 100
    statistiques.csv            indicateurs globaux et par discipline
    journal_corrections.csv     chaque correction automatique (avant, après, règle)
"""
import argparse
import re
import unicodedata
from pathlib import Path

import pandas as pd

# nom attendu -> noms acceptés dans le fichier d'entrée
ALIAS = {
    "id_publication": ["id_publication", "id_progres"],
    "url_source": ["url_source", "url_fiche"],
    "type": ["type"],
    "titre": ["titre"],
    "resume": ["resume", "résumé"],
    "annee": ["annee", "année"],
    "reference": ["reference_bibliographique", "revue_volume_pages_brut"],
    "lien_article": ["lien_article", "lien_article_brut"],
    "doi": ["doi"],
    "discipline": ["discipline", "discipline_progres"],
    "mots_cles": ["mots_cles", "mots_cles_brut"],
    "ids_auteurs": ["ids_auteurs_anonymes", "ids_auteurs_internes"],
}

CORRECTIONS_MOTS_CLES = {"form facto": "form factor"}  # à enrichir

STOP_FR = {"le", "la", "les", "de", "des", "du", "un", "une", "et", "en", "au", "aux", "pour",
           "dans", "sur", "par", "est", "que", "qui", "ce", "cette", "ces", "sont", "nous",
           "avec", "ou", "à", "l", "d", "au"}
STOP_EN = {"the", "of", "and", "in", "for", "on", "with", "from", "to", "an", "a", "by", "at",
           "as", "is", "are", "this", "that", "these", "was", "were", "which", "we", "be"}
MOTS_FR = {"burkinabè", "société", "éducation", "pauvreté", "femmes", "enfants", "jeunes",
           "langue", "langues", "histoire", "village", "famille", "migration", "foncier",
           "conflit", "genre", "retraite", "veuvage", "scolaire", "déplacés", "mariage"}
MOTS_EN = {"education", "school", "social", "women", "children", "youth", "language", "history",
           "family", "land", "conflict", "gender", "security", "climate", "policy",
           "development", "rural", "urban", "identity", "health"}
SUFFIXES_FR = ("tion", "ique", "iques", "ité", "ités", "isme", "ment", "aire", "aires", "eux", "euse")
SUFFIXES_EN = ("tion", "ing", "ity", "ness", "ogy", "ics", "ship", "ment", "ism")
NEUTRES = {"burkina faso", "ouagadougou", "bobo-dioulasso", "bobo dioulasso", "sahel",
           "sub-saharan africa", "afrique", "covid-19"}

PLACEHOLDERS = {"aucun mot-clé renseigné", "aucun mot clé renseigné", "n/a", "-", "néant"}
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>]+", re.I)
JOURNAL = []


def log(id_, champ, avant, apres, regle):
    if avant != apres:
        JOURNAL.append({"id_publication": id_, "champ": champ, "avant": avant,
                        "apres": apres, "regle": regle})


def nfc(s):
    s = re.sub(r"\s+([̀-ͯ])", r"\1", s)   # espace avant un diacritique
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"\s+", " ", s).strip()


def est_majuscule(s):
    lettres = [c for c in s if c.isalpha()]
    return bool(lettres) and sum(c.isupper() for c in lettres) / len(lettres) > 0.7


def extraire_doi(*champs):
    for c in champs:
        m = DOI_RE.search(c or "")
        if m:
            return m.group(0).rstrip(".,;)").lower()
    return ""


def eclater_mots_cles(brut):
    s = nfc(brut).strip(" .")
    if not s:
        return []
    out = []
    for k in re.split(r"[;,]|\s[–—]\s", s):
        k = k.strip(" .«»\"'")
        if k and k.casefold() not in PLACEHOLDERS:
            out.append(k)
    return out


def langue_texte(texte):
    mots = re.findall(r"\w+", texte.casefold().replace("’", "'"))
    fr = sum(m in STOP_FR for m in mots)
    en = sum(m in STOP_EN for m in mots)
    return "fr" if fr > en else "en" if en > fr else "indetermine"


def langue_mot_cle(original):
    norm = original.casefold()
    if re.fullmatch(r"[A-Z0-9]{2,6}s?", original) or norm in NEUTRES:
        return "neutre"
    if re.search(r"[ɛɔɲŋɓɗ]", norm):
        return "langue_nationale"
    mots = re.findall(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*", norm)
    fr = sum(1 for w in mots if w in MOTS_FR or w in STOP_FR or re.search(r"[éèêëàâùûçôîï]", w)
             or w.endswith(SUFFIXES_FR))
    en = sum(1 for w in mots if w in MOTS_EN or w in STOP_EN or w.endswith(SUFFIXES_EN))
    # les suffixes -tion / -ment existent dans les deux langues : on ne conclut que si un marqueur propre existe
    if fr == en:
        return "indetermine"
    return "fr" if fr > en else "en"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("entree")
    ap.add_argument("sortie")
    args = ap.parse_args()

    df = pd.read_csv(args.entree, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    col = {}
    for cible, noms in ALIAS.items():
        trouve = next((n for n in noms if n in df.columns), None)
        if trouve is None and cible not in ("resume",):
            raise SystemExit(f"Colonne introuvable pour « {cible} » (cherché : {noms})")
        col[cible] = trouve
    get = lambda r, k: r[col[k]] if col[k] else ""

    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)

    pubs, couples = [], []
    for _, r in df.iterrows():
        id_ = get(r, "id_publication").strip()
        anomalies = []

        titre = nfc(get(r, "titre"))
        log(id_, "titre", get(r, "titre"), titre, "espaces / Unicode NFC")
        if est_majuscule(titre):
            anomalies.append("titre_majuscules")
        if len(titre) > 250 or re.search(r"\bpp\.|\bActes\b|\bEditions?\s*:", titre):
            anomalies.append("titre_contient_reference")

        resume = nfc(get(r, "resume"))
        if len(resume) < 30:
            anomalies.append("resume_inutilisable")
        lang_resume = langue_texte(resume) if len(resume) >= 30 else "indetermine"

        doi = extraire_doi(get(r, "doi"), get(r, "lien_article"))
        log(id_, "doi", get(r, "doi"), doi, "DOI extrait, minuscules")
        if not doi:
            anomalies.append("doi_absent")

        type_ = get(r, "type").strip().capitalize() or "Non renseigné"
        if type_ == "Non renseigné":
            anomalies.append("type_absent")

        ids = [i.strip() for i in re.split(r"[|;]", get(r, "ids_auteurs")) if i.strip()]
        if not ids:
            anomalies.append("aucun_id_auteur")

        mots = eclater_mots_cles(get(r, "mots_cles"))
        if not mots:
            anomalies.append("aucun_mot_cle")
        lt = langue_texte(titre)
        langue_ref = lang_resume if lang_resume != "indetermine" else lt
        for brut in mots:
            norm = re.sub(r"\s+", " ", brut.casefold()).strip()
            norm = CORRECTIONS_MOTS_CLES.get(norm, norm)
            if norm != brut.casefold():
                log(id_, "mot_cle", brut, norm, "correction manuelle connue")
            lg = langue_mot_cle(brut)
            couples.append({
                "id_publication": id_, "discipline": nfc(get(r, "discipline")),
                "mot_cle_brut": brut, "mot_cle": norm, "langue": lg,
                # si le mot-clé seul ne permet pas de conclure : langue du résumé (approximation)
                "langue_probable": lg if lg == "neutre" or lg == "langue_nationale"
                                   else (lg if lg != "indetermine" else langue_ref),
            })

        pubs.append({
            "id_publication": id_, "url_source": get(r, "url_source"), "type": type_,
            "titre": titre, "annee": int(get(r, "annee")) if get(r, "annee").strip().isdigit() else "",
            "revue_ou_reference": nfc(get(r, "reference")), "doi": doi,
            "discipline": nfc(get(r, "discipline")), "resume": resume,
            "langue_resume": lang_resume, "mots_cles_nettoyes": " | ".join(mots),
            "nb_mots_cles": len(mots), "ids_auteurs_anonymes": "|".join(ids),
            "anomalies": ";".join(anomalies),
        })

    pubs = pd.DataFrame(pubs)
    couples = pd.DataFrame(couples)

    top = (couples.groupby("mot_cle")
           .agg(frequence=("id_publication", "size"), nb_publications=("id_publication", "nunique"),
                langue=("langue_probable", "first"), exemple=("mot_cle_brut", "first"))
           .reset_index()
           .sort_values(["frequence", "mot_cle"], ascending=[False, True]).head(100))

    n = len(couples)
    stats = [
        ("publications", len(pubs)),
        ("couples_publication_motcle", n),
        ("mots_cles_distincts", couples["mot_cle"].nunique()),
        ("mots_cles_par_publication_moyenne", round(n / max(len(pubs), 1), 2)),
        ("mots_cles_apparaissant_une_seule_fois", int((couples["mot_cle"].value_counts() == 1).sum())),
        ("doi_absents", int((pubs["doi"] == "").sum())),
        ("types_absents", int((pubs["type"] == "Non renseigné").sum())),
        ("resumes_inutilisables", int(pubs["anomalies"].str.contains("resume_inutilisable").sum())),
        ("titres_avec_reference_collee", int(pubs["anomalies"].str.contains("titre_contient_reference").sum())),
        ("ids_auteurs_distincts", pubs["ids_auteurs_anonymes"].nunique()),
    ]
    for langue in ("fr", "en", "neutre", "langue_nationale", "indetermine"):
        k = int((couples["langue"] == langue).sum())
        stats.append((f"mots_cles_langue_{langue}", k))
        stats.append((f"part_mots_cles_langue_{langue}_pct", round(100 * k / max(n, 1), 1)))
    base = couples[~couples["langue_probable"].isin(["neutre", "langue_nationale"])]
    for langue in ("fr", "en"):
        k = int((base["langue_probable"] == langue).sum())
        stats.append((f"part_{langue}_probable_hors_neutres_pct", round(100 * k / max(len(base), 1), 1)))
    for d, k in pubs["discipline"].value_counts().items():
        stats.append((f"discipline: {d}", int(k)))
    for a, k in pubs["annee"].value_counts().sort_index().items():
        stats.append((f"annee: {a}", int(k)))
    for t, k in pubs["type"].value_counts().items():
        stats.append((f"type: {t}", int(k)))

    pubs.to_csv(sortie / "publications_propres.csv", index=False, encoding="utf-8")
    couples.to_csv(sortie / "publications_mots_cles.csv", index=False, encoding="utf-8")
    top.to_csv(sortie / "top_mots_cles.csv", index=False, encoding="utf-8")
    pd.DataFrame(stats, columns=["indicateur", "valeur"]).to_csv(
        sortie / "statistiques.csv", index=False, encoding="utf-8")
    pd.DataFrame(JOURNAL, columns=["id_publication", "champ", "avant", "apres", "regle"]).to_csv(
        sortie / "journal_corrections.csv", index=False, encoding="utf-8")
    print(f"{len(pubs)} publications, {n} couples publication-mot-clé "
          f"({couples['mot_cle'].nunique()} mots-clés distincts) -> {sortie}")


if __name__ == "__main__":
    main()
