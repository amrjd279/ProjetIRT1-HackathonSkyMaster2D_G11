import pygame
import random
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

def dessiner_scene(player, ennemis, pnj):
    cam_x, cam_y = world.camera_position
    world.draw()
    screen.blit(pnj._surf, pnj._rect.move(-cam_x, -cam_y))
    for perso in [*ennemis, player]:
        pos = perso._surface.get_rect(midbottom=perso._rect.midbottom)
        screen.blit(perso._surface, pos.move(-cam_x, -cam_y))


def nouvelle_partie():
    player = entity.Joueur(map.get_player_start_pos(settings.world_map, settings.tile_size))
    # (colonne, ligne) dans la carte de settings.py : ajoutes-en autant que tu veux
    positions = [(18, 9), (23, 9), (42, 4), (59, 9), (71, 8), (78, 9)]
    ennemis = pygame.sprite.Group(*[entity.Ennemi((c * 100, l * 100)) for c, l in positions])
    return player, ennemis


police = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 28)
police_titre = pygame.font.Font("assets/fonts/police.otf", 150)
mort_sound = pygame.mixer.Sound("assets/sounds/player_die.mp3")
arrivee = pygame.Rect(map.trouver("G"), (100, 100))

def dessiner_hud(player):
    pygame.draw.rect(screen, (30, 30, 35), (36, 36, 408, 32), border_radius=6)
    largeur = int(400 * max(0, player._vie) / 750)
    pygame.draw.rect(screen, (170, 30, 35), (40, 40, largeur, 24), border_radius=4)
    screen.blit(police.render(f"Or : {player.gold}    XP : {player._xp}", True, (235, 225, 190)), (40, 78))

