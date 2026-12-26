import pygame
import math
import random
import Menu_pause
import Menu_principal
import Menu_crie
import map
import settings
import Boutons
import entity
import personnages
from effets import Effets, ADD, VUE_L, VUE_H, halo, ajouter_lueur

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
vue = pygame.Surface((VUE_L, VUE_H)).convert()
world = map.World(settings.world_map, vue, (VUE_L, VUE_H))

effect = pygame.mixer.Sound('assets/sounds/start_button.mp3')

pygame.mixer.init()
pygame.mixer.music.load("assets/sounds/Menu.mp3")
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(1.0)


pygame.display.flip()

effets = Effets()
police = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 22)
police_titre = pygame.font.Font("assets/fonts/police.otf", 150)
mort_sound = pygame.mixer.Sound("assets/sounds/player_die.mp3")
sons_cris = [pygame.mixer.Sound(f"assets/sounds/tu-hum_{nom}.mp3")
             for nom in ("icebreath", "firebreath", "fusrodah", "slowtime")]
couleurs_cris = [(120, 190, 255), (255, 140, 50), (160, 130, 255), (200, 200, 190)]
arrivee = pygame.Rect(map.trouver("G"), (100, 100))
# (x, y du sol) : change ou ajoute des braseros ici
braseros = [(330, 1000), (930, 800), (1960, 1000), (3140, 600), (4260, 500), (5250, 800), (6250, 1000), (7000, 900), (8080, 1000), (8760, 800)]
cadavres = []                       # (x, y, gauche, moment de la mort)
derniere_camera = 0
lisser = True
debut_jeu = 0


def nouvelle_partie():
    global debut_jeu
    debut_jeu = pygame.time.get_ticks()
    x, y = map.get_player_start_pos(settings.world_map, settings.tile_size)
    player = entity.Joueur((x + 60, y))
    # (colonne, ligne) dans la carte de settings.py : ajoutes-en autant que tu veux
    positions = [(18, 9), (23, 9), (42, 4), (59, 9), (62, 9), (69, 8), (78, 9), (81, 9)]
    ennemis = pygame.sprite.Group(*[entity.Ennemi((c * 100, l * 100)) for c, l in positions])
    cadavres.clear()
    return player, ennemis


def toucher(player, e, degats, sens):
    """Un coup du joueur sur un ennemi : dégâts, étincelles, butin."""
    if not e.prendre_degats(degats, sens):
        return
    effets.impact(e._rect.centerx, e._rect.centery - 12, sens)
    if e._vie <= 0:
        player.gold += e._drop_gold
        player._xp += e._drop_xp
        cadavres.append((e._rect.centerx, e._rect.bottom, e.sens < 0, pygame.time.get_ticks()))


def lancer_cri(player, ennemis):
    now = pygame.time.get_ticks()
    if now < player._cri_pret:
        return
    numero = player._cri_choisi
    cri = menu_cri.cris[numero]
    player._cri_debut = now
    player._cri_pret = now + cri.recharge * 1000
    player._cri_sens = player.sens
    sons_cris[numero].play()
    sens = player.sens
    for e in ennemis:
        distance = (e._rect.centerx - player._rect.centerx) * sens
        if 0 < distance < 640 and abs(e._rect.centery - player._rect.centery) < 160:
            toucher(player, e, cri.degats * 5, sens)
            if numero == 2:              # Fus-ro-dah : projette au loin
                e._recul = 46 * sens
                e._vertical_speed = -13
            if numero in (0, 3):         # glace et temps : ralentit 4 secondes
                e._ralenti_fin = now + 4000


