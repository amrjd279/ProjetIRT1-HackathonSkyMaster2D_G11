import math
import random
import pygame
from settings import tile_size, world_map
from effets import MULT, VUE_L, VUE_H

pygame.init()

WHITE = (255, 255, 255)


def get_player_start_pos(world_map, tile_size):
    for row_index, row in enumerate(world_map):
        for col_index, cell in enumerate(row):
            if cell == "P":
                return (col_index * tile_size, row_index * tile_size)
    return (0, 0)


def trouver(lettre):
    """Position en pixels d'une lettre de la carte."""
    for l, ligne in enumerate(world_map):
        if lettre in ligne:
            return (ligne.index(lettre) * tile_size, l * tile_size)
    return (0, 0)


class Bloc(pygame.sprite.Sprite):
    """Un bloc solide de la carte (le dessin est fait en une fois dans World)."""
    def __init__(self, pos, size):
        super().__init__()
        self.rect = pygame.Rect(pos, (size, size))


class World:
    """
    QUI : Amr Jaddad
    Date : 20.05.2025
    Classe représentant le monde du jeu : décor, terrain et caméra.
    """

    def __init__(self, world_data, screen, size, background_path="assets/img/background.jpg"):
        self.screen = screen
        self.world_data = world_data
        self.map = world_map
        self.size = size
        self.rect = pygame.Rect(0, 0, len(self.map[0]) * tile_size, len(self.map) * tile_size)
        self.camera_position = [0, 0]
        self.keyboard_move = [0, 0]
        self._setup_world(world_data)

        fond = pygame.image.load(background_path).convert()
        self._background = pygame.transform.smoothscale(fond, (VUE_L + 400, 1035))
        self._background.fill((205, 212, 235), special_flags=MULT)
        self.hasard = random.Random(7)
        self._terrain = self._peindre_terrain()
        self._foret = self._peindre_foret(0.45, 15, (35, 43, 52), 270)
        self._avant = self._peindre_foret(1.35, 13, (7, 10, 17), 250, herbes=True)
        for couche in (self._foret, self._avant):
            couche.set_alpha(255, pygame.RLEACCEL)      # affichage plus rapide

    def _setup_world(self, layout):
        self.tiles = pygame.sprite.Group()
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                if cell == "X":
                    self.tiles.add(Bloc((col_index * tile_size, row_index * tile_size), tile_size))

    def plein(self, c, l):
        if l >= len(self.map):
            return True
        return 0 <= l and 0 <= c < len(self.map[l]) and self.map[l][c] == "X"

    # ------------------------------------------------------------------ dessin du terrain
    def _peindre_terrain(self):
        t, h = tile_size, self.hasard
        terrain = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        # La pierre est posée en miroir pour ne voir aucune couture
        pierre = pygame.transform.smoothscale(pygame.image.load("assets/img/pierre.png").convert_alpha(), (450, 450))
        motif = pygame.Surface((900, 900), pygame.SRCALPHA)
        for i in (0, 1):
            for j in (0, 1):
                motif.blit(pygame.transform.flip(pierre, bool(i), bool(j)), (i * 450, j * 450))
        ombre = pygame.Surface((t, t))
        for l, ligne in enumerate(self.map):
            for c, case in enumerate(ligne):
                if case != "X":
                    continue
                x, y = c * t, l * t
                for px in range(x // 900 * 900, x + t, 900):
                    for py in range(y // 900 * 900, y + t, 900):
                        zone = pygame.Rect(px, py, 900, 900).clip((x, y, t, t))
                        terrain.blit(motif, zone, zone.move(-px, -py))
                # plus on descend sous la surface, plus il fait sombre
                fond = 0
                while self.plein(c, l - 1 - fond) and fond < 4:
                    fond += 1
                for k in range(t):
                    v = max(70, 255 - fond * 62 - int(k * 0.62))
                    pygame.draw.line(ombre, (v, v, min(255, v + 6)), (0, k), (t, k))
                terrain.blit(ombre, (x, y), special_flags=MULT)
                # côtés à nu : arrondis et ébréchés
                for cote, voisin in ((0, c - 1), (1, c + 1)):
                    if not self.plein(voisin, l):
                        for k in range(22):
                            v = 105 + k * 7
                            bande = pygame.Surface((1, t))
                            bande.fill((v, v, v))
                            terrain.blit(bande, (x + (t - 1 - k if cote else k), y), special_flags=MULT)
                        for _ in range(6):
                            py, prof = y + h.randrange(8, t), h.randint(3, 9)
                            bord = x + t if cote else x - 1
                            s = -1 if cote else 1
                            pygame.draw.polygon(terrain, (0, 0, 0, 0), [(bord, py - h.randint(6, 14)), (bord + s * prof, py), (bord, py + h.randint(6, 14))])
                if not self.plein(c, l + 1):
                    for _ in range(7):
                        px = x + h.randrange(t)
                        pygame.draw.polygon(terrain, (0, 0, 0, 0), [(px - h.randint(6, 13), y + t), (px, y + t - h.randint(4, 12)), (px + h.randint(6, 13), y + t)])
                    for _ in range(h.randint(2, 5)):                       # stalactites de glace
                        px, long, large = x + h.randrange(10, t - 10), h.randint(14, 46), h.randint(3, 6)
                        pygame.draw.polygon(terrain, (150, 184, 214, 190), [(px - large, y + t - 9), (px + large, y + t - 9), (px, y + t - 9 + long)])
                        pygame.draw.line(terrain, (225, 240, 252, 230), (px - 1, y + t - 8), (px, y + t - 16 + long))
        for l in range(len(self.map)):
            c = 0
            while c < len(self.map[l]):
                debut = c
                while self.plein(c, l) and not self.plein(c, l - 1) and c < len(self.map[l]):
                    c += 1
                if c > debut:
                    self._poser_neige(terrain, debut * t, l * t, (c - debut) * t)
                else:
                    c += 1
        return terrain.convert_alpha()

    def _poser_neige(self, terrain, x, y, largeur):
        """Herbes gelées puis couche de neige irrégulière sur toute la plateforme."""
        h = self.hasard
        image = pygame.Surface(((largeur + 24) * 2, 200), pygame.SRCALPHA)
        for _ in range(largeur // 13):
            bx, haut, incline = h.uniform(20, largeur * 2), h.uniform(16, 58), h.uniform(-16, 12)
            ton = h.choice([(92, 84, 58), (120, 108, 76), (70, 72, 56), (150, 150, 140)])
            pygame.draw.lines(image, ton, False, [(bx, 104), (bx + incline * 0.3, 104 - haut * 0.6), (bx + incline, 104 - haut)], 3)
        graine = h.uniform(0, 99)
        def vague(p, f):
            return math.sin(p * 0.021 * f + graine) + math.sin(p * 0.053 * f + graine * 2) * 0.6 + math.sin(p * 0.13 * f) * 0.3
        fin = (largeur + 24) * 2
        haut = [(p, 94 - vague(p, 1) * 3.4 + (max(0, 20 - p) + max(0, p - fin + 20)) * 0.9) for p in range(0, fin + 1, 6)]
        bas = [(p, 122 + vague(p, 2.3) * 9 + h.uniform(-3, 5)) for p in range(0, fin + 1, 6)]
        pygame.draw.polygon(image, (30, 40, 56, 150), haut + [(a, b + 11) for a, b in bas][::-1])
        pygame.draw.polygon(image, (142, 164, 194), haut + bas[::-1])
        pygame.draw.polygon(image, (196, 211, 230), haut + [(a, b - 12) for a, b in bas][::-1])
        pygame.draw.polygon(image, (238, 244, 252), haut + [(a, b + 12 + vague(a, 1.7) * 2) for a, b in haut][::-1])
        for _ in range(largeur // 9):
            pygame.draw.circle(image, (255, 255, 255), (h.randrange(10, fin - 10), h.randrange(98, 116)), 1)
        terrain.blit(pygame.transform.smoothscale(image, (largeur + 24, 100)), (x - 12, y - 48))

    def _sapin(self, image, x, sol, haut, couleur):
        h = self.hasard
        pygame.draw.line(image, [int(v * 0.7) for v in couleur], (x, sol), (x, sol - haut), max(2, haut // 60))
        etages = haut // 7
        for i in range(etages):
            f = i / etages
            y = sol - haut + f * haut * 0.92
            portee = (4 + f * haut * 0.25) * h.uniform(0.7, 1.12)
            for s in (-1, 1):
                k = h.uniform(0.8, 1.2)
                bout = (x + s * portee, y + portee * 0.42)
                pygame.draw.polygon(image, [min(255, int(v * k)) for v in couleur], [(x, y - 5), bout, (x + s * portee * 0.5, y + portee * 0.42 + 7), (x, y + 9)])

    def _peindre_foret(self, parallaxe, nombre, couleur, haut, herbes=False):
        """Couche d'arbres qui défile à sa propre vitesse."""
        h = self.hasard
        largeur = int(VUE_L + (self.rect.width - VUE_L) * parallaxe)
        image = pygame.Surface((largeur, 520), pygame.SRCALPHA)
        image.fill((*couleur, 0))
        if herbes:
            for _ in range(largeur // 5):
                groupe = math.sin(h.random() * 99)
                x, taille = h.randrange(largeur), h.uniform(20, 62) * (0.7 + 0.3 * groupe)
                pygame.draw.polygon(image, couleur, [(x - 3, 520), (x + h.uniform(-22, 16), 520 - taille), (x + 3, 520)])
            return image.convert_alpha()
        for _ in range(int(nombre * largeur / VUE_L)):
            self._sapin(image, h.randrange(largeur), 520, int(haut * h.uniform(0.55, 1.35)), couleur)
        return image.convert_alpha()

    # ------------------------------------------------------------------ affichage
    def dessiner_fond(self, cx, cy, effets):
        avance = cx / max(1, self.rect.width - self.size[0])
        self.screen.blit(self._background, (-400 * max(0, min(1, avance)), -cy * 0.4))
        self.screen.blit(self._foret, (-cx * 0.45, 475 - cy * 0.5))
        effets.dessiner_brume(self.screen, effets.brume_loin, 560 - cy * 0.5, 14, cx, 0.5)

    def draw(self, cx=None, cy=None):
        if cx is None:
            cx, cy = self.camera_position
        self.screen.blit(self._terrain, (0, 0), (int(cx), int(cy), *self.size))

    def dessiner_avant(self, cx, cy):
        self.screen.blit(self._avant, (-cx * 1.35, self.size[1] - 495))

    def get_camera_position(self):
        return self.camera_position

    def move_camera(self, cible, regard=0):
        """La caméra suit la cible en douceur et regarde un peu devant elle."""
        but_x = self.clamp(cible.centerx + regard - self.size[0] // 2, 0, self.rect.width - self.size[0])
        but_y = self.clamp(cible.centery - self.size[1] // 2, 0, self.rect.height - self.size[1])
        self.camera_position[0] += (but_x - self.camera_position[0]) * 0.07
        self.camera_position[1] += (but_y - self.camera_position[1]) * 0.1

    def clamp(self, n, minn, maxn):
        return max(min(maxn, n), minn)
