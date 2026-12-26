"""Zones, difficultés et création des 100 niveaux."""
import random
from settings import world_map

NB_NIVEAUX = 100
HAUTEUR = 15                # nombre de lignes d'un niveau

DIFFICULTES = {
    "facile": dict(nom="Facile", vie=0.7, degats=0.55, ecart_pierres=20, ennemis=0.7, chute=False, retour=False,
                   texte="Ennemis plus faibles, qui ne reviennent pas. Tomber dans un trou blesse sans tuer."),
    "moyen": dict(nom="Moyen", vie=1.0, degats=1.0, ecart_pierres=30, ennemis=1.0, chute=True, retour=True,
                  texte="L'expérience normale. Les ennemis reviennent quand tu meurs."),
    "difficile": dict(nom="Difficile", vie=1.45, degats=1.5, ecart_pierres=46, ennemis=1.4, chute=True, retour=True,
                      texte="Ennemis nombreux et brutaux, peu de pierres, et tu perds la moitié de ton or en mourant."),
}

# neige : couleurs de la couche posée sur le sol (ombre, milieu, clair, éclat)
ZONES = [
    dict(nom="Montagnes gelées", dehors=True, fond=(205, 212, 235), pierre=(255, 255, 255), ambiance=(68, 78, 106),
         sol=[(142, 164, 194), (196, 211, 230), (238, 244, 252), (255, 255, 255)], pointes=(150, 184, 214), arbres=(35, 43, 52),
         meteo="neige", brume=(168, 186, 212), feu=(255, 158, 74), ennemis=["draugr", "loup"], couleur=(120, 170, 220)),
    dict(nom="Cryptes nordiques", dehors=False, fond=(190, 205, 235), pierre=(190, 205, 225), ambiance=(80, 90, 116),
         sol=[(58, 62, 66), (84, 88, 90), (112, 114, 112), (150, 150, 142)], pointes=(70, 74, 80), arbres=(36, 42, 54),
         meteo="poussiere", brume=(110, 130, 150), feu=(110, 170, 255), ennemis=["draugr", "mage"], couleur=(110, 125, 150)),
    dict(nom="Forêt maudite", dehors=True, fond=(130, 175, 135), pierre=(190, 215, 175), ambiance=(56, 80, 64),
         sol=[(38, 58, 30), (58, 84, 40), (88, 118, 56), (150, 190, 90)], pointes=(62, 70, 40), arbres=(20, 36, 28),
         meteo="spores", brume=(120, 170, 130), feu=(150, 255, 120), ennemis=["loup", "mage"], couleur=(90, 150, 90)),
    dict(nom="Ruines dwemers", dehors=False, fond=(235, 190, 130), pierre=(255, 220, 165), ambiance=(108, 90, 70),
         sol=[(92, 62, 28), (138, 98, 46), (186, 142, 72), (240, 205, 130)], pointes=(150, 108, 52), arbres=(52, 38, 22),
         meteo="vapeur", brume=(190, 165, 130), feu=(255, 190, 90), ennemis=["automate", "mage"], couleur=(190, 145, 75)),
    dict(nom="Temple du dragon", dehors=False, fond=(225, 130, 110), pierre=(225, 185, 175), ambiance=(108, 72, 74),
         sol=[(46, 38, 38), (74, 60, 58), (104, 84, 78), (255, 140, 60)], pointes=(60, 46, 46), arbres=(38, 22, 22),
         meteo="braises", brume=(170, 90, 60), feu=(255, 110, 40), ennemis=["draugr", "automate", "mage"], couleur=(190, 75, 60)),
]

# Pouvoirs appris devant un mur de mots, à la fin de ces niveaux
POUVOIRS = {"fus": 1, "double": 2, "yol": 3, "escalade": 5, "liz": 7, "tiid": 9}
NOMS_POUVOIRS = {
    "fus": ("Fus-ro-dah", "Projette les ennemis et brise les murs fissurés"),
    "double": ("Double saut", "Appuie encore sur Espace en l'air"),
    "yol": ("Yol-toor-Shul", "Souffle de feu, fait fondre la glace"),
    "escalade": ("Escalade", "Glisse le long d'un mur, puis Espace pour rebondir"),
    "liz": ("Liz-slen-Nus", "Souffle de glace, ralentit les ennemis"),
    "tiid": ("Tiid-klo-ul", "Ralentit le temps autour de toi"),
}
CRIS = ["liz", "yol", "fus", "tiid"]           # même ordre que dans Menu_crie.py

