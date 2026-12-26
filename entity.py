import random
import pygame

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

    def bouger(self, dx, tiles):
        """Avance, tombe, et s'arrête contre les blocs."""
        dx = int(dx + self._recul)
        self._recul = int(self._recul * 0.82)
        self._rect.x = max(0, self._rect.x + dx)
        for t in tiles:
            if self._rect.colliderect(t.rect):
                if dx > 0:
                    self._rect.right = t.rect.left
                else:
                    self._rect.left = t.rect.right
                self._vx = 0

        etait_au_sol = self._au_sol
        self._vertical_speed = min(self._vertical_speed + 1, 20)
        self._rect.y += self._vertical_speed
        self._au_sol = False
        self._choc = 0
        for t in tiles:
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
        self._recul = 14 * sens
        self._hit = True
        self._hit_time = now
        if self._vie <= 0:
            self._etat = False
            self.kill()
        return True


class Joueur(Entite, pygame.sprite.Sprite):
    """Amand Lucas - 20-05-2025 : le héros."""
    def __init__(self, position):
        Entite.__init__(self, position)
        pygame.sprite.Sprite.__init__(self)
        self._vitesse = 7.6
        self._degats = 100
        self._xp = 0
        self._gold = 50
        self._liste_cri_joueur = [0, 1, 2, 3]
        self._cri_choisi = 1
        self._cri_pret = 0
        self._cri_debut = -9999

        self._jump_speed = -19
        self._dernier_sol = -9999
        self._dashing = False
        self._dash_start_time = 0
        self._dash_duration = 130
        self._dash_cooldown = 0
        self._attacking_duration = 300
        self._attacking_cooldown = 0
        self._e_pressed = False

        self._jump_sound = pygame.mixer.Sound("assets/sounds/player_jump.mp3")
        self._dash_sound = pygame.mixer.Sound("assets/sounds/dash.wav")
        self._epee_sound = pygame.mixer.Sound("assets/sounds/Sword_Woosh.mp3")

    @property
    def vie(self):
        return self._vie

    @vie.setter
    def vie(self, value):
        self._vie = value

    @property
    def gold(self):
        return self._gold

    @gold.setter
    def gold(self, value):
        self._gold = value

    @property
    def liste_cri_joueur(self):
        return self._liste_cri_joueur

    def attaque(self):
        self._attacking = True
        self._attacking_start_time = pygame.time.get_ticks()
        self._epee_sound.play()

    def update(self, keys, pnj, tiles):
        now = pygame.time.get_ticks()
        voulu = 0
        if keys[pygame.K_q]:
            voulu = -self._vitesse
            self._direction = "left"
        if keys[pygame.K_d]:
            voulu = self._vitesse
            self._direction = "right"
        # Inertie : il prend de l'élan et freine, moins vite en l'air
        self._vx += (voulu - self._vx) * (0.24 if self._au_sol else 0.13)
        if abs(self._vx) < 0.4 and voulu == 0:
            self._vx = 0

        if keys[pygame.K_LSHIFT] and not self._dashing and now >= self._dash_cooldown:
            self._dashing = True
            self._dash_start_time = now
            self._dash_sound.play()
        dx = round(self._vx)
        if self._dashing:
            dx = 22 * self.sens
            self._vertical_speed = min(0, self._vertical_speed)
            if now - self._dash_start_time >= self._dash_duration:
                self._dashing = False
                self._dash_cooldown = now + 1000

        # Saut : encore possible juste après avoir quitté un bord, plus haut si on garde Espace
        if self._au_sol:
            self._dernier_sol = now
        if keys[pygame.K_SPACE] and now - self._dernier_sol < 90 and self._vertical_speed >= 0:
            self._vertical_speed = self._jump_speed
            self._dernier_sol = -9999
            self._jump_sound.play()
        elif not keys[pygame.K_SPACE] and self._vertical_speed < -8:
            self._vertical_speed += 2
        self.bouger(dx, tiles)

        if keys[pygame.K_e] and self._rect.inflate(80, 0).colliderect(pnj._rect):
            if not self._e_pressed:
                pnj.retirer_or(self)
            self._e_pressed = True
        else:
            self._e_pressed = False

        if pygame.mouse.get_pressed()[0] and not self._attacking and now >= self._attacking_cooldown:
            self.attaque()
        if self._attacking and now - self._attacking_start_time >= self._attacking_duration:
            self._attacking = False
            self._attacking_cooldown = now + 110
        if self._hit and now - self._hit_time >= self._hit_duration:
            self._hit = False


