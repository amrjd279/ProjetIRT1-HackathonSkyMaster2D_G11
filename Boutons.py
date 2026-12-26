import pygame

class BoutonPlay:
    def __init__(self, play_sound=None):
        super(BoutonPlay, self).__init__()
        self._WIDTH = 1920
        self._image_orig = pygame.image.load("assets/img/jouer.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (400, 150))
        self._surf_rect = self._surf.get_rect(center=(self._WIDTH/2,500))
        self._play_sound = play_sound
        
    def play_sound(self):
        if self._play_sound:
            self._play_sound.play()

    def draw(self, screen):
        """
        Daniel Herman
            21/05/25
                       commencer a jouer au jeu quand on appuie sur le bouton

                       param (type) nom_variable: menu principal

                       return: /

                       raises (typeErreur): /
                """
        screen.blit(self._surf, self._surf_rect)

class BoutonQuitter:
    def __init__(self):
        super(BoutonQuitter, self).__init__()
        self._WIDTH = 1920
        self._image_orig = pygame.image.load("assets/img/quitter.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (400, 150))
        self._surf_rect = self._surf.get_rect(center=(self._WIDTH / 2, 900))

    def draw(self, screen):
        """
        Daniel Herman
            21/05/25
                       quitter le jeu quand on appuie sur le bouton

                       param (type) nom_variable: menu principal

                       return: /

                       raises (typeErreur): /
                """
        screen.blit(self._surf, self._surf_rect)
class DeuxiemeBoutonOptions:
    def __init__(self):

        self._WIDTH = 1920
        self._image_orig = pygame.image.load("assets/img/settings.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (400, 150))
        self._surf_rect = self._surf.get_rect(center=(self._WIDTH / 2, 700))

    def draw(self, screen):
        """
        Daniel Herman
            21/05/25
                       dessiner la surface du bouton pour venir dans options dans menu principal

                       param (type) nom_variable: menu principal

                       return: /

                       raises (typeErreur): /
                """
        screen.blit(self._surf, self._surf_rect)
class DeuxiemeRetour:
    def __init__(self):
        self._image_orig = pygame.image.load("assets/img/retour.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (150,150))
        self._surf_rect = self._surf.get_rect(center=(50,50))

    def draw(self, screen):
        screen.blit(self._surf, self._surf_rect)

class DeuxiemeVolume:
    def __init__(self, click_sound=None, play_sound=None):
        self._vol = 100
        self._HEIGHT = 1080
        self._WIDTH = 1920
        self._image_orig = pygame.image.load("assets/img/volume.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (200, 200))
        self._rect = self._surf.get_rect(center=(self._WIDTH / 3.5, self._HEIGHT / 2))
        self._number = 0
        self._font = pygame.font.SysFont(None, 75, )
        self._text = self._font.render(f"{self._number} %", True, (255,255,255))
        self._text_rect = self._text.get_rect(center=((self._WIDTH / 2) + 450, self._HEIGHT / 2))
        # Ajoute les sons à contrôler
        self._click_sound = click_sound
        self._play_sound = play_sound
        self.set_volume(self._vol)

    def set_volume(self, number):
        self._number = max(0, min(100, number))
        self._text = self._font.render(f"{self._number} %", True, (255,255,255))
        volume = self._number / 100
        pygame.mixer.music.set_volume(volume)
        # Applique le volume aux sons si présents
        if self._click_sound:
            self._click_sound.set_volume(volume)
        if self._play_sound:
            self._play_sound.set_volume(volume)
            
    def draw(self, screen):
        """
        Daniel Herman
            21/05/25
               dessiner la surface volume, le pourcentage

               param (type) nom_variable: menu principal

               return: /

               raises (typeErreur): /"""

        screen.blit(self._surf, self._rect)
        screen.blit(self._text, self._text_rect)

class BoutonOptions:
    def __init__(self):

        self._image_orig = pygame.image.load("assets/img/settings.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (400, 150))
        self._rect = self._surf.get_rect(topleft=(1050, 600))

class House: # le bouton pr revenir dans le main menu dans le menu pause
    def __init__(self):

        self._image_orig = pygame.image.load("assets/img/mainMenu.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (400, 150))
        self._rect = self._surf.get_rect(topleft=(450, 600))

class Retour:

    def __init__(self):

        self._image_orig = pygame.image.load("assets/img/retour.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (150, 150))
        self._surf_rect = self._surf.get_rect(center=(0,0))

    def draw(self, screen):
        """
            Daniel Herman
            21/05/25

            param (type) nom_variable: menu pause (normalement)

            return: /

            raises (typeErreur): il spawn au debut au (0,0) de la fenetre principal et 0.5 sec apres switch
            au (0,0) du menu pause, faut quil soit tjrs au (0,0) du menu pause"""
        screen.blit(self._surf, self._surf_rect)
class Volume:
    def __init__(self):
        self._vol = 100

        self._HEIGHT = 1080
        self._WIDTH = 1920
        self._image_orig = pygame.image.load("assets/img/volume.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (200, 200))
        self._rect = self._surf.get_rect(center=(self._WIDTH / 3.5, self._HEIGHT / 2))

        self._number = 0

        self._font = pygame.font.SysFont(None, 75)
        self._text = self._font.render(f"{self._number} %", True, (255,255,255))
        self._text_rect = self._text.get_rect(center=((self._WIDTH / 2) + 450, self._HEIGHT / 2))

        self.set_volume(self._vol)
    def set_volume(self, number):
        self._number = max(0, min(100, number))  # garde entre 0 et 100
        self._text = self._font.render(f"{self._number} %", True, (255,255,255))
        pygame.mixer.music.set_volume(self._number / 100)
    def draw(self, screen):

        """
        Daniel Herman
            21/05/25
            afficher un rectangle pr representer apres un volume

            param (type) nom_variable: menu option

            return: /

            raises (typeErreur): /"""
        screen.blit(self._surf, self._rect)
        screen.blit(self._text, self._text_rect)
class AugmenterVolume:
    def __init__(self):

        self._image_orig = pygame.image.load("assets/img/augVolume.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (250, 150))
        self._rect = self._surf.get_rect(topright=(1250, 300))

    def draw(self, screen):
        """
            Daniel Herman
            21/05/25

               dessiner la surface augmenter volume

               param (type) nom_variable: menu principal ou menu pause

               return: /

               raises (typeErreur): /"""
        screen.blit(self._surf, self._rect)
class DiminuerVolume:
    def __init__(self):

        self._image_orig = pygame.image.load("assets/img/dimVolume.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (250, 150))
        self._rect = self._surf.get_rect(topright=(1250,600))

    def draw(self, screen):
        """
        Daniel Herman
            21/05/25
        dessiner la surface diminuer volume

        param (type) nom_variable: menu principal ou menu pause

        return: /

        raises (typeErreur): /
        """
        screen.blit(self._surf, self._rect)