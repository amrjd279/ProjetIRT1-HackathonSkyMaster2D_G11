import pygame
import Boutons

class MenuPause:
    def __init__(self, shared_volume):
        super(MenuPause, self).__init__()
        self._HEIGHT = 1080
        self._WIDTH = 1920
        self._image_orig = pygame.image.load("assets/img/optionMenu.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (self._WIDTH - 100, self._HEIGHT - 100))
        self._rect = self._surf.get_rect(center=(self._WIDTH / 2, self._HEIGHT / 2))
        self._return_to_main_menu = False
        self._return_to_options = False
        self.sound2 = shared_volume._play_sound
        self._button_sound = shared_volume._click_sound

        self._is_paused = False

        # Texte principal
        self._font = pygame.font.Font("assets/fonts/police.otf", 150)
        self._text = self._font.render("Game Paused", True, (255,255,255))
        self._text_rect = self._text.get_rect(center=(self._WIDTH / 2, 200))
        self._dimVolume = Boutons.DiminuerVolume()
        self._dimVolume_surf = self._dimVolume._surf
        self._dimVolume_rect = self._dimVolume._rect


        self._font_small = pygame.font.Font("assets/fonts/police.otf", 75)
        self._text2 = self._font_small.render("  Press <esc> for resume", True, (255,255,255))
        self._text_rect2 = self._text.get_rect(center=((self._WIDTH / 2) + 57.5, 400))

        self._house = Boutons.House()
        self._house_surf = self._house._surf
        self._house_rect = self._house._rect

        self._button_option = Boutons.BoutonOptions()
        self._button_surf = self._button_option._surf
        self._button_rect = self._button_option._rect

        self._clean_screen = False

        self._volume = shared_volume
        self._volume_surf = self._volume._surf
        self._volume_rect = self._volume._rect

        self._retour = Boutons.Retour()
        self._retour_surf = self._retour._surf
        self._retour_rect = self._retour._surf_rect

        self._augmVolume = Boutons.AugmenterVolume()
        self._augmVolume_surf = self._augmVolume._surf
        self._augmVolume_rect = self._augmVolume._rect

        self._dimVolume = Boutons.DiminuerVolume()
        self._dimVolume_surf = self._dimVolume._surf
        self._dimVolume_rect = self._dimVolume._rect
        
    def pause(self):
        """
        Daniel Herman, Amr Jaddad
            21/05/25
                va permettre de verifier si c'est en pause

                param (type) nom_variable: / self.is_paused permet de verifier si c'est mis en pause ou pas

                return: /

                raises (typeErreur): /"""
        self._is_paused = not self._is_paused

    def mouse_click_menu_principal(self, pos):
        """
            Qui : Daniel Herman,
            Date : 22.05.2025
            permet de detecter si on clique sur le bouton pr retourner menu principal

            """
        if self._is_paused and not self._clean_screen and self._house_rect.collidepoint(pos):
            self._button_sound.play()
            self._clean_screen = True
            self._return_to_main_menu = True

    def mouse_click_options(self, pos):
        """
                    Qui : Daniel Herman,
                    Date : 22.05.2025
                    permet de detecter si on clique sur le bouton pr aller ds options dans pause

                    """
        if self._is_paused and not self._clean_screen and self._button_rect.collidepoint(pos):
            self._button_sound.play()
            self._clean_screen = True
            self._return_to_options = True

    def mouse_click_retour(self, pos):
        """
            Qui : Daniel Herman,
            Date : 22.05.2025
            permet de detecter si on clique sur le bouton pr retourner, dans option

            """
        if self._is_paused and self._clean_screen and self._return_to_options and self._retour_rect.collidepoint(pos):
            self._button_sound.play()
            self._clean_screen = False
            self._return_to_options = False

    def mouse_click_add_volume(self, pos):
        """
            Qui : Daniel Herman,
            Date : 22.05.2025
            permet de detecter si on clique sur le bouton pr augmenter le volume

            """
        if self._augmVolume_rect.collidepoint(pos):
            self._button_sound.play()
            self._volume.set_volume(self._volume._number + 5)

    def mouse_click_dim_volume(self, pos):
        """
                    Qui : Daniel Herman,
                    Date : 22.05.2025
                    permet de detecter si on clique sur le bouton pr diminuer le volume

                    """
        if self._dimVolume_rect.collidepoint(pos):
            self._button_sound.play()
            self._volume.set_volume(self._volume._number - 5)


    def draw(self, screen):
        """
        Daniel Herman
            21/05/25
                    va permettre de dessiner le menu pause, d'enlever les elements existants du menu
                    quand on appuie sur options et la ca affiche un bouton retour et volume
                    on peut diminuer ou augmenter le volume (prochainement) et ca affiche les pourcentages, ca affiche
                    les boutons augmenter et diminuer volume

                    param (type) nom_variable: la fenetre du jeu de base

                    return: /

                    raises (typeErreur): pour le bouton de retour en arriere, quand j'appuie sur options
                    le bouton retour est Ã  (0,0) de la fenetre principal et 0.5 sec apres c'est a (0,0)
                    du menu pause, faut regler ce probleme"""
        if self._is_paused:
            screen.blit(self._surf, self._rect)

            #Affiche nouveau menu en ayant appuyÃ© sur options
            if self._clean_screen and self._return_to_options:
                font = pygame.font.Font("assets/fonts/police.otf", 80)
                text = font.render("OPTIONS", True, (255,255,255))
                text_rect = text.get_rect(center=(self._WIDTH / 2, 100))
                screen.blit(text, text_rect)
                self._volume.draw(screen)
                self._retour.draw(screen)
                self._retour_rect.topleft = self._rect.left, self._rect.top
                self._augmVolume.draw(screen)
                self._dimVolume.draw(screen)

            elif not self._clean_screen:
                # Affiche le menu pause
                screen.blit(self._text, self._text_rect)
                screen.blit(self._text2, self._text_rect2)
                screen.blit(self._house_surf, self._house_rect)
                screen.blit(self._button_surf, self._button_rect)
                
                
                
                
                
                

    