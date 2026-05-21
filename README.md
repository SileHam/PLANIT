# Events Platform

Ce projet est une plateforme de gestion des evenements avec Django.

Dans cette application, on peut creer des evenements, gerer les inscriptions des participants, envoyer des notifications et exporter les donnees en Excel.

## Structure du projet

Le projet est separe en deux parties :

```text
FRONTEND/
  static/      # fichiers CSS et JavaScript
  templates/   # pages HTML

BACKEND/
  accounts/          # partie utilisateurs
  events/            # partie evenements
  events_platform/   # configuration principale de Django
  fixtures/          # donnees de test
  media/             # images ajoutees
  db.sqlite3         # base de donnees locale
  manage.py
  requirements.txt
```

## Installation

Pour lancer le projet, il faut entrer dans le dossier `BACKEND`, creer un environnement virtuel, installer les packages puis lancer le serveur.

```powershell
cd BACKEND
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py loaddata fixtures/data.json
python manage.py runserver
```

Apres ca, le site marche ici :

```text
http://127.0.0.1:8000/
```

## Comptes de test

J'ai ajoute des comptes de test dans la fixture. Le mot de passe est le meme pour tous :

```text
password123
```

Les comptes sont :

- `admin` : compte administrateur
- `organizer1` : organisateur
- `organizer2` : organisateur
- `participant1` : participant
- `participant2` : participant

## Commandes utiles

Quelques commandes que j'utilise dans le projet :

```powershell
cd BACKEND
python manage.py createsuperuser
python manage.py envoyer_rappels
python manage.py check
```

En mode developpement, les emails ne sont pas envoyes vraiment. Ils s'affichent seulement dans la console grace a cette configuration :

```text
EMAIL_BACKEND = django.core.mail.backends.console.EmailBackend
```

## API

Les routes principales de l'API sont :

- `/api/evenements/`
- `/api/inscriptions/`
