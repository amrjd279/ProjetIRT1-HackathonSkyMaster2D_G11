import pygame
import Boutons

class MenuPrincipal:
    def __init__(self, shared_volume):
        super(MenuPrincipal, self).__init__()
        self._WIDTH = 1920
        self._HEIGHT = 1080
        self._image_orig = pygame.image.load("assets/img/imageMP.png").convert_alpha()
        self._surf = pygame.transform.scale(self._image_orig, (self._WIDTH-10, self._HEIGHT-10))
        self._rect = self._surf.get_rect(center=(self._WIDTH/2, self._HEIGHT/2))
        self._dimVolume = Boutons.DiminuerVolume()
        self._dimVolume_surf = self._dimVolume._surf
        self._dimVolume_rect = self._dimVolume._rect
        self.sound2 = shared_volume._play_sound
        self._button_sound = shared_volume._click_sound

        self._in_options = False

        self._bouton_play = Boutons.BoutonPlay(play_sound=shared_volume._play_sound)
        self._bouton_play_surf = self._bouton_play._surf
        self._bouton_play_surf_rect = self._bouton_play._surf_rect

        self._bouton_quitter = Boutons.BoutonQuitter()
        self._bouton_quitter_surf = self._bouton_quitter._surf
        self._bouton_quitter_surf_rect = self._bouton_quitter._surf_rect

        self._bouton_option = Boutons.DeuxiemeBoutonOptions()
        self._bouton_option_surf = self._bouton_option._surf
        self._bouton_option_surf_rect = self._bouton_option._surf_rect

        self._return_to_home = False
        self._return_to_options = False

        self._volume = shared_volume
        self._volume_surf = self._volume._surf
        self._volume_rect = self._volume._rect



        self._retour = Boutons.DeuxiemeRetour()
        self._retour_surf = self._retour._surf
        self._retour_rect = self._retour._surf_rect

        self._augmVolume = Boutons.AugmenterVolume()
        self._augmVolume_surf = self._augmVolume._surf
        self._augmVolume_rect = self._augmVolume._rect

        self._dimVolume = Boutons.DiminuerVolume()
        self._dimVolume_surf = self._dimVolume._surf
        self._dimVolume_rect = self._dimVolume._rect

        self._in_options = False
    def mouse_click_quitter(self, pos):
        """
                            Qui : Daniel Herman,
                            Date : 22.05.2025
                            permet de detecter si on clique sur le bouton pr quitter le jeu

                            """
        if self._bouton_quitter_surf_rect.collidepoint(pos):
            self._button_sound.play()
            self._return_to_home = True

    def mouse_click_options(self, pos):
        """
                            Qui : Daniel Herman,
                            Date : 22.05.2025
                            permet de detecter si on clique sur le bouton pr aller dans options

                            """
        if self._bouton_option_surf_rect.collidepoint(pos):
            self._button_sound.play()
            self._in_options = True

    def mouse_click_retour_options(self, pos):
        """
                            Qui : Daniel Herman,
                            Date : 22.05.2025
                            permet de detecter si on clique sur le bouton pr retourner, c'est dans options

                            """
        if self._retour_rect.collidepoint(pos):
            self._button_sound.play()
            self._in_options = False

    def mouse_click_play(self, pos):
        """
                            Qui : Daniel Herman,
                            Date : 22.05.2025
                            permet de detecter si on clique sur le bouton pr jouer

                            """
        if self._bouton_play_surf_rect.collidepoint(pos):
            self._bouton_play.play_sound()
            return True
        return False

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
                    dessiner le menu principal avec titre, bouton play, bouton options, bouton quitter, afficher le
                    nouveau menu quand on appuie sur option de menu principal

                    param (type) nom_variable: fenetre du jeu

                    return: /

                    raises (typeErreur): /"""
        screen.blit(self._surf, self._rect)

        font = pygame.font.Font("assets/fonts/police.otf", 80)

        if self._in_options:
            # Titre OPTIONS
            text = font.render("OPTIONS", True, (255,255,255))
            text_rect = text.get_rect(center=(self._WIDTH / 2, 100))
            screen.blit(text, text_rect)

            self._volume.draw(screen)

            self._retour.draw(screen)

            self._augmVolume.draw(screen)
            self._dimVolume.draw(screen)
        else:


            screen.blit(self._bouton_play_surf, self._bouton_play_surf_rect)
            screen.blit(self._bouton_quitter_surf, self._bouton_quitter_surf_rect)
            screen.blit(self._bouton_option_surf, self._bouton_option_surf_rect)