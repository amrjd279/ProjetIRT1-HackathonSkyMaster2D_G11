import pygame
from map import World, WHITE
from Cri import *
#from Joueur import *

screen = pygame.display.set_mode((1920, 1080))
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

        Peut provoquer une erreur d'indexation si le joueur débloque les cris dans le mauvais ordre
        """

        police = pygame.font.Font("assets/Fonts/Grand9KPixel.ttf", 20)
        instructions_affichages = police.render("Appuyez sur TAB pour fermer le menu.",True,(255,255,255))
        instructions_rect = instructions_affichages.get_rect(topleft=(440,5))

        screen.blit(instructions_affichages,instructions_rect)

        for cri in self.cris:
            try:
                #Cri 1
                if self.cris.index(cri) == id_cri_joueur[0] and self.cris.index(cri) in id_cri_joueur :
                    surface = pygame.image.load("assets/img/icebreath.png").convert_alpha()
                    screen.blit(surface,cri.position)
                    # Affichage nom
                    cri_1_affichage = police.render(cri.nom, True, (173, 216, 230))

                    cri_1_rect = cri_1_affichage.get_rect(topleft=(90,160))

                    screen.blit(cri_1_affichage,cri_1_rect)
                # Cri 2
                if self.cris.index(cri) == id_cri_joueur[1] and self.cris.index(cri) in id_cri_joueur :
                    surface = pygame.image.load("assets/img/firebreath.png").convert_alpha()
                    screen.blit(surface,cri.position)
                    #Affichage nom
                    cri_2_affichage = police.render(cri.nom, True, (255, 85, 0))
                    cri_2_rect = cri_2_affichage.get_rect(topleft=(380, 160))

                    screen.blit(cri_2_affichage, cri_2_rect)
                # Cri 3
                if self.cris.index(cri) == id_cri_joueur[2] and self.cris.index(cri) in id_cri_joueur :
                    surface = pygame.image.load("assets/img/fusrodah.png").convert_alpha()
                    screen.blit(surface,cri.position)
                    # Affichage nom
                    cri_3_affichage = police.render(cri.nom, True, (136, 0, 133))

                    cri_3_rect = cri_3_affichage.get_rect(topleft=(730, 160))

                    screen.blit(cri_3_affichage, cri_3_rect)
                # Cri 4
                if self.cris.index(cri) == id_cri_joueur[3] and self.cris.index(cri) in id_cri_joueur :
                    surface = pygame.image.load("assets/img/slowtime.png").convert_alpha()
                    screen.blit(surface,cri.position)
                    # Affichage nom

                    cri_4_affichage = police.render(cri.nom, True, (180, 180, 180))
                    cri_4_rect = cri_4_affichage.get_rect(topleft=(1040, 160))

                    screen.blit(cri_4_affichage, cri_4_rect)
            except:
                continue

    def selectionner_cri(self,mouse_buttons,id_cri_joueur):

        """
        Flavio Tamellini

        21-05-2025

        Cette fonction va permettre au joueur de séléctionner un cri parmis ceux qu'il a débloqué

        Elle va avoir deux paramètres : 1) mouse_buttons qui va servir à enregister les bouttons préssés de la souris (surtout le clic gauche ici)
                                        2) la liste d'id des cris du héros qui permet de savoir quels cris il débloqué ou non
        Ne retourne rien

        Peut aussi provoquer une erreur d'indexation si le joueur essaie de cliquer dans la zone d'un cri qu'il n'a pas encore débloqué
        """

        position_souris = pygame.mouse.get_pos()
        if mouse_buttons[0]:
            try:
                if self.cris[0].rect_image.collidepoint(position_souris) and id_cri_joueur[0] in id_cri_joueur:
                    print(self.cris[0].nom)
                if self.cris[1].rect_image.collidepoint(position_souris) and id_cri_joueur[1] in id_cri_joueur:
                    print(self.cris[1].nom)
                if self.cris[2].rect_image.collidepoint(position_souris) and id_cri_joueur[2] in id_cri_joueur:
                    print(self.cris[2].nom)
                if self.cris[3].rect_image.collidepoint(position_souris) and id_cri_joueur[3] in id_cri_joueur:
                    print(self.cris[3].nom)
            except:
                pass
        return None