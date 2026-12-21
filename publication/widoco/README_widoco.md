# Documentation de l'ontologie avec WIDOCO

La documentation HTML de l'ontologie `eliora_g3.owl` se trouve dans le dossier `ontology/widoco/` avec [WIDOCO](https://github.com/dgarijo/WIDOCO) 1.4.26.

## Ouvrir la documentation

Ouvrir dans un navigateur :
- `ontology/widoco/index-fr.html` (version française) ;
- `ontology/widoco/index-en.html` (version anglaise).

La page présente le titre, les créateurs, la licence, la classe `AuthorBlock`, la propriété `discipline` et le schéma de l'ontologie.

## Documentation

Prérequis : Java 8 ou plus récent (testé avec Java 17.0.12) et le fichier `widoco-1.4.26-jar-with-dependencies_JDK-17.jar` (à télécharger sur la page des versions de WIDOCO) placé dans un dossier `tools/` à la racine du dépôt. Ce dossier est exclu de Git (`.gitignore`) à cause de la taille du fichier (environ 25 Mo).

Depuis la racine du dépôt :
```
java -jar tools/widoco-1.4.26-jar-with-dependencies_JDK-17.jar -ontFile ontology/eliora_g3.owl -outFolder ontology/widoco -getOntologyMetadata -rewriteAll -lang fr-en -webVowl
```

| Option | Effet |
|---|---|
| `-ontFile` | ontologie à documenter |
| `-outFolder` | dossier de sortie |
| `-getOntologyMetadata` | lit le titre, les créateurs et la licence dans l'en-tête de l'ontologie |
| `-rewriteAll` | remplace une documentation déjà générée |
| `-lang fr-en` | documentation en français et en anglais |
| `-webVowl` | ajoute un schéma visuel |

## Limite

L'adresse de l'ontologie (`https://w3id.org/eliora/g3`) n'est pas encore enregistrée auprès de w3id.org : elle ne répond pas. La documentation est donc consultable en local uniquement.
