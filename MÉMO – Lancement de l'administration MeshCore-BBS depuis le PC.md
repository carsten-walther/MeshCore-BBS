# MÉMO – Lancement de l'administration MeshCore-BBS depuis le PC

## 1. Connexion au serveur depuis Windows

1. Ouvrir **Windows PowerShell**.
2. Saisir la commande SSH :

```
ssh meshcore-bbs@192.168.1.34
```

1. Attendre l'affichage de l'invite :

```
meshcore-bbs@meshcore-bbs:~$
```

La connexion au serveur est établie.

## 2. Lancer la console d'administration BBS

Depuis l'invite SSH, saisir :

```
docker exec -it meshcore-bbs python admin.py
```

La console affiche notamment :

```
MeshCore BBS Admin — type 'help' for commands, 'quit' to exit
bbs>
```

La console d'administration est maintenant accessible.

## 3. Commandes principales

### Consulter l'état de la BBS

```
stats
```

Affiche le nombre d'utilisateurs, de messages et de salons.

```
users
```

Liste les utilisateurs connus.

```
rooms
```

Liste les salons et leur activité.

### Consulter les salons

```
room-members lobby
```

Affiche les membres du salon lobby.

```
room-members Le-Havre
```

Affiche les membres du salon Le-Havre.

### Consulter les messages

```
posts lobby
```

Affiche les messages du salon lobby.

```
posts Le-Havre
```

Affiche les messages du salon Le-Havre.

### Afficher l'aide

```
help
```

Affiche toutes les commandes disponibles.

## 4. Quitter la console

Pour quitter l'administration :

```
quit
```

On revient alors à l'invite SSH :

```
meshcore-bbs@meshcore-bbs:~$
```

Pour fermer la connexion au serveur :

```
exit
```

On revient à Windows PowerShell.

## 5. Points de vigilance

- Respecter exactement l'orthographe des commandes.
- Laisser un espace entre la commande et son paramètre.
- Les noms de salons doivent être respectés, notamment `Le-Havre`.
- Ne pas confondre l'invite SSH (`$`) et l'invite d'administration (`bbs>`).
- Ne pas exécuter de commande de suppression sans avoir vérifié son effet.
- La console d'administration communique avec le service BBS déjà en fonctionnement. Elle ne démarre pas une deuxième instance.

## 6. Récapitulatif express

Les deux commandes indispensables :

**Connexion au serveur :**

```
ssh meshcore-bbs@192.168.1.34
```

**Ouverture de l'administration :**

```
docker exec -it meshcore-bbs python admin.py
```

**Fermeture :** `quit`, puis `exit`.