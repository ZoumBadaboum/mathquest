#!/usr/bin/env python3
"""Génère tools/automatismes_figures.json : les graphiques / tableaux des questions d'automatismes.
Le moteur SVG est celui de index.html (même format de figure que tools/make_figures.py — voir son en-tête).
Chaque entrée : id de question -> {f:[figure | {tb:[[cellule,…],…]} , …], fa:'description pour lecteur d'écran'}.
 - {tb:…} = tableau HTML (les cellules peuvent contenir du $LaTeX$) ; une figure peut avoir cap='légende'.
convert_automatismes.py recopie f/fa dans content/automatismes.json.
Usage : python tools/make_figures_auto.py
"""
import json, math, os

def L(p, q, c='r', **kw): return dict(k='L', p=[list(p), list(q)], c=c, **kw)
def C(p, c='r', **kw):    return dict(k='C', p=[list(x) for x in p], c=c, **kw)
def P(p, c='r', **kw):    return dict(k='P', p=[list(x) for x in p], c=c, **kw)
def M(p, t=None, d='ne', m=None, c='k', r=None):
    e = dict(k='M', p=list(p), d=d, c=c)
    if t: e['t'] = t
    if m: e['m'] = m
    if r: e['r'] = r
    return e
def T(p, t, d='ne', c='k'): return dict(k='T', p=list(p), t=t, d=d, c=c)
def A(c, r, a, col, f, **kw): return dict(k='A', c=list(c), r=r, a=list(a), sec=1, col=col, f=f, fo=.92, **kw)

F = {}
def put(i, figs, fa): F[i] = dict(f=figs, fa=fa)

# ---------- F1 : images et antécédents (courbes avec points marqués) ----------
def courbe(ax, pts, marks):
    d = [C(pts, 'b')] + [M(p, m='x' if k == 'x' else None) for p, k in marks]
    return dict(ax=ax, s=[1, 1], o=1, d=d)
g1 = courbe([-2, 7, -4, 1], [(-2, 0), (-1, -1), (0, -4), (1, -3), (2, -2), (4, -1), (5, 1), (6, -1), (7, -2)],
            [((-2, 0), 'o'), ((-1, -1), 'x'), ((0, -4), 'o'), ((1, -3), 'x'), ((2, -2), 'x'), ((4, -1), 'x'), ((5, 1), 'x'), ((6, -1), 'x'), ((7, -2), 'x')])
g2 = courbe([-6, 3, -2, 2], [(-6, 1), (-5, -1), (-4, -2), (-3, -1), (-2, 1), (0, 2), (1, 1), (2, -1), (3, -2)],
            [((-6, 1), 'x'), ((-5, -1), 'x'), ((-4, -2), 'x'), ((-3, -1), 'x'), ((-2, 1), 'x'), ((0, 2), 'o'), ((1, 1), 'x'), ((2, -1), 'x'), ((3, -2), 'x')])
g3 = courbe([-2, 7, -2, 3], [(-2, -1), (-1, 0), (0, 3), (1, 2), (2, 1), (4, 0), (5, -2), (6, 0), (7, 1)],
            [((-2, -1), 'x'), ((-1, 0), 'o'), ((0, 3), 'o'), ((1, 2), 'x'), ((2, 1), 'x'), ((4, 0), 'o'), ((5, -2), 'x'), ((6, 0), 'o'), ((7, 1), 'x')])
for i in ('F1.1', 'F1.2'): put(i, [g1], "Courbe d'une fonction sur [−2 ; 7], repère quadrillé")
for i in ('F1.3', 'F1.4'): put(i, [g2], "Courbe d'une fonction sur [−6 ; 3], repère quadrillé")
put('F1.5', [g3], "Courbe d'une fonction sur [−2 ; 7], repère quadrillé")

# ---------- S1 : lire des graphiques usuels ----------
def bars(xs, vals, col, w=.6):
    return [P([(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, v), (x - w / 2, v)], col, z=1, f=col, fo=.85) for x, v in zip(xs, vals)]

