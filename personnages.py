"""Personnages dessinés et animés par le code : squelette, armure, cape, arme."""
import math
import pygame
from effets import ajouter_lueur

E = 2                       # on dessine 2 fois plus grand puis on réduit : contours lisses
L, H = 230, 180             # taille de la zone de dessin
SOL = 160                   # hauteur des pieds dans cette zone
_toile = pygame.Surface((L * E, H * E), pygame.SRCALPHA)

HEROS = dict(peau=(196, 150, 120), tissu=(62, 70, 88), cuir=(92, 62, 40), metal=(138, 144, 156), fourrure=(120, 104, 86),
             cape=(74, 26, 28), jambe=(66, 54, 46), barbe=(150, 92, 48), dos=0.06, yeux=None)
DRAUGR = dict(peau=(98, 108, 104), tissu=(52, 54, 50), cuir=(58, 50, 42), metal=(92, 92, 84), fourrure=(70, 68, 62),
              cape=None, jambe=(80, 88, 84), barbe=(120, 124, 118), dos=0.36, yeux=(110, 200, 255))


AUTOMATE = dict(peau=(150, 112, 58), tissu=(96, 70, 38), cuir=(120, 86, 44), metal=(196, 150, 78), fourrure=(110, 82, 44),
                cape=None, jambe=(138, 100, 52), barbe=(90, 66, 36), dos=0.12, yeux=(255, 170, 70))
SEIGNEUR = dict(DRAUGR, tissu=(44, 34, 50), metal=(74, 70, 84), cape=(36, 22, 48), fourrure=(96, 90, 92), dos=0.16, yeux=(255, 90, 60))