def animer(player, ennemis):
    """Effets liés aux mouvements, une fois par image."""
    now = pygame.time.get_ticks()
    for perso in [player, *ennemis]:
        x, y = perso._rect.midbottom
        if perso._choc > 7:
            effets.poussiere(x, y, perso._choc)
        elif perso._au_sol and abs(perso._vx) > 3 and random.random() < 0.3:
            effets.poussiere(x - perso.sens * 14, y, 1)
    age = now - player._cri_debut
    if age < 650:
        effets.cri(player._cri_choisi, player._rect.centerx + player._cri_sens * 14, player._rect.top + 14, player._cri_sens, age)
    if random.random() < 0.02:            # souffle dans l'air froid
        for _ in range(5):
            effets.particule("neige", player._rect.centerx + player.sens * 16, player._rect.top + 14,
                             player.sens * random.uniform(0.5, 1.6), random.uniform(-0.4, 0), 40, 5)
    for x, y in braseros:
        if abs(x - player._rect.centerx) < 1500:
            effets.particule("feu", x + random.uniform(-9, 9), y - 46, random.uniform(-0.4, 0.4), random.uniform(-2, -0.8),
                             random.randint(16, 34), random.uniform(9, 17))
            if random.random() < 0.08:
                effets.particule("or", x, y - 60, random.uniform(-1, 1), random.uniform(-3, -1.5), 60, 3)
    if abs(arrivee.centerx - player._rect.centerx) < 1900:
        effets.particule("or", arrivee.centerx + random.uniform(-60, 60), arrivee.bottom - random.uniform(0, 80),
                         0, random.uniform(-3, -1), 70, random.uniform(3, 8))
    for mort in cadavres[:]:
        if now - mort[3] > 1000 and random.random() < 0.6:
            effets.cendres(mort[0] + (45 if mort[2] else -45), mort[1])
        if now - mort[3] > 1500:
            cadavres.remove(mort)
    effets.update()


def dessiner_brasero(x, y):
    pygame.draw.polygon(vue, (34, 32, 34), [(x - 4, y - 32), (x + 4, y - 32), (x + 9, y), (x - 9, y)])
    pygame.draw.polygon(vue, (52, 48, 48), [(x - 20, y - 46), (x + 20, y - 46), (x + 11, y - 30), (x - 11, y - 30)])
    pygame.draw.line(vue, (92, 82, 74), (x - 21, y - 46), (x + 21, y - 46), 4)


