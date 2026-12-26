"""Une partie : niveau en cours, objets, combats, affichage de la scène et sauvegarde."""
import math
import random
import pygame
import entity
import map
import personnages
from effets import Effets, ADD, VUE_L, VUE_H, halo, ajouter_lueur
from niveaux import (ARMES, CRIS, HAUTEUR, NB_NIVEAUX, NOMS_POUVOIRS, Niveau, est_boss)
from sauvegarde import enregistrer
from settings import WIDTH, HEIGHT, tile_size

T = tile_size
COULEURS_CRIS = [(120, 190, 255), (255, 140, 50), (160, 130, 255), (200, 200, 190)]
STYLES = {"draugr": personnages.DRAUGR, "automate": personnages.AUTOMATE, "seigneur": personnages.SEIGNEUR}
DIALOGUES = {
    "Montagnes gelées": ["Te voilà debout, Enfant de Dragon. Le froid garde les portes de ce pays.",
                         "Les murs de mots parlent à ton sang. Approche-toi et écoute.",
                         "Reviens sur tes pas quand tu seras plus fort : la montagne cache des coffres."],
    "Cryptes nordiques": ["Ne réveille pas ceux qui dorment. Trop tard, ils t'ont entendu.",
                          "Un mur fissuré ne résiste pas à Fus-ro-dah."],
    "Forêt maudite": ["Les loups d'ici ne chassent pas pour manger.", "Les mages renégats ont empoisonné ces arbres. Frappe-les vite."],
    "Ruines dwemers": ["Les Dwemers ont disparu, pas leurs machines.", "Un automate est lourd : il recule à peine. Esquive, puis frappe fort."],
    "Temple du dragon": ["Tu sens la chaleur ? Il sait que tu viens.", "Aucun Thu'um n'est plus vieux que celui de ce temple."],
}