def pie(parts, ax=(-2.4, 2.4, -1.5, 1.5), cap=None):
    """parts = [(nom, degrés, couleur)] ; on tourne dans le sens horaire à partir de midi."""
    d, t0 = [], 0
    for nom, deg, col in parts:
        t1 = t0 + deg
        d.append(A((0, 0), 1, (90 - t1, 90 - t0), '#fff', col, w=1.5))
        m = math.radians(90 - (t0 + t1) / 2); cx, cy = math.cos(m), math.sin(m)
        h = 'e' if cx > .35 else 'w' if cx < -.35 else ''
        v = 'n' if cy > .35 else 's' if cy < -.35 else ''
        dr = (v + h) or ('n' if cy > 0 else 's')
        d.append(T((1.05 * cx, 1.05 * cy), nom, dr))
        t0 = t1
    f = dict(ax=list(ax), axes=0, w=430, h=270, d=d)
    if cap: f['cap'] = cap
    return f
put('S1.2', [pie([('Renouvelables', 22, '#8fd19e'), ('Hydroélectricité', 25, '#8ecae6'), ('Nucléaire', 14, '#ffe08a'),
                  ('Gaz naturel', 87, '#b794f4'), ('Pétrole', 112, '#d9b99b'), ('Charbon', 100, '#6b7280')],
                 cap='Consommation mondiale en énergie primaire en 2021 : 165 417 TWh')],
    "Diagramme circulaire de la consommation mondiale d'énergie primaire : charbon, pétrole, gaz naturel, nucléaire, hydroélectricité, renouvelables")

rap = [(1990, 2.3), (1992, 2.6), (1993, 2.2), (1994, 2.6), (1996, 2.5), (1998, 3.5), (2000, 3.1), (2001, 3.8), (2002, 3.2), (2003, 2.6),
       (2004, 2.7), (2005, 2.8), (2006, 3.5), (2007, 3.2), (2009, 4.1), (2010, 2.7), (2012, 2.2), (2015, 1.8), (2017, 2.4), (2018, 2.1)]
put('S1.3', [dict(ml=60, ax=[1989, 2019, 0, 0.00045], s=[2, 0.0001], g=[2, 0.00005], xt=0, yl='Fréquence du mot (en %)', xl='Année',
                  d=[C([(x, v * 1e-4) for x, v in rap], 'g')] + [T((x, 0), str(x), 's') for x in range(1990, 2019, 4)]
                     + [T((2014, 0.00023), 'rap', 'n', 'g')])],
    "Courbe de la fréquence du mot « rap » dans des livres français de 1990 à 2018")

cr2 = lambda x: round(341.67 * x - 8.333 * x * x)
put('S1.4', [dict(ml=48, ax=[0, 20, 0, 4000], s=[5, 1000], g=[1, 500], xl='Temps (en minutes)', yl='Distance (en m)',
                  d=[M((x, 250 * x), c='b') for x in range(1, 17)] + [M((x, cr2(x)), c='o') for x in range(1, 17)]
                     + [M((0.8, 3800), c='b'), T((1.2, 3800), 'Coureur 1', 'e'), M((0.8, 3450), c='o'), T((1.2, 3450), 'Coureur 2', 'e')])],
    "Nuage de points : distance parcourue par deux coureurs en fonction du temps, de 1 à 16 minutes")

def serie(ctrl, jit, lo=None, hi=None, ph=0.0):
    out = []
    for dday in range(92):
        for (a, va), (b, vb) in zip(ctrl, ctrl[1:]):
            if a <= dday <= b: base = va + (vb - va) * (dday - a) / (b - a); break
        v = base + jit * math.sin(dday * 2.3 + ph) * .6 + jit * math.sin(dday * 5.1 + ph) * .4
        if lo is not None: v = max(lo, v)
        if hi is not None: v = min(hi, v)
        out.append((dday, round(v)))
    return out