def dessiner_scene(player, ennemis, pnj):
    global derniere_camera, lisser
    now = pygame.time.get_ticks()
    temps = now / 1000
    sx, sy = effets.decalage()
    cx = int(max(0, min(world.rect.width - VUE_L, world.camera_position[0] + sx)))
    cy = int(max(0, min(world.rect.height - VUE_H, world.camera_position[1] + sy)))
    lueurs = []                      # dessinées après l'ombre pour qu'elles brillent

    world.dessiner_fond(cx, cy, effets)
    world.draw(cx, cy)
    for x, y in braseros:
        if -100 < x - cx < VUE_L + 100:
            dessiner_brasero(x - cx, y - cy)
        vacille = 0.86 + 0.14 * math.sin(now * 0.013 + x) * math.sin(now * 0.007 + x)
        effets.eclairer(x, y - 60, 430 * vacille, (255, 158, 74))
        lueurs.append((x, y - 54, 150 * vacille, (92, 44, 14)))

    # le mage
    x, y = pnj._rect.midbottom
    if -150 < x - cx < VUE_L + 150:
        personnages.ombre(vue, x - cx, y - cy, 64)
        personnages.mage(temps)
        gauche = player._rect.centerx < x
        vue.blit(personnages.sortir(gauche), (x - cx - personnages.L // 2, y - cy - personnages.SOL))
        baton = x + (-24 if gauche else 24)
        effets.eclairer(baton, y - 108, 260, (255, 214, 140))
        lueurs.append((baton, y - 108, 46, (190, 150, 80)))

    for x, y, gauche, debut in cadavres:
        personnages.dessiner_guerrier(vue, personnages.DRAUGR, x - cx, y - cy, gauche, "touche", 0, mort=(now - debut) / 1500)

    for e in ennemis:
        x, y = e._rect.midbottom
        if not -150 < x - cx < VUE_L + 150:
            continue
        coup = None
        if e._attacking:
            depuis = now - e._attacking_start_time
            coup = 0 if depuis < e.PREPARATION else min(1, (depuis - e.PREPARATION) / e.COUP)
        etat = "touche" if e._hit else "air" if not e._au_sol else "course" if abs(e._vx) > 0.6 else "repos"
        gele = now < e._ralenti_fin
        if e._au_sol:
            personnages.ombre(vue, x - cx, y - cy)
        oeil = personnages.dessiner_guerrier(
            vue, personnages.DRAUGR, x - cx, y - cy, e.sens < 0, etat, temps + e._rect.y, e._phase, e._vx, e._vertical_speed, coup,
            (90, 78, 70) if now - e._hit_time < 70 else (0, 34, 70) if gele else None)
        if oeil:
            lueurs.append((oeil[0] + cx, oeil[1] + cy, 15, (70, 150, 230)))
            effets.eclairer(oeil[0] + cx, oeil[1] + cy, 100, (40, 90, 150))
        if e._vie < 300:
            pygame.draw.rect(vue, (12, 10, 12), (x - cx - 32, y - cy - 128, 64, 7))
            pygame.draw.rect(vue, (190, 40, 36), (x - cx - 31, y - cy - 127, int(62 * max(0, e._vie) / 300), 5))

    # le héros
    x, y = player._rect.midbottom
    if player._vie > 0:
        coup = (now - player._attacking_start_time) / player._attacking_duration if player._attacking else None
        etat = "dash" if player._dashing else "touche" if player._hit else "air" if not player._au_sol else \
            "course" if abs(player._vx) > 0.8 else "repos"
        if player._au_sol:
            personnages.ombre(vue, x - cx, y - cy)
        personnages.dessiner_guerrier(vue, personnages.HEROS, x - cx, y - cy, player.sens < 0, etat, temps, player._phase,
                                      player._vx, player._vertical_speed, coup, (60, 6, 4) if now - player._hit_time < 90 else None)
        if etat == "dash":
            effets.poussiere(x - player.sens * 20, y - 40, 3)
    effets.eclairer(x, y - 60, 300, (120, 118, 125))

    effets.dessiner_particules(vue, cx, cy)
    effets.dessiner_brume(vue, effets.brume_pres, 850 - cy, 30, cx, 1.0)
    if arrivee.x - cx < VUE_L + 500:
        effets.eclairer(arrivee.centerx, arrivee.centery, 620, (255, 196, 96))
    effets.appliquer_lumiere(vue, cx, cy)

    # colonne de lumière dorée de l'arrivée, comme sur l'image du menu
    if arrivee.x - cx < VUE_L + 300:
        battement = round(0.85 + 0.15 * math.sin(temps * 2), 1)
        for largeur, teinte in ((210, (58, 36, 10)), (80, (110, 74, 26)), (18, (200, 160, 90))):
            colonne = pygame.transform.scale(halo(120, tuple(int(c * battement) for c in teinte)), (largeur, VUE_H * 2))
            vue.blit(colonne, (arrivee.centerx - cx - largeur // 2, arrivee.bottom - cy - VUE_H), (0, 0, largeur, VUE_H), special_flags=ADD)
    for x, y, rayon, couleur in lueurs:
        if -200 < x - cx < VUE_L + 200:
            ajouter_lueur(vue, x - cx, y - cy, rayon, couleur)
    effets.dessiner_feux(vue, cx, cy)
    world.dessiner_avant(cx, cy)
    effets.dessiner_neige(vue, cx - derniere_camera)
    derniere_camera = cx
    if player._rect.inflate(80, 0).colliderect(pnj._rect):
        aide = police.render("[E] Se soigner : 15 or", True, (240, 226, 190))
        vue.blit(aide, aide.get_rect(center=(pnj._rect.centerx - cx, pnj._rect.top - cy - 40)))
    # Si l'ordinateur ne suit pas, on passe à un agrandissement plus rapide
    if lisser and now - debut_jeu > 4000 and 0 < clock.get_fps() < 48:
        lisser = False
    agrandir = pygame.transform.smoothscale if lisser else pygame.transform.scale
    agrandir(vue, (WIDTH, HEIGHT), screen)


def barre(x, y, largeur, hauteur, part, couleur):
    """Barre effilée aux deux bouts."""
    def forme(l, h):
        return [(x - l / 2, y), (x - l / 2 + 12, y - h / 2), (x + l / 2 - 12, y - h / 2), (x + l / 2, y), (x + l / 2 - 12, y + h / 2), (x - l / 2 + 12, y + h / 2)]
    pygame.draw.polygon(screen, (10, 11, 14), forme(largeur + 12, hauteur + 8))
    pygame.draw.polygon(screen, (142, 138, 126), forme(largeur + 12, hauteur + 8), 2)
    if part > 0.02:
        l = max(26, largeur * part)
        pygame.draw.polygon(screen, couleur, forme(l, hauteur))
        pygame.draw.line(screen, [min(255, c + 70) for c in couleur], (x - l / 2 + 12, y - hauteur / 2 + 2), (x + l / 2 - 13, y - hauteur / 2 + 2), 2)


def dessiner_hud(player, ennemis):
    now = pygame.time.get_ticks()
    barre(WIDTH // 2, HEIGHT - 48, 420, 14, max(0, player._vie) / entity.VIE_MAX, (158, 26, 30))
    cri = menu_cri.cris[player._cri_choisi]
    part = 1 - max(0, player._cri_pret - now) / (cri.recharge * 1000)
    barre(330, HEIGHT - 48, 300, 10, part, couleurs_cris[player._cri_choisi] if part >= 1 else (90, 92, 100))
    nom = police.render(cri.nom, True, (226, 222, 208))
    screen.blit(nom, nom.get_rect(center=(330, HEIGHT - 76)))
    butin = police.render(f"Or {player.gold}     XP {player._xp}", True, (232, 214, 160))
    screen.blit(butin, butin.get_rect(center=(WIDTH - 330, HEIGHT - 48)))
    # boussole : ennemis en rouge, arrivée en or
    pygame.draw.line(screen, (150, 146, 134), (WIDTH // 2 - 320, 44), (WIDTH // 2 + 320, 44), 2)
    for bout in (-320, 320):
        pygame.draw.circle(screen, (190, 184, 166), (WIDTH // 2 + bout, 44), 5)
    for cible, couleur, taille in [(e._rect.centerx, (214, 52, 44), 5) for e in ennemis] + [(arrivee.centerx, (255, 206, 104), 8)]:
        ecart = (cible - player._rect.centerx) / 10
        if abs(ecart) < 315 or taille == 8:
            px = WIDTH // 2 + max(-312, min(312, ecart))
            pygame.draw.polygon(screen, couleur, [(px, 44 - taille), (px + taille, 44), (px, 44 + taille), (px - taille, 44)])
    # bords rouges quand la vie est basse ou après un coup
    danger = max(0, 1 - (now - player._hit_time) / 350) * 0.8
    if 0 < player._vie < 200:
        danger = max(danger, 0.4 + 0.25 * math.sin(now * 0.008))
    if danger > 0.05:
        for cote in (0, WIDTH):
            ajouter_lueur(screen, cote, HEIGHT // 2, 540, (int(danger * 4 + 0.5) * 38, 0, 0))


def dessiner_fin(titre, couleur):
    voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    voile.fill((0, 0, 0, 170))
    screen.blit(voile, (0, 0))
    texte = police_titre.render(titre, True, couleur)
    screen.blit(texte, texte.get_rect(center=(WIDTH // 2, 450)))
    aide = police.render("Appuie sur Entrée pour recommencer", True, (230, 230, 230))
    screen.blit(aide, aide.get_rect(center=(WIDTH // 2, 620)))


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
    image = 0
    pnj = entity.Pnj((560, 908))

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
                        player, ennemis = nouvelle_partie()
                        fin = None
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
            # Petit ralenti quand un ennemi meurt
            image += 1
            ralenti = cadavres and pygame.time.get_ticks() - cadavres[-1][3] < 260
            if not fin and not (ralenti and image % 3):
                player.update(keys, pnj, world.tiles)
                ennemis.update(player, world.tiles)
                if player._rect.top > world.rect.height:
                    player._vie = 0
                if player._vie <= 0:
                    fin = "Tu es mort"
                    mort_sound.play()
                elif player._rect.colliderect(arrivee):
                    fin = "Victoire"
            sens = player.sens
            if player._attacking:
                epee = player._rect.move(58 * sens, 0).inflate(24, 10)
                for e in ennemis:
                    if epee.colliderect(e._rect):
                        toucher(player, e, player._degats, sens)
            animer(player, ennemis)
            world.move_camera(player._rect, 160 * sens)
            dessiner_scene(player, ennemis, pnj)
            dessiner_hud(player, ennemis)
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
