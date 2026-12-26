<div align="center">

![SkyMaster 2D](assets/img/skymaster2d.png)

**Jeu d'action et de plateforme en 2D, dans un univers nordique inspiré de Skyrim et d'Ori and the Blind Forest.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-2.6-2E7D32)
![Hackathon](https://img.shields.io/badge/Hackathon%20IRT1-Groupe%2011-B71C1C)

</div>

![Aperçu du jeu](assets/img/apercu.png)

## Sommaire

- [Présentation](#présentation)
- [Fonctionnalités](#fonctionnalités)
- [Installation](#installation)
- [Commandes](#commandes)
- [Comment jouer](#comment-jouer)
- [Arborescence](#arborescence)
- [Architecture du code](#architecture-du-code)
- [Personnaliser le jeu](#personnaliser-le-jeu)
- [Dépannage](#dépannage)
- [Pistes d'amélioration](#pistes-damélioration)
- [Équipe](#équipe)

## Présentation

SkyMaster 2D est un jeu développé en Python avec Pygame, dans le cadre du hackathon 2025 de première année (IRT1).

Le joueur incarne un guerrier nordique. Il traverse une montagne enneigée de nuit, affronte des draugrs à l'épée et aux cris draconiques, et doit atteindre la colonne de lumière au bout de la carte.

## Fonctionnalités

- **Déplacements** : course avec inertie, saut plus ou moins haut selon l'appui, dash
- **Combat** : épée, recul, ennemis qui patrouillent, poursuivent et préparent leurs coups
- **Quatre cris draconiques** : glace, feu, projection et ralentissement
- **Mage guérisseur** : il rend de la vie contre de l'or
- **Rendu** : éclairage dynamique, brouillard, neige, particules et décor en profondeur
- **Animations** : personnages dessinés et animés par le code
- **Interface** : barre de vie, recharge du cri, or, XP et boussole
- **Menus** : menu principal, pause, options avec réglage du volume

## Installation

**Prérequis** : Python 3.10 ou plus récent.

Depuis le dossier du projet, sous Windows :

```powershell
py -m pip install -r requirements.txt
py main.py
```

Sous macOS ou Linux :

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

> Lancez toujours le jeu depuis le dossier du projet : les images et les sons sont chargés depuis `assets/`.

## Commandes

| Touche | Action |
| --- | --- |
| `Q` / `D` | Aller à gauche / à droite |
| `Espace` | Sauter (garder appuyé pour sauter plus haut) |
| `Maj gauche` | Dash |
| `Clic gauche` | Coup d'épée |
| `Tab` | Ouvrir ou fermer le menu des cris |
| `Clic droit` | Lancer le cri choisi |
| `E` | Se soigner auprès du mage |
| `Échap` | Pause ou reprise |
| `Entrée` | Recommencer après une mort ou une victoire |

## Comment jouer

**Objectif** : atteindre la colonne de lumière dorée, indiquée par le losange doré de la boussole.

- Le draugr lève sa hache avant de frapper : c'est le moment d'esquiver.
- Tomber dans un trou est mortel.
- Chaque ennemi vaincu rapporte de l'or et de l'XP.
- Le mage rend 300 points de vie contre 15 pièces d'or.

| Cri | Effet | Dégâts | Recharge |
| --- | --- | --- | --- |
| Liz-slen-Nus | Glace : ralentit 4 secondes | 100 | 5,5 s |
| Yol-toor-Shul | Feu | 125 | 3,5 s |
| Fus-ro-dah | Projette les ennemis au loin | 150 | 4 s |
| Tiid-klo-ul | Temps : ralentit 4 secondes | 50 | 2 s |

Un coup d'épée inflige 100 points de dégâts. Un draugr a 300 points de vie, le joueur en a 750.

## Arborescence

```text
SkyMaster2D/
├── main.py                  # Point d'entrée du jeu
├── start.py                 # Boucle principale, affichage de la scène, interface
├── settings.py              # Carte du niveau et dimensions
├── map.py                   # Terrain, décor, caméra
├── entity.py                # Joueur, draugrs, mage, collisions
├── personnages.py           # Dessin et animation des personnages
├── effets.py                # Lumière, particules, brouillard, neige
├── Cri.py                   # Modèle d'un cri draconique
├── Boutons.py               # Boutons et volume
├── Menu_principal.py        # Menu principal
├── Menu_pause.py            # Menu pause
├── Menu_crie.py             # Menu des cris
├── tile.py                  # Ancienne tuile (n'est plus utilisée)
├── requirements.txt         # Dépendances Python
├── Choses_faites            # Journal de travail
├── README.md
├── .gitignore
└── assets/
    ├── fonts/               # Polices
    │   ├── Grand9KPixel.ttf
    │   └── police.otf
    ├── img/                 # Images
    │   ├── background.jpg       # Montagnes
    │   ├── pierre.png           # Texture du terrain
    │   ├── imageMP.png          # Fond du menu principal
    │   ├── optionMenu.png       # Fond du menu pause
    │   ├── skymaster2d.png      # Logo
    │   ├── apercu.png           # Capture du jeu
    │   ├── icebreath.png, firebreath.png, fusrodah.png, slowtime.png
    │   ├── jouer.png, quitter.png, settings.png, retour.png, ...
    │   └── player_*.png, draugr_*.png   # Premiers sprites
    └── sounds/              # Musiques et bruitages
        ├── Menu.mp3             # Musique du menu
        ├── ambiance.ogg         # Ambiance en jeu
        ├── Sword_Woosh.mp3, dash.wav, player_jump.mp3, player_die.mp3
        ├── click.mp3, start_button.mp3
        └── tu-hum_*.mp3         # Un son par cri
```

## Architecture du code

```mermaid
flowchart LR
    main[main.py] --> start[start.py]
    start --> menus[Menu_principal, Menu_pause, Menu_crie]
    start --> map[map.py]
    start --> entity[entity.py]
    start --> personnages[personnages.py]
    start --> effets[effets.py]
    menus --> Boutons[Boutons.py]
    menus --> Cri[Cri.py]
    map --> settings[settings.py]
    map --> effets
    personnages --> effets
```

À chaque image, `start.py` lit les commandes, met à jour les entités, puis dessine la scène du fond vers l'avant : décor, terrain, personnages, lumière, effets et interface.

## Personnaliser le jeu

La carte se modifie dans `settings.py` : `X` est un bloc, `P` le départ et `G` l'arrivée.

| Réglage | Fichier | Élément |
| --- | --- | --- |
| Vitesse et saut du joueur | `entity.py` | `_vitesse`, `_jump_speed` |
| Vie et dégâts des draugrs | `entity.py` | `_vie`, `_degats` dans `Ennemi` |
| Position des ennemis | `start.py` | `positions` |
| Position des braseros | `start.py` | `braseros` |
| Quantité de neige | `effets.py` | `range(190)` |
| Dégâts et recharge des cris | `Menu_crie.py` | `self.cris` (dégâts multipliés par 5 en jeu) |

## Dépannage

| Problème | Solution |
| --- | --- |
| `No module named 'pygame'` | Relancer l'installation des dépendances |
| `No file 'assets/...' found` | Lancer le jeu depuis le dossier du projet |
| Fenêtre plus grande que l'écran | Le jeu s'affiche en 1920 × 1080 : utiliser un écran de cette taille ou réduire la mise à l'échelle de Windows |
| Jeu lent | Fermer les autres programmes ; l'affichage se simplifie seul si nécessaire |

## Pistes d'amélioration

- Utiliser l'XP pour améliorer la vie ou la force
- Ajouter des niveaux et un boss
- Débloquer les cris au fil de la partie
- Sauvegarder la progression
- Proposer un choix de difficulté

## Équipe

Projet réalisé par le **groupe 11** :

- Lucas Amand
- Lucas Ernoud
- Daniel Herman
- Amr Jaddad
- Flavio Tamellini

---

Projet étudiant à but pédagogique, sans lien avec Bethesda Softworks ni Moon Studios. *Skyrim* et *Ori and the Blind Forest* appartiennent à leurs propriétaires respectifs.