class Partie:
    def __init__(self, ecran, menu_cri, sauvegarde):
        self.ecran, self.menu_cri, self.sauvegarde = ecran, menu_cri, sauvegarde
        self.vue = pygame.Surface((VUE_L, VUE_H)).convert()
        self.police = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 22)
        self.grande = pygame.font.Font("assets/fonts/Grand9KPixel.ttf", 44)
        self.titre = pygame.font.Font("assets/fonts/police.otf", 130)
        son = pygame.mixer.Sound
        self.sons = {"epee": son("assets/sounds/Sword_Woosh.mp3"), "saut": son("assets/sounds/player_jump.mp3"),
                     "dash": son("assets/sounds/dash.wav"), "mort": son("assets/sounds/player_die.mp3"),
                     "bonus": son("assets/sounds/start_button.mp3")}
        self.sons_cris = [son(f"assets/sounds/tu-hum_{nom}.mp3") for nom in ("icebreath", "firebreath", "fusrodah", "slowtime")]
        self.lisser = True
        self.horloge = None
        self.niveau = None

    # ==================================================================== niveau et sauvegarde
    @property
    def profil(self):
        return self.sauvegarde[self.sauvegarde["difficulte"]]

    def charger(self, numero, pierre=-1):
        """Prépare un niveau ; pierre = checkpoint de départ (-1 : début du niveau)."""
        self.ecran.fill((6, 8, 12))
        texte = self.grande.render(f"Niveau {numero}", True, (210, 200, 170))
        self.ecran.blit(texte, texte.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        pygame.display.flip()
        n = self.niveau = Niveau(numero, self.sauvegarde["difficulte"])
        p = self.profil
        self.monde = map.World(n.grille, self.vue, (VUE_L, VUE_H), n.zone, numero, n.depart[1] * T)
        self.effets = Effets(n.zone)
        self.pierre = pierre if pierre < len(n.pierres) else -1
        self.pierres_actives = set(range(self.pierre + 1))
        for i, (c, l, genre) in enumerate(n.barrieres):
            if f"{numero}-{i}" not in p["barrieres"]:
                b = map.Bloc((c * T, l * T), T)
                b.rect.height, b.genre, b.cle = 2 * T, genre, f"{numero}-{i}"
                self.monde.barrieres.append(b)
        self.potions = [(c * T + 50, l * T) for c, l in n.potions]
        self.pnj = entity.Pnj((n.mage[0] * T + 28, n.mage[1] * T - 92))
        self.replique = 0
        self.vus = set()
        self.compte = 0
        self.debut = self.debut_jeu = pygame.time.get_ticks()
        self.message = (n.zone["nom"], f"Niveau {numero}", pygame.time.get_ticks())
        self.dialogue = None
        self.ennemis = pygame.sprite.Group()
        p["niveau"], p["pierre"], p["commence"] = numero, self.pierre, True
        self._reapparaitre(True)
        enregistrer(self.sauvegarde)

    def _reapparaitre(self, tous):
        n = self.niveau
        if tous or n.regles["retour"]:
            self.ennemis.empty()
            for c, l, genre in n.ennemis:
                self.ennemis.add(entity.Ennemi(c * T + 50, l * T, genre, n.numero, n.regles))
        c, l = n.pierres[self.pierre] if self.pierre >= 0 else n.depart
        choix = getattr(self, "player", None)
        self.player = entity.Joueur((0, 0), self.profil, self.sons)
        self.player._rect.midbottom = (c * T + 50, l * T)
        if choix:
            self.player._cri_choisi = choix._cri_choisi
        self.appui_sur = self.player._rect.topleft
        self.projectiles, self.cadavres = [], []
        self.fin = None
        self.image = 0
        x = self.player._rect.centerx - VUE_L // 2
        y = self.player._rect.centery - VUE_H * 0.64
        r = self.monde.rect
        self.monde.camera_position = [max(0, min(x, r.width - VUE_L)), max(0, min(y, r.height - VUE_H))]
        self.derniere_camera = int(self.monde.camera_position[0])

    def recommencer(self):
        """Mort : retour au dernier point de sauvegarde."""
        self._reapparaitre(False)

    def annoncer(self, titre, texte):
        self.message = (titre, texte, pygame.time.get_ticks())

    def activer_pierre(self, i):
        self.pierre = i
        self.pierres_actives.add(i)
        self.player._vie = self.player.vie_max
        self.profil["niveau"], self.profil["pierre"] = self.niveau.numero, i
        ok = enregistrer(self.sauvegarde)
        self.sons["bonus"].play()
        self.annoncer("Pierre de dragon", "Partie sauvegardée, vie restaurée" if ok else "Sauvegarde impossible dans ce dossier")
        c, l = self.niveau.pierres[i]
        for _ in range(30):
            self.effets.particule("glace", c * T + 50 + random.uniform(-30, 30), l * T - random.uniform(0, 130), 0, random.uniform(-4, -1), 60, random.uniform(5, 12))

    # ==================================================================== actions du joueur
    def touche(self, touche):
        """Une touche vient d'être enfoncée."""
        if self.fin:
            return
        p = self.player
        if touche == pygame.K_e:
            self.interagir()
        elif touche == pygame.K_a:
            p.attaque(puissant=True)
        elif touche == pygame.K_f and self.profil["potions"] > 0 and p._vie < p.vie_max:
            self.profil["potions"] -= 1
            p._vie = min(p.vie_max, p._vie + int(p.vie_max * 0.45))
            self.sons["bonus"].play()

    def cible_e(self):
        """Ce avec quoi la touche E peut agir : (genre, indice, texte, x, y)."""
        n, r = self.niveau, self.player._rect.inflate(70, 20)
        for i, (c, l, secret) in enumerate(n.coffres):
            if f"{n.numero}-{i}" not in self.profil["coffres"] and r.colliderect((c * T + 15, l * T - 60, 70, 60)):
                return "coffre", i, "[E] Ouvrir le coffre", c * T + 50, l * T - 80
        if r.colliderect(self.pnj._rect):
            blesse = self.player._vie < self.player.vie_max and self.profil["or"] >= 15
            return "mage", 0, "[E] Se soigner : 15 or" if blesse else "[E] Parler", self.pnj._rect.centerx, self.pnj._rect.top - 36
        for i, (c, l) in enumerate(n.pierres):
            if i in self.pierres_actives and r.colliderect((c * T + 20, l * T - 130, 60, 130)):
                return "pierre", i, "[E] Se reposer    [M] Voyager", c * T + 50, l * T - 160
        if n.numero > 1 and r.colliderect((n.depart[0] * T - 60, n.depart[1] * T - 130, 110, 130)):
            return "retour", 0, f"[E] Revenir au niveau {n.numero - 1}", n.depart[0] * T + 40, n.depart[1] * T - 160
        return None

    def interagir(self):
        cible = self.cible_e()
        if not cible:
            return
        genre, i = cible[:2]
        if genre == "coffre":
            self.ouvrir_coffre(i)
        elif genre == "pierre":
            self.activer_pierre(i)
        elif genre == "retour":
            self.charger(self.niveau.numero - 1)
        elif self.pnj.retirer_or(self.player):
            self.sons["bonus"].play()
            self.dialogue = ("Que la chaleur te revienne.", pygame.time.get_ticks())
        else:
            phrases = DIALOGUES[self.niveau.zone["nom"]]
            self.dialogue = (phrases[self.replique % len(phrases)], pygame.time.get_ticks())
            self.replique += 1

    def ouvrir_coffre(self, i):
        n, p = self.niveau, self.profil
        c, l, secret = n.coffres[i]
        p["coffres"].append(f"{n.numero}-{i}")
        arme = next((k for k, a in enumerate(ARMES) if a[0] == n.numero), None)
        if secret and i == 0 and arme and arme > p["arme"]:
            p["arme"] = arme
            self.annoncer(ARMES[arme][1], f"Arme légendaire : {ARMES[arme][2]} dégâts")
        elif secret:
            p["fragments"] += 1
            if p["fragments"] % 3 == 0:
                self.player._vie = self.player.vie_max
                self.annoncer("Fragment de dragon", "Trois fragments réunis : vie maximale +50")
            else:
                self.annoncer("Fragment de dragon", f"{p['fragments'] % 3} sur 3 pour augmenter ta vie")
        else:
            p["potions"] += 1
            p["or"] += 25
            self.annoncer("Coffre", "Une potion et 25 pièces d'or")
        self.sons["bonus"].play()
        for _ in range(26):
            self.effets.particule("or", c * T + 50 + random.uniform(-24, 24), l * T - 40, random.uniform(-2, 2), random.uniform(-5, -1), 60, random.uniform(3, 8))
        enregistrer(self.sauvegarde)

    def lancer_cri(self):
        p, now = self.player, pygame.time.get_ticks()
        numero = p._cri_choisi
        if self.fin or now < p._cri_pret or not p.sait(CRIS[numero]):
            return
        cri = self.menu_cri.cris[numero]
        rangs = self.profil["rangs"]
        p._cri_debut = now
        p._cri_pret = now + cri.recharge * 1000 * (1 - 0.06 * rangs["recharge"])
        p._cri_sens = sens = p.sens
        self.sons_cris[numero].play()
        degats = int(cri.degats * 5 * (1 + 0.15 * rangs["cris"]) * (1 + self.niveau.numero * 0.012))
        for e in list(self.ennemis):
            distance = (e._rect.centerx - p._rect.centerx) * sens
            if 0 < distance < 640 and abs(e._rect.bottom - p._rect.bottom) < 170:
                self.toucher(e, degats, sens)
                if numero == 2:                       # Fus-ro-dah : projette au loin
                    e._recul = int(46 * sens / e._poids)
                    e._vertical_speed = int(-13 / e._poids)
                if numero in (0, 3):                  # glace et temps : ralentit 4 secondes
                    e._ralenti_fin = now + 4000
        if numero == 2:
            self.projectiles = [t for t in self.projectiles if (t[0] - p._rect.centerx) * sens < 0]
        zone = pygame.Rect(0, 0, 420, 90)
        zone.midleft = p._rect.center
        if sens < 0:
            zone.midright = p._rect.center
        for b in self.monde.barrieres[:]:
            if zone.colliderect(b.rect) and {"rocher": 2, "glace": 1}[b.genre] == numero:
                self.monde.barrieres.remove(b)
                self.profil["barrieres"].append(b.cle)
                self.effets.secousse = 16
                for _ in range(40):
                    self.effets.particule("neige" if b.genre == "rocher" else "glace", b.rect.centerx, b.rect.y + random.uniform(0, 200),
                                          sens * random.uniform(0, 9), random.uniform(-5, 2), random.randint(25, 55), random.uniform(6, 14))

    def toucher(self, e, degats, sens):
        if not e.prendre_degats(degats, sens):
            return
        self.effets.impact(e._rect.centerx, e._rect.centery - 12, sens)
        if e._vie <= 0:
            self.profil["or"] += e.butin
            self.profil["xp"] += e.xp
            self.compte += 1
            self.cadavres.append((e._rect.centerx, e._rect.bottom, e.sens < 0, pygame.time.get_ticks(), e.genre))
            if e.genre == "seigneur":
                self.effets.secousse = 26
                self.annoncer("Seigneur draugr vaincu", "Le passage est ouvert")

    def tirer(self, e, joueur):
        """Projectile d'un mage ou d'un boss."""
        x, y = e._rect.centerx + e.sens * 30, e._rect.top + 24 * e.type["taille"]
        dx, dy = joueur._rect.centerx - x, joueur._rect.centery - y
        d = math.hypot(dx, dy) or 1
        vitesse = 11 if e.genre == "seigneur" else 8.5
        genre = "feu" if e.genre == "seigneur" else {"spores": "poison", "neige": "glace", "poussiere": "glace"}.get(self.niveau.zone["meteo"], "feu")
        self.projectiles.append([x, y, dx / d * vitesse, dy / d * vitesse, 150, e._degats, genre])

    # ==================================================================== mise à jour
    def boss(self):
        return next((e for e in self.ennemis if e.genre == "seigneur"), None)

    def update(self, keys, souris, bloque=False):
        now, p, n = pygame.time.get_ticks(), self.player, self.niveau
        self.image += 1
        ralenti = self.cadavres and now - self.cadavres[-1][3] < 260
        if not self.fin and not bloque and not (ralenti and self.image % 3):
            if souris[0]:
                p.attaque()
            p.update(keys, self.monde)
            for e in list(self.ennemis):
                if abs(e._rect.centerx - p._rect.centerx) < 1700:
                    e.update(p, self.monde, self.tirer)
                    if e._rect.top > self.monde.rect.height:
                        e.kill()
            self._projectiles()
            self._ramasser(now)
            if p._rect.top > self.monde.rect.height:
                if n.regles["chute"]:
                    p._vie = 0
                else:                                  # facile : on remonte en perdant de la vie
                    p._vie -= 150
                    p._rect.topleft = self.appui_sur
                    p._vx = p._vertical_speed = 0
                    p._hit, p._hit_time = True, now
            elif p._au_sol and abs(p._vx) < 9 and self._sol_large(p._rect):
                self.appui_sur = p._rect.topleft
            zone = p.zone_coup()
            if zone:
                for e in list(self.ennemis):
                    if e not in p._touches and zone.colliderect(e._rect):
                        p._touches.add(e)
                        self.toucher(e, p.degats, p.sens)
                        if p._puissant:
                            e._recul = int(26 * p.sens / e._poids)
                            self.effets.secousse = 15
            if p._vie <= 0:
                self.fin = "mort"
                self.sons["mort"].play()
                if self.sauvegarde["difficulte"] == "difficile":
                    self.profil["or"] //= 2
                enregistrer(self.sauvegarde)
        self._animer(now)
        self.monde.move_camera(p._rect, 160 * p.sens)
        self.vus.update(range(max(0, p._rect.centerx // T - 7), p._rect.centerx // T + 8))

    def _sol_large(self, r):
        """Vrai si le sol continue des deux côtés : endroit sûr pour réapparaître."""
        return all((c, r.bottom // T) in self.monde.tiles for c in ((r.left - 20) // T, (r.right + 20) // T))

    def _projectiles(self):
        for t in self.projectiles[:]:
            t[0] += t[2]
            t[1] += t[3]
            t[4] -= 1
            boite = pygame.Rect(t[0] - 9, t[1] - 9, 18, 18)
            self.effets.particule(t[6], t[0], t[1], -t[2] * 0.15, -t[3] * 0.15, 16, 13)
            if boite.colliderect(self.player._rect):
                if not self.player._dashing:                      # le dash traverse les sorts
                    self.player.prendre_degats(t[5], 1 if t[2] > 0 else -1)
                    t[4] = 0
            if t[4] <= 0 or any(boite.colliderect(b.rect) for b in self.monde.proches(boite)):
                self.projectiles.remove(t)
                for _ in range(8):
                    self.effets.particule(t[6], t[0], t[1], random.uniform(-4, 4), random.uniform(-4, 4), 20, 10)

    def _ramasser(self, now):
        p, n = self.player, self.niveau
        for x, y in self.potions[:]:
            if p._rect.colliderect((x - 16, y - 40, 32, 40)):
                self.potions.remove((x, y))
                self.profil["potions"] += 1
                self.sons["bonus"].play()
                self.annoncer("Potion de soin", "Touche F pour la boire")
        for i, (c, l) in enumerate(n.pierres):
            if i not in self.pierres_actives and p._rect.colliderect((c * T + 10, l * T - 130, 80, 130)):
                self.activer_pierre(i)
        if n.mur and n.mur[2] not in self.profil["pouvoirs"] and p._rect.colliderect((n.mur[0] * T - 30, n.mur[1] * T - 160, 160, 160)):
            self.apprendre(n.mur[2])
        c, l = n.sortie
        if p._rect.colliderect((c * T, l * T - 200, T, 200)):
            if self.boss():
                if now - self.message[2] > 2500:
                    self.annoncer("Passage scellé", "Vaincs le Seigneur draugr")
                return
            if n.mur and n.mur[2] not in self.profil["pouvoirs"]:
                self.apprendre(n.mur[2])
            self.fin = "victoire"
            self.duree = (now - self.debut) // 1000
            pr = self.profil
            if n.numero not in pr["termines"]:
                pr["termines"].append(n.numero)
            pr["niveau_max"] = max(pr["niveau_max"], min(NB_NIVEAUX, n.numero + 1))
            pr["niveau"], pr["pierre"] = min(NB_NIVEAUX, n.numero + 1), -1
            self.sons["bonus"].play()
            enregistrer(self.sauvegarde)

    def apprendre(self, pouvoir):
        self.profil["pouvoirs"].append(pouvoir)
        if pouvoir in CRIS:
            self.player._cri_choisi = CRIS.index(pouvoir)
        nom, texte = NOMS_POUVOIRS[pouvoir]
        self.annoncer(nom, texte + (" (clic droit)" if pouvoir in CRIS else ""))
        self.sons_cris[2].play()
        self.effets.secousse = 14
        c, l, _ = self.niveau.mur
        for _ in range(50):
            self.effets.particule("force", c * T + random.uniform(-60, 160), l * T - random.uniform(0, 170), random.uniform(-2, 2), random.uniform(-3, 0), 70, random.uniform(6, 14))
        enregistrer(self.sauvegarde)

    def _animer(self, now):
        fx, p = self.effets, self.player
        for perso in [p, *self.ennemis]:
            x, y = perso._rect.midbottom
            if abs(x - p._rect.centerx) > 1100:
                continue
            if perso._choc > 7:
                fx.poussiere(x, y, perso._choc)
            elif perso._au_sol and abs(perso._vx) > 3 and random.random() < 0.3:
                fx.poussiere(x - perso.sens * 14, y, 1)
        if p._glisse and random.random() < 0.5:
            fx.poussiere(p._rect.centerx + p._cote_mur * 22, p._rect.bottom - 10, 1)
        age = now - p._cri_debut
        if age < 650:
            fx.cri(p._cri_choisi, p._rect.centerx + p._cri_sens * 14, p._rect.top + 14, p._cri_sens, age)
        if self.niveau.zone["meteo"] == "neige" and random.random() < 0.02:       # souffle dans l'air froid
            for _ in range(5):
                fx.particule("neige", p._rect.centerx + p.sens * 16, p._rect.top + 14, p.sens * random.uniform(0.5, 1.6), random.uniform(-0.4, 0), 40, 5)
        flamme = {(110, 170, 255): "glace", (150, 255, 120): "poison"}.get(self.niveau.zone["feu"], "feu")
        for c, l in self.niveau.braseros:
            x, y = c * T + 50, l * T
            if abs(x - p._rect.centerx) < 1000:
                fx.particule(flamme, x + random.uniform(-9, 9), y - 46, random.uniform(-0.4, 0.4), random.uniform(-2.4, -1.2), random.randint(16, 34), random.uniform(9, 17))
        c, l = self.niveau.sortie
        if abs(c * T - p._rect.centerx) < 1300 and not self.boss():
            fx.particule("or", c * T + 50 + random.uniform(-60, 60), l * T - random.uniform(0, 80), 0, random.uniform(-3, -1), 70, random.uniform(3, 8))
        for mort in self.cadavres[:]:
            if now - mort[3] > 1000 and random.random() < 0.6:
                fx.cendres(mort[0] + (45 if mort[2] else -45), mort[1])
            if now - mort[3] > 1500:
                self.cadavres.remove(mort)
        fx.update()

    # ==================================================================== dessin de la scène
    def dessiner(self):
        now, vue, fx, n, p = pygame.time.get_ticks(), self.vue, self.effets, self.niveau, self.player
        temps = now / 1000
        monde, feu = self.monde, n.zone["feu"]
        sx, sy = fx.decalage()
        cx = int(max(0, min(monde.rect.width - VUE_L, monde.camera_position[0] + sx)))
        cy = int(max(0, min(monde.rect.height - VUE_H, monde.camera_position[1] + sy)))
        lueurs = []                                  # dessinées après l'ombre pour qu'elles brillent

        def visible(x):
            return -160 < x - cx < VUE_L + 160

        monde.dessiner_fond(cx, cy, fx)
        if n.mur and visible(n.mur[0] * T):
            self._mur_de_mots(n.mur, cx, cy, temps, lueurs)
        if n.numero > 1 and visible(0):
            self._porte(n.depart[0] * T, n.depart[1] * T, cx, cy)
        monde.draw(cx, cy)
        for b in monde.barrieres:
            if visible(b.rect.x):
                self._barriere(b, cx, cy)
        for c, l in n.braseros:
            x, y = c * T + 50, l * T
            if visible(x):
                pygame.draw.polygon(vue, (34, 32, 34), [(x - cx - 4, y - cy - 32), (x - cx + 4, y - cy - 32), (x - cx + 9, y - cy), (x - cx - 9, y - cy)])
                pygame.draw.polygon(vue, (52, 48, 48), [(x - cx - 20, y - cy - 46), (x - cx + 20, y - cy - 46), (x - cx + 11, y - cy - 30), (x - cx - 11, y - cy - 30)])
                pygame.draw.line(vue, (92, 82, 74), (x - cx - 21, y - cy - 46), (x - cx + 21, y - cy - 46), 4)
            vacille = 0.86 + 0.14 * math.sin(now * 0.013 + x) * math.sin(now * 0.007 + x)
            fx.eclairer(x, y - 60, 430 * vacille, feu)
            lueurs.append((x, y - 54, 150 * vacille, tuple(v // 3 for v in feu)))
        for i, (c, l) in enumerate(n.pierres):
            if visible(c * T):
                self._pierre(c * T + 50, l * T, i in self.pierres_actives, cx, cy, temps, lueurs)
        for i, (c, l, secret) in enumerate(n.coffres):
            if visible(c * T):
                self._coffre(c * T + 50, l * T, secret, f"{n.numero}-{i}" in self.profil["coffres"], cx, cy, lueurs)
        for x, y in self.potions:
            if visible(x):
                y2 = y - cy - 14 + math.sin(temps * 3 + x) * 3
                pygame.draw.circle(vue, (150, 24, 30), (x - cx, y2), 10)
                pygame.draw.circle(vue, (240, 110, 100), (x - cx - 3, y2 - 3), 3)
                pygame.draw.rect(vue, (170, 160, 140), (x - cx - 4, y2 - 19, 8, 10))
                lueurs.append((x, y - 14, 34, (110, 24, 20)))

        x, y = self.pnj._rect.midbottom
        if visible(x):
            personnages.ombre(vue, x - cx, y - cy, 64)
            personnages.mage(temps)
            gauche = p._rect.centerx < x
            vue.blit(personnages.sortir(gauche), (x - cx - personnages.L // 2, y - cy - personnages.SOL))
            baton = x + (-24 if gauche else 24)
            fx.eclairer(baton, y - 108, 260, (255, 214, 140))
            lueurs.append((baton, y - 108, 46, (190, 150, 80)))

        for x, y, gauche, debut, genre in self.cadavres:
            if genre in STYLES:
                personnages.dessiner_guerrier(vue, STYLES[genre], x - cx, y - cy, gauche, "touche", 0, mort=(now - debut) / 1500, taille=entity.TYPES[genre]["taille"])
        for e in self.ennemis:
            if visible(e._rect.centerx):
                self._ennemi(e, cx, cy, now, lueurs)

        x, y = p._rect.midbottom
        if p._vie > 0:
            etat = "dash" if p._dashing else "touche" if p._hit else "air" if not p._au_sol else "course" if abs(p._vx) > 0.8 else "repos"
            if p._au_sol:
                personnages.ombre(vue, x - cx, y - cy)
            style = dict(personnages.HEROS, lame=ARMES[self.profil["arme"]][3])
            personnages.dessiner_guerrier(vue, style, x - cx, y - cy, p.sens < 0, etat, temps, p._phase, p._vx, p._vertical_speed, p.avancee_coup(),
                                          (60, 6, 4) if now - p._hit_time < 90 else (40, 34, 14) if p._puissant and p.avancee_coup() == 0 else None)
            if etat == "dash":
                fx.poussiere(x - p.sens * 20, y - 40, 3)
        fx.eclairer(x, y - 60, 300, (120, 118, 125))
        for t in self.projectiles:
            fx.eclairer(t[0], t[1], 200, fx.COULEURS[t[6]][1])
            lueurs.append((t[0], t[1], 26, fx.COULEURS[t[6]][0]))

        fx.dessiner_particules(vue, cx, cy)
        fx.dessiner_brume(vue, fx.brume_pres, monde.base - 150 - cy, 30, cx, 1.0)
        sortie_x, sortie_y = n.sortie[0] * T + 50, n.sortie[1] * T
        ouvert = not self.boss()
        if sortie_x - cx < VUE_L + 500:
            fx.eclairer(sortie_x, sortie_y - 50, 620, (255, 196, 96) if ouvert else (90, 20, 16))
        fx.appliquer_lumiere(vue, cx, cy)

        if sortie_x - cx < VUE_L + 300:              # colonne de lumière de la sortie
            battement = round(0.85 + 0.15 * math.sin(temps * 2), 1)
            bandes = ((210, (58, 36, 10)), (80, (110, 74, 26)), (18, (200, 160, 90))) if ouvert else ((90, (60, 8, 6)), (14, (120, 20, 14)))
            for largeur, teinte in bandes:
                colonne = pygame.transform.scale(halo(120, tuple(int(c * battement) for c in teinte)), (largeur, VUE_H * 2))
                vue.blit(colonne, (sortie_x - cx - largeur // 2, sortie_y - cy - VUE_H), (0, 0, largeur, VUE_H), special_flags=ADD)
        for x, y, rayon, couleur in lueurs:
            if visible(x):
                ajouter_lueur(vue, x - cx, y - cy, rayon, couleur)
        fx.dessiner_feux(vue, cx, cy)
        monde.dessiner_avant(cx, cy)
        fx.dessiner_meteo(vue, cx - self.derniere_camera)
        self.derniere_camera = cx
        cible = None if self.fin else self.cible_e()
        if cible:
            aide = self.police.render(cible[2], True, (240, 226, 190))
            vue.blit(aide, aide.get_rect(center=(cible[3] - cx, cible[4] - cy)))
        # Si l'ordinateur ne suit pas, on passe à un agrandissement plus rapide
        if self.lisser and self.horloge and now - self.debut_jeu > 4000 and 0 < self.horloge.get_fps() < 48:
            self.lisser = False
        (pygame.transform.smoothscale if self.lisser else pygame.transform.scale)(vue, (WIDTH, HEIGHT), self.ecran)

    def _ennemi(self, e, cx, cy, now, lueurs):
        vue, (x, y) = self.vue, e._rect.midbottom
        temps = now / 1000 + e._poids
        teinte = (90, 78, 70) if now - e._hit_time < 70 else (0, 34, 70) if now < e._ralenti_fin else None
        coup, gauche = e.avancee_coup(), e.sens < 0
        if e._au_sol:
            personnages.ombre(vue, x - cx, y - cy, int(70 * e.type["taille"]))
        if e.genre in STYLES:
            etat = "touche" if e._hit and e._poids < 2 else "air" if not e._au_sol else "course" if abs(e._vx) > 0.6 else "repos"
            oeil = personnages.dessiner_guerrier(vue, STYLES[e.genre], x - cx, y - cy, gauche, etat, temps, e._phase / e.type["taille"], e._vx,
                                                 e._vertical_speed, coup, teinte, taille=e.type["taille"])
            couleur = STYLES[e.genre]["yeux"]
        else:
            if e.genre == "loup":
                foret = self.niveau.zone["meteo"] == "spores"
                couleur = (170, 255, 110) if foret else (150, 210, 255)
                ox, oy = personnages.loup(temps, e._phase, e._vx, coup is not None, (58, 62, 54) if foret else (128, 136, 148), couleur)
            else:
                couleur = {"spores": (130, 240, 90), "braises": (255, 120, 50), "vapeur": (255, 180, 80)}.get(self.niveau.zone["meteo"], (120, 190, 255))
                charge = min(1, (now - e._attacking_start_time) / e.type["prep"]) if e._attacking and not e._a_frappe else 0
                personnages.mage(temps, (44, 38, 58), couleur, charge)
                ox, oy = 24, -108
                self.effets.eclairer(x + ox * e.sens, y + oy, 150 + 160 * charge, couleur)
            vue.blit(personnages.sortir(gauche, teinte), (x - cx - personnages.L // 2, y - cy - personnages.SOL))
            oeil = (x - cx + ox * e.sens, y - cy + oy)
        if oeil:
            lueurs.append((oeil[0] + cx, oeil[1] + cy, 44 if e.genre == "mage" else 15 * e.type["taille"], tuple(int(c * 0.75) for c in couleur)))
        if e._vie < e.vie_max and e.genre != "seigneur":
            haut = y - cy - e._rect.height - 36
            pygame.draw.rect(vue, (12, 10, 12), (x - cx - 32, haut, 64, 7))
            pygame.draw.rect(vue, (190, 40, 36), (x - cx - 31, haut + 1, int(62 * max(0, e._vie) / e.vie_max), 5))

    def _pierre(self, x, y, active, cx, cy, temps, lueurs):
        """Pierre de dragon : le point de sauvegarde."""
        px, py = x - cx, y - cy
        forme = [(-24, 0), (-20, -84), (-10, -122), (6, -132), (18, -104), (24, 0)]
        pygame.draw.polygon(self.vue, (40, 44, 52), [(px + a - 2, py + b) for a, b in forme])
        pygame.draw.polygon(self.vue, (92, 98, 108), [(px + a * 0.86, py + b * 0.97) for a, b in forme])
        pygame.draw.polygon(self.vue, (122, 128, 138), [(px + a * 0.86, py + b * 0.97) for a, b in (forme[1], forme[2], (-4, -112), (-8, -4), (-22, -2))])
        pygame.draw.polygon(self.vue, (56, 58, 64), [(px - 34, py), (px - 28, py - 12), (px + 28, py - 12), (px + 34, py)])
        rune = (120, 215, 255) if active else (44, 50, 60)
        for a, b in (((-6, -100), (8, -90)), ((8, -90), (-6, -78)), ((0, -72), (0, -48)), ((0, -62), (10, -54)), ((-8, -40), (8, -40)), ((-8, -40), (0, -26)), ((8, -40), (0, -26))):
            pygame.draw.line(self.vue, rune, (px + a[0], py + a[1]), (px + b[0], py + b[1]), 3)
        if active:
            self.effets.eclairer(x, y - 70, 330, (110, 190, 255))
            lueurs.append((x, y - 64, 84 + 6 * round(math.sin(temps * 2)), (34, 84, 120)))

    def _coffre(self, x, y, secret, ouvert, cx, cy, lueurs):
        px, py = x - cx, y - cy
        bois, fer = ((70, 52, 78), (206, 170, 84)) if secret else ((92, 62, 38), (120, 118, 116))
        pygame.draw.rect(self.vue, [v // 2 for v in bois], (px - 30, py - 30, 60, 30))
        pygame.draw.rect(self.vue, bois, (px - 27, py - 28, 54, 26))
        haut = -58 if ouvert else -46
        pygame.draw.polygon(self.vue, bois if not ouvert else [v // 2 for v in bois], [(px - 30, py - 30), (px - 26, py + haut), (px + 26, py + haut), (px + 30, py - 30)])
        for d in (-22, 18):
            pygame.draw.rect(self.vue, fer, (px + d, py - 44, 5, 44))
        pygame.draw.line(self.vue, fer, (px - 30, py - 30), (px + 30, py - 30), 4)
        if not ouvert:
            pygame.draw.rect(self.vue, fer, (px - 6, py - 34, 12, 13))
            lueurs.append((x, y - 28, 60, (90, 64, 22) if secret else (40, 30, 14)))
            self.effets.eclairer(x, y - 30, 150, (160, 130, 80))

    def _barriere(self, b, cx, cy):
        r = b.rect.move(-cx, -cy)
        h = random.Random(b.cle)
        if b.genre == "glace":
            for i in range(9):
                x = r.x + i * 11
                haut = r.y + h.randint(0, 14)
                pygame.draw.polygon(self.vue, h.choice([(150, 196, 226), (116, 168, 208), (186, 220, 242)]), [(x - 3, r.bottom), (x, haut), (x + 9, haut + 12), (x + 15, r.bottom)])
                pygame.draw.line(self.vue, (226, 244, 255), (x + 1, haut + 4), (x, r.bottom), 2)
            self.effets.eclairer(b.rect.centerx, b.rect.centery, 190, (80, 130, 170))
        else:
            for l in range(4):
                for c in range(2):
                    v = h.randint(74, 112)
                    x, y = r.x + c * 50 - (l % 2) * 12, r.y + l * 50
                    pygame.draw.polygon(self.vue, (v // 2, v // 2, v // 2), [(x, y + 10), (x + 14, y), (x + 54, y + 3), (x + 60, y + 44), (x + 12, y + 51)])
                    pygame.draw.polygon(self.vue, (v, v - 2, v - 6), [(x + 4, y + 11), (x + 16, y + 3), (x + 51, y + 6), (x + 55, y + 40), (x + 14, y + 46)])
            points = [(r.x + 50 + h.randint(-22, 22), r.y + k * 25) for k in range(9)]
            pygame.draw.lines(self.vue, (10, 10, 12), False, points, 5)
            pygame.draw.lines(self.vue, (120, 100, 210), False, points, 1)

    def _mur_de_mots(self, mur, cx, cy, temps, lueurs):
        c, l, pouvoir = mur
        x, y = c * T + 50 - cx, l * T - cy
        appris = pouvoir in self.profil["pouvoirs"]
        contour = [(x + math.cos(a) * 130, y - 40 - math.sin(a) * 150) for a in [math.pi * i / 16 for i in range(17)]]
        pygame.draw.polygon(self.vue, (30, 33, 40), [(x + 132, y + 20)] + contour + [(x - 132, y + 20)])
        pygame.draw.polygon(self.vue, (82, 88, 98), [(x + 118, y + 20)] + [(x + (a - x) * 0.9, y - 40 + (b - y + 40) * 0.92) for a, b in contour] + [(x - 118, y + 20)])
        rune = (92, 98, 112) if appris else tuple(int(v * (0.8 + 0.2 * math.sin(temps * 3))) for v in (190, 170, 255))
        h = random.Random(pouvoir)
        for rang in range(4):
            for i in range(9 - abs(rang - 2)):
                px, py = x - 84 + i * 21 + abs(rang - 2) * 10, y - 132 + rang * 32
                for _ in range(3):
                    pygame.draw.line(self.vue, rune, (px + h.randint(-6, 6), py + h.randint(-10, 10)), (px + h.randint(-6, 6), py + h.randint(-10, 10)), 2)
        if not appris:
            self.effets.eclairer(c * T + 50, l * T - 90, 380, (150, 130, 255))
            lueurs.append((c * T + 50, l * T - 80, 180, (50, 38, 100)))

    def _porte(self, x, y, cx, cy):
        px, py = x - cx, y - cy
        pygame.draw.rect(self.vue, (52, 54, 60), (px - 62, py - 138, 124, 140), border_top_left_radius=58, border_top_right_radius=58)
        pygame.draw.rect(self.vue, (10, 11, 15), (px - 44, py - 120, 88, 122), border_top_left_radius=42, border_top_right_radius=42)

    # ==================================================================== interface
    def _barre(self, x, y, largeur, hauteur, part, couleur):
        """Barre effilée aux deux bouts."""
        def forme(l, h):
            return [(x - l / 2, y), (x - l / 2 + 12, y - h / 2), (x + l / 2 - 12, y - h / 2), (x + l / 2, y), (x + l / 2 - 12, y + h / 2), (x - l / 2 + 12, y + h / 2)]
        e = self.ecran
        pygame.draw.polygon(e, (10, 11, 14), forme(largeur + 12, hauteur + 8))
        pygame.draw.polygon(e, (142, 138, 126), forme(largeur + 12, hauteur + 8), 2)
        if part > 0.02:
            l = max(26, largeur * min(1, part))
            pygame.draw.polygon(e, couleur, forme(l, hauteur))
            pygame.draw.line(e, [min(255, c + 70) for c in couleur], (x - l / 2 + 12, y - hauteur / 2 + 2), (x + l / 2 - 13, y - hauteur / 2 + 2), 2)

    def ecrire(self, texte, centre, couleur=(232, 226, 208), police=None, gauche=False):
        """Texte avec une ombre pour rester lisible sur tous les décors."""
        police = police or self.police
        image, fond = police.render(texte, True, couleur), police.render(texte, True, (6, 7, 10))
        r = image.get_rect(midleft=centre) if gauche else image.get_rect(center=centre)
        self.ecran.blit(fond, r.move(2, 2))
        self.ecran.blit(image, r)
        return r

    def dessiner_hud(self):
        now, p, pr, n, e = pygame.time.get_ticks(), self.player, self.profil, self.niveau, self.ecran
        self._barre(WIDTH // 2, HEIGHT - 48, 420, 14, max(0, p._vie) / p.vie_max, (158, 26, 30))
        numero = p._cri_choisi
        if p.sait(CRIS[numero]):
            cri = self.menu_cri.cris[numero]
            total = cri.recharge * 1000 * (1 - 0.06 * pr["rangs"]["recharge"])
            part = 1 - max(0, p._cri_pret - now) / total
            self._barre(330, HEIGHT - 48, 300, 10, part, COULEURS_CRIS[numero] if part >= 1 else (90, 92, 100))
            self.ecrire(cri.nom, (330, HEIGHT - 78))
        else:
            self.ecrire("Aucun cri appris", (330, HEIGHT - 48), (150, 150, 150))
        self.ecrire(f"Or {pr['or']}     XP {pr['xp']}     Potions {pr['potions']} [F]", (WIDTH - 360, HEIGHT - 48), (232, 214, 160))
        self.ecrire(n.zone["nom"], (40, 44), n.zone["feu"], gauche=True)
        self.ecrire(f"Niveau {n.numero} / {NB_NIVEAUX}   {n.regles['nom']}", (40, 78), (190, 188, 180), gauche=True)
        # boussole : ennemis en rouge, pierres en bleu, sortie en or
        pygame.draw.line(e, (150, 146, 134), (WIDTH // 2 - 320, 44), (WIDTH // 2 + 320, 44), 2)
        for bout in (-320, 320):
            pygame.draw.circle(e, (190, 184, 166), (WIDTH // 2 + bout, 44), 5)
        reperes = [(m._rect.centerx, (214, 52, 44), 5) for m in self.ennemis] + [(c * T + 50, (110, 200, 255), 6) for c, _ in n.pierres]
        for cible, couleur, taille in reperes + [(n.sortie[0] * T + 50, (255, 206, 104), 8)]:
            ecart = (cible - p._rect.centerx) / 10
            if abs(ecart) < 315 or taille == 8:
                px = WIDTH // 2 + max(-312, min(312, ecart))
                pygame.draw.polygon(e, couleur, [(px, 44 - taille), (px + taille, 44), (px, 44 + taille), (px - taille, 44)])
        boss = self.boss()
        if boss and abs(boss._rect.centerx - p._rect.centerx) < 1200:
            self.ecrire("Seigneur draugr", (WIDTH // 2, 92), (232, 190, 170))
            self._barre(WIDTH // 2, 124, 700, 14, max(0, boss._vie) / boss.vie_max, (130, 40, 120))
        # bords rouges quand la vie est basse ou après un coup
        danger = max(0, 1 - (now - p._hit_time) / 350) * 0.8
        if 0 < p._vie < p.vie_max * 0.27:
            danger = max(danger, 0.4 + 0.25 * math.sin(now * 0.008))
        if int(danger * 4 + 0.5):
            for cote in (0, WIDTH):
                ajouter_lueur(e, cote, HEIGHT // 2, 540, (int(danger * 4 + 0.5) * 38, 0, 0))
        age = now - self.message[2]
        if age < 3200 and not self.fin:
            force = min(1, age / 300, (3200 - age) / 700)
            bande = pygame.Surface((WIDTH, 150), pygame.SRCALPHA)
            for k in range(75):
                alpha = int(150 * force * math.sin(math.pi * k / 150))
                pygame.draw.line(bande, (4, 6, 10, alpha), (0, k), (WIDTH, k))
                pygame.draw.line(bande, (4, 6, 10, alpha), (0, 149 - k), (WIDTH, 149 - k))
            for texte, police, y, couleur in ((self.message[0], self.grande, 58, (236, 222, 180)), (self.message[1], self.police, 108, (206, 206, 200))):
                image = police.render(texte, True, couleur)
                image.set_alpha(int(255 * force))
                bande.blit(image, image.get_rect(center=(WIDTH // 2, y)))
            e.blit(bande, (0, 190))
        if self.dialogue and now - self.dialogue[1] < 4500:
            boite = pygame.Rect(0, 0, 1100, 110)
            boite.center = (WIDTH // 2, HEIGHT - 170)
            fond = pygame.Surface(boite.size, pygame.SRCALPHA)
            fond.fill((8, 9, 14, 215))
            e.blit(fond, boite)
            pygame.draw.rect(e, (142, 126, 90), boite, 2)
            self.ecrire("Le mage", (boite.x + 26, boite.y + 30), (240, 190, 110), gauche=True)
            self.ecrire(self.dialogue[0], (boite.x + 26, boite.y + 70), gauche=True)

    def dessiner_fin(self):
        voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 165))
        self.ecran.blit(voile, (0, 0))
        n = self.niveau.numero
        if self.fin == "mort":
            self.ecrire("Tu es mort", (WIDTH // 2, 430), (190, 40, 40), self.titre)
            self.ecrire("Entrée : revenir à la dernière pierre de dragon", (WIDTH // 2, 590))
        else:
            self.ecrire("Victoire", (WIDTH // 2, 400), (225, 190, 90), self.titre)
            trouves = sum(f"{n}-{i}" in self.profil["coffres"] for i in range(len(self.niveau.coffres)))
            self.ecrire(f"Temps {self.duree // 60}:{self.duree % 60:02d}     Ennemis vaincus {self.compte}     Coffres {trouves} / {len(self.niveau.coffres)}", (WIDTH // 2, 540))
            self.ecrire("Tu t'es échappé. Le Thu'um est à toi." if n == NB_NIVEAUX else f"Entrée : niveau {n + 1}", (WIDTH // 2, 610))
        self.ecrire("Échap : menu des niveaux", (WIDTH // 2, 660), (170, 170, 165))

    # -------------------------------------------------------------------- carte (touche M)
    def _echelle(self):
        colonnes = len(self.niveau.grille[0])
        case = min(14, 1700 // colonnes)
        return case, (WIDTH - colonnes * case) // 2, 420

    def dessiner_carte(self):
        n, p, e = self.niveau, self.player, self.ecran
        voile = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        voile.fill((6, 8, 14, 225))
        e.blit(voile, (0, 0))
        self.ecrire(n.zone["nom"], (WIDTH // 2, 150), n.zone["feu"], self.grande)
        case, x0, y0 = self._echelle()
        for c in self.vus:
            if c < len(n.grille[0]):
                for l in range(HAUTEUR):
                    plein = n.grille[l][c] == "X"
                    pygame.draw.rect(e, [int(v * 0.75) for v in n.zone["couleur"]] if plein else (22, 26, 36), (x0 + c * case, y0 + l * case, case, case))
        def marque(c, l, couleur, taille):
            x, y = x0 + (c + 0.5) * case, y0 + (l - 0.5) * case
            pygame.draw.polygon(e, couleur, [(x, y - taille), (x + taille, y), (x, y + taille), (x - taille, y)])
        for i, (c, l, _) in enumerate(n.coffres):
            if c in self.vus:
                marque(c, l, (90, 90, 90) if f"{n.numero}-{i}" in self.profil["coffres"] else (230, 180, 70), 7)
        for i, (c, l) in enumerate(n.pierres):
            if c in self.vus:
                marque(c, l, (110, 210, 255) if i in self.pierres_actives else (90, 100, 115), 11)
        if n.sortie[0] in self.vus:
            marque(*n.sortie, (255, 235, 170), 11)
        marque(p._rect.centerx / T - 0.5, p._rect.bottom / T, (230, 60, 50), 9)
        voyage = self.pierre_proche() is not None
        self.ecrire("Rouge : toi     Bleu : pierres     Jaune : coffres     Blanc : sortie", (WIDTH // 2, 720))
        self.ecrire("Clique sur une pierre bleue pour t'y rendre" if voyage else "Pour voyager, ouvre la carte à côté d'une pierre active", (WIDTH // 2, 765), (170, 200, 220))
        # progression dans les 100 niveaux
        for i in range(NB_NIVEAUX):
            fait = i + 1 in self.profil["termines"]
            pygame.draw.rect(e, (225, 190, 90) if i + 1 == n.numero else (120, 170, 120) if fait else (44, 48, 58), (460 + i * 10, 850, 7, 22))
        self.ecrire(f"{len(self.profil['termines'])} niveaux terminés sur {NB_NIVEAUX}", (WIDTH // 2, 905))
        self.ecrire("M : fermer", (WIDTH // 2, 960), (150, 150, 150))

    def pierre_proche(self):
        cible = self.cible_e()
        return cible[1] if cible and cible[0] == "pierre" else None

    def clic_carte(self, pos):
        """Déplacement rapide entre pierres actives. Renvoie True si on a voyagé."""
        if self.pierre_proche() is None:
            return False
        case, x0, y0 = self._echelle()
        for i in self.pierres_actives:
            c, l = self.niveau.pierres[i]
            if math.hypot(pos[0] - x0 - (c + 0.5) * case, pos[1] - y0 - (l - 0.5) * case) < 22:
                self.player._rect.midbottom = (c * T + 50, l * T)
                self.activer_pierre(i)
                return True
        return False
