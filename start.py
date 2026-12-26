import pygame

pygame.init()
pygame.mixer.init()

from settings import WIDTH, HEIGHT

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SkyMaster 2D")

import Boutons
import Menu_crie
import Menu_pause
import Menu_principal
from Menu_niveaux import MenuNiveaux, MenuPouvoirs
from jeu import Partie
from niveaux import CRIS, NB_NIVEAUX
from sauvegarde import charger, enregistrer

clock = pygame.time.Clock()
click_sound = pygame.mixer.Sound("assets/sounds/click.mp3")
play_sound = pygame.mixer.Sound("assets/sounds/start_button.mp3")
volume = Boutons.DeuxiemeVolume(click_sound=click_sound, play_sound=play_sound)
sauvegarde = charger()
menu_cri = Menu_crie.Menucri()
menu_pause = Menu_pause.MenuPause(volume)
menu_principal = Menu_principal.MenuPrincipal(volume)
menu_niveaux = MenuNiveaux(sauvegarde)
menu_pouvoirs = MenuPouvoirs(sauvegarde)
partie = Partie(screen, menu_cri, sauvegarde)
partie.horloge = clock


def musique(fichier):
    pygame.mixer.music.load(fichier)
    pygame.mixer.music.play(-1)
    pygame.mixer.music.set_volume(volume._number / 100)


def main():
    """
    Qui : Daniel Herman, Lucas Ernoud
    Date : 22.05.2025
    Boucle principale : passe du menu principal au menu des niveaux, au jeu et à la pause.
    """
    MENU, NIVEAUX, JEU, PAUSE = "menu", "niveaux", "jeu", "pause"
    etat = MENU
    panneau = None                    # en jeu : None, "cris", "carte" ou "pouvoirs"
    relacher = False                  # attend que le clic soit relâché avant d'attaquer
    musique("assets/sounds/Menu.mp3")
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and etat == JEU:
                if event.key == pygame.K_RETURN and partie.fin:
                    if partie.fin == "mort":
                        partie.recommencer()
                    elif partie.niveau.numero < NB_NIVEAUX:
                        partie.charger(partie.niveau.numero + 1)
                elif not partie.fin and event.key in (pygame.K_TAB, pygame.K_m, pygame.K_c):
                    voulu = {pygame.K_TAB: "cris", pygame.K_m: "carte", pygame.K_c: "pouvoirs"}[event.key]
                    panneau = None if panneau == voulu else voulu
                elif panneau is None:
                    partie.touche(event.key)

            elif event.type == pygame.KEYUP and event.key == pygame.K_ESCAPE:
                if etat == NIVEAUX:
                    etat = MENU
                elif etat == JEU and partie.fin:
                    etat = NIVEAUX
                    musique("assets/sounds/Menu.mp3")
                elif etat == JEU and panneau:
                    panneau = None
                elif etat == JEU:
                    menu_pause.pause()
                    etat = PAUSE
                elif etat == PAUSE:
                    menu_pause._is_paused = menu_pause._clean_screen = menu_pause._return_to_options = False
                    etat = JEU

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                if etat == JEU and panneau is None:
                    partie.lancer_cri()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()
                relacher = True
                if etat == MENU:
                    if menu_principal._in_options:
                        menu_principal.mouse_click_retour_options(pos)
                        menu_principal.mouse_click_add_volume(pos)
                        menu_principal.mouse_click_dim_volume(pos)
                    elif menu_principal.mouse_click_play(pos):
                        etat = NIVEAUX
                    else:
                        menu_principal.mouse_click_quitter(pos)
                        menu_principal.mouse_click_options(pos)
                elif etat == NIVEAUX:
                    action = menu_niveaux.clic(pos)
                    if action == "retour":
                        etat = MENU
                    elif action:
                        play_sound.play()
                        partie.charger(action[1], action[2])
                        musique("assets/sounds/ambiance.ogg")
                        etat, panneau = JEU, None
                    click_sound.play()
                elif etat == PAUSE:
                    if menu_pause._return_to_options:
                        menu_pause.mouse_click_retour(pos)
                        menu_pause.mouse_click_add_volume(pos)
                        menu_pause.mouse_click_dim_volume(pos)
                    else:
                        menu_pause.mouse_click_menu_principal(pos)
                        menu_pause.mouse_click_options(pos)
                    if menu_pause._return_to_main_menu:
                        menu_pause._is_paused = menu_pause._clean_screen = False
                        menu_pause._return_to_main_menu = menu_pause._return_to_options = False
                        enregistrer(sauvegarde)
                        etat = MENU
                        musique("assets/sounds/Menu.mp3")
                elif panneau == "carte":
                    if partie.clic_carte(pos):
                        panneau = None
                elif panneau == "pouvoirs":
                    if menu_pouvoirs.clic(pos) == "vie":
                        partie.player._vie += 60
                elif panneau is None:
                    relacher = False
        if menu_principal._return_to_home:
            running = False

        # ------------------------------------------------------------ AFFICHAGE
        if etat == MENU:
            screen.fill((0, 0, 0))
            menu_principal.draw(screen)
        elif etat == NIVEAUX:
            menu_niveaux.draw(screen)
        elif etat == PAUSE:
            partie.dessiner()
            voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            voile.fill((0, 0, 0, 120))
            screen.blit(voile, (0, 0))
            menu_pause.draw(screen)
        else:
            souris = pygame.mouse.get_pressed()
            if not souris[0]:
                relacher = False
            partie.update(pygame.key.get_pressed(), (False,) * 3 if relacher else souris, panneau is not None)
            partie.dessiner()
            partie.dessiner_hud()
            if partie.fin:
                panneau = None
                partie.dessiner_fin()
            if panneau == "cris":
                connus = [i for i, cri in enumerate(CRIS) if cri in partie.profil["pouvoirs"]]
                screen.blit(menu_cri.surf, menu_cri.rect)
                menu_cri.afficher_cri(connus, screen)
                choix = menu_cri.selectionner_cri(souris, connus)
                if choix is not None:
                    partie.player._cri_choisi = choix
                    panneau, relacher = None, True
            elif panneau == "carte":
                partie.dessiner_carte()
            elif panneau == "pouvoirs":
                menu_pouvoirs.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    if partie.niveau:
        enregistrer(sauvegarde)
    pygame.quit()
    raise SystemExit
