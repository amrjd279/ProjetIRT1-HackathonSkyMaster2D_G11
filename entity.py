import pygame
import random
from settings import WIDTH, HEIGHT
pygame.init()
resolution = (WIDTH, HEIGHT)
screen = pygame.display.set_mode(resolution)
#---------------------------------------------------------Classes------------------------------------------------------------

class Entite:
    def __init__(self, position):
        self._vie = 750
        self._degats = 3
        self._vitesse = 3
        self._etat = True
        self._position = position
        self._vertical_speed = 0
        self._au_sol = False
        self._recul = 0

    def bouger(self, dx, tiles):
        """Avance, tombe, et s'arrête contre les blocs."""
        dx += self._recul
        self._recul = int(self._recul * 0.8)
        self._rect.x = max(0, self._rect.x + dx)
        for t in tiles:
            if self._rect.colliderect(t.rect):
                if dx > 0:
                    self._rect.right = t.rect.left
                else:
                    self._rect.left = t.rect.right

        self._vertical_speed = min(self._vertical_speed + 1, 20)
        self._rect.y += self._vertical_speed
        self._au_sol = False
        for t in tiles:
            if self._rect.colliderect(t.rect):
                if self._vertical_speed > 0:
                    self._rect.bottom = t.rect.top
                    self._au_sol = True
                else:
                    self._rect.top = t.rect.bottom
                self._vertical_speed = 0

