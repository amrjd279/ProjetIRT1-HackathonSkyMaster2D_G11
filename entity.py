import random
import pygame
from niveaux import ARMES

pygame.init()

VIE_MAX = 750
LARGEUR, HAUTEUR = 44, 92       # taille d'un personnage pour les collisions


class Entite:
    def __init__(self, position):
        self._vie = VIE_MAX
        self._degats = 3
        self._vitesse = 3
        self._etat = True
        self._position = position
        self._rect = pygame.Rect(position, (LARGEUR, HAUTEUR))
        self._direction = "right"
        self._vx = 0.0
        self._vertical_speed = 0
        self._au_sol = False
        self._recul = 0
        self._mur = 0
        self._poids = 1              # les gros ennemis reculent moins
        self._phase = 0.0            # avancée de la foulée, pour l'animation
        self._choc = 0               # vitesse d'arrivée au sol, pour la poussière
        self._attacking = False
        self._attacking_start_time = -9999
        self._hit = False
        self._hit_time = -9999
        self._hit_duration = 180

    @property
    def sens(self):
        return 1 if self._direction == "right" else -1

    def bouger(self, dx, monde):
        """Avance, tombe, et s'arrête contre les blocs."""
        dx = int(dx + self._recul)
        self._recul = int(self._recul * 0.82)
        self._rect.x = max(0, self._rect.x + dx)
        self._mur = 0                # -1 ou 1 : côté du mur touché
        for t in monde.proches(self._rect):
            if self._rect.colliderect(t.rect):
                if dx > 0:
                    self._rect.right = t.rect.left
                    self._mur = 1
                else:
                    self._rect.left = t.rect.right
                    self._mur = -1
                self._vx = 0

        etait_au_sol = self._au_sol
        self._vertical_speed = min(self._vertical_speed + 1, 20)
        self._rect.y += self._vertical_speed
        self._au_sol = False
        self._choc = 0
        for t in monde.proches(self._rect):
            if self._rect.colliderect(t.rect):
                if self._vertical_speed > 0:
                    self._rect.bottom = t.rect.top
                    self._au_sol = True
                    if not etait_au_sol:
                        self._choc = self._vertical_speed
                else:
                    self._rect.top = t.rect.bottom
                self._vertical_speed = 0
        if self._au_sol:
            self._phase += abs(dx) * 0.031

    def prendre_degats(self, degats, sens=0):
        """Renvoie True si le coup a porté."""
        now = pygame.time.get_ticks()
        if now - self._hit_time < 400:          # invincible un court instant
            return False
        self._vie -= degats
        self._recul = int(14 * sens / self._poids)
        self._hit = True
        self._hit_time = now
        if self._vie <= 0:
            self._etat = False
            self.kill()
        return True


