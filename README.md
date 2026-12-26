<div align="center">

![SkyMaster 2D](assets/img/skymaster2d.png)

**Metroidvania 2D en 100 niveaux, dans un univers nordique inspiré de Skyrim et d'Ori and the Blind Forest.**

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

Le joueur incarne un Enfant de Dragon. Il traverse 100 niveaux répartis en 5 zones, apprend de nouveaux pouvoirs devant les murs de mots, puis revient dans les niveaux passés ouvrir ce qui lui était interdit.

## Fonctionnalités

- **100 niveaux** reliés entre eux, avec un boss tous les 10 niveaux
- **5 zones** : montagnes gelées, cryptes nordiques, forêt maudite, ruines dwemers, temple du dragon
- **3 difficultés**, chacune avec sa propre sauvegarde
- **Points de sauvegarde** : les pierres de dragon, qui servent aussi au voyage rapide
- **Déplacements** : saut, double saut, dash, escalade par rebond sur les murs
- **Combat** : attaque rapide, attaque puissante, quatre cris draconiques
- **5 créatures** : draugr, loup, mage renégat, automate dwemer, Seigneur draugr
- **Exploration** : coffres secrets, armes légendaires, fragments de dragon, potions
- **Améliorations** : quatre branches à renforcer avec l'XP
- **Rendu** : éclairage dynamique, brouillard, particules, personnages animés par le code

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
| `Espace` | Sauter ; encore une fois en l'air pour le double saut |
| `Espace` contre un mur | Rebondir (escalade) |
| `Maj gauche` | Dash, qui traverse aussi les sorts |
| `Clic gauche` | Attaque rapide |
| `A` | Attaque puissante |
| `Clic droit` | Lancer le cri choisi |
| `Tab` | Choisir un cri |
| `E` | Interagir : coffre, mage, pierre, porte |
| `F` | Boire une potion |
| `M` | Carte et voyage rapide |
| `C` | Pouvoirs et améliorations |
| `Échap` | Pause |
| `Entrée` | Continuer après une mort ou une victoire |

## Comment jouer

**Objectif** : atteindre la colonne de lumière de chaque niveau. Tous les 10 niveaux, un Seigneur draugr la garde fermée.

- Toucher une pierre de dragon sauvegarde la partie et rend toute la vie. Après une mort, on repart de la dernière pierre.
- Les ennemis arment leur coup avant de frapper : c'est le moment d'esquiver.
- Les coffres en hauteur demandent le double saut ou l'escalade. Les tunnels fermés demandent un cri : Yol-toor-Shul pour la glace, Fus-ro-dah pour la roche fissurée.
- Trois fragments de dragon augmentent la vie maximale de 50.
- Le mage rend 300 points de vie contre 15 pièces d'or.

| Difficulté | Vie des ennemis | Dégâts reçus | Chute dans un trou | Ennemis après une mort |
| --- | --- | --- | --- | --- |
| Facile | × 0,7 | × 0,55 | Perte de 150 points de vie | Restent vaincus |
| Moyen | × 1 | × 1 | Mortelle | Reviennent |
| Difficile | × 1,45 | × 1,5 | Mortelle, et moitié de l'or perdue à chaque mort | Reviennent |

| Pouvoir | Appris au niveau |
| --- | --- |
| Fus-ro-dah | 1 |
| Double saut | 2 |
| Yol-toor-Shul | 3 |
| Escalade | 5 |
| Liz-slen-Nus | 7 |
| Tiid-klo-ul | 9 |

| Cri | Effet | Dégâts | Recharge |
| --- | --- | --- | --- |
| Liz-slen-Nus | Glace : ralentit 4 secondes | 100 | 5,5 s |
| Yol-toor-Shul | Feu | 125 | 3,5 s |
| Fus-ro-dah | Projette les ennemis au loin | 150 | 4 s |
| Tiid-klo-ul | Temps : ralentit 4 secondes | 50 | 2 s |