class Joueur(Entite, pygame.sprite.Sprite):
    def __init__(self,position):
        super().__init__(position)
        pygame.sprite.Sprite.__init__(self)
        self._idle_left = [
            pygame.transform.scale(pygame.image.load("assets/img/player_idle1_left.png").convert_alpha(), (47, 57)),
            pygame.transform.scale(pygame.image.load("assets/img/player_idle2_left.png").convert_alpha(), (47, 57))
        ]
        self._idle_right = [
            pygame.transform.scale(pygame.image.load("assets/img/player_idle1_right.png").convert_alpha(), (47, 57)),
            pygame.transform.scale(pygame.image.load("assets/img/player_idle2_right.png").convert_alpha(), (47, 57))
        ]
        self._dash_left = pygame.transform.scale(pygame.image.load("assets/img/player_dash_left.png").convert_alpha(), (45, 64))
        self._dash_right = pygame.transform.scale(pygame.image.load("assets/img/player_dash_right.png").convert_alpha(), (45, 64))
        self._attack_left = pygame.transform.scale(pygame.image.load("assets/img/player_attack_left.png").convert_alpha(), (45, 64))
        self._attack_right = pygame.transform.scale(pygame.image.load("assets/img/player_attack_right.png").convert_alpha(), (45, 64))
        self._hit_left = pygame.transform.scale(pygame.image.load("assets/img/player_hurt_left.png").convert_alpha(), (45, 64))
        self._hit_right = pygame.transform.scale(pygame.image.load("assets/img/player_hurt_right.png").convert_alpha(), (45, 64))
        self._die = pygame.transform.scale(pygame.image.load("assets/img/player_die.png").convert_alpha(), (45, 64))
        
        self._anim_index = 0
        self._surface = self._idle_right[self._anim_index]
        self._rect = self._surface.get_rect()
        self._last_anim_time = pygame.time.get_ticks()
        self._anim_delay = 150
        self.image = self._surface
        self.rect = self._rect

        self._xp = 0
        self.id_cri_joueur = None
        self._liste_cri_joueur = [0,1,2,3]
        self._gold = 50

        self._direction = "right"
        self._rect.topleft = position

        self._jumping = False
        self._jump_speed = -19
        self._vitesse = 7
        self._degats = 100
        self._cri_choisi = 2
        self._cri_pret = 0
        self._cri_debut = -1000
        self._epee_sound = pygame.mixer.Sound("assets/sounds/Sword_Woosh.mp3")
        self._jump_sound = pygame.mixer.Sound("assets/sounds/player_jump.mp3")
        self._gravity = 1
        self._vertical_speed = 0

        self._dashing = False
        self._dash_start_time = 0
        self._dash_duration = 100
        self._dash_cooldown = 0
        self._dash_sound = pygame.mixer.Sound("assets/sounds/dash.wav")

        self._attacking = False
        self._attacking_start_time = 0
        self._attacking_duration = 250
        self._attacking_cooldown = 0

        self._hit = False
        self._hit_time = 0
        self._hit_duration = 150

        self._e_pressed = False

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
    def id_cri_joueur(self):
        return self._id_cri_joueur
    
    @id_cri_joueur.setter
    def id_cri_joueur(self, value):
        self._id_cri_joueur = value

    @property
    def liste_cri_joueur(self):
        return self._liste_cri_joueur


    def attaque(self):
        """
        Amand Lucas - 20-05-2025
        Fonction pour gérer l'attaque du joueur.
        param self: l'instance de la classe Joueur
        param ennemi: l'ennemi ciblé
        return: Aucun
        """
        self._attacking = True
        self._epee_sound.play()
        self._attacking_start_time = pygame.time.get_ticks()
        if self._direction == "left":
            self._surface = self._attack_left
        elif self._direction == "right":
            self._surface = self._attack_right

    def prendre_degats(self, degats, sens=0):
        now = pygame.time.get_ticks()
        if now - self._hit_time < 400:   # invincible un court instant
            return
        self._vie -= degats
        self._recul = 14 * sens
        self._hit = True
        self._hit_time = now
        if self._vie <= 0:
            self._etat = False
            self.kill()

    def update(self, keys, pnj, tiles):
        now = pygame.time.get_ticks()
        dx = 0
        if keys[pygame.K_q]:
            dx = -self._vitesse
            self._direction = "left"
        if keys[pygame.K_d]:
            dx = self._vitesse
            self._direction = "right"
        moving = dx != 0

        if keys[pygame.K_LSHIFT] and not self._dashing and now >= self._dash_cooldown:
            self._dashing = True
            self._dash_start_time = now
            self._dash_sound.play()
        if self._dashing:
            dx = 20 if self._direction == "right" else -20
            if now - self._dash_start_time >= self._dash_duration:
                self._dashing = False
                self._dash_cooldown = now + 1000

        if keys[pygame.K_SPACE] and self._au_sol:
            self._vertical_speed = self._jump_speed
            self._jump_sound.play()
        self.bouger(dx, tiles)

        if keys[pygame.K_e] and self._rect.colliderect(pnj._rect):
            if not self._e_pressed:
                pnj.retirer_or(self)
            self._e_pressed = True
        else:
            self._e_pressed = False

        if pygame.mouse.get_pressed()[0] and not self._attacking and now >= self._attacking_cooldown:
            self.attaque()
        if self._attacking and now - self._attacking_start_time >= self._attacking_duration:
            self._attacking = False
            self._attacking_cooldown = now + 150
        if self._hit and now - self._hit_time >= self._hit_duration:
            self._hit = False

        if not moving:
            self._anim_index = 0
        elif now - self._last_anim_time > self._anim_delay:
            self._anim_index = (self._anim_index + 1) % 2
            self._last_anim_time = now

        gauche = self._direction == "left"
        if self._hit:
            self._surface = self._hit_left if gauche else self._hit_right
        elif self._attacking:
            self._surface = self._attack_left if gauche else self._attack_right
        elif self._dashing:
            self._surface = self._dash_left if gauche else self._dash_right
        else:
            self._surface = (self._idle_left if gauche else self._idle_right)[self._anim_index]

