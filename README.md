# Skymaster 2D

Skymaster 2D est un jeu de plateforme et d'aventure développé en Python avec Pygame.

Le joueur explore une carte inspirée de l'univers fantasy de Skyrim, affronte des ennemis, utilise des compétences et progresse grâce à des pouvoirs draconiques.

## Prérequis

- Python 3.10 ou supérieur
- Pygame

## Installation

Depuis le dossier du projet :

```powershell
py -m pip install -r requirements.txt
```

## Lancement

```powershell
py main.py
```

## Commandes

- **Q / D** : se déplacer
- **Espace** : sauter
- **Maj gauche** : dash
- **Clic gauche** : attaquer
- **E** : interagir avec le PNJ
- **Tab** : ouvrir le menu des cris
- **Echap** : mettre en pause ou reprendre

## Fonctionnalités

- Déplacements, saut et dash
- Combat contre des ennemis
- Interaction avec un PNJ
- Menu principal
- Menu pause et réglage du volume
- Sélection de cris draconiques

## Structure du projet

- `main.py` : point d'entrée du jeu
- `start.py` : boucle principale
- `entity.py` : joueur, ennemis et PNJ
- `map.py` : carte et caméra
- `tile.py` : tuiles du monde
- `settings.py` : paramètres et niveau
- `Menu_*.py` : interfaces du jeu
- `assets/` : images, sons et polices
