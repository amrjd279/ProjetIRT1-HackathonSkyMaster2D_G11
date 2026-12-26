world_map = [
    '                                                                                               ',
    '                                                                                               ',
    '                                                                                               ',
    '                                                                                               ',
    '                                                                                               ',
    '                                        XXXXX                                                  ',
    '                              XXX    XX       XX                                           XXXX',
    '                           XX     XX             XX                                      G XXXX',    
    '        XXX  XXX          X                         XX                                 XXXXXXXX',
    'P      XX      XX   X    X                            XX       XX  XXXX  XX        XXXXXXXXXXXX',      
    'XXXXXXXXX      XXXXXX XXXX                               XXXXXXXX   XX   XXXXXXXXXXXXXXXXXXXXXX',
]


tile_size = 100
WIDTH, HEIGHT = 1920,  1080
TOUT_DEBLOQUER = False      # True : tous les niveaux sont ouverts (pratique pour une démonstration)

"""
QUI : Amr Jaddad
Date : 20.05.2025
Description :
Fichier de configuration du jeu.
Il contient les paramètres de la fenêtre, la taille des tuiles, et la carte du monde.
Il définit également les couleurs utilisées dans le jeu.
Attributs :
- tile_size : taille d'une tuile
- WIDTH : largeur de la fenêtre
- HEIGHT : hauteur de la fenêtre
- TOUT_DEBLOQUER : ouvre tous les niveaux
"""