# Déploiement de Skosmos pour le thésaurus SHS ÉLIORA G3

Ce dossier contient la configuration qui permet de publier le thésaurus `thesaurus/eliora_g3_shs_final.ttl` dans une instance **Skosmos locale**, lancée avec Docker. Seule la configuration est versionnée ici : le code de Skosmos est téléchargé séparément (voir l'installation).

## Ce qui est lancé

Trois conteneurs, regroupés dans le projet Docker `skosmos-eliora` :

| Service | Rôle | Adresse sur votre machine |
|---|---|---|
| `fuseki` | base de données RDF (Apache Jena Fuseki 6.2.0, avec index de recherche) | http://localhost:9030 |
| `fuseki-cache` | cache Varnish entre Skosmos et Fuseki | http://localhost:9031 |
| `skosmos` | site web de consultation du thésaurus | **http://localhost:19090** |

Cette installation est indépendante des conteneurs VocBench (`eliora-vocbench`) et Fuseki du projet `deployment` utilisés pour l'étape 4 : elle n'utilise pas les mêmes ports.

## Prérequis

- Docker Desktop ouvert (état « Engine running »), environ 15 Go libres sur le disque C:.
- Git et Git Bash.
- Le fichier `thesaurus/eliora_g3_shs_final.ttl` du dépôt.

## Installation (une seule fois)

1. Télécharger Skosmos, **hors du dépôt** du projet :
   ```
   cd ~
   git clone -c core.autocrlf=false https://github.com/NatLibFi/Skosmos.git skosmos-eliora
   ```
   L'option `core.autocrlf=false` évite que Windows modifie les fins de ligne des scripts du conteneur.
2. Remplacer la configuration par défaut par celle de ce dossier :
   ```
   cp deployment/skosmos/config-docker-compose.ttl ~/skosmos-eliora/dockerfiles/config/config-docker-compose.ttl
   ```
   (à lancer depuis la racine du dépôt du projet).
3. Construire et démarrer les conteneurs (10 à 20 minutes la première fois) :
   ```
   cd ~/skosmos-eliora
   docker compose up -d --build
   ```
4. Charger le thésaurus dans Fuseki (depuis la racine du dépôt du projet) :
   ```
   curl -X POST -H "Content-Type: text/turtle" -T thesaurus/eliora_g3_shs_final.ttl "http://localhost:9030/skosmos/data?graph=http://example.org/eliora/g3/vocab/shs/"
   ```
   La réponse doit indiquer `"count" : 362` (nombre de triplets du fichier).
5. Vider le cache et redémarrer le site :
   ```
   cd ~/skosmos-eliora
   docker compose restart fuseki-cache skosmos
   ```
6. Ouvrir **http://localhost:19090**.

## Utilisation au quotidien

| Besoin | Commande (dans `~/skosmos-eliora`) | Équivalent Docker Desktop |
|---|---|---|
| Relancer Skosmos après un arrêt de Docker ou de l'ordinateur | `docker compose up -d` | bouton triangle de la ligne `skosmos-eliora` |
| Vérifier l'état | `docker compose ps` | |
| Arrêter en conservant les données | `docker compose stop` | bouton carre de la ligne `skosmos-eliora` |
| Lire les messages d'un service | `docker compose logs --tail 30 skosmos` | onglet Logs |

Ne pas utiliser `docker compose down` ni supprimer le groupe dans Docker Desktop : les données chargées dans Fuseki seraient perdues (il faudrait refaire l'étape 4 de l'installation).

## Mettre à jour le thésaurus

Après avoir régénéré `thesaurus/eliora_g3_shs_final.ttl` :
1. effacer l'ancien graphe :
   ```
   curl -X DELETE "http://localhost:9030/skosmos/data?graph=http://example.org/eliora/g3/vocab/shs/"
   ```
2. refaire l'étape 4 de l'installation, puis l'étape 5.

## Configuration du thésaurus

Le fichier `config-docker-compose.ttl` déclare le vocabulaire `:eliora` :

| Paramètre | Valeur |
|---|---|
| Titre | « Thésaurus SHS ÉLIORA G3 » (fr), « ÉLIORA G3 Humanities and Social Sciences Thesaurus » (en) |
| Espace de noms (`void:uriSpace`) | `http://example.org/eliora/g3/vocab/shs/` |
| Graphe Fuseki (`skosmos:sparqlGraph`) | `http://example.org/eliora/g3/vocab/shs/` |
| Langues du contenu | français (par défaut), anglais |

## Problèmes connus

| Symptôme | Cause et solution |
|---|---|
| `read-only file system` pendant le build | le disque interne de Docker est passé en lecture seule (souvent disque presque plein) : libérer de la place, fermer Docker Desktop, lancer `wsl --shutdown` dans PowerShell, relancer Docker Desktop, puis `docker builder prune -f` |
| `docker compose ps` n'affiche rien | les conteneurs sont arrêtés : `docker compose up -d` |
| `Connection reset by peer` pendant le chargement | Fuseki n'a pas fini de démarrer : attendre une minute |
| La page s'affiche sans concepts | cache à vider : `docker compose restart fuseki-cache skosmos`, puis Ctrl+F5 dans le navigateur |
| `port is already allocated` | créer un fichier `.env` dans `~/skosmos-eliora` avec `SKOSMOS_PORT`, `FUSEKI_PORT` et `CACHE_PORT` et d'autres valeurs |

## Limites

- Cette instance est **locale** (accessible depuis la machine qui l'exécute) : elle n'est pas publiée sur internet.
- Les adresses du thésaurus (`example.org`) sont provisoires : elles ne se résolvent pas. Une adresse persistante (w3id.org) est prévue après la publication (voir le livrable 7).