vern = serie([(0, 165), (8, 170), (15, 200), (22, 260), (30, 326), (36, 280), (44, 220), (50, 195), (56, 240), (60, 280), (65, 306), (70, 270), (76, 240), (82, 226), (91, 216)], 8, 160, 330)
alfo = serie([(0, 70), (8, 68), (15, 95), (22, 130), (30, 176), (36, 140), (44, 112), (50, 96), (56, 102), (60, 120), (65, 130), (70, 116), (76, 106), (82, 96), (91, 100)], 6, 65, 180)
alfo = [(x, min(140, max(90, v)) if x >= 45 else v) for x, v in alfo]
dates = ['21/09', '06/10', '21/10', '05/11', '20/11', '05/12', '20/12']
put('S1.5', [dict(ax=[-2, 92, 50, 350], s=[15, 50], g=[15, 25], xt=0, yl='Débit (m³/s)',
                  d=[M(p, c='b', r=2.4) for p in vern] + [M(p, c='o', r=2.4) for p in alfo]
                     + [T((k * 15, 50), dt, 's') for k, dt in enumerate(dates)]
                     + [M((3, 335), c='b'), T((5, 335), 'Vernon', 'e'), M((3, 308), c='o'), T((5, 308), 'Alfortville', 'e')])],
    "Nuage de points : débits de la Seine à Vernon et à Alfortville du 21 septembre au 20 décembre 2022")

# ---------- S2 / F3 / P2 : tableaux et fréquences cumulées ----------
put('S2.2', [dict(ax=[0, 160, 0, 100], s=[16, 10], xl='Taille (en mm)', yl='Fréquences cumulées croissantes (en %)',
                  d=[P([(0, 0), (56, 11), (59, 13), (66, 25), (75, 39), (82, 53), (87, 61), (105, 82), (160, 100)], 'b')])],
    "Polygone des fréquences cumulées croissantes des tailles de haricots, de 0 à 160 mm")
put('S2.3', [dict(tb=[["Scores", "$1$", "$2$", "$3$", "$4$"], ["Nombre d'apparitions", "$51$", "$54$", "$46$", "$49$"]])], "Tableau des effectifs")
sgn = lambda a: dict(tb=[["$x$", "$-\\infty$", "", "$%s$" % a, "", "$+\\infty$"], ["$f(x)$", "", "$-$", "$0$", "$+$", ""]])
put('F3.2', [sgn(4)], "Tableau de signes de f")
put('F3.5', [sgn(-2)], "Tableau de signes de f")
def mini(p, q, cap):
    return dict(ax=[-3, 3, -3, 3], s=[100, 100], g=[100, 100], o=1, w=130, h=130, ml=8, xt=0, yt=0, cap=cap,
                d=[L(p, q, 'b'), T((0, 0), 'O', 'sw')])
put('F3.3', [mini((-1.25, 0), (0, 1.5), 'a'), mini((0, -1.5), (1.25, 0), 'b'), mini((0, 1.5), (1.25, 0), 'c'), mini((0, -1.5), (-1.25, 0), 'd')],
    "Quatre repères sans graduations contenant chacun une droite")
put('P2-S4.1', [dict(tb=[["Numéro de la face", "$1$", "$2$", "$3$", "$4$"], ["Probabilité", "$0,2$", "$0,3$", "$\\frac{1}{5}$", "$x$"]])],
    "Tableau de la loi de probabilité du dé")

# ---------- S3 : boîtes à moustaches ----------
def hbox(ax, mn, q1, md, q3, mx, y0=.8, y1=2.2):
    ym = (y0 + y1) / 2
    return [P([(q1, y0), (q3, y0), (q3, y1), (q1, y1)], 'b', z=1, f='b', fo=.22), P([(md, y0), (md, y1)], 'r', w=3.2),
            P([(mn, ym), (q1, ym)], 'b'), P([(q3, ym), (mx, ym)], 'b'), P([(mn, ym - .35), (mn, ym + .35)], 'b'), P([(mx, ym - .35), (mx, ym + .35)], 'b')]
put('S3.1', [dict(ax=[-1, 15, 0, 3], s=[1, 1], ny=1, h=120, xl='Nombre de SMS', d=hbox(None, 0, 4, 6, 10, 13))],
    "Boîte à moustaches horizontale graduée de 0 à 14")
