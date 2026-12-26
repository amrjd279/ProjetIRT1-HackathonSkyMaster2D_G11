import pygame
import Menu_pause
import Menu_principal
import Menu_crie
import map
import settings
import Boutons
import entity

pygame.init()
pygame.mixer.init()

WIDTH = 1920
HEIGHT = 1080

screen = pygame.display.set_mode((WIDTH, HEIGHT))
menu_cri_actif = False
menu_cri = Menu_crie.Menucri()

clock = pygame.time.Clock()
click_sound = pygame.mixer.Sound('assets/sounds/click.mp3')
play_sound = pygame.mixer.Sound('assets/sounds/start_button.mp3')

volume = Boutons.DeuxiemeVolume(click_sound=click_sound, play_sound=play_sound)
menu_pause = Menu_pause.MenuPause(volume)
menu_principal = Menu_principal.MenuPrincipal(volume)

# Instancie la map
world = map.World(settings.world_map, screen, (1920, 1080))

effect = pygame.mixer.Sound('assets/sounds/start_button.mp3')

pygame.mixer.init()
pygame.mixer.music.load("assets/sounds/Menu.mp3")
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(1.0)


pygame.display.flip()

def main():

    """
    Qui : Daniel Herman, Lucas Ernoud
    Date : 22.05.2025
    Description :
    Ce programme initialise et gère la boucle principale d'un jeu utilisant Pygame.
    Il permet de naviguer entre le menu principal, le jeu et le menu pause,
    en gérant les interactions clavier et souris pour changer d'état et afficher les écrans appropriés.
    va lancer le menu et la map
    Attributs :
    - STATE_MENU_PRINCIPAL : état du menu principal
    - STATE_PAUSE : état de pause
    - STATE_PLAYING : état de jeu
    - has_played_sound : pr pouvoir rejouer la musique principale dans le menu et pas qd on est dans le jeu
    Methodes :
    - main : boucle principale du jeu, gère les événements et l'affichage
    ...
    """

    
    STATE_MENU_PRINCIPAL = "menu_principal"
    STATE_PAUSE = "pause"
    STATE_PLAYING = "playing"
    has_played_sound = False

    current_state = STATE_MENU_PRINCIPAL
    running = True

    from settings import world_map, tile_size

    # Trouver la position du joueur (P)
    player_start_pos = map.get_player_start_pos(world_map, tile_size)
    player = entity.Joueur(player_start_pos)
    playerGroupe = pygame.sprite.Group()
    playerGroupe.add(player)

    # Instancie les ennemis et PNJ selon tes besoins
    ennemi = entity.Ennemi((900, 900))
    ennemis = pygame.sprite.Group()
    ennemis.add(ennemi)
    pnj = entity.Pnj((800, 900))

    while running:
        for event in pygame.event.get():
            # quitter quand on appuie sur la croix
            if event.type == pygame.QUIT:
                running = False
                ""
            elif event.type == pygame.KEYDOWN:
                # si on appuie sur esc
                
                if event.key == pygame.K_LEFT:
                    world.keyboard_move[0] = -5
                elif event.key == pygame.K_RIGHT:
                    world.keyboard_move[0] = 5
                elif event.key == pygame.K_UP:
                    world.keyboard_move[1] = -5
                elif event.key == pygame.K_DOWN:
                    world.keyboard_move[1] = 5
            elif event.type == pygame.KEYUP:
                if event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                    world.keyboard_move[0] = 0
                if event.key in [pygame.K_UP, pygame.K_DOWN]:
                    world.keyboard_move[1] = 0
                
                if event.key == pygame.K_ESCAPE:
                    # si on est deja dans le jeu on peut appuyer sur esc pour mettre en pause
                    if current_state == STATE_PLAYING:
                        menu_pause.pause()
                        current_state = STATE_PAUSE
                    # si on est mis en pause on peut reappuyer sur esc pour revenir au jeu
                    elif current_state == STATE_PAUSE:
                        menu_pause.pause()
                        current_state = STATE_PLAYING

            # si on appuie sur click gauche de la souris
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                if current_state == STATE_MENU_PRINCIPAL:
                    menu_principal.mouse_click_quitter(mouse_pos)
                    if menu_principal.mouse_click_play(mouse_pos):
                        pygame.mixer.music.stop()
                        current_state = STATE_PLAYING
                        has_played_sound = False
                    menu_principal.mouse_click_options(mouse_pos)
                    menu_principal.mouse_click_retour_options(mouse_pos)
                    menu_principal.mouse_click_add_volume(mouse_pos)
                    menu_principal.mouse_click_dim_volume(mouse_pos)
                elif current_state == STATE_PAUSE:
                    menu_pause.mouse_click_menu_principal(mouse_pos)
                    menu_pause.mouse_click_options(mouse_pos)
                    menu_pause.mouse_click_retour(mouse_pos)
                    menu_pause.mouse_click_add_volume(mouse_pos)
                    menu_pause.mouse_click_dim_volume(mouse_pos)

                    # si on decide d'aller dans le menu principal via la pause tous les elements
                    # de la fenetre de base de pause s'enlevent
                    if menu_pause._return_to_main_menu:
                        current_state = STATE_MENU_PRINCIPAL
                        menu_pause._is_paused = False
                        menu_pause._clean_screen = False
                        menu_pause._return_to_main_menu = False
                        menu_pause._return_to_options = False

                        if not pygame.mixer.music.get_busy(): #detecte si une musique est deja en trina de jouer
                            pygame.mixer.music.load("assets/sounds/Menu.mp3")
                            pygame.mixer.music.play(-1)
                            pygame.mixer.music.set_volume(volume._number / 100)
        if menu_principal._return_to_home:
            running = False
        # -------------------------------------------------AFFICHAGE--------------------------------------------------------
        if current_state == STATE_MENU_PRINCIPAL:
            screen.fill((0, 0, 0))
            menu_principal.draw(screen)
        elif current_state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            mouse_buttons = pygame.mouse.get_pressed()
            screen.fill((0, 0, 0))
            world.move_camera()
            world.draw()
            player.update(keys)
            

            # Affichage du PNJ
            screen.blit(pnj._surf, pnj._rect)

            # Affichage du joueur (si tu veux l'afficher manuellement)
            for j in playerGroupe:
                screen.blit(j._surface, j._rect)

            # Mise à jour et affichage des ennemis
            ennemis.update()
            for e in ennemis:
                screen.blit(e._surface, e._rect)
                if player._rect.colliderect(e._rect):
                    if player._attacking:
                        e.prendre_degats(player._degats)
                    else:
                        e.attaque(player)

            # Affichage et gestion du menu cri si actif
            if 'menu_cri_actif' in globals() and menu_cri_actif:
                screen.blit(menu_cri.surf, menu_cri.rect)
                menu_cri.afficher_cri(player._liste_cri_joueur, screen)
                menu_cri.selectionner_cri(mouse_buttons, player._liste_cri_joueur)
            elif current_state == STATE_PAUSE:
                # Affiche d'abord le jeu
                screen.fill((0, 0, 0))
                world.move_camera()
                world.draw()
                # Ajoute un voile semi-transparent
                voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                voile.fill((0, 0, 0, 120))  # 120 = transparence (0=transparent, 255=opaque)
                screen.blit(voile, (0, 0))
                # Puis le menu pause par desus
                menu_pause.draw(screen)

            keys = pygame.key.get_pressed()
            mouse_buttons = pygame.mouse.get_pressed()

        # Mise à jour du joueur
        

        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    raise SystemExit