class Joueur(Entite, pygame.sprite.Sprite):
    """Amand Lucas - 20-05-2025 : le héros. `profil` est la partie sauvegardée."""
    def __init__(self, position, profil, sons):
        Entite.__init__(self, position)
        pygame.sprite.Sprite.__init__(self)
        self.profil = profil
        self.sons = sons
        self._vie = self.vie_max
        self._vitesse = 7.6
        self._cri_choisi = 2
        self._cri_pret = 0
        self._cri_debut = -9999
        self._cri_sens = 1

        self._jump_speed = -19
        self._dernier_sol = -9999
        self._demande_saut = -9999
        self._espace = False
        self._double_pret = False
        self._elan_mur = 0
        self._glisse = False
        self._dashing = False
        self._dash_start_time = 0
        self._dash_duration = 130
        self._dash_cooldown = 0
        self._puissant = False
        self._attacking_duration = 300
        self._attacking_cooldown = 0
        self._touches = set()        # ennemis déjà touchés par le coup en cours

    @property
    def vie_max(self):
        return VIE_MAX + 60 * self.profil["rangs"]["vie"] + 50 * (self.profil["fragments"] // 3)

    @property
    def degats(self):
        force = ARMES[self.profil["arme"]][2] * (1 + 0.1 * self.profil["rangs"]["force"])
        return int(force * (2.2 if self._puissant else 1))

    def sait(self, pouvoir):
        return pouvoir in self.profil["pouvoirs"]

    def attaque(self, puissant=False):
        now = pygame.time.get_ticks()
        if self._attacking or now < self._attacking_cooldown:
            return
        self._attacking = True
        self._puissant = puissant
        self._attacking_duration = 520 if puissant else 300
        self._attacking_start_time = now
        self._touches = set()
        self.sons["epee"].play()

    def avancee_coup(self):
        """0 à 1 pendant un coup, None sinon. Le coup puissant commence par un temps d'élan."""
        if not self._attacking:
            return None
        t = (pygame.time.get_ticks() - self._attacking_start_time) / self._attacking_duration
        return max(0, (t - 0.42) / 0.58) if self._puissant else t

    def zone_coup(self):
        coup = self.avancee_coup()
        if coup is None or coup <= 0:
            return None
        return self._rect.move(58 * self.sens, 0).inflate(60 if self._puissant else 24, 24)

    def update(self, keys, monde):
        now = pygame.time.get_ticks()
        voulu = 0
        if keys[pygame.K_q]:
            voulu = -self._vitesse
        if keys[pygame.K_d]:
            voulu = self._vitesse
        if voulu:
            self._direction = "right" if voulu > 0 else "left"
        # Inertie : il prend de l'élan et freine, moins vite en l'air
        if now >= self._elan_mur:
            self._vx += (voulu - self._vx) * (0.24 if self._au_sol else 0.13)
        if abs(self._vx) < 0.4 and voulu == 0:
            self._vx = 0

        if keys[pygame.K_LSHIFT] and not self._dashing and now >= self._dash_cooldown:
            self._dashing = True
            self._dash_start_time = now
            self.sons["dash"].play()
        dx = round(self._vx)
        if self._dashing:
            dx = 22 * self.sens
            self._vertical_speed = min(0, self._vertical_speed)
            if now - self._dash_start_time >= self._dash_duration:
                self._dashing = False
                self._dash_cooldown = now + 1000

        # Sauts : au sol (ou juste après un bord), contre un mur, puis double saut
        espace = keys[pygame.K_SPACE]
        if espace and not self._espace:
            self._demande_saut = now
        self._espace = espace
        if self._au_sol:
            self._dernier_sol = now
            self._double_pret = self.sait("double")
        if now - self._demande_saut < 110:
            if now - self._dernier_sol < 90:
                self._sauter(self._jump_speed)
            elif self._glisse:
                self._vx = -11 * self._cote_mur
                self._direction = "left" if self._cote_mur > 0 else "right"
                self._elan_mur = now + 170
                self._double_pret = self.sait("double")
                dx = round(self._vx)
                self._sauter(-19)
            elif self._double_pret and now - self._demande_saut < 20:
                self._double_pret = False
                self._sauter(-19)
        elif not espace and self._vertical_speed < -8:
            self._vertical_speed += 2          # touche relâchée : saut plus court
        self.bouger(dx, monde)

        # Escalade : il glisse lentement contre un mur
        self._glisse = False
        if self.sait("escalade") and not self._au_sol and self._mur and voulu * self._mur > 0:
            self._glisse = True
            self._cote_mur = self._mur
            self._vertical_speed = min(self._vertical_speed, 3)

        if self._attacking and now - self._attacking_start_time >= self._attacking_duration:
            self._attacking = False
            self._attacking_cooldown = now + (380 if self._puissant else 110)
        if self._hit and now - self._hit_time >= self._hit_duration:
            self._hit = False

    def _sauter(self, vitesse):
        self._vertical_speed = vitesse
        self._demande_saut = self._dernier_sol = -9999
        self.sons["saut"].play()


class Pnj(pygame.sprite.Sprite):
    """Le mage guérisseur."""
    def __init__(self, position):
        super().__init__()
        self._rect = pygame.Rect(position, (LARGEUR, HAUTEUR))

    def retirer_or(self, player):
        if player.profil["or"] >= 15 and player._vie < player.vie_max:
            player.profil["or"] -= 15
            player._vie = min(player.vie_max, player._vie + 300)
            return True
        return False


# prep : temps pendant lequel il arme son coup (c'est le moment d'esquiver)
TYPES = {
    "draugr": dict(vie=270, degats=80, vitesse=4, portee=80, prep=380, pause=1300, taille=1, boite=(44, 92), xp=5),
    "loup": dict(vie=150, degats=55, vitesse=6.4, portee=190, prep=260, pause=1500, taille=1, boite=(70, 56), xp=4),
    "mage": dict(vie=170, degats=60, vitesse=2.4, portee=560, prep=620, pause=2100, taille=1, boite=(44, 92), xp=6),
    "automate": dict(vie=400, degats=100, vitesse=2.8, portee=90, prep=520, pause=1500, taille=1.12, boite=(50, 102), xp=8),
    "seigneur": dict(vie=1700, degats=130, vitesse=3.6, portee=140, prep=560, pause=1200, taille=1.65, boite=(76, 152), xp=60),
}


class Ennemi(Entite, pygame.sprite.Sprite):
    """Amand Lucas - 20-05-2025 : une créature. Le genre fixe son comportement."""
    COUP = 260

    def __init__(self, x, sol, genre, niveau, regles):
        t = TYPES[genre]
        Entite.__init__(self, (0, 0))
        pygame.sprite.Sprite.__init__(self)
        self.genre, self.type = genre, t
        self._rect = pygame.Rect((0, 0), t["boite"])
        self._rect.midbottom = (x, sol)
        self._direction = random.choice(["left", "right"])
        self.vie_max = self._vie = int(t["vie"] * regles["vie"] * (1 + niveau * 0.022))
        self._degats = int(t["degats"] * regles["degats"] * (1 + niveau * 0.011))
        self._poids = 5 if genre == "seigneur" else 1.6 if genre == "automate" else 1
        self.xp = t["xp"] + niveau // 10
        self.butin = random.randint(5, 14) + niveau // 5 + (150 if genre == "seigneur" else 0)
        self._ralenti_fin = 0
        self._a_frappe = False
        self._cri_suivant = 0

    def avancee_coup(self):
        if not self._attacking:
            return None
        depuis = pygame.time.get_ticks() - self._attacking_start_time
        return 0 if depuis < self.type["prep"] else min(1, (depuis - self.type["prep"]) / self.COUP)

    def update(self, joueur, monde, tirer):
        now, t = pygame.time.get_ticks(), self.type
        ecart_x = joueur._rect.centerx - self._rect.centerx
        ecart_y = abs(joueur._rect.bottom - self._rect.bottom)
        voit_joueur = abs(ecart_x) < (760 if self.genre in ("mage", "seigneur") else 620) and ecart_y < 190
        depuis = now - self._attacking_start_time
        lent = now < self._ralenti_fin

        # Attaque en deux temps : il arme son coup, puis il frappe
        if self._attacking:
            if self._hit and self._poids < 2:
                self._attacking = False
            elif depuis > t["prep"] and not self._a_frappe:
                self._a_frappe = True
                if self.genre == "mage":
                    tirer(self, joueur)
                elif self.genre == "loup":
                    self._vx = 15 * self.sens              # il bondit
                    self._vertical_speed = -9
                elif self.genre == "seigneur" and abs(ecart_x) > t["portee"]:
                    tirer(self, joueur)
                elif ecart_x * self.sens > -20 and abs(ecart_x) < t["portee"] + 15 and ecart_y < 90 * t["taille"]:
                    joueur.prendre_degats(self._degats, self.sens)
            elif depuis > t["prep"] + self.COUP and (self._au_sol or self.genre != "loup"):
                self._attacking = False
            if self.genre == "loup" and self._a_frappe and self._rect.colliderect(joueur._rect):
                joueur.prendre_degats(self._degats, self.sens)
        else:
            if voit_joueur and abs(ecart_x) > 10:
                self._direction = "right" if ecart_x > 0 else "left"
            loin = self.genre == "seigneur" and now > self._cri_suivant and abs(ecart_x) < 700
            if voit_joueur and (abs(ecart_x) < t["portee"] or loin) and ecart_y < (170 if self.genre in ("mage", "seigneur") else 70) \
                    and depuis > t["pause"] * (2 if lent else 1) and not self._hit and self._au_sol:
                self._attacking = True
                self._a_frappe = False
                self._attacking_start_time = now
                if loin:
                    self._cri_suivant = now + 4200

        # Il avance, sauf au bord du vide
        vitesse = t["vitesse"] if voit_joueur else 1.6
        if lent:
            vitesse = min(vitesse, 1)
        pieds = self._rect.right if self.sens > 0 else self._rect.left - 10
        devant = pygame.Rect(pieds, self._rect.bottom, 10, 10)
        vide = self._au_sol and not any(devant.colliderect(b.rect) for b in monde.proches(devant))
        arret = 330 if self.genre == "mage" else min(62, t["portee"] * 0.75) * t["taille"]
        bond = self.genre == "loup" and self._attacking and self._a_frappe
        if not bond:
            if vide or not self._au_sol or self._attacking or (voit_joueur and abs(ecart_x) < arret):
                vitesse = 0
            self._vx += (vitesse * self.sens - self._vx) * 0.2
            if vide:
                self._vx = 0
        avant = self._rect.x
        self.bouger(round(self._vx), monde)
        bloque = self._rect.x == avant and abs(self._vx) < 0.5 or vide
        if not voit_joueur and bloque and self._au_sol and not self._attacking:
            if vide or self._bute(monde):
                self._direction = "left" if self.sens > 0 else "right"

        if self._hit and now - self._hit_time >= self._hit_duration:
            self._hit = False

    def _bute(self, monde):
        """Y a-t-il un mur juste devant ?"""
        zone = self._rect.move(6 * self.sens, -4)
        return zone.left < 0 or any(zone.colliderect(b.rect) for b in monde.proches(zone))