bl, br = 11.4, 10.5
put('S3.4', [dict(ax=[8, 44, 0, 5.2], s=[2, 1], lab=[2, 1], ny=1, h=200, xl='Salaire (en k€)',
                  d=hbox(None, 11.4, 14.8, 19.7, 28.6, 42.2, 3.0, 4.0) + hbox(None, 10.5, 12.5, 15.7, 20.5, 28, 1.0, 2.0)
                     + [T((8.3, 4.55), 'Île-de-France', 'e'), T((8.3, 2.55), 'Hors Île-de-France', 'e')]),
              dict(tb=[["", "Île-de-France", "Hors Île-de-France"], ["Min", "$11,4$", "$10,5$"], ["$Q_1$", "$14,8$", "$12,5$"],
                       ["Médiane", "$19,7$", "$15,7$"], ["$Q_3$", "$28,6$", "$20,5$"], ["Max", "$42,2$", "$28$"]])],
    "Deux boîtes à moustaches des salaires annuels, en Île-de-France et hors Île-de-France, avec leurs valeurs")

def vbox(x, mn, q1, md, q3, mx, w=.3, col='#8a8f98'):
    return [P([(x - w, q1), (x + w, q1), (x + w, q3), (x - w, q3)], col, z=1, f=col, fo=.45), P([(x - w, md), (x + w, md)], 'r', w=3.2),
            P([(x, mn), (x, q1)], col), P([(x, q3), (x, mx)], col), P([(x - w / 2, mn), (x + w / 2, mn)], col), P([(x - w / 2, mx), (x + w / 2, mx)], col)]
put('S3.5', [dict(ml=50, ax=[0, 3, 800, 2800], s=[1, 200], nx=1, w=300, h=300, yl='Salaire (en €)',
                  d=vbox(1, 1300, 1400, 1700, 1900, 2100) + vbox(2, 1200, 1600, 1700, 2000, 2300)
                     + [T((1, 800), 'E_1', 's'), T((2, 800), 'E_2', 's')])],
    "Deux boîtes à moustaches verticales des salaires dans les entreprises E1 et E2")

# ---------- F4 : courbe avec points marqués ----------
pf = [(-3, -2), (-2, 0), (-1, -1), (0, -4), (2, 0), (3, 1), (4, 2), (5, 3), (6, 2)]
put('F4.2', [dict(ax=[-3, 6, -4, 3], s=[1, 1], o=1, d=[C(pf, 'b')] + [M(p) for p in pf] + [T((5.4, 1.3), 'C_f', 'e', 'b')])],
    "Courbe d'une fonction f sur [−3 ; 6], repère quadrillé")

put('F4.4', F['F4.2']['f'], "Courbe d'une fonction f sur [−3 ; 6], repère quadrillé")
p5 = [(-4, -1), (-3, 0), (-2, 1), (-1, 0), (0, -1), (2, -2), (3, -3), (4, -2), (5, -1)]
put('F4.5', [dict(ax=[-4, 5, -3, 1], s=[1, 1], o=1, d=[C(p5, 'b')] + [M(p) for p in p5] + [T((4.2, -0.4), 'C_f', 'e', 'b')])],
    "Courbe d'une fonction f sur [−4 ; 5], repère quadrillé")

# ---------- questions reprises avec formulation corrigée (voir _note de la clé) ----------
put('F4.3', F['F4.2']['f'], "Courbe d'une fonction f sur [−3 ; 6], repère quadrillé")
p6 = [(-6, -3), (-5, -2), (-4, -1), (-3, 0), (-2, -1), (0, -2), (1, -3), (2, -4), (3, -3), (4, -2)]
put('F4.1', [dict(ax=[-6, 4, -4.5, 0.5], s=[1, 1], o=1, d=[C(p6, 'b')] + [M(p) for p in p6] + [T((-5.7, -3.5), 'C_f', 'e', 'b')])],
    "Courbe d'une fonction f sur [−6 ; 4], repère quadrillé")
