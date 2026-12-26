"""Menu des 100 niveaux et des difficultés, et menu des pouvoirs."""
import pygame
from niveaux import (ARMES, DIFFICULTES, NB_NIVEAUX, NOMS_POUVOIRS, POUVOIRS, est_boss, zone_du_niveau)
from sauvegarde import enregistrer
from settings import WIDTH, HEIGHT, TOUT_DEBLOQUER

CLAIR, GRIS, OR = (232, 226, 208), (150, 150, 148), (236, 200, 110)


class Panneau:
    """Outils de dessin communs aux deux menus."""
    def __init__(self, sauvegarde):
        self.sauvegarde = sauvegarde
        self.petite = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 22)
        self.moyenne = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 30)
        self.titre = pygame.font.Font("assets/fonts/police.otf", 84)

    @property
    def profil(self):
        return self.sauvegarde[self.sauvegarde["difficulte"]]

    def ecrire(self, ecran, texte, pos, couleur=CLAIR, police=None, gauche=False):
        image = (police or self.petite).render(texte, True, couleur)
        ecran.blit(image, image.get_rect(midleft=pos) if gauche else image.get_rect(center=pos))

    def bouton(self, ecran, rect, texte, actif=True, choisi=False):
        survol = actif and rect.collidepoint(pygame.mouse.get_pos())
        fond = (92, 72, 34) if choisi else (52, 56, 66) if survol else (28, 31, 38)
        pygame.draw.rect(ecran, fond, rect, border_radius=6)
        pygame.draw.rect(ecran, OR if choisi or survol else (92, 92, 92), rect, 2, border_radius=6)
        self.ecrire(ecran, texte, rect.center, CLAIR if actif else (96, 96, 96), self.moyenne)

    def paragraphe(self, ecran, texte, x, y, largeur, couleur=GRIS):
        ligne = ""
        for mot in texte.split():
            if self.petite.size(ligne + mot)[0] > largeur:
                self.ecrire(ecran, ligne, (x, y), couleur, gauche=True)
                ligne, y = "", y + 32
            ligne += mot + " "
        self.ecrire(ecran, ligne, (x, y), couleur, gauche=True)
        return y + 32


