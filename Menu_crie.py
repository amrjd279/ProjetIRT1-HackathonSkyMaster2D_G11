import pygame
from Cri import *
#from Joueur import *

class Menucri:
    def __init__(self):

        self.cris = [Cri("Liz-slen-Nus",20,5.5,3,"assets/img/icebreath.png",[50,30]),
                     Cri("Yol-toor-Shul",25,3.5,3,"assets/img/firebreath.png",[340,30]),
                     Cri("Fus-ro-dah",30,4.0,2,"assets/img/fusrodah.png",[670,30]),
                     Cri("Tiid-klo-ul",10,2.0,4,"assets/img/slowtime.png",[970,30])]
        self.surf = pygame.Surface((1920,200))
        self.surf.fill((50, 50, 50))

        self.rect = self.surf.get_rect()

    def afficher_cri(self,id_cri_joueur,screen):

        """
        Flavio tamellini
        21-05-2025

        Cette fonction sert à afficher tous les cris que le joueur a débloqué au moment de l'ouverture du menu

        Elle va avoir deux paramètres : 1) la liste d'id des cris du héros qui permet de savoir quels cris il débloqué ou non
                                        2) l'écran de jeu permettant de placer les éléments à notre guise

        Ne retourne rien

        """

        police = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 20)
        instructions_affichages = police.render("Appuyez sur TAB pour fermer le menu.",True,(255,255,255))
        instructions_rect = instructions_affichages.get_rect(topleft=(440,5))

        screen.blit(instructions_affichages,instructions_rect)

        couleurs = [(173, 216, 230), (255, 85, 0), (190, 110, 255), (180, 180, 180)]
        for i, cri in enumerate(self.cris):
            if i in id_cri_joueur:
                screen.blit(cri.surface_image, cri.position)
                nom = police.render(cri.nom, True, couleurs[i])
            else:
                nom = police.render("Pas encore appris", True, (110, 110, 110))
            screen.blit(nom, nom.get_rect(center=(cri.position[0] + 100, 172)))

    def selectionner_cri(self, mouse_buttons, id_cri_joueur):
        """Renvoie le numéro du cri cliqué, ou None."""
        if mouse_buttons[0]:
            for i, cri in enumerate(self.cris):
                if i in id_cri_joueur and cri.rect_image.collidepoint(pygame.mouse.get_pos()):
                    return i
        return None

