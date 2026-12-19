# GrosDoudou 🧸

Un bot Discord en Python avec neuf commandes slash, une mascotte illustrée et des statistiques persistées dans SQLite.

## Commandes

| Commande | Description |
| --- | --- |
| `/smash` | Défie GrosDoudou dans un match amical et comptabilise le défi. |
| `/hug` | Offre un câlin à GrosDoudou. |
| `/pet` | Caresse GrosDoudou. |
| `/nourrir` | Donne une nourriture à GrosDoudou ou lui fait faire un faux croc rigolo à un membre. |
| `/competeurkg` | Affiche le poids de GrosDoudou (20 kg + 0,1 kg par point de faim donné). |
| `/mascotte` | Affiche l’image de la mascotte. |
| `/profil` | Consulte ses câlins, caresses, défis, faim et XP. |
| `/classement` | Classe les membres selon leurs câlins et caresses. |
| `/aide` | Affiche la liste des commandes. |

## Lancer en local

Python 3.10 ou plus récent est requis.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows : .venv\Scripts\activate
pip install -r requirements.txt
export DISCORD_TOKEN="votre-token-discord"  # PowerShell : $env:DISCORD_TOKEN="votre-token-discord"
python bot.py
```

Le bot crée automatiquement `data/grosdoudou.sqlite3`. Pour déplacer la base,
définissez `DATABASE_PATH`. N’ajoutez jamais le token au code, à un fichier
commité ou à une capture d’écran.

Dans le [portail développeur Discord](https://discord.com/developers/applications),
créez une application et un bot, copiez son token dans `DISCORD_TOKEN`, puis
invitez-le sur votre serveur avec les permissions nécessaires pour voir les
salons et envoyer des messages. Les commandes slash ne nécessitent pas
d’intents privilégiés.

## Déploiement sur Railway

1. Importez ce dépôt dans Railway et créez un service depuis le dépôt GitHub.
   Le `Procfile` démarre le bot avec `python bot.py`.
2. Dans **Variables** du service, ajoutez `DISCORD_TOKEN` avec le token du bot.
   Vous pouvez aussi définir `DATABASE_PATH=/data/grosdoudou.sqlite3`.
3. Ajoutez un **Volume** Railway au service et montez-le sur `/data` afin que
   la base SQLite soit conservée lors des redéploiements.
4. Déployez le service et consultez les journaux Railway : le bot affiche son
   nom lorsqu’il se connecte et synchronise ses commandes slash.

Le processus doit rester un worker actif ; aucun port HTTP n’est requis.

`/nourrir` accepte une seule option : `nourriture` ou `membre`. Une nourriture
rapporte 10 points de faim et 5 XP ; le faux croc (le membre réapparaît
immédiatement, indemne) rapporte 50 points de faim et 25 XP. Les gains et
l’historique des repas sont conservés dans SQLite.

## Tests

```bash
python -m unittest discover -s tests -v
```
