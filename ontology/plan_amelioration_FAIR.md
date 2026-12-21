# Plan d'amélioration FAIR — ÉLIORA G3 (SHS)

Livrable 7 (partie « score FAIR avec plan d'amélioration »).

## 1. Scores mesurés (FOOPS!, ontologie `eliora_g3.owl`)

| Étape | Score global | Action qui l'a fait évoluer |
|---|---|---|
| Version initiale | 36 % | — |
| Après métadonnées | 67 % | licence, créateurs, versions, préfixe `vann` |
| Version actuelle | **90 %** | IRI de version, sérialisations WIDOCO corrigées |

Détail actuel : Findable 2,83/4 — Accessible 0 — Interoperable 3/3 — Reusable 7,67/8.

## 2. Plan d'amélioration

| # | Problème constaté | Principe | Action | Qui | Effort | Effet attendu |
|---|---|---|---|---|---|---|
| 1 | L'IRI `https://w3id.org/eliora/g3` n'est pas enregistrée : elle ne se résout pas | A1 (Accessible) | Déposer une demande de redirection sur le dépôt `perma-id/w3id.org` (fichier `.htaccess` vers la page WIDOCO hébergée) | Groupe | Faible (1 demande) | Accessible > 0 ; Findable en hausse |
| 2 | Les termes gardent des IRI `example.org` | F1 | Migrer les IRI des termes vers `w3id.org/eliora/g3/...` une fois (1) acceptée | Groupe | Moyen | IRI persistantes pour toutes les ressources |
| 3 | Documentation et services hébergés sur la machine d'un membre | A1, F4 | Héberger WIDOCO et Skosmos sur GitHub Pages ou un serveur de l'université | Binôme | Moyen | Accès stable et public |
| 4 | Pas de DOI pour l'ontologie et le thésaurus | F1, F4 | Archiver une version sur Zenodo (DOI) et le citer dans les métadonnées | Groupe | Faible | Citabilité, trouvabilité |
| 5 | qSKOS : 34 relations `broader` sans `narrower` inverse | Qualité / I | Lancer `scripts/04c_ajouter_narrower.py` et re-valider (SHACL + qSKOS) | Toi | Faible | Critère « Unidirectionally Related Concepts » en baisse |
| 6 | qSKOS : critère « No Common Languages » en échec | Qualité / I | Identifier les concepts sans libellé fr/en commun (requête SPARQL), ajouter les libellés manquants | Binôme (VocBench) | Faible | 27/28 ou 28/28 |
| 7 | 28 correspondances ajoutées par script, contrôlées par échantillonnage seulement (50 sur 148 ; accord 96 %, kappa 0,83) | R1.2 (provenance, qualité) | Si temps disponible : relecture complète par deux annotateurs ; sinon, conserver et signaler la méthode | Groupe | Faible | Alignements plus fiables |
| 8 | RAMEAU (36 %) et PACTOLS (26 %) sous-estimés | I | Obtenir leurs exports (Opentheso RDF/SKOS, data.bnf.fr) et relancer `05e_completer_referentiel.py` | Groupe | Moyen | Couverture réelle |
| 9 | Aucun libellé en langue nationale (mooré, dioula, fulfulde) | R | Ajouter des libellés `@mos`, `@dyu`, `@ff` avec une source locale | Groupe | Élevé | Thésaurus plus utile localement |
| 10 | Disciplines non alignées sur OECD FORD | I | Intégrer le schéma du groupe transversal quand il sera disponible | Groupe transversal | Dépend d'autrui | Interopérabilité entre groupes |

## 3. Priorités

1. **Court terme (avant la soutenance)** : 5, 6 (7 est optionnel) — rapides, mesurables par relance des scripts.
2. **Moyen terme** : 1, 2, 3, 4 — ce sont ceux qui font monter les notes « Accessible » et « Findable » de FOOPS!.
3. **Long terme** : 8, 9, 10 — dépendent de sources externes.

## 4. Vérification

Après chaque action : relancer `python scripts/07b_shacl_thesaurus.py`, qSKOS et FOOPS!, puis noter le nouveau score dans ce tableau.