Ce sont les valeurs de base : les dégâts des cris augmentent avec les niveaux et les améliorations.

## Arborescence

```text
SkyMaster2D/
├── main.py                  # Point d'entrée du jeu
├── start.py                 # Boucle principale, passage d'un menu à l'autre
├── jeu.py                   # Partie en cours : combats, objets, scène, interface
├── niveaux.py               # Zones, difficultés, création des 100 niveaux
├── sauvegarde.py            # Lecture et écriture de la progression
├── settings.py              # Dimensions, carte du niveau 1
├── map.py                   # Terrain, décor, caméra
├── entity.py                # Joueur, ennemis, mage, collisions
├── personnages.py           # Dessin et animation des personnages
├── effets.py                # Lumière, particules, brouillard, neige
├── Cri.py                   # Modèle d'un cri draconique
├── Boutons.py               # Boutons et volume
├── Menu_principal.py        # Menu principal
├── Menu_niveaux.py          # Menu des niveaux et menu des pouvoirs
├── Menu_pause.py            # Menu pause
├── Menu_crie.py             # Menu des cris
├── tile.py                  # Ancienne tuile (n'est plus utilisée)
├── sauvegarde.json          # Créé par le jeu (à ne pas publier)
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
    start --> menus[Menus]
    start --> jeu[jeu.py]
    menus --> sauvegarde[sauvegarde.py]
    jeu --> sauvegarde
    jeu --> niveaux[niveaux.py]
    jeu --> map[map.py]
    jeu --> entity[entity.py]
    jeu --> personnages[personnages.py]
    jeu --> effets[effets.py]
    niveaux --> settings[settings.py]
```

À chaque image, `start.py` lit les commandes, puis `jeu.py` met à jour les entités et dessine la scène du fond vers l'avant : décor, terrain, personnages, lumière, effets et interface.

## Personnaliser le jeu

Le niveau 1 se modifie dans `settings.py` : `X` est un bloc et `G` l'arrivée. Les autres niveaux sont créés par `niveaux.py`, toujours à l'identique pour un même numéro.

| Réglage | Fichier | Élément |
| --- | --- | --- |
| Ouvrir tous les niveaux (démonstration) | `settings.py` | `TOUT_DEBLOQUER = True` |
| Difficultés | `niveaux.py` | `DIFFICULTES` |
| Couleurs, météo et ennemis d'une zone | `niveaux.py` | `ZONES` |
| Niveau où l'on apprend un pouvoir | `niveaux.py` | `POUVOIRS` |
| Armes légendaires | `niveaux.py` | `ARMES` |
| Vie, dégâts et vitesse des ennemis | `entity.py` | `TYPES` |
| Vitesse et saut du joueur | `entity.py` | `_vitesse`, `_jump_speed` |

## Dépannage

| Problème | Solution |
| --- | --- |
| `No module named 'pygame'` | Relancer l'installation des dépendances |
| `No file 'assets/...' found` | Lancer le jeu depuis le dossier du projet |
| Fenêtre plus grande que l'écran | Le jeu s'affiche en 1920 × 1080 : utiliser un écran de cette taille ou réduire la mise à l'échelle de Windows |
| Recommencer à zéro | Supprimer `sauvegarde.json` |
| Jeu lent | Fermer les autres programmes ; l'affichage se simplifie seul si nécessaire |

## Pistes d'amélioration

- Ajouter un dragon comme boss final
- Ajouter des factions et des quêtes
- Donner une musique propre à chaque zone
- Prendre en charge la manette

## Équipe

Projet réalisé par le **groupe 11** :

- Lucas Amand
- Lucas Ernoud
- Daniel Herman
- Amr Jaddad
- Flavio Tamellini

---

Projet étudiant à but pédagogique, sans lien avec Bethesda Softworks ni Moon Studios. *Skyrim* et *Ori and the Blind Forest* appartiennent à leurs propriétaires respectifs.