class Pnj(pygame.sprite.Sprite):
    """Le mage guérisseur."""
    def __init__(self, position):
        super().__init__()
        self._position = position
        self._rect = pygame.Rect(position, (LARGEUR, HAUTEUR))

    @property
    def rect(self):
        return self._rect

    def retirer_or(self, player):
        if player.gold >= 15 and player._vie < VIE_MAX:
            player.gold -= 15
            player.vie = min(VIE_MAX, player.vie + 300)
            return True
        return False


class Ennemi(Entite, pygame.sprite.Sprite):
    """Amand Lucas - 20-05-2025 : un draugr."""
    PREPARATION = 380           # temps pendant lequel il lève sa hache : c'est le moment d'esquiver
    COUP = 260

    def __init__(self, position):
        Entite.__init__(self, position)
        pygame.sprite.Sprite.__init__(self)
        self._direction = random.choice(["left", "right"])
        self._vie = 300
        self._degats = 90
        self._drop_xp = random.randint(1, 5)
        self._drop_gold = random.randint(5, 15)
        self._ralenti_fin = 0
        self._a_frappe = False

    def update(self, joueur, tiles):
        now = pygame.time.get_ticks()
        ecart_x = joueur._rect.centerx - self._rect.centerx
        ecart_y = abs(joueur._rect.centery - self._rect.centery)
        voit_joueur = abs(ecart_x) < 620 and ecart_y < 160
        depuis = now - self._attacking_start_time

        # Attaque en deux temps : il arme son coup, puis il frappe
        if self._attacking:
            if self._hit:
                self._attacking = False
            elif depuis > self.PREPARATION and not self._a_frappe:
                self._a_frappe = True
                if ecart_x * self.sens > -20 and abs(ecart_x) < 95 and ecart_y < 80:
                    joueur.prendre_degats(self._degats, self.sens)
            elif depuis > self.PREPARATION + self.COUP:
                self._attacking = False
        else:
            if voit_joueur and abs(ecart_x) > 10:
                self._direction = "right" if ecart_x > 0 else "left"
            if voit_joueur and abs(ecart_x) < 80 and ecart_y < 60 and depuis > 1300 and not self._hit:
                self._attacking = True
                self._a_frappe = False
                self._attacking_start_time = now

        # Il avance, sauf au bord du vide
        vitesse = 4 if voit_joueur else 1.6
        if now < self._ralenti_fin:
            vitesse = 1
        pieds = self._rect.right if self.sens > 0 else self._rect.left - 10
        devant = pygame.Rect(pieds, self._rect.bottom, 10, 10)
        vide = self._au_sol and not any(devant.colliderect(t.rect) for t in tiles)
        if vide or not self._au_sol or self._attacking or (voit_joueur and abs(ecart_x) < 62):
            vitesse = 0
        self._vx += (vitesse * self.sens - self._vx) * 0.2
        if vide:
            self._vx = 0
        avant = self._rect.x
        self.bouger(round(self._vx), tiles)
        bloque = self._rect.x == avant and abs(self._vx) < 0.5 or vide
        if not voit_joueur and bloque and self._au_sol and not self._attacking:
            if vide or self._bute(tiles):
                self._direction = "left" if self.sens > 0 else "right"

        if self._hit and now - self._hit_time >= self._hit_duration:
            self._hit = False

    def _bute(self, tiles):
        """Y a-t-il un mur juste devant ?"""
        zone = self._rect.move(6 * self.sens, -4)
        return zone.left < 0 or any(zone.colliderect(t.rect) for t in tiles)
