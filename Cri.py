import pygame

class Cri(pygame.sprite.Sprite):
    def __init__(self,nom : str,degats : int,recharge : float, impact_vitesse : int,image,position : list):
        super().__init__()
        self._nom = nom
        self._degats = degats
        self._recharge = recharge
        self._impact_vitesse = impact_vitesse
        self._position = position
        self._surface_image = pygame.image.load(image)
        self._rect_image = self._surface_image.get_rect()
        self._rect_image.topleft = position


    @property
    def nom(self):
        return self._nom

    @property
    def degats(self):
        return self._degats

    @property
    def recharge(self):
        return self._recharge

    @property
    def impact_vitesse(self):
        return self._impact_vitesse

    @property
    def position(self):
        return self._position

    @property
    def surface_image(self):
        return self._surface_image

    @property
    def rect_image(self):
        return self._rect_image
    
    
