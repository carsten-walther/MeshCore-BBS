# MeshCore BBS — modifications et commandes

Ce document récapitule les ajouts spécifiques intégrés au dépôt F6CYK, les commandes disponibles côté radio MeshCore et les commandes d'administration depuis le PC.

> Les commandes MeshCore sont envoyées en message privé (DM) au nœud BBS. Les commandes de console PC sont exécutées dans le terminal d'administration du BBS. Elles ne sont pas interchangeables.

## 1. Modifications apportées

Les évolutions suivantes ont été intégrées à la branche principale :

### Météo

- Ajout de la commande MeshCore `!weather [lieu]`.
- La météo utilise wttr.in avec Open-Meteo en solution de repli.
- Ajout de `!weather-channel <lieu>` : récupère le résultat du plugin météo et le publie dans le canal MeshCore `#test`. Le BBS renvoie une confirmation en DM.

### Marées

- Ajout du plugin `tide`, activable dans `bbs.features.commands`.
- La commande `!tide <port> [date]` fournit les horaires et hauteurs des pleines mers (PM) et basses mers (BM), avec coefficient lorsqu'il est disponible.
- Les données sont obtenues auprès de l'API api-maree.fr. La variable d'environnement `TIDE_API_KEY` doit être configurée côté serveur.
- Les formats de date acceptés par le plugin sont `demain`, `JJ/MM/AAAA` et `AAAA-MM-JJ`. Sans date, la journée courante est utilisée.
- Ajout de `!tide-channel <port> [date]` : publie le résultat du plugin marées dans `#test` et confirme l'opération en DM.

### Publication d'une annonce Flood depuis MeshCore

- Ajout de la commande `!advert --flood` pour déclencher une annonce Flood depuis un DM MeshCore.
- Cette commande n'est enregistrée que si une liste d'autorisation est configurée.
- L'accès est limité à la clé publique complète de l'appareil autorisé, configurée sous `bbs.features.advert_admin_pubkeys`.
- Toute autre clé publique est refusée. L'argument doit être exactement `--flood`.
- Le BBS considère la demande acceptée uniquement si le firmware retourne `EventType.OK`. Le message de confirmation indique l'acceptation par le périphérique ; il ne constitue pas une preuve de réception ou de propagation par les autres nœuds.