class Pnj(pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self._position = position
        self._surf = pygame.image.load("assets/img/Pnj.png").convert_alpha()
        self._rect = self._surf.get_rect()
        self._rect.topleft = position 


    @property
    def surf(self):
        return self._surf

    @property
    def rect(self):
        return self._rect

    def retirer_or(self, player):
        if player.gold >= 15 and player._vie < 750:
            player.gold -= 15
            print("Vous avez payé")
            print(player.gold)
            self.restaurer_vie(player)
            return True
        else:
            return False

    def restaurer_vie(self, player):
        player.vie += 300
        if player.vie >750:
            player.vie = 750
        print(player.vie)


class Ennemi(Entite, pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__(position)
        pygame.sprite.Sprite.__init__(self)
        self._idle_left = [
            pygame.transform.scale(pygame.image.load("assets/img/draugr_idle1_left.png").convert_alpha(), (47, 57)),
            pygame.transform.scale(pygame.image.load("assets/img/draugr_idle2_left.png").convert_alpha(), (47, 57))
        ]
        self._idle_right = [
            pygame.transform.scale(pygame.image.load("assets/img/draugr_idle1_right.png").convert_alpha(), (47, 57)),
            pygame.transform.scale(pygame.image.load("assets/img/draugr_idle2_right.png").convert_alpha(), (47, 57))
        ]
        self._hit_left = pygame.transform.scale(pygame.image.load("assets/img/draugr_hurt_left.png").convert_alpha(), (45, 64))
        self._hit_right = pygame.transform.scale(pygame.image.load("assets/img/draugr_hurt_right.png").convert_alpha(), (45, 64))
        self._die = pygame.transform.scale(pygame.image.load("assets/img/draugr_die.png").convert_alpha(), (45, 64))

        self._surface = self._idle_right[0]
        self._rect = self._surface.get_rect()
        self._rect.topleft = position
        self._direction = "left"
        self._next_direction_change = pygame.time.get_ticks() + random.randint(50, 800)
        self._anim_index = 0
        self._last_anim_time = pygame.time.get_ticks()
        self._anim_delay = 200
        self.image = self._surface
        self.rect = self._rect

        self._drop_xp = random.randint(1, 5)
        self._drop_gold = random.randint(5, 15)
        self._vie = 300
        self._degats = 75
        self._attacking = False
        self._attacking_start_time = 0
        self._ralenti_fin = 0
        self._attack_left = pygame.transform.scale(pygame.image.load("assets/img/draugr_attack_left.png").convert_alpha(), (45, 64))
        self._attack_right = pygame.transform.scale(pygame.image.load("assets/img/draugr_attack_right.png").convert_alpha(), (45, 64))
        
        self._hit = False
        self._hit_time = 0
        self._hit_duration = 150


    def prendre_degats(self, degats, sens=0):
        now = pygame.time.get_ticks()
        if now - self._hit_time < 400:   # invincible un court instant
            return
        self._vie -= degats
        self._recul = 14 * sens
        self._hit = True
        self._hit_time = now
        if self._vie <= 0:
            self._etat = False
            self.kill()

    def update(self, joueur, tiles):
        now = pygame.time.get_ticks()
        ecart_x = joueur._rect.centerx - self._rect.centerx
        ecart_y = abs(joueur._rect.centery - self._rect.centery)
        voit_joueur = abs(ecart_x) < 500 and ecart_y < 150
        if voit_joueur and abs(ecart_x) > 10:
            self._direction = "right" if ecart_x > 0 else "left"
        sens = 1 if self._direction == "right" else -1

        # Il frappe s'il est assez près, une fois par seconde
        if voit_joueur and abs(ecart_x) < 55 and ecart_y < 60 and now - self._attacking_start_time > 1000:
            self._attacking = True
            self._attacking_start_time = now
            joueur.prendre_degats(self._degats, sens)
        if now - self._attacking_start_time > 250:
            self._attacking = False

        # Il avance, sauf au bord du vide
        vitesse = 4 if voit_joueur else 2
        if now < self._ralenti_fin:
            vitesse = 1
        pieds = self._rect.right if sens > 0 else self._rect.left - 10
        devant = pygame.Rect(pieds, self._rect.bottom, 10, 10)
        vide = self._au_sol and not any(devant.colliderect(t.rect) for t in tiles)
        if vide or self._attacking or (voit_joueur and abs(ecart_x) < 45):
            vitesse = 0
        avant = self._rect.x
        self.bouger(vitesse * sens, tiles)
        if not voit_joueur and self._rect.x == avant and self._au_sol:
            self._direction = "left" if sens > 0 else "right"

        if now - self._last_anim_time > self._anim_delay:
            self._anim_index = (self._anim_index + 1) % 2
            self._last_anim_time = now
        if self._hit and now - self._hit_time >= self._hit_duration:
            self._hit = False
        gauche = self._direction == "left"
        if self._hit:
            self._surface = self._hit_left if gauche else self._hit_right
        elif self._attacking:
            self._surface = self._attack_left if gauche else self._attack_right
        else:
            self._surface = (self._idle_left if gauche else self._idle_right)[self._anim_index]

