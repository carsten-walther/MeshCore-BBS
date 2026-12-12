# MeshCore BBS — administration web locale

La première version de l'interface d'administration est intégrée au processus BBS.
Elle est désactivée par défaut. Elle ne démarre que si `BBS_WEB_ADMIN_PASSWORD`
est défini.

## Docker Compose

Dans le fichier `.env` situé à côté de `docker-compose.yaml`, définir :

```dotenv
# Adresse IPv4 LAN de la machine Docker (ex. 192.168.1.20)
BBS_WEB_ADMIN_BIND=192.168.1.20
# Mot de passe long et unique pour le compte web "admin"
BBS_WEB_ADMIN_PASSWORD=remplacer-par-un-secret-long-et-aleatoire
```

Ne pas versionner le fichier `.env`. Restreindre également le port TCP 8080
dans le pare-feu de l'hôte au seul sous-réseau local de confiance.

Recréer le conteneur après modification :

```bash
docker compose up -d --build
```

Puis ouvrir `http://ADRESSE-LAN-DU-SERVEUR:8080` et s'authentifier avec
l'utilisateur `admin` et le mot de passe configuré.

**Sécurité réseau :** HTTP Basic ne chiffre pas les identifiants. Cette version
est destinée à un LAN de confiance uniquement. Pour un réseau partagé ou des
données sensibles, placer l'interface derrière un reverse proxy HTTPS et
limiter l'accès par pare-feu. Ne pas rediriger le port 8080 sur Internet.

## Configuration hors Docker

Définir les variables d'environnement avant de démarrer `main.py` :

- `BBS_WEB_ADMIN_PASSWORD` : active l'interface et définit le mot de passe.
- `BBS_WEB_ADMIN_HOST` : adresse d'écoute du processus (défaut `0.0.0.0`).
- `BBS_WEB_ADMIN_PORT` : port d'écoute (défaut `8080`).
- `BBS_CONFIG` : chemin de configuration BBS, comme pour le serveur radio.

## Fonctionnalités de cette première version

- Tableau de bord (comptes, publications, salons).
- Liste des utilisateurs et filtre local.
- Liste des salons et statistiques.
- Consultation des dernières publications d'un salon.
- Informations de l'équipement radio.
- Authentification HTTP Basic, vérification à temps constant du secret.
- Données obtenues via la socket Unix d'administration du BBS. Le serveur web
  n'ouvre ni SQLite ni une seconde connexion au compagnon MeshCore.

Cette version est volontairement en lecture seule. Les actions de modération,
l'édition de configuration, la gestion MQTT et les journaux seront ajoutés
après validation de ce socle.
