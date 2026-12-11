# Note explicative — Déploiement de MeshCore-BBS avec l’image F6CYK

## 1. Objet

Cette note décrit la mise à jour du déploiement MeshCore-BBS afin d’utiliser l’image Docker publiée par le dépôt GitHub `F6CYK/F6CYK_MeshCore-BBS`, ainsi que la validation de la commande d’administration `weather-channel`.

## 2. Image Docker utilisée

Le dépôt F6CYK publie son image sur GitHub Container Registry (GHCR). L’image configurée dans le fichier `docker-compose.yaml` est désormais :

```text
ghcr.io/f6cyk/f6cyk_meshcore-bbs:latest
```

Le workflow GitHub Actions **Build and publish Docker image** a été vérifié : son exécution sur la branche `main` était réussie.

L’image a ensuite été téléchargée avec :

```bash
docker compose pull meshcore-bbs
```

Puis le service a été recréé avec :

```bash
docker compose up -d meshcore-bbs
```

## 3. Vérification du conteneur

La commande suivante a permis de vérifier l’image réellement utilisée et l’état du service :

```bash
docker ps --filter name=meshcore-bbs
```

Résultat constaté :

- Image : `ghcr.io/f6cyk/f6cyk_meshcore-bbs:latest`
- Nom du conteneur : `meshcore-bbs`
- État : `Up ... (healthy)`

Le conteneur fonctionne donc avec l’image F6CYK et son contrôle de santé indique `healthy`.

## 4. Conservation de la configuration locale

Le nom de l’image a été remplacé dans `docker-compose.yaml`. Les autres paramètres du fichier Compose, notamment les montages de volumes et les réglages locaux, ont été conservés.

Les données persistantes restent montées depuis les répertoires locaux définis dans le fichier Compose.

## 5. Validation de la commande météo

La console d’administration a été ouverte avec :

```bash
docker exec -it meshcore-bbs python admin.py
```

La console a affiché les informations du BBS, notamment le nom `FR76LH_F6CYK_BBS`, les salles `lobby` et `Le-Havre`, ainsi que la base de données `/data/bbs.db`.

La commande suivante a ensuite été exécutée dans l’invite `bbs>` :

```text
weather-channel Le Havre
```

Le test a été déclaré concluant : la commande fonctionne et le message météo est publié dans le canal MeshCore `#test`.

## 6. État final

À l’issue des opérations :

- le service MeshCore-BBS utilise l’image `ghcr.io/f6cyk/f6cyk_meshcore-bbs:latest` ;
- le conteneur est en état `healthy` ;
- la console d’administration est accessible ;
- la commande `weather-channel Le Havre` fonctionne ;
- la publication météo dans le canal `#test` a été validée ;
- les paramètres locaux du fichier Compose ont été préservés.

## 7. Commandes utiles

| Opération | Commande |
|---|---|
| Télécharger l’image | `docker compose pull meshcore-bbs` |
| Démarrer ou recréer le service | `docker compose up -d meshcore-bbs` |
| Vérifier le conteneur | `docker ps --filter name=meshcore-bbs` |
| Ouvrir la console d’administration | `docker exec -it meshcore-bbs python admin.py` |
| Publier la météo dans `#test` | `weather-channel Le Havre` (dans la console `bbs>`) |

---

**Note :** cette documentation décrit l’état constaté à la fin de la mise à jour et du test. Elle ne constitue pas une procédure de restauration ni une description exhaustive de l’architecture du BBS.
