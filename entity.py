import pygame
import random
import Menu_crie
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
        self._jump_speed = -16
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

        self._tab_pressed = False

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


    def dash(self):
        """
        Amand Lucas - 20-05-2025
        Fonction pour effectuer un dash dans la direction actuelle du joueur.

        param self: l'instance de la classe Joueur
        param dashing: booléen pour savoir si le joueur est en train de dash
        param dash_start_time: le temps de début du dash
        param dash_duration: la durée du dash
        param dash_cooldown: le temps de recharge du dash
        return: Aucun
        """
        self._dashing = True
        self._dash_sound.play()
        self._dash_start_time = pygame.time.get_ticks()
        for i in range(50):
            if self._direction == "left":
                self._surface = self._dash_left
                self._rect.move_ip(-self._vitesse, 0)
                screen.blit(self._surface, self._rect)
            elif self._direction == "right":
                self._surface = self._dash_right
                self._rect.move_ip(self._vitesse, 0)
                screen.blit(self._surface, self._rect)

    def sauter(self):
        """
        Amand Lucas - 20-05-2025
        Fonction pour gérer le saut du joueur.
        param self: l'instance de la classe Joueur
        return: Aucun
        """
        if self._jumping:
            self._rect.move_ip(0, self._vertical_speed)
            self._vertical_speed += self._gravity
            if self._rect.bottom >= resolution[1]:
                self._rect.bottom = resolution[1]
                self._jumping = False
                self._vertical_speed = 0


    def attaque(self):
        """
        Amand Lucas - 20-05-2025
        Fonction pour gérer l'attaque du joueur.
        param self: l'instance de la classe Joueur
        param ennemi: l'ennemi ciblé
        return: Aucun
        """
        self._attacking = True
        self._attacking_start_time = pygame.time.get_ticks()
        if self._direction == "left":
            self._surface = self._attack_left
        elif self._direction == "right":
            self._surface = self._attack_right

    def prendre_degats(self, degats):
        """
        Amand Lucas - 21-05-2025
        Fonction pour gérer les dégâts subis par le Joueur.
        param self: l'instance de la classe Joueur
        param degats: le montant de dégâts subis
        return: Aucun
        """
        self._vie -= degats
        self._hit = True
        self._hit_time = pygame.time.get_ticks()
        if self._vie <= 0:
            self._etat = False
            self.kill()

        

    def update(self, keys):
        """
        Amand Lucas - 20-05-2025
        Fonction pour mettre à jour l'état du joueur en fonction des touches pressées.
        param self: l'instance de la classe Joueur
        param keys: les touches pressées
        return: Aucun
        """
        global menu_cri_actif
        moving = False
        now = pygame.time.get_ticks()
        self.sauter()

        if keys[pygame.K_LSHIFT] and not self._dashing and now >= self._dash_cooldown:
            self.dash()
            moving = True  

        if keys[pygame.K_TAB]:
            if not self._tab_pressed:
                menu_cri_actif = not menu_cri_actif
                self._tab_pressed = True
        else:
            self._tab_pressed = False

        if keys[pygame.K_e] and player._rect.colliderect(pnj._rect):
            if not hasattr(self, "_e_pressed") or not self._e_pressed:
                pnj.retirer_or()
                self._e_pressed = True
        else:
            self._e_pressed = False

        if keys[pygame.K_q]:
            self._rect.move_ip(-self._vitesse, 0)
            self._direction = "left"
            moving = True

        if keys[pygame.K_d]:
            self._rect.move_ip(self._vitesse, 0)
            self._direction = "right"
            moving = True

        if keys[pygame.K_SPACE] and not self._jumping:
            self._jump_sound.play()
            self._jumping = True
            self._vertical_speed = self._jump_speed
        
        if pygame.mouse.get_pressed()[0] and not self._attacking and now >= self._attacking_cooldown:
            self._attacking = True
            self.attaque()


        if self._attacking:
            if now - self._attacking_start_time >= self._attacking_duration:
                self._attacking = False
                self._attacking_cooldown = now 
            else:
                return

        if self._hit:
            if now - self._hit_time < self._hit_duration:
                if self._direction == "left":
                    self._surface = self._hit_left
                else:
                    self._surface = self._hit_right
                return
            else:
                self._hit = False

        if moving:
            if now - self._last_anim_time > self._anim_delay:
                self._anim_index = (self._anim_index + 1) % 2
                self._last_anim_time = now
        else:
            self._anim_index = 0

        if self._dashing:
            if now - self._dash_start_time >= self._dash_duration:
                self._dashing = False
                self._dash_cooldown = now + 3000 
            else:
                return

        if not self._dashing:
            if self._direction == "left":
                self._surface = self._idle_left[self._anim_index]
            else:
                self._surface = self._idle_right[self._anim_index]


        if self._rect.left < 0:
            self._rect.left = 0
        if self._rect.right > resolution[0]:
            self._rect.right = resolution[0]
        if self._rect.top <= 0:
            self._rect.top = 0
        if self._rect.bottom >= resolution[1]:
            self._rect.bottom = resolution[1]
    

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

    def retirer_or(self):
        if player.gold >= 15 and player._vie < 750:
            player.gold -= 15
            print("Vous avez payé")
            print(player.gold)
            self.restaurer_vie()
            return True
        else:
            return False

    def restaurer_vie(self):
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
        self._drop_gold = random.randint(1, 3)
        
        self._hit = False
        self._hit_time = 0
        self._hit_duration = 150


    def attaque(self, joueur):
        """
        Amand Lucas - 20-05-2025
        Fonction pour gérer l'attaque de l'Ennemi.
        param self: l'instance de la classe Joueur
        param ennemi: l'ennemi ciblé
        return: Aucun
        """
        self._attacking = True
        self._attacking_start_time = pygame.time.get_ticks()
        joueur.prendre_degats(self._degats)

    def prendre_degats(self, degats):
        
        """
        Amand Lucas - 21-05-2025
        Fonction pour gérer les dégâts subis par l'ennemi.
        param self: l'instance de la classe Ennemi
        param degats: le montant de dégâts subis
        return: Aucun
        """
        self._vie -= degats
        self._hit = True
        self._hit_time = pygame.time.get_ticks()
        if self._vie <= 0:
            self._etat = False
            self.kill()

            
    def seDeplacer(self):
        """
        Amand Lucas - 20-05-2025
        Fonction pour gérer le mouvement de l'ennemi.
        param self: l'instance de la classe Ennemi
        return: Aucun
        """
        if self._direction == "left":
            self._rect.move_ip(-self._vitesse, 0)
            if self._rect.left <= 0:
                self._rect.left = 0
                self._direction = "right"
        elif self._direction == "right":
            self._rect.move_ip(self._vitesse, 0)
            if self._rect.right >= resolution[0]:
                self._rect.right = resolution[0]
                self._direction = "left"


    def gestion_collisions(player, ennemis):
        """
        Amand Lucas - 21-05-2025
        Fonction pour gérer les collisions entre le joueur et les ennemis.
        param player: l'instance de la classe Joueur
        param ennemis: le groupe d'ennemis
        return: Aucun
        """
        for e in ennemis:
            screen.blit(e._surface, e._rect)
            if player._rect.colliderect(e._rect):
                if player._attacking:
                    e.prendre_degats(player._degats)
                else:
                    e.attaque(player)


    def update(self):
        """
        Amand Lucas - 20-05-2025
        Fonction pour mettre à jour l'état de l'ennemi.
        param self: l'instance de la classe Ennemi
        return: Aucun
        """
        now = pygame.time.get_ticks()

        if now >= self._next_direction_change:
            self._direction = random.choice(["left", "right"])
            self._next_direction_change = now + random.randint(50, 800)

        self.seDeplacer()

        if now - self._last_anim_time > self._anim_delay:
            self._anim_index = (self._anim_index + 1) % 2
            self._last_anim_time = now
        if self._direction == "left":
            self._surface = self._idle_left[self._anim_index]
        else:
            self._surface = self._idle_right[self._anim_index]

        if self._hit:
            if now - self._hit_time < self._hit_duration:
                if self._direction == "left":
                    self._surface = self._hit_left
                elif self._direction == "right":
                    self._surface = self._hit_right
            else:
                self.hit = False
