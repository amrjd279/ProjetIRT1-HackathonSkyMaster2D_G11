"""Lumières, particules, brouillard, neige et secousses de caméra."""
import math
import random
import pygame

# La scène est dessinée à cette taille puis agrandie à l'écran : personnages plus grands et jeu plus fluide
VUE_L, VUE_H = 1440, 810

ADD = pygame.BLEND_RGB_ADD
MULT = pygame.BLEND_RGB_MULT
_halos = {}


def halo(rayon, couleur):
    """Tache de lumière douce (gardée en mémoire pour aller vite)."""
    rayon = max(2, int(rayon) if rayon < 12 else int(rayon) // 6 * 6)
    cle = (rayon, couleur)
    if cle not in _halos:
        base = pygame.Surface((128, 128))
        for r in range(64, 0, -1):
            force = (1 - r / 64) ** 2
            pygame.draw.circle(base, [int(c * force) for c in couleur], (64, 64), r)
        _halos[cle] = pygame.transform.smoothscale(base, (rayon * 2, rayon * 2)).convert()
    return _halos[cle]


def ajouter_lueur(surface, x, y, rayon, couleur):
    image = halo(rayon, couleur)
    surface.blit(image, (x - image.get_width() // 2, y - image.get_height() // 2), special_flags=ADD)


def nappe(largeur, hauteur, couleur, densite, graine):
    """Bande de brouillard qui se répète sans couture."""
    hasard = random.Random(graine)
    petit = pygame.Surface((240, 60), pygame.SRCALPHA)
    petit.fill((*couleur, 0))
    for _ in range(densite):
        r = hasard.randint(8, 24)
        tache = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        for k in range(r, 0, -1):
            pygame.draw.circle(tache, (*couleur, int(34 * (1 - k / r))), (r, r), k)
        x, y = hasard.randrange(240), int(hasard.triangular(r * 0.8, 60 - r, 34))
        for decalage in (-240, 0, 240):
            petit.blit(tache, (x - r + decalage, y - r))
    return pygame.transform.smoothscale(petit, (largeur, hauteur)).convert_alpha()


class Effets:
    # couleur au cours de la vie d'une particule lumineuse
    COULEURS = {
        "feu": [(215, 135, 52), (185, 84, 20), (130, 42, 8), (58, 16, 4)],
        "glace": [(210, 240, 255), (120, 190, 255), (50, 110, 200), (15, 40, 90)],
        "force": [(210, 200, 255), (140, 120, 255), (80, 60, 190), (25, 20, 70)],
        "temps": [(230, 230, 210), (160, 165, 160), (90, 95, 100), (30, 32, 36)],
        "poison": [(190, 255, 150), (110, 220, 80), (50, 130, 40), (16, 50, 14)],
        "or": [(255, 225, 140), (230, 170, 70), (140, 90, 30), (50, 30, 10)],
    }

    def __init__(self, zone):
        self.zone = zone
        self.particules = []
        self.lumieres = []
        self.ondes = []
        self.secousse = 0
        self.brume_loin = nappe(VUE_L, 380, zone["brume"], 80, 4)
        self.brume_pres = nappe(VUE_L, 300, zone["brume"], 55, 9)
        self.flocons = [[random.random() * VUE_L, random.random() * VUE_H, random.choice((0.5, 0.5, 0.8, 0.8, 1.2, 2.2)),
                         random.random() * 6.28] for _ in range(190)]
        self.images_neige = {}
        for p in (0.5, 0.8, 1.2, 2.2):
            r = max(2, int(p * 3.2))
            image = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            image.fill((235, 242, 255, 0))
            for k in range(r, 0, -1):
                pygame.draw.circle(image, (235, 242, 255, int((95 if p > 2 else 225) * (1 - (k - 1) / r))), (r + 1, r + 1), k)
            self.images_neige[p] = image.convert_alpha()
        # Lumière du soir : bleue, plus sombre sur les bords
        self.ambiance = pygame.Surface((VUE_L // 4, VUE_H // 4)).convert()
        self.ambiance.fill(zone["ambiance"])
        lueur = pygame.transform.smoothscale(halo(240, (112, 112, 112)), (520, 320))
        self.ambiance.blit(lueur, (-80, -70), special_flags=ADD)
        self.carte = self.ambiance.copy()
        self.demi_carte = pygame.Surface((VUE_L // 2, VUE_H // 2)).convert()
        self.grande_carte = pygame.Surface((VUE_L, VUE_H)).convert()

    # ---------------------------------------------------------------- création
    def particule(self, genre, x, y, vx, vy, vie, taille):
        if len(self.particules) < 650:
            self.particules.append([genre, x, y, vx, vy, 0, vie, taille])

    def poussiere(self, x, y, nombre=8):
        for _ in range(nombre):
            self.particule("neige", x + random.uniform(-16, 16), y - 3, random.uniform(-2.2, 2.2),
                           random.uniform(-1.8, -0.2), random.randint(18, 34), random.uniform(5, 11))

    def impact(self, x, y, sens):
        self.secousse = max(self.secousse, 9)
        for _ in range(16):
            self.particule("etincelle", x, y, sens * random.uniform(2, 13), random.uniform(-8, 3), random.randint(10, 24), 2)
        for _ in range(12):
            self.particule("sang", x, y, sens * random.uniform(0, 7), random.uniform(-6, 1), random.randint(20, 40), random.uniform(2, 4))
        self.eclairer(x, y, 170, (255, 210, 150))

    def cendres(self, x, y):
        for _ in range(1):
            self.particule("glace", x + random.uniform(-45, 45), y - random.uniform(0, 26), random.uniform(-0.8, 0.8),
                           random.uniform(-2.6, -0.5), random.randint(30, 75), random.uniform(3, 7))

    def eclairer(self, x, y, rayon, couleur):
        """Lumière pour cette image seulement."""
        self.lumieres.append((x, y, rayon, couleur))

    def cri(self, numero, x, y, sens, age):
        """À appeler à chaque image pendant qu'un cri est actif."""
        genre = ("glace", "feu", "force", "temps")[numero]
        teinte = self.COULEURS[genre][1]
        if numero in (0, 1):
            for _ in range(8):
                vitesse = random.uniform(13, 21)
                self.particule(genre, x + sens * 14, y, sens * vitesse, random.uniform(-2.6, 2.2),
                               random.randint(16, 32), random.uniform(12, 25))
            for d in (60, 220, 380):
                self.eclairer(x + sens * d, y, 330, teinte)
            self.secousse = max(self.secousse, 4)
        elif age < 40:
            self.ondes.append([x + sens * 20, y, sens, 0, teinte, numero])
            self.secousse = 22 if numero == 2 else 6
            for _ in range(40):
                self.particule(genre, x + sens * 20, y, sens * random.uniform(4, 26), random.uniform(-5, 5),
                               random.randint(12, 30), random.uniform(8, 18))
        if numero in (2, 3):
            self.eclairer(x + sens * age, y, 420, teinte)

    # -------------------------------------------------------------- mise à jour
    def update(self):
        self.secousse *= 0.86
        vivantes = []
        for p in self.particules:
            p[5] += 1
            if p[5] >= p[6]:
                continue
            p[1] += p[3]
            p[2] += p[4]
            genre = p[0]
            if genre in ("etincelle", "sang"):
                p[4] += 0.5
            elif genre in ("feu", "or"):
                p[3] *= 0.94
                p[4] = p[4] * 0.94 - 0.13
            else:
                p[3] *= 0.93
                p[4] *= 0.95
            vivantes.append(p)
        self.particules = vivantes
        for o in self.ondes:
            o[3] += 1
        self.ondes = [o for o in self.ondes if o[3] < 26]

    def decalage(self):
        if self.secousse < 0.6:
            return 0, 0
        return random.uniform(-1, 1) * self.secousse, random.uniform(-1, 1) * self.secousse

    # ------------------------------------------------------------------ dessin
    def dessiner_particules(self, ecran, cx, cy):
        """Matières éclairées par la scène : poussière et sang."""
        for genre, x, y, vx, vy, age, vie, taille in self.particules:
            if genre == "sang":
                pygame.draw.circle(ecran, (88, 12, 14), (x - cx, y - cy), max(1, taille * (1 - age / vie)))
            elif genre == "neige":
                image = pygame.transform.scale(self.images_neige[2.2], [int(taille * (1.4 + age / vie * 2))] * 2)
                ecran.blit(image, (x - cx - image.get_width() / 2, y - cy - image.get_height() / 2))

    def dessiner_feux(self, ecran, cx, cy):
        """Tout ce qui brille, dessiné après l'ombre."""
        for genre, x, y, vx, vy, age, vie, taille in self.particules:
            if genre == "etincelle":
                pygame.draw.line(ecran, (255, 215, 140), (x - cx, y - cy), (x - cx - vx * 1.6, y - cy - vy * 1.6), 2)
            elif genre in self.COULEURS and -60 < x - cx < VUE_L + 60:
                avance = age / vie
                couleur = self.COULEURS[genre][min(3, int(avance * 4))]
                ajouter_lueur(ecran, x - cx, y - cy, taille * (0.8 + avance * 1.5), couleur)
        for x, y, sens, age, couleur, numero in self.ondes:
            force = 1 - age / 26
            for k in range(4):
                rayon = 30 + age * 17 - k * 22
                if rayon > 12:
                    teinte = [int(c * force * (1 - k * 0.2)) for c in couleur]
                    angle = 0.62
                    points = [(x - cx + sens * math.cos(a) * rayon, y - cy + math.sin(a) * rayon)
                              for a in [angle * (i / 9 - 1) for i in range(19)]]
                    pygame.draw.lines(ecran, teinte, False, points, max(1, int(9 * force) - k))

    def dessiner_brume(self, ecran, image, y, vitesse, camera_x, parallaxe):
        x = -(pygame.time.get_ticks() * vitesse / 1000 + camera_x * parallaxe) % VUE_L
        ecran.blit(image, (x - VUE_L, y))
        ecran.blit(image, (x, y))

    def appliquer_lumiere(self, ecran, cx, cy):
        """Assombrit la scène, sauf là où il y a une source de lumière."""
        self.carte.blit(self.ambiance, (0, 0))
        for x, y, rayon, couleur in self.lumieres:
            if -rayon < x - cx < VUE_L + rayon:
                ajouter_lueur(self.carte, (x - cx) / 4, (y - cy) / 4, rayon / 4, couleur)
        self.lumieres = []
        pygame.transform.smoothscale(self.carte, self.demi_carte.get_size(), self.demi_carte)
        pygame.transform.scale(self.demi_carte, (VUE_L, VUE_H), self.grande_carte)
        ecran.blit(self.grande_carte, (0, 0), special_flags=MULT)

    def dessiner_meteo(self, ecran, dx):
        """Neige, poussière, spores, vapeur ou braises selon la zone."""
        genre = self.zone["meteo"]
        if genre == "neige":
            self.dessiner_neige(ecran, dx)
            return
        temps = pygame.time.get_ticks() / 1000
        monte = {"braises": -2.4, "vapeur": -1.2, "spores": -0.35, "poussiere": 0.25}[genre]
        for f in self.flocons[:70 if genre == "poussiere" else 100]:
            p = f[2]
            f[0] = (f[0] + math.sin(temps * 0.8 + f[3]) * 0.8 * p - dx * p * 0.7) % (VUE_L + 20)
            f[1] = (f[1] + monte * p) % (VUE_H + 20)
            force = 0.5 + 0.5 * math.sin(temps * 2 + f[3] * 3)
            teinte = {"braises": (230, 100, 30), "vapeur": (70, 58, 44), "spores": (90, 190, 70), "poussiere": (80, 84, 92)}[genre]
            ajouter_lueur(ecran, f[0] - 10, f[1] - 10, 26 if genre == "vapeur" else 3 + p * 2.4, tuple(int(c * round(force * 4) / 4) for c in teinte))

    def dessiner_neige(self, ecran, dx):
        temps = pygame.time.get_ticks() / 1000
        vent = 1.6 + math.sin(temps * 0.4) * 1.1
        for f in self.flocons:
            p = f[2]
            f[0] = (f[0] - (vent + math.sin(temps * 1.7 + f[3]) * 0.5) * p * 1.5 - dx * p * 0.7) % (VUE_L + 20)
            f[1] = (f[1] + p * 2.1) % (VUE_H + 20)
            ecran.blit(self.images_neige[p], (f[0] - 10, f[1] - 10))