def dessiner_fin(titre, couleur):
    voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    voile.fill((0, 0, 0, 170))
    screen.blit(voile, (0, 0))
    texte = police_titre.render(titre, True, couleur)
    screen.blit(texte, texte.get_rect(center=(WIDTH // 2, 450)))
    aide = police.render("Appuie sur Entrée pour recommencer", True, (230, 230, 230))
    screen.blit(aide, aide.get_rect(center=(WIDTH // 2, 620)))


sons_cris = [pygame.mixer.Sound(f"assets/sounds/tu-hum_{nom}.mp3")
             for nom in ("icebreath", "firebreath", "fusrodah", "slowtime")]
couleurs_cris = [(150, 215, 255), (255, 120, 30), (150, 110, 255), (200, 200, 200)]

def lancer_cri(player, ennemis):
    now = pygame.time.get_ticks()
    if now < player._cri_pret:
        return
    numero = player._cri_choisi
    cri = menu_cri.cris[numero]
    player._cri_debut = now
    player._cri_pret = now + cri.recharge * 1000
    sons_cris[numero].play()
    sens = 1 if player._direction == "right" else -1
    for e in ennemis:
        distance = (e._rect.centerx - player._rect.centerx) * sens
        if 0 < distance < 600 and abs(e._rect.centery - player._rect.centery) < 150:
            e.prendre_degats(cri.degats * 5, sens)
            if numero == 2:              # Fus-ro-dah : projette au loin
                e._recul = 45 * sens
            if numero in (0, 3):         # glace et temps : ralentit 4 secondes
                e._ralenti_fin = now + 4000
            if e._vie <= 0:
                player.gold += e._drop_gold
                player._xp += e._drop_xp

def dessiner_cri(player):
    age = pygame.time.get_ticks() - player._cri_debut
    if age < 400:
        onde = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        x = player._rect.centerx - world.camera_position[0]
        y = player._rect.centery - world.camera_position[1]
        sens = 1 if player._direction == "right" else -1
        for i in range(5):
            r = 20 + age // 4 + i * 12
            centre = (x + sens * (age * 1.2 + i * 25), y)
            pygame.draw.circle(onde, (*couleurs_cris[player._cri_choisi], 150 - age // 3), centre, r, 6)
        screen.blit(onde, (0, 0))


# x, y, taille : les gros flocons sont plus proches, donc plus rapides
flocons = [[random.randrange(WIDTH), random.randrange(HEIGHT), random.randint(1, 4)] for _ in range(180)]

def dessiner_neige():
    for f in flocons:
        f[0] = (f[0] - f[2] * 0.6) % WIDTH
        f[1] = (f[1] + f[2] * 1.2) % HEIGHT
        pygame.draw.circle(screen, (235, 240, 250), f[:2], f[2])

def lumiere_arrivee():
    halo = pygame.Surface((100, HEIGHT), pygame.SRCALPHA)
    halo.fill((255, 215, 120, 70))
    screen.blit(halo, (arrivee.x - world.camera_position[0], arrivee.bottom - HEIGHT - world.camera_position[1]))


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
    menu_cri_actif = False

    current_state = STATE_MENU_PRINCIPAL
    running = True

    from settings import world_map, tile_size

    player, ennemis = nouvelle_partie()
    fin = None
    pnj = entity.Pnj((500, 943))

    while running:
        for event in pygame.event.get():
            # quitter quand on appuie sur la croix
            if event.type == pygame.QUIT:
                running = False
                ""
            elif event.type == pygame.KEYDOWN:
                # si on appuie sur esc
                if event.key == pygame.K_RETURN and fin:
                    player, ennemis = nouvelle_partie()
                    fin = None
                if event.key == pygame.K_TAB:
                    menu_cri_actif = not menu_cri_actif
                elif event.key == pygame.K_LEFT:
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

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                if current_state == STATE_PLAYING and not fin:
                    lancer_cri(player, ennemis)

            # si on appuie sur click gauche de la souris
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                if current_state == STATE_MENU_PRINCIPAL:
                    menu_principal.mouse_click_quitter(mouse_pos)
                    if menu_principal.mouse_click_play(mouse_pos):
                        pygame.mixer.music.load("assets/sounds/ambiance.ogg")
                        pygame.mixer.music.play(-1)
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

                        pygame.mixer.music.load("assets/sounds/Menu.mp3")
                        pygame.mixer.music.play(-1)
                        pygame.mixer.music.set_volume(volume._number / 100)
        if menu_principal._return_to_home:
            running = False
        # -------------------------------------------------AFFICHAGE--------------------------------------------------------
        if current_state == STATE_MENU_PRINCIPAL:
            screen.fill((0, 0, 0))
            menu_principal.draw(screen)
        elif current_state == STATE_PAUSE:
            dessiner_scene(player, ennemis, pnj)
            voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            voile.fill((0, 0, 0, 120))
            screen.blit(voile, (0, 0))
            menu_pause.draw(screen)
        elif current_state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            mouse_buttons = pygame.mouse.get_pressed()
            if not fin:
                player.update(keys, pnj, world.tiles)
                ennemis.update(player, world.tiles)
                if player._rect.top > world.rect.height:
                    player._vie = 0
                if player._vie <= 0:
                    fin = "Tu es mort"
                    mort_sound.play()
                elif player._rect.colliderect(arrivee):
                    fin = "Victoire"
            sens = 1 if player._direction == "right" else -1
            if player._attacking:
                epee = player._rect.move(45 * sens, 0)
                for e in ennemis:
                    if epee.colliderect(e._rect):
                        e.prendre_degats(player._degats, sens)
                        if e._vie <= 0:
                            player.gold += e._drop_gold
                            player._xp += e._drop_xp
            world.move_camera(player._rect)
            dessiner_scene(player, ennemis, pnj)
            lumiere_arrivee()
            dessiner_neige()
            dessiner_cri(player)
            dessiner_hud(player)
            if fin:
                dessiner_fin(fin, (190, 40, 40) if fin == "Tu es mort" else (225, 190, 90))

            if menu_cri_actif:
                screen.blit(menu_cri.surf, menu_cri.rect)
                menu_cri.afficher_cri(player._liste_cri_joueur, screen)
                choix = menu_cri.selectionner_cri(mouse_buttons, player._liste_cri_joueur)
                if choix is not None:
                    player._cri_choisi = choix
                    menu_cri_actif = False
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    raise SystemExit