def ton(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def pt(p, angle, longueur):
    """Point à cette distance ; angle 0 = vers le bas, positif = vers l'avant."""
    return p[0] + math.sin(angle) * longueur, p[1] + math.cos(angle) * longueur


def poly(couleur, points):
    pygame.draw.polygon(_toile, couleur, [(x * E, y * E) for x, y in points])


def rond(couleur, p, r):
    pygame.draw.circle(_toile, couleur, (p[0] * E, p[1] * E), r * E)


def capsule(couleur, a, b, ra, rb):
    d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
    poly(couleur, [(a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb),
                   (b[0] - nx * rb, b[1] - ny * rb), (a[0] - nx * ra, a[1] - ny * ra)])
    rond(couleur, a, ra)
    rond(couleur, b, rb)


def membre(couleur, a, b, ra, rb):
    """Membre en volume : ombre, matière, reflet."""
    capsule(ton(couleur, 0.42), a, b, ra + 0.8, rb + 0.8)
    capsule(couleur, a, b, ra - 0.2, rb - 0.2)
    dx, dy = ra * 0.28, -ra * 0.3
    capsule(ton(couleur, 1.38), (a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy), ra * 0.38, rb * 0.34)


def jambe(s, hanche, cuisse, genou, sombre):
    g = pt(hanche, cuisse, 23)
    p = pt(g, cuisse - genou, 22)
    k = 0.62 if sombre else 1
    membre(ton(s["jambe"], k), hanche, g, 7.6, 5.6)
    membre(ton(s["cuir"], k), g, p, 5.8, 4.4)
    membre(ton(s["cuir"], k * 0.8), (p[0] - 1, p[1] + 2), (p[0] + 8, p[1] + 3.4), 4, 2.8)
    membre(ton(s["metal"], k), (g[0] + 1, g[1] - 2), (g[0] + 1, g[1] + 3), 4.4, 3.2)
    return p


def bras(s, epaule, haut, coude, sombre):
    c = pt(epaule, haut, 17)
    m = pt(c, haut + coude, 16)
    k = 0.62 if sombre else 1
    membre(ton(s["tissu"], k), epaule, c, 6, 4.8)
    membre(ton(s["cuir"], k), c, m, 5, 3.8)
    rond(ton(s["peau"], k), m, 3.8)
    return m


def epee(s, main, angle):
    d = pt((0, 0), angle, 1)
    n = (-d[1], d[0])
    garde, pointe = pt(main, angle, 6), pt(main, angle, 58)
    membre(s["cuir"], pt(main, angle, -8), garde, 1.9, 1.9)
    capsule(ton(s["metal"], 0.7), (garde[0] + n[0] * 8, garde[1] + n[1] * 8), (garde[0] - n[0] * 8, garde[1] - n[1] * 8), 2, 2)
    avant = pt(main, angle, 50)
    for cote, k in ((1, 1.5), (-1, 0.85)):
        poly(ton(s.get("lame", s["metal"]), k), [garde, (garde[0] + n[0] * 3.6 * cote, garde[1] + n[1] * 3.6 * cote),
                                  (avant[0] + n[0] * 2.6 * cote, avant[1] + n[1] * 2.6 * cote), pointe])


def hache(s, main, angle):
    d = pt((0, 0), angle, 1)
    n = (-d[1], d[0])
    membre(s["cuir"], pt(main, angle, -16), pt(main, angle, 40), 2, 2)
    t = pt(main, angle, 34)
    for cote in (1, -1):
        lame = [(t[0] - d[0] * 5, t[1] - d[1] * 5), (t[0] + n[0] * 17 * cote - d[0] * 14, t[1] + n[1] * 17 * cote - d[1] * 14),
                (t[0] + n[0] * 20 * cote, t[1] + n[1] * 20 * cote),
                (t[0] + n[0] * 16 * cote + d[0] * 13, t[1] + n[1] * 16 * cote + d[1] * 13), (t[0] + d[0] * 5, t[1] + d[1] * 5)]
        poly(ton(s["metal"], 0.95 if cote > 0 else 0.7), lame)
        pygame.draw.lines(_toile, ton(s["metal"], 1.7), False, [(x * E, y * E) for x, y in lame[1:4]], 2)


def cape(s, cou, vitesse, temps, chute):
    """La cape traîne derrière et flotte au vent."""
    angle = -0.22 - min(1.15, abs(vitesse) * 0.14) - max(0, chute) * 0.05
    avant, arriere = [], []
    p = cou
    for i in range(8):
        onde = math.sin(temps * 7 - i * 0.8) * (0.05 + i * 0.022)
        largeur = 5 + i * 1.7
        a = angle * (0.45 + i * 0.1) + onde
        avant.append((p[0] + largeur * 0.75, p[1]))
        arriere.append((p[0] - largeur, p[1] + 1))
        p = pt(p, a, 9.5)
    poly(ton(s["cape"], 0.5), avant + arriere[::-1])
    for i in range(7):
        for f, k in ((0.15, 0.85), (0.5, 1.25), (0.8, 0.95)):
            x1 = arriere[i][0] + (avant[i][0] - arriere[i][0]) * f
            x2 = arriere[i + 1][0] + (avant[i + 1][0] - arriere[i + 1][0]) * f
            capsule(ton(s["cape"], k), (x1, arriere[i][1]), (x2, arriere[i + 1][1]), 1.3, 1.6)


def tete(s, t, incline, temps):
    x, y = t
    def q(dx, dy):
        c, n = math.cos(incline), math.sin(incline)
        return x + dx * c - dy * n, y + dx * n + dy * c
    rond(ton(s["peau"], 0.5), t, 9)
    rond(s["peau"], q(1, 0), 8)
    poly(ton(s["peau"], 1.12), [q(7, -2), q(11, 2.4), q(7, 3.6)])                              # nez
    if s["yeux"]:
        poly(ton(s["peau"], 0.35), [q(-1, 4), q(8, 4.5), q(6, 9), q(0, 8)])                     # mâchoire creuse
        for i in range(4):
            capsule(ton(s["barbe"], 0.7), q(-5 - i, 2), q(-8 - i * 1.4, 15 + i * 2), 1, 0.6)
    else:
        poly(ton(s["barbe"], 0.6), [q(-3, 2), q(9, 4), q(9, 11), q(4, 17), q(-2, 10)])
        for i in range(5):
            capsule(ton(s["barbe"], 0.9 + i % 2 * 0.35), q(i * 2 - 1, 5), q(i * 1.6 + 0.5, 12 + (i % 3) * 1.5), 0.9, 0.6)
    # casque : calotte, bord, protège-nez, cornes
    dome = [q(-10 * math.cos(a), -1 - 12.5 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]]
    poly(ton(s["metal"], 0.55), dome)
    poly(s["metal"], [q(-7.5 * math.cos(a) + 1, -2.5 - 9.5 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]])
    capsule(ton(s["metal"], 1.45), q(3, -10), q(6, -6), 1.3, 1)
    capsule(ton(s["metal"], 0.72), q(-9.5, -1), q(9.5, -1), 1.9, 1.9)
    capsule(ton(s["metal"], 0.9), q(7.5, -1), q(8, 4), 1.4, 1)
    for cote, k in ((-1, 0.75), (1, 1)):
        base = q(-3 + cote * 2.5, -8)
        milieu, bout = q(-9 + cote * 3, -15), q(-6 + cote * 4, -25)
        capsule(ton((176, 162, 134), k * 0.75), base, milieu, 3, 2.2)
        capsule(ton((196, 182, 152), k), milieu, bout, 2.1, 0.6)
    oeil = q(5.4, 0.8)
    rond((18, 14, 12), oeil, 1.8)
    if s["yeux"]:
        rond(ton(s["yeux"], 1.6), oeil, 1.6)
    return oeil


def guerrier(s, etat, temps, phase, vitesse, chute, coup):
    """Dessine un guerrier tourné vers la droite. coup : 0 à 1 pendant l'attaque, sinon None."""
    _toile.fill((0, 0, 0, 0))
    souffle = math.sin(temps * 2.2)
    penche = s["dos"] + min(0.3, abs(vitesse) * 0.026)
    if etat == "air":
        monte = chute < 0
        jambes = [(0.75 if monte else 0.35, 1.15 if monte else 0.5), (-0.25 if monte else -0.3, 0.75 if monte else 0.35)]
    elif etat == "course":
        jambes = [(0.72 * math.sin(p) + 0.12, 0.2 + 1.15 * max(0, math.cos(p))) for p in (phase, phase + math.pi)]
        penche += 0.03 * math.sin(phase * 2)
    else:
        jambes = [(0.26, 0.2), (-0.2, 0.1)]
    if etat == "dash":
        jambes, penche = [(0.95, 0.9), (-0.85, 0.35)], 0.62
    if etat == "touche":
        penche -= 0.42
    if coup is not None:
        elan = 1 - (1 - max(0, min(1, coup))) ** 3
        penche += -0.16 + 0.42 * elan

    bas = max(math.cos(c) * 23 + math.cos(c - g) * 22 for c, g in jambes)
    hanche = (L / 2, SOL - 6 - bas + (souffle * 0.5 if etat == "repos" else 0))
    cou = pt(hanche, math.pi - penche, 37 + souffle * 0.4)
    epaule = pt(hanche, math.pi - penche, 31)

    if s["cape"]:
        cape(s, (cou[0] - 4, cou[1] + 3), vitesse, temps, chute)

    # bras et bouclier du fond
    balance = math.sin(phase) if etat == "course" else souffle * 0.06
    m = bras(s, (epaule[0] + 3, epaule[1]), 0.35 + balance * 0.6, 0.85, True)
    if not s["yeux"]:
        rond(ton(s["cuir"], 0.45), m, 14)
        rond(ton(s["cuir"], 0.95), m, 12.4)
        for i in range(-2, 3):
            haut = math.sqrt(144 - (i * 5) ** 2)
            pygame.draw.line(_toile, ton(s["cuir"], 0.6), ((m[0] + i * 5) * E, (m[1] - haut) * E), ((m[0] + i * 5) * E, (m[1] + haut) * E), 2)
        pygame.draw.circle(_toile, ton(s["metal"], 0.8), (m[0] * E, m[1] * E), 14 * E, 4)
        rond(ton(s["metal"], 0.7), m, 4.6)
        rond(ton(s["metal"], 1.4), (m[0] + 1, m[1] - 1.4), 2)
    jambe(s, (hanche[0] + 2, hanche[1]), *jambes[1], True)
    jambe(s, (hanche[0] - 1, hanche[1]), *jambes[0], False)

    # torse, tunique, mailles, ceinture
    membre(s["tissu"], pt(hanche, math.pi - penche, 5), epaule, 9.5, 12)
    balancement = math.sin(phase * 2) * 2 if etat == "course" else 0
    for i in range(6):
        x = hanche[0] - 11 + i * 4
        poly(ton(s["tissu"], 0.6 + 0.16 * (i % 3)), [(x, hanche[1] - 5), (x + 5.4, hanche[1] - 5),
             (x + 4.6 - vitesse * 0.6 + balancement, hanche[1] + 14 + (i * 7 % 5)), (x - 1 - vitesse * 0.6 + balancement, hanche[1] + 12 + (i * 5 % 6))])
    for r in range(5):
        for c in range(4):
            o = pt(hanche, math.pi - penche, 9 + r * 5)
            rond(ton(s["metal"], 0.55 + 0.16 * c), (o[0] - 5.5 + c * 4 + r % 2, o[1]), 1.5)
    capsule(ton(s["cuir"], 1.1), pt(epaule, -1.2, 9), (hanche[0] + 8, hanche[1] - 5), 1.8, 1.8)
    capsule(ton(s["cuir"], 0.7), (hanche[0] - 10, hanche[1] - 4), (hanche[0] + 10, hanche[1] - 4), 2.7, 2.7)
    rond(ton(s["metal"], 1.5), (hanche[0] + 6, hanche[1] - 4), 2.4)

    incline = penche * 0.45 + (0.15 if s["yeux"] else 0)
    oeil = tete(s, pt(cou, math.pi - penche * 0.7, 9), incline, temps)
    for i in range(9):                                                          # col de fourrure
        a = -1.9 + i * 0.48
        p = (cou[0] - 1 + math.sin(a) * 10, cou[1] + 4 + math.cos(a) * 3.6)
        capsule(ton(s["fourrure"], 0.7 + (i * 5 % 4) * 0.18), p, (p[0] + math.sin(a) * 4 - 1, p[1] + 6), 3.4, 1)

    # bras armé
    if coup is None:
        haut, coude, arme = 0.1 - balance * 0.55, 0.6, 1.15 - balance * 0.25
        if etat == "air":
            haut, arme = 0.7, 1.9
        if etat == "dash":
            haut, coude, arme = -0.9, 0.1, -1.4
    else:
        haut = 3.75 - 2.75 * elan
        coude, arme = 0.35 * (1 - elan), haut + 0.4 - 0.5 * elan
    m = bras(s, (epaule[0] - 3, epaule[1] + 1), haut, coude, False)
    (hache if s["yeux"] else epee)(s, m, arme)
    rond(s["peau"], m, 3.4)
    membre(s["metal"], (epaule[0] - 5, epaule[1] - 1), (epaule[0] - 2, epaule[1] + 4), 7, 5.4)       # épaulière
    return oeil, epaule


def mage(temps, robe=(92, 26, 30), boule=(255, 236, 180), incante=0):
    _toile.fill((0, 0, 0, 0))
    x, b = L / 2, SOL
    s = math.sin(temps * 1.6)
    poly(ton(robe, 0.45), [(x - 11, b - 74), (x + 9, b - 74), (x + 19 + s, b), (x - 21, b)])
    for i in range(7):
        poly(ton(robe, 0.65 + 0.2 * (i % 3)), [(x - 8 + i * 2.2, b - 70), (x - 6 + i * 2.2, b - 70), (x - 13 + i * 5 + s * 0.6, b - 1), (x - 17 + i * 5 + s * 0.6, b - 1)])
    capsule((150, 116, 54), (x - 17, b - 2), (x + 16 + s, b - 2), 1.6, 1.6)
    capsule(ton((120, 90, 50), 0.8), (x - 11, b - 42), (x + 10, b - 42), 2.4, 2.4)
    baton = x + 25
    membre((84, 62, 42), (baton, b), (baton - 1, b - 104), 2.2, 2)
    membre(robe, (x + 3, b - 66), (x + 14, b - 54), 7, 6)
    membre(robe, (x + 14, b - 54), (baton - 3, b - 60 + s * 0.4), 6, 5)
    rond((190, 146, 118), (baton, b - 60 + s * 0.4), 3.8)
    rond(ton(robe, 0.5), (x, b - 82 + s * 0.4), 13)
    rond((24, 16, 16), (x + 4, b - 81 + s * 0.4), 9)
    rond((186, 142, 114), (x + 5, b - 80 + s * 0.4), 6.6)
    poly((205, 205, 200), [(x + 1, b - 77), (x + 12, b - 77), (x + 9, b - 56), (x + 5, b - 60)])
    rond((20, 14, 12), (x + 8.4, b - 82 + s * 0.4), 1.4)
    poly(robe, [(x - 13, b - 72), (x - 14, b - 88), (x - 4, b - 99), (x + 8, b - 94), (x + 4, b - 90), (x - 2, b - 84), (x - 2, b - 72)])
    rond(boule, (baton - 1, b - 108), 4.6 + incante * 4)


def loup(temps, phase, vitesse, bond, poil=(92, 98, 110), oeil_c=(255, 210, 90)):
    """Bête à quatre pattes tournée vers la droite."""
    _toile.fill((0, 0, 0, 0))
    x, b = L / 2, SOL
    course = min(1, abs(vitesse) / 5)
    y = b - 40 + math.sin(phase * 2) * 3 * course - (4 if bond else 0)
    for i, (px, dec, loin) in enumerate(((-24, 0.6, 1), (22, 0, 1), (-28, math.pi + 0.6, 0), (17, math.pi, 0))):
        a = math.sin(phase * 1.3 + dec) * 0.85 * course
        if bond:
            a = 1.1 if px > 0 else -1.1
        genou = pt((x + px, y + 8), a + (0.25 if px < 0 else -0.1), 17)
        pied = pt(genou, a - (0.55 if px < 0 else 0.15) - 0.6 * course * max(0, math.cos(phase * 1.3 + dec)), 18)
        c = ton(poil, 0.55 if loin else 0.95)
        membre(c, (x + px, y + 6), genou, 7.5 if px < 0 else 6.4, 4)
        membre(c, genou, pied, 3.8, 2.6)
        membre(c, pied, (pied[0] + 5, pied[1] + 1), 3, 2.2)
    queue = pt((x - 32, y - 4), -1.25 - 0.4 * course + math.sin(temps * 4) * 0.12, 30)
    membre(ton(poil, 0.85), (x - 32, y - 4), queue, 5, 7)
    membre(poil, (x - 25, y), (x + 4, y + 1), 13, 12)
    membre(poil, (x + 2, y), (x + 22, y - 3), 13, 16)
    for i in range(16):                                            # poils du dos et du cou
        px = x - 32 + i * 4.4
        capsule(ton(poil, 0.7 + (i * 7 % 5) * 0.16), (px, y - 9 - max(0, i - 9) * 1.1), (px - 7, y - 17 - max(0, i - 8) * 1.9), 2.6, 0.7)
    tx, ty = x + 38, y - 15 + math.sin(temps * 3) * 0.6
    membre(poil, (x + 24, y - 6), (tx - 4, ty), 12, 9)
    membre(poil, (tx - 2, ty), (tx + 5, ty + 1), 9, 7.5)
    ouvert = 5 if bond else 1.5
    poly((70, 14, 16), [(tx + 6, ty + 2), (tx + 21, ty + 3), (tx + 18, ty + 5 + ouvert), (tx + 6, ty + 6 + ouvert)])
    membre(ton(poil, 1.1), (tx + 6, ty), (tx + 20, ty + 1.5), 5, 3)
    membre(ton(poil, 0.8), (tx + 5, ty + 6 + ouvert), (tx + 16, ty + 5 + ouvert), 2.6, 1.6)
    rond((14, 12, 14), (tx + 22, ty), 2.2)
    for d in (10, 14, 18):
        poly((235, 230, 214), [(tx + d, ty + 3), (tx + d + 2.4, ty + 3), (tx + d + 1.2, ty + 7)])
    for d in (-6, 0):
        poly(ton(poil, 0.6 if d else 0.95), [(tx + d - 3, ty - 5), (tx + d - 5, ty - 18), (tx + d + 4, ty - 7)])
    rond(oeil_c, (tx + 6, ty - 2.4), 1.8)
    return tx + 6 - x, ty - 2.4 - b


def sortir(gauche, teinte=None, taille=1):
    image = pygame.transform.smoothscale(_toile, (int(L * taille), int(H * taille)))
    if teinte:
        image.fill((*teinte, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return pygame.transform.flip(image, True, False) if gauche else image


def dessiner_guerrier(ecran, s, x, y, gauche, etat, temps, phase=0, vitesse=0, chute=0, coup=None, teinte=None, mort=None, taille=1):
    """x, y : position des pieds à l'écran. Renvoie la position de l'œil."""
    if not -150 < x < ecran.get_width() + 150:
        return None
    oeil, epaule = guerrier(s, etat, temps, phase, abs(vitesse), chute, coup)
    image = sortir(gauche, teinte, taille)
    if mort is not None:                                   # il bascule en arrière puis s'efface
        angle = 88 * min(1, mort * 3) ** 2
        image = pygame.transform.rotate(image, -angle if gauche else angle)
        image.set_alpha(int(255 * min(1, 2.2 - mort * 2.2)))
        pivot = pygame.Vector2(0, (H / 2 - SOL + 6) * taille).rotate(angle if gauche else -angle)
        ecran.blit(image, image.get_rect(center=(x + pivot.x, y + pivot.y)))
        return None
    ecran.blit(image, (x - L * taille / 2, y - SOL * taille))
    sens = -1 if gauche else 1
    if coup is not None and 0.08 < coup < 0.75:            # traînée de l'arme
        trace = pygame.Surface((L, H))
        elan = 1 - (1 - coup) ** 3
        fin, debut = 3.75 - 2.75 * elan, 3.75 - 2.75 * max(0, elan - 0.5)
        for i in range(14):
            a, a2 = debut + (fin - debut) * i / 14, debut + (fin - debut) * (i + 1) / 14
            k = (i / 14) ** 2 * (1 - coup)
            pygame.draw.polygon(trace, [int(c * k) for c in (190, 205, 235)],
                                [pt(epaule, a, 50 + i), pt(epaule, a, 88), pt(epaule, a2, 88), pt(epaule, a2, 51 + i)])
        if gauche:
            trace = pygame.transform.flip(trace, True, False)
        if taille != 1:
            trace = pygame.transform.smoothscale(trace, image.get_size())
        ecran.blit(trace, (x - L * taille / 2, y - SOL * taille), special_flags=pygame.BLEND_RGB_ADD)
    return x + (oeil[0] - L / 2) * sens * taille, y + (oeil[1] - SOL) * taille


def ombre(ecran, x, y, largeur=70):
    tache = pygame.Surface((largeur, 14), pygame.SRCALPHA)
    pygame.draw.ellipse(tache, (8, 12, 22, 60), tache.get_rect())
    pygame.draw.ellipse(tache, (8, 12, 22, 110), tache.get_rect().inflate(-largeur // 3, -5))
    ecran.blit(tache, (x - largeur // 2, y - 6))
