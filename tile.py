import pygame

class Tile(pygame.sprite.Sprite):
    """
    QUI : Amr Jaddad
    Date : 20.05.2025
    Classe représentant une tuile du monde.
    Elle hérite de pygame.sprite.Sprite et représente une image de tuile.
    Attributs :
    - image : image de la tuile
    - rect : rectangle de la tuile pour la gestion des collisions
    - pos : position de la tuile
    - size : taille de la tuile
    ...
    Méthodes :
    - __init__ : initialise la tuile avec une image et une position
    - update : met à jour la position de la tuile
    """
    def __init__(self, pos, size):
        super().__init__()
        self.image = pygame.image.load('assets/img/pierre.png').convert_alpha()
        self.image = pygame.transform.scale(self.image, (size, size))
        self.rect = self.image.get_rect()
        self.rect.topleft = pos