# Lecteur de première ligne Excel

Petite application web locale : elle permet de sélectionner un classeur `.xlsx` ou `.xlsm` et affiche les cellules de la première ligne de sa première feuille.

## Prérequis

- Windows, macOS ou Linux
- Python 3.10 ou plus récent
- Un navigateur web récent

## Installation et lancement

Ouvrez un terminal dans le dossier du projet.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Si PowerShell bloque l'activation de l'environnement, utilisez l'invite de commandes (`cmd`) :

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Quand le terminal indique que le serveur fonctionne, ouvrez :

**http://127.0.0.1:5000**

Sélectionnez votre fichier Excel puis cliquez sur **Afficher la première ligne**.

## Arrêter l'application

Dans le terminal où le serveur tourne, faites `Ctrl + C`.

Pour les lancements suivants, il suffit de rouvrir un terminal dans le dossier, d'activer l'environnement virtuel, puis de lancer `python app.py`.

## Fonctionnement et limites

- Seule la première ligne de la première feuille est affichée.
- Les formats `.xlsx` et `.xlsm` sont acceptés ; les anciens `.xls` ne le sont pas.
- Taille maximale d'envoi : 20 Mo.
- Le serveur écoute sur `127.0.0.1` : l'application est accessible depuis ce PC uniquement.
- Le fichier envoyé est lu en mémoire et n'est pas enregistré par l'application.
- Les valeurs de formules affichées dépendent des valeurs calculées et enregistrées dans le classeur par Excel.