class MenuNiveaux(Panneau):
    def __init__(self, sauvegarde):
        super().__init__(sauvegarde)
        fond = pygame.image.load("assets/img/optionMenu.png").convert()
        self.fond = pygame.transform.smoothscale(fond, (WIDTH, HEIGHT))
        self.fond.fill((70, 74, 84), special_flags=pygame.BLEND_RGB_MULT)
        self.difficultes = {d: pygame.Rect(120 + i * 300, 190, 280, 62) for i, d in enumerate(DIFFICULTES)}
        self.cases = [pygame.Rect(120 + i % 10 * 116, 290 + i // 10 * 70, 106, 60) for i in range(NB_NIVEAUX)]
        self.jouer = pygame.Rect(1370, 800, 430, 70)
        self.continuer = pygame.Rect(1370, 890, 430, 70)
        self.retour = pygame.Rect(120, 60, 200, 60)
        self.choisi = None

    def ouvert(self, n):
        return TOUT_DEBLOQUER or n <= self.profil["niveau_max"]

    def clic(self, pos):
        """Renvoie "retour", ("jouer", niveau, pierre) ou None."""
        if self.retour.collidepoint(pos):
            return "retour"
        for d, r in self.difficultes.items():
            if r.collidepoint(pos):
                self.sauvegarde["difficulte"] = d
                self.choisi = None
                enregistrer(self.sauvegarde)
        for i, r in enumerate(self.cases):
            if r.collidepoint(pos) and self.ouvert(i + 1):
                self.choisi = i + 1
        p = self.profil
        if self.jouer.collidepoint(pos):
            return "jouer", self.choisi or p["niveau_max"], -1
        if self.continuer.collidepoint(pos) and p["commence"]:
            return "jouer", p["niveau"], p["pierre"]
        return None

    def draw(self, ecran):
        p, souris = self.profil, pygame.mouse.get_pos()
        ecran.blit(self.fond, (0, 0))
        self.ecrire(ecran, "Niveaux", (WIDTH // 2, 95), OR, self.titre)
        self.bouton(ecran, self.retour, "Retour")
        for d, r in self.difficultes.items():
            self.bouton(ecran, r, DIFFICULTES[d]["nom"], choisi=d == self.sauvegarde["difficulte"])
        n = self.choisi or p["niveau_max"]
        for i, r in enumerate(self.cases):
            k, ouvert = i + 1, self.ouvert(i + 1)
            if ouvert and r.collidepoint(souris):
                n = k
            couleur = zone_du_niveau(k)["couleur"]
            force = 0.62 if k in p["termines"] else 0.4 if ouvert else 0.13
            pygame.draw.rect(ecran, [int(v * force) for v in couleur], r, border_radius=5)
            if k == n:
                pygame.draw.rect(ecran, OR, r, 3, border_radius=5)
            elif ouvert:
                pygame.draw.rect(ecran, couleur, r, 1, border_radius=5)
            self.ecrire(ecran, str(k), r.center, CLAIR if ouvert else (84, 86, 92), self.moyenne)
            if est_boss(k):
                pygame.draw.circle(ecran, (200, 50, 44) if ouvert else (80, 34, 34), (r.right - 13, r.y + 13), 6)
            if k in p["termines"]:
                pygame.draw.lines(ecran, (150, 230, 140), False, [(r.x + 8, r.bottom - 14), (r.x + 13, r.bottom - 8), (r.x + 23, r.bottom - 21)], 3)
        zone = zone_du_niveau(n)
        cadre = pygame.Rect(1330, 190, 510, 800)
        fond = pygame.Surface(cadre.size, pygame.SRCALPHA)
        fond.fill((8, 10, 16, 190))
        ecran.blit(fond, cadre)
        pygame.draw.rect(ecran, zone["couleur"], cadre, 2)
        x = cadre.x + 36
        self.ecrire(ecran, f"Niveau {n}", (x, 240), OR, self.moyenne, gauche=True)
        self.ecrire(ecran, zone["nom"], (x, 284), zone["feu"], gauche=True)
        y = 340
        if est_boss(n):
            self.ecrire(ecran, "Boss : Seigneur draugr", (x, y), (230, 110, 96), gauche=True)
            y += 40
        for pouvoir, niveau in POUVOIRS.items():
            if niveau == n:
                self.ecrire(ecran, f"Mur de mots : {NOMS_POUVOIRS[pouvoir][0]}", (x, y), (186, 170, 255), gauche=True)
                y += 40
        coffres = sum(c.startswith(f"{n}-") for c in p["coffres"])
        self.ecrire(ecran, f"Coffres ouverts : {coffres}", (x, y), gauche=True)
        y = self.paragraphe(ecran, "Certains coffres demandent un pouvoir appris plus loin : reviens les chercher.", x, y + 46, 430)
        self.ecrire(ecran, DIFFICULTES[self.sauvegarde["difficulte"]]["nom"], (x, y + 30), OR, gauche=True)
        self.paragraphe(ecran, DIFFICULTES[self.sauvegarde["difficulte"]]["texte"], x, y + 68, 430)
        self.ecrire(ecran, f"{len(p['termines'])} terminés sur {NB_NIVEAUX}", (x, 760), gauche=True)
        self.bouton(ecran, self.jouer, f"Jouer le niveau {n if self.choisi is None or self.choisi == n else self.choisi}")
        self.bouton(ecran, self.continuer, f"Continuer : niveau {p['niveau']}" if p["commence"] else "Aucune sauvegarde", p["commence"])


class MenuPouvoirs(Panneau):
    """Pouvoirs appris et améliorations achetées avec l'XP (touche C)."""
    BRANCHES = [("vie", "Endurance", "+60 vie maximale"), ("force", "Arme à une main", "+10 % de dégâts à l'épée"),
                ("cris", "Voix du dragon", "+15 % de dégâts des cris"), ("recharge", "Souffle court", "-6 % de recharge des cris")]
    RANG_MAX = 10

    def __init__(self, sauvegarde):
        super().__init__(sauvegarde)
        self.boutons = {b[0]: pygame.Rect(1500, 300 + i * 140, 220, 64) for i, b in enumerate(self.BRANCHES)}

    def cout(self, branche):
        return 30 * (self.profil["rangs"][branche] + 1)

    def clic(self, pos):
        p = self.profil
        for b, r in self.boutons.items():
            if r.collidepoint(pos) and p["rangs"][b] < self.RANG_MAX and p["xp"] >= self.cout(b):
                p["xp"] -= self.cout(b)
                p["rangs"][b] += 1
                enregistrer(self.sauvegarde)
                return b
        return None

    def draw(self, ecran):
        p = self.profil
        voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        voile.fill((6, 8, 14, 228))
        ecran.blit(voile, (0, 0))
        self.ecrire(ecran, "Pouvoirs", (WIDTH // 2, 110), OR, self.titre)
        self.ecrire(ecran, "Appris devant les murs de mots", (160, 230), GRIS, gauche=True)
        for i, (cle, (nom, texte)) in enumerate(NOMS_POUVOIRS.items()):
            y, su = 300 + i * 92, cle in p["pouvoirs"]
            pygame.draw.circle(ecran, (170, 150, 255) if su else (48, 50, 60), (180, y), 14)
            self.ecrire(ecran, nom, (220, y - 14), CLAIR if su else (100, 102, 110), self.moyenne, gauche=True)
            self.ecrire(ecran, texte if su else f"À découvrir au niveau {POUVOIRS[cle]}", (220, y + 20), GRIS, gauche=True)
        self.ecrire(ecran, f"Améliorations : {p['xp']} XP", (1000, 230), OR, gauche=True)
        for i, (cle, nom, texte) in enumerate(self.BRANCHES):
            y, rang = 330 + i * 140, p["rangs"][cle]
            self.ecrire(ecran, nom, (1000, y - 22), CLAIR, self.moyenne, gauche=True)
            self.ecrire(ecran, texte, (1000, y + 12), GRIS, gauche=True)
            for k in range(self.RANG_MAX):
                pygame.draw.rect(ecran, OR if k < rang else (50, 52, 60), (1000 + k * 42, y + 36, 34, 9))
            plein = rang >= self.RANG_MAX
            self.bouton(ecran, self.boutons[cle], "Maximum" if plein else f"{self.cout(cle)} XP", not plein and p["xp"] >= self.cout(cle))
        arme = ARMES[p["arme"]]
        self.ecrire(ecran, f"Arme : {arme[1]} ({arme[2]} dégâts)     Fragments de dragon : {p['fragments']}", (WIDTH // 2, 930))
        self.ecrire(ecran, "C : fermer", (WIDTH // 2, 990), GRIS)