# Armes légendaires cachées dans les coffres secrets : niveau, nom, dégâts, couleur de la lame
ARMES = [(0, "Épée de fer", 100, (138, 144, 156)), (4, "Épée d'acier céleste", 125, (150, 175, 205)),
         (14, "Lame nordique", 155, (120, 200, 225)), (30, "Lame d'ébonite", 190, (78, 74, 100)),
         (52, "Lame daedrique", 235, (190, 50, 44)), (76, "Aubéclat", 290, (255, 214, 120))]


def zone_du_niveau(n):
    return ZONES[(n - 1) // 5 % len(ZONES)]


def est_boss(n):
    return n % 10 == 0


class Niveau:
    """Grille de blocs et position de tout ce que contient un niveau."""
    def __init__(self, n, difficulte):
        self.numero = n
        self.zone = zone_du_niveau(n)
        self.regles = DIFFICULTES[difficulte]
        self.hasard = random.Random(4200 + n)
        self.sol = []                    # ligne du sol pour chaque colonne (None = trou)
        self.colonnes = []
        self.coffres = []                # (colonne, ligne du sol, secret ?)
        self.barrieres = []              # (colonne, ligne du haut, genre)
        self.interdits = set()           # colonnes où ne rien poser
        if n == 1:
            self._niveau_original()
        else:
            self._generer()
        self.grille = ["".join(c[l] for c in self.colonnes) for l in range(HAUTEUR)]
        self._placer()

    # ------------------------------------------------------------------ construction
    def _ajouter(self, sol, plein=True):
        c = [" "] * HAUTEUR
        if sol is not None:
            for l in range(sol, HAUTEUR if plein else sol + 1):
                c[l] = "X"
        self.colonnes.append(c)
        self.sol.append(sol)

    def _plat(self, s, longueur, plein=True):
        for _ in range(longueur):
            self._ajouter(s, plein)

    def _niveau_original(self):
        """Le niveau 1 est la carte d'origine de settings.py."""
        vide = HAUTEUR - len(world_map)
        for c in range(len(world_map[0])):
            colonne = [" "] * vide + ["X" if ligne[c] == "X" else " " for ligne in world_map]
            self.colonnes.append(colonne)
            self.sol.append(colonne.index("X") if "X" in colonne else None)
            for l, ligne in enumerate(world_map):
                if ligne[c] == "G":
                    self.sortie = (c, l + 1 + vide)
        for c in (3, 4, 5):
            self.colonnes[c][10] = "X"
        self.coffres += [(4, 10, True), (42, self.sol[42], False)]
        self.interdits |= {42, 88, 89, 90, 91, 92, 93, 94}
        self.debut_fin = 87

    def _corniche(self, s):
        """Coffre en hauteur : il faut le double saut ou l'escalade."""
        debut = len(self.sol)
        self._plat(s, 8)
        for c in range(debut + 3, debut + 6):
            self.colonnes[c][s - 3] = "X"
        self.coffres.append((debut + 4, s - 3, True))
        return s

    def _souterrain(self, s, genre):
        """Tunnel sous le sol, fermé par une barrière qu'un cri peut détruire."""
        debut = len(self.sol)
        self._plat(s, 7)
        for c in range(debut + 1, debut + 7):
            self.colonnes[c][s + 1] = self.colonnes[c][s + 2] = " "
        for k in (3, 2, 1):
            self._ajouter(s + k)
            self.interdits.add(len(self.sol) - 1)
        self._plat(s, 3)
        self.coffres.append((debut + 2, s + 3, genre is not None))
        if genre:
            self.barrieres.append((debut + 4, s + 1, genre))
        return s

    def _generer(self):
        h, n = self.hasard, self.numero
        longueur = 74 + int(n * 0.55)
        s = 10
        self._plat(s, 9)
        a_poser = [(0.3, "corniche"), (0.62, "souterrain")]
        if h.random() < 0.6:
            a_poser.insert(1, (0.45, "cave"))
        dernier = None
        while len(self.sol) < longueur:
            if a_poser and len(self.sol) > a_poser[0][0] * longueur:
                genre = a_poser.pop(0)[1]
                if genre == "corniche":
                    s = self._corniche(s)
                    continue
                while s > 11:
                    s -= 1
                    self._plat(s, 2)
                s = self._souterrain(s, None if genre == "cave" else "rocher" if n % 2 else "glace")
                continue
            choix = [c for c in ("plat", "monte", "descend", "trou", "iles", "iles") if c != dernier]
            dernier = genre = h.choice(choix)
            if genre == "plat":
                self._plat(s, h.randint(5, 8))
            elif genre == "monte":
                for _ in range(h.randint(1, 3)):
                    s = max(7, s - 1)
                    self._plat(s, h.randint(2, 4))
            elif genre == "descend":
                for _ in range(h.randint(1, 2)):
                    s = min(11, s + h.randint(1, 2))
                    self._plat(s, h.randint(3, 5))
            elif genre == "trou":
                self._plat(None, h.randint(1, 2))
                self._plat(s, h.randint(4, 6))
            else:
                for _ in range(h.randint(2, 3 + n // 40)):
                    if h.random() < 0.5 and s > 7:
                        self._plat(None, 1)
                        s -= 1
                    else:
                        self._plat(None, h.randint(1, 2))
                        s = min(11, s + h.randint(0, 1))
                    self._plat(s, h.randint(2, 4), plein=False)
                self._plat(None, 1)
                self._plat(s, h.randint(4, 6))
        self._plat(s, 5)
        self.debut_fin = len(self.sol)
        self._plat(s, 17 if est_boss(n) else 9)
        self.sortie = (len(self.sol) - 3, s)
        for _ in range(8):
            self._ajouter(max(1, s - 5))
        self.interdits |= set(range(len(self.sol) - 13, len(self.sol)))
        if not self.zone["dehors"]:                      # plafond des lieux fermés
            for c in range(len(self.sol)):
                proches = [x for x in self.sol[max(0, c - 5):c + 6] if x is not None and x > 2]
                for l in range(0, max(1, min(proches or [7]) - 5)):
                    self.colonnes[c][l] = "X"

    # ------------------------------------------------------------------ objets et ennemis
    def _placer(self):
        h, n, r = self.hasard, self.numero, self.regles
        sol = self.sol
        libres = [c for c in range(1, self.debut_fin) if sol[c] is not None and c not in self.interdits
                  and sol[c - 1] == sol[c] and c + 1 < len(sol) and sol[c + 1] == sol[c]]
        pris = {c for c, _, _ in self.coffres}
        self.depart = (1, sol[1])
        self.mage = (6 if n > 1 else 5, sol[5])
        pris |= set(range(0, 8))
        self.pierres = []
        prochaine = r["ecart_pierres"] * 0.7
        for c in libres:
            if c >= prochaine and c not in pris:
                self.pierres.append((c, sol[c]))
                pris |= {c - 1, c, c + 1}
                prochaine = c + r["ecart_pierres"]
        if est_boss(n):                                   # toujours une pierre avant le boss
            c = self.debut_fin - 2
            if not self.pierres or c - self.pierres[-1][0] > 6:
                self.pierres.append((c, sol[c]))
            pris |= {c - 1, c, c + 1}
        c = self.debut_fin + 2
        appris = [p for p, niveau in POUVOIRS.items() if niveau == n]
        self.mur = (c, sol[c], appris[0]) if appris else None
        self.braseros, dernier = [], -9
        for c in libres:
            if c - dernier > 9 and c not in pris:
                self.braseros.append((c, sol[c]))
                dernier = c
                pris.add(c)
        self.braseros.append((self.sortie[0] - 2, self.sortie[1]))
        place = [c for c in libres if c > 11 and c not in pris]
        nombre = int((5 + n * 0.09) * r["ennemis"])
        self.ennemis = []
        for i in range(nombre):
            zone = [c for c in place if (i + 0.1) / nombre <= (c - 11) / max(1, self.debut_fin - 11) <= (i + 1) / nombre]
            if zone:
                c = h.choice(zone)
                genre = h.choices(self.zone["ennemis"], [3, 2, 1][:len(self.zone["ennemis"])])[0]
                self.ennemis.append((c, sol[c], genre))
        if est_boss(n):
            self.ennemis.append((self.debut_fin + 9, sol[self.debut_fin + 9], "seigneur"))
        self.potions = [(c, sol[c]) for c in h.sample(place, min(len(place), 1 + (n % 3 == 0)))]