put('S3.2', [dict(ax=[-1, 21, 0, 3], s=[1, 1], ny=1, h=120, xl='Note (sur 20)', d=hbox(None, 3, 5, 9, 15, 17))],
    "Boîte à moustaches horizontale des notes, graduée de 0 à 20")
put('S3.3', [dict(ml=50, ax=[0, 3, 800, 3000], s=[1, 200], nx=1, w=300, h=300, yl='Salaire (en €)',
                  d=vbox(1, 900, 1000, 1250, 1550, 2130) + vbox(2, 1000, 1100, 1550, 1700, 2830)
                     + [T((1, 800), 'F', 's'), T((2, 800), 'H', 's')])],
    "Deux boîtes à moustaches verticales des salaires des femmes (F) et des hommes (H)")
put('S4.1', [dict(ml=44, ax=[2015.5, 2020.5, 60, 90], s=[1, 5], g=[1, 5], xt=0, xl='Année', yl="Chiffre d'affaires (en milliers d'euros)",
                  d=[C([(2016, 70), (2017, 75), (2018, 78), (2019, 72), (2020, 85)], 'g')] + [M(p, c='g') for p in [(2016, 70), (2017, 75), (2018, 78), (2019, 72), (2020, 85)]]
                     + [T((y, 60), str(y), 's') for y in range(2016, 2021)])],
    "Courbe du chiffre d'affaires de 2016 à 2020 ; l'axe vertical commence à 60")
put('S1.1', [dict(ax=[-0.4, 2.9, 0, 32], s=[0.5, 10], g=[0.5, 5], xl="Quantité d'eau bue (en L) par jour", yl='Nombre de personnes',
                  d=bars([0, .5, 1, 1.5, 2, 2.5], [5, 10, 25, 20, 15, 5], '#4caf50', .4))],
    "Diagramme en bâtons : nombre de personnes selon la quantité d'eau bue par jour")
put('S4.5', [dict(ax=[0.4, 4.6, 0, 0.47], s=[1, 0.1], g=[1, 0.05], xt=0, xl="Nombre d'hospitalisations", yl='Fréquence',
                  d=bars([1, 2, 3, 4], [.42, .30, .18, .10], '#9aa0a6', 1) + [T((i + 1, v), lab, 'n') for i, (v, lab) in enumerate([(.42, '0,42'), (.30, '0,30'), (.18, '0,18'), (.10, '0,10')])]
                     + [T((i + 1, 0), str(i), 's') for i in range(4)])],
    "Diagramme en barres contiguës des fréquences du nombre d'hospitalisations")

# ---------- S4 : diagrammes ----------
put('S4.2', [pie([('11 ans', 270, '#a8e0a0'), ('Moins de 11 ans', 18, '#ffe08a'), ('Plus de 11 ans', 72, '#7a3db8')])],
    "Diagramme circulaire de l'âge de 120 élèves de 6ème : 11 ans, moins de 11 ans, plus de 11 ans")
put('S4.3', [dict(ax=[0, 5, 0, 350], s=[1, 50], g=[5, 50], xt=0, h=250, yl='Effectif',
                  d=bars([1, 2, 3, 4], [123, 321, 234, 88], '#8a8f98') + [T((i + 1, 0), n, 's') for i, n in enumerate(['Rouge', 'Bleu', 'Jaune', 'Vert'])])],
    "Diagramme en barres : rouge, bleu, jaune, vert")
put('S4.4', [dict(ax=[0, 8, 0, 7], s=[1, 1], xl='Masse du colis (en kg)', yl='Effectif', h=260, d=bars(range(1, 8), [3, 5, 6, 5, 2, 2, 1], 'b'))],
    "Diagramme en barres des masses de colis de 1 à 7 kg")

if __name__ == '__main__':
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'automatismes_figures.json')
    json.dump(F, open(dest, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('%d questions illustrées → %s (%d Ko)' % (len(F), dest, os.path.getsize(dest) // 1024))