Exemple de configuration (ne jamais publier de vraie clé publique d'administration dans un dépôt public) :

```yaml
bbs:
  features:
    advert_admin_pubkeys:
      - "REMPLACER_PAR_LA_CLE_PUBLIQUE_COMPLETE_AUTORISEE"
```

### Corrections de compatibilité et de fiabilité

- Adaptation du plugin marées au format actuel de réponse de l'endpoint `/sites` de l'API, qui renvoie un objet contenant `sites`.
- Ajout de tests pour les commandes de publication météo et marées, les contrôles d'autorisation de la commande advert et la validation de la réponse du firmware.
- Renforcement du contrôle de résultat de `!advert --flood` : seul un événement `OK` est considéré comme une acceptation.
- Corrections de conformité CI (retours à la ligne finaux et assertion de test).

## 2. Commandes envoyées depuis MeshCore

Envoyer ces commandes en DM au nœud BBS.

### Commandes générales et rooms

| Commande | Fonction |
|---|---|
| `!help` | Liste compacte des commandes disponibles. |
| `!help <commande>` | Aide détaillée sur une commande. |
| `!help extras` | Liste des commandes optionnelles activées. |
| `!rooms` | Liste les rooms disponibles, leur nombre de membres et l'ancienneté du dernier message. |
| `!join <room>` | Rejoindre une room. |
| `!leave` | Quitter la room actuelle. |
| `!whereami` ou `!pwd` | Afficher la room actuelle et le nombre de messages non lus. |
| `!post <texte>` | Publier un message dans la room actuelle. |
| `!read [n]` | Lire les nouveaux messages de la room actuelle, avec une limite facultative. |
| `!search <texte>` | Rechercher dans les messages de la room actuelle. |
| `!who` | Lister les membres de la room actuelle et leur activité récente. |
| `!undo` | Supprimer son dernier message dans le délai autorisé. |

### Messages privés et utilisateurs

| Commande | Fonction |
|---|---|
| `!msg [nom] <texte>` | Envoyer un message privé à un utilisateur. |
| `!msg <préfixe_de_clé> <texte>` | Envoyer un message privé en utilisant un préfixe de clé publique. |
| `!reply <texte>` | Répondre au dernier message privé reçu. |
| `!inbox` | Lire les messages privés non lus. |
| `!users` | Lister les utilisateurs récemment actifs. |
| `!seen <nom>` | Afficher la dernière activité d'un utilisateur ; dépend de l'activation de la commande. |
| `!whoami` | Afficher l'identité reconnue par le BBS ; dépend de l'activation de la commande. |

Pour les noms comportant des espaces, utiliser la forme entre crochets, par exemple `!msg [Nom Complet] Bonjour`.

### Services météo, marées et radio

| Commande | Fonction |
|---|---|
| `!weather [lieu]` | Afficher la météo actuelle ; sans lieu, utilise le lieu configuré. |
| `!weather-channel <lieu>` | Publier la météo dans le canal `#test`. |
| `!solar` | Afficher les indices solaires et les conditions des bandes HF. |
| `!tide <port> [date]` | Afficher les horaires et hauteurs des marées du port et de la date demandés. |
| `!tide-channel <port> [date]` | Publier les horaires de marée dans le canal `#test`. |
| `!ping` | Afficher les informations de signal du dernier message (SNR, RSSI, sauts, chemin) et la moyenne sur 24 h. |
| `!stats` | Afficher les compteurs d'utilisateurs, de messages et de rooms. |

Les commandes optionnelles dépendent de la configuration `bbs.features.commands`. Les commandes de publication météo et marées sont ajoutées automatiquement lorsque leur plugin correspondant est chargé.

### Commande d'administration MeshCore restreinte

| Commande | Fonction |
|---|---|
| `!advert --flood` | Demander au périphérique d'envoyer une annonce Flood. Réservée aux clés publiques présentes dans `bbs.features.advert_admin_pubkeys`. |

Cette commande est volontairement limitée à l'appareil autorisé. Ne pas ajouter de clé privée ni de secret API dans le dépôt.

## 3. Commandes de la console PC (administration BBS)

Dans l'installation Docker, ouvrir la console interactive depuis le terminal du serveur :

```bash
docker exec -it meshcore-bbs python admin.py
```

L'invite `bbs>` indique que la console d'administration est ouverte. Saisir `help` pour afficher l'aide, puis `quit` pour quitter.

### Informations générales

| Commande à l'invite `bbs>` | Fonction |
|---|---|
| `help` | Afficher l'aide de la console. |
| `stats` | Afficher les compteurs utilisateurs, messages et rooms. |
| `users` | Lister les utilisateurs et leur dernière activité. |
| `rooms` | Lister les rooms, leurs membres et le dernier message. |

### Consultation et gestion des messages

| Commande | Fonction |
|---|---|
| `posts <room> [-n N]` | Afficher les derniers messages d'une room (20 par défaut). Exemple : `posts lobby -n 50`. |
| `purge-posts --days N` | Marquer comme supprimés les messages plus anciens que N jours. |
| `purge-posts --room <room>` | Marquer comme supprimés tous les messages d'une room. |
| `delete-post <id>` | Marquer comme supprimé un message identifié par son ID. |

### Gestion des utilisateurs

| Commande | Fonction |
|---|---|
| `kick <pubkey>` | Retirer un utilisateur de toutes les rooms. |
| `delete-user <pubkey>` | Supprimer un utilisateur et marquer ses messages comme supprimés. |

Un préfixe unique de clé publique peut être utilisé. Si le préfixe correspond à plusieurs utilisateurs, la console signale l'ambiguïté.

### Gestion des rooms

| Commande | Fonction |
|---|---|
| `room-add <nom>` | Créer une room dans la base de données. |
| `room-delete <nom>` | Supprimer une room, ses adhésions et marquer ses messages comme supprimés. |
| `room-members <nom>` | Afficher les membres d'une room et leur dernière activité. |
| `room-kick <nom> <pubkey>` | Retirer un utilisateur d'une room précise. |

**Attention :** `room-delete` est une opération destructive. `room-add` crée la room dans la base de données ; pour la conserver après redémarrage, ajouter également son nom à `bbs.rooms.names` dans le fichier de configuration.

### Commandes agissant sur le périphérique MeshCore

Ces commandes nécessitent que le processus BBS soit en fonctionnement : la connexion radio est détenue par le BBS et les opérations passent par son socket d'administration.

| Commande à l'invite `bbs>` | Fonction |
|---|---|
| `contacts` | Lister les contacts connus du périphérique à la suite de leurs annonces. |
| `device-info` | Afficher le firmware, les paramètres radio et les statistiques du périphérique. |
| `advert` | Envoyer une annonce standard immédiatement. |
| `advert --flood` | Envoyer une annonce Flood immédiatement depuis la console PC. |
| `advert-channel --channel <nom> --text <texte>` | Publier immédiatement un texte dans un canal donné. |
| `advert-channels` | Envoyer immédiatement les annonces des canaux configurés. |
| `weather-channel <lieu>` | Publier la météo dans le canal `#test`. |

Exemple :

```text
bbs> posts Le-Havre -n 20
bbs> device-info
bbs> weather-channel Le Havre
```

### Exécution ponctuelle depuis le terminal Linux

Les commandes d'administration peuvent aussi être exécutées sans ouvrir la console interactive :

```bash
docker exec -it meshcore-bbs python admin.py stats
docker exec -it meshcore-bbs python admin.py rooms
docker exec -it meshcore-bbs python admin.py posts lobby -n 50
docker exec -it meshcore-bbs python admin.py contacts
docker exec -it meshcore-bbs python admin.py device-info
docker exec -it meshcore-bbs python admin.py advert --flood
```

## 4. Journaux et état du service Docker

Depuis le terminal Linux du serveur :

```bash
docker logs --tail 100 -f meshcore-bbs
```

Arrêter le suivi des logs avec `Ctrl+C` (cela n'arrête pas le conteneur).

Vérifier l'état et le healthcheck :

```bash
docker inspect --format 'État={{.State.Status}} Santé={{.State.Health.Status}} Image={{.Config.Image}}' meshcore-bbs
```

## 5. Configuration et sécurité

- Les commandes optionnelles MeshCore sont activées dans `bbs.features.commands`.
- Les rooms disponibles sont définies dans `bbs.rooms.names`.
- Le plugin marées nécessite `TIDE_API_KEY` dans l'environnement du conteneur. Conserver cette clé dans le fichier d'environnement local protégé, jamais dans Git.
- La commande MeshCore `!advert --flood` est contrôlée par `bbs.features.advert_admin_pubkeys`, qui contient les clés publiques complètes autorisées.
- La console PC est une interface d'administration locale. Il n'existe pas de commande d'administration générale accessible à tous les utilisateurs MeshCore.
- Les commandes de suppression de messages, d'utilisateurs ou de rooms doivent être utilisées avec prudence.

## 6. Références de code

- `app/bbs/bbs.py` : routeur MeshCore et commandes de publication.
- `app/bbs/plugins/weather.py`, `solar.py`, `tide.py` : plugins météo, solaire et marées.
- `app/admin.py` : console interactive et commandes d'administration PC.
- `app/bbs/adminserver.py` : socket local utilisé pour les opérations sur le périphérique.
- `config/config.example.yaml` : exemple de configuration et activation des commandes.
