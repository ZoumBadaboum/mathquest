#!/usr/bin/env python3
"""Génère content/figures.json : les figures (graphiques, schémas) des QCM et exos types bac.
Le moteur de rendu SVG est dans index.html (section « Figures »). Ici on ne décrit que les DONNÉES.
Les clés sont les ids de content/qcm_bac.json et content/exos_bac.json ; la valeur est la liste des
figures, dans l'ordre d'apparition des blocs « [Description …] » de l'énoncé.

Usage : python tools/make_figures.py

Format d'une figure :
  ax=[xmin,xmax,ymin,ymax]  fenêtre          s=[pasX,pasY]  graduations       lab=[kx,ky] un label sur k
  g=[gx,gy]  pas du quadrillage              o=1  repère orthonormé            axes=0  pas d'axes (géométrie)
  xl / yl  titres des axes                   d=[éléments]
Éléments (k) :
  C  courbe lissée passant par p=[[x,y(,pente)],…]   L  droite par 2 points p=[[..],[..]]   V/H  droite x=… / y=…
  P  polyligne (z=1 fermée, f=remplissage)           O  cercle c,r                         A  arc/secteur c,r,a=[deg,deg],sec=1
  M  point p, t=nom, d=direction, m='x' pour une croix   T  texte p,t
  couleur c : r b g v p o y k (col pour O et A, où c = centre) ; dash=1 pointillé ; w épaisseur ; f remplissage ; t='C_f' (indice avec _)
"""
import json, math, os

def pts(f, a, b, n=160):
    return [[round(a + (b - a) * i / n, 4), round(f(a + (b - a) * i / n), 4)] for i in range(n + 1)]

def L(p, q, c='r', **kw): return dict(k='L', p=[list(p), list(q)], c=c, **kw)
def C(p, c='r', **kw):    return dict(k='C', p=[list(x) for x in p], c=c, **kw)
def P(p, c='r', **kw):    return dict(k='P', p=[list(x) for x in p], c=c, **kw)
def M(p, t=None, d='ne', m=None, c='k'):
    e = dict(k='M', p=list(p), d=d, c=c)
    if t: e['t'] = t
    if m: e['m'] = m
    return e
def T(p, t, d='ne', c='k'): return dict(k='T', p=list(p), t=t, d=d, c=c)

F = {}

# ---------- QCM ----------
F['A1q6'] = [dict(ax=[-1, 4, 0, 40], s=[1, 10], d=[L((0, 30), (3, 0)), M((0, 30), m='x'), M((3, 0), m='x')])]
F['A3q2'] = [dict(ax=[-3, 5, -3, 5], s=[1, 1], g=[.5, .5], o=1,
                  d=[L((0, 2), (2, 0)), T((3.3, -1.3), '(Δ)', 'ne', 'r'),
                     M((0, 0), 'O', 'se'), M((1, 0), 'I', 'ne', 'x'), M((0, 1), 'J', 'ne', 'x')])]
F['A4q7'] = [dict(ax=[-10, 10, -10, 10], s=[1, 1], lab=[2, 2], o=1, d=[L((0, -1), (2, 2))])]
F['A4q10'] = [dict(ax=[-5, 7, -4, 4], s=[1, 1], o=0,
                   d=[C([(-3, -4), (-2, 1), (-1.5, 1.3), (-1, 1), (1, -1.6), (2, -1), (3, 1), (4.2, 2.8), (5, 1), (5.7, -4)]),
                      T((4.3, 2.9), 'C_f', 'ne', 'r')])]
F['A5q3'] = [dict(ax=[-5, 9, -3, 3], s=[1, 1],
                  d=[C([(-5, 3), (-3, 0), (-1, -2), (2, 0), (4, 2), (6, 0), (9, -2)])])]
F['A6q5'] = [dict(ax=[-3, 3, -3, 3], s=[1, 1], g=[.25, .25], o=1,
                  d=[P(pts(lambda x: 1 / x, .3, 3, 200), 'r'), P(pts(lambda x: 1 / x, -3, -.3, 200), 'r')])]
F['A6q7'] = [dict(ax=[-2, 9, 0, 6], s=[1, 1],
                  d=[L((2, 4), (7, 1)), M((2, 4), m='x'), M((7, 1), m='x'), T((7.4, 0.9), '(d)', 'ne', 'r')])]
F['A7q1'] = [dict(ax=[-5, 4, -5, 6], s=[1, 1],
                  d=[L((0, -1), (1, -1), 'b'), T((-4.9, -1.1), 'y = −1', 'se', 'b'),
                     C([(-5, -2), (-4.6, -1), (-2.7, 5.6), (0, 3), (1, 1), (1.5, -1), (2.7, -4.5), (3.5, -1), (4, 2)])])]
F['A7q3'] = [dict(ax=[0, 8, -1, 3], s=[1, 1], g=[1, .2],
                  d=[L((0, 2), (6, 0)), M((0, 2), m='x'), M((3, 1), m='x'), M((6, 0), m='x')])]
F['A7q6'] = [dict(ax=[-2, 4, -2, 3], s=[1, 1], o=1,
                  d=[P(pts(lambda x: .5 * (x - 1) ** 2 - 2, -1.9, 3.9), 'b'), L((-2, 2.5), (2, -1.5), 'r'),
                     T((-0.9, 1.45), 'C_f', 'ne', 'r'), T((3.55, 0.55), 'C_g', 'e', 'b')])]
F['B1q4'] = [dict(ax=[-8, 8, -4, 7], s=[1, 1], o=1,
                  d=[dict(k='V', x=3, c='r'), L((0, 0), (1, -1), 'g'), dict(k='H', y=3, c='v'), L((0, 1), (-1, 0), 'p'),
                     T((3, 6.2), 'D_1', 'e', 'r'), T((-5.4, 5.4), 'D_2', 'ne', 'g'),
                     T((-7.7, 3), 'D_3', 'n', 'v'), T((5.0, 5.95), 'D_4', 'se', 'p')])]
F['B2q5'] = [dict(ax=[-4, 10, 0, 30], s=[1, 5],
                  d=[C([(-4, 15), (-3.2, 10), (-2, 5), (-1.2, 10), (0, 25), (0.8, 30), (3, 15), (6.5, 26), (8, 10), (9, 2.5), (9.7, 10), (10, 15)]),
                     T((6.5, 26.4), 'C', 'n', 'r')])]
F['B3q4'] = [dict(ax=[-2, 7, -1, 3], s=[1, 1], o=1, d=[L((0, 3), (6, 0))])]
F['B4q3'] = [dict(ax=[-4, 6, -2, 5], s=[1, 1],
                  d=[C([(-4, -1), (-2, 3), (-0.5, 4.5), (1, 3), (3.5, -1.4), (5, 3)]), T((4.2, 4.0), 'C_f', 'ne', 'r')])]
F['B5q4'] = [dict(ax=[-1, 7, -2, 5], s=[1, 1], g=[.5, .5], o=1,
                  d=[L((0, -2), (2, 0), 'b'), T((5.2, 3.4), '(d)', 'ne', 'b')])]

# ---------- Exercices ----------
F['A1e2'] = [dict(ax=[0, 24, 0, 10], s=[1, 1], g=[.5, .5], lab=[2, 1], h=300,
                  xl='Horaire de la journée', yl='Puissance électrique (en kW)',
                  d=[C([(0, 0), (5, 0), (8, 1), (10, 4), (11, 6), (13, 8), (15, 6), (16, 4), (18, 1), (21, 0), (24, 0)]),
                     T((13.3, 8.2), 'C_f', 'ne', 'r')])]

def tree_svg():
    """Trois arbres : année 0, 1, 2 (le tronc, puis chaque branche se divise en 2 chaque année)."""
    out = ['<svg viewBox="0 0 520 200" width="520" style="max-width:100%;height:auto" aria-hidden="true" fill="none" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round">']
    def branch(x, y, ang, ln, depth, shrink=.72):
        x2, y2 = x + ln * math.sin(ang), y - ln * math.cos(ang)
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x, y, x2, y2))
        if depth > 0:
            for da in (-.5, .5): branch(x2, y2, ang + da, ln * shrink, depth - 1, shrink)
    for i, yr in enumerate((0, 1, 2)):
        cx = 90 + 170 * i
        out.append('<line x1="%d" y1="170" x2="%d" y2="130"/>' % (cx, cx))   # tronc
        for da in (-.5, .5): branch(cx, 130, da, 55, yr, .68)
        out.append('<text x="%d" y="192" text-anchor="middle" fill="var(--ink)" stroke="none" font-size="13">Année %d</text>' % (cx, yr))
    out.append('</svg>')
    return ''.join(out)
F['A2e1'] = [dict(svg=tree_svg())]

F['A2e3'] = [dict(ax=[0, 7, 0, 50], s=[1, 10],
                  d=[P(pts(lambda x: 9 / x + 4 * x + 7, .17, 7, 300), 'r'), L((1, 20), (3, 10), 'b'),
                     M((1, 20), 'A', 'ne'), M((3, 10), 'B', 'ne'),
                     T((6.1, 35.5), 'C_f', 'ne', 'r'), T((3.9, 6.5), 'T_A', 'ne', 'b')])]
F['A3e3'] = [dict(ax=[-.3, 4.6, -.4, 3.5], s=[1, 1], o=1,
                  d=[M((1, 0), 'K', 'n'), M((4, 0), 'P', 'n'), M((2.3, 3), 'M', 'n')])]
F['A4e1'] = [dict(ax=[-2, 6, -9, 12], s=[1, 3],
                  d=[P(pts(lambda x: (x - 3) ** 2 * math.exp(x), -2, 4.5, 400), 'r'),
                     P(pts(lambda x: (x - 1) * (x - 3) * math.exp(x), -2, 4.5, 400), 'b'),
                     T((1.1, 10.9), 'C', 'ne', 'r'), T((-1.7, 2.6), "C'", 'ne', 'b')])]

# cartes horizontales : de l'apex d'un triangle à l'apex du suivant
def card_house(N=3, w=2.0, h=1.8):
    d = []
    for k in range(N):
        n = N - k; y = k * h; x0 = -(n - 1) * w / 2
        for i in range(n):
            cx = x0 + i * w
            d.append(P([(cx - w / 2, y), (cx, y + h), (cx + w / 2, y)], 'k', w=3))
        for i in range(n - 1):
            cx = x0 + i * w
            d.append(P([(cx, y + h), (cx + w, y + h)], 'y', w=3.5))
    d.append(P([(-N * w / 2 - .4, 0), (N * w / 2 + .4, 0)], 'k', w=1.5))
    return d
F['A4e2'] = [dict(ax=[-3.6, 3.6, -.3, 5.8], axes=0, o=1, d=card_house())]

F['A4e3'] = [dict(ax=[-.8, 5.8, -.9, 10.9], s=[1, 1], o=1,
                  d=[P([(0, 0), (0, 10), (5, 10), (5, 0)], 'k', z=1, w=2.2),
                     P([(0, 3), (4, 0), (5, 6)], 'r', w=2.2),
                     M((0, 0), 'O', 'ne'), M((0, 10), 'A', 'ne'), M((5, 10), 'B', 'ne'), M((5, 0), 'C', 'ne'),
                     M((0, 3), 'D', 'ne'), M((5, 6), 'E', 'ne'), M((4, 0), 'F', 'ne')])]
F['A6e2'] = [dict(ax=[-3, 3, 0, 4], s=[1, 1], o=1,
                  d=[C([(-2, 0), (-1, 1.35, 0), (0, 1, -.5)], 'r'), P(pts(lambda x: .5 * x * x - .5 * x + 1, 0, 3, 120), 'b'),
                     M((0, 1), 'M', 'nw'), T((-1.9, 0.9), 'C_f', 'ne', 'r'), T((2.1, 2.7), 'C_g', 'nw', 'b')])]
F['A7e1'] = [dict(ax=[0, 9, 1000, 1110], s=[1, 10], h=300,
                  d=[P([(0, 1100), (9, 1010)], 'r'), M((8, 1020), m='x'), T((1.2, 1089), 'C_f', 'ne', 'r')])]
F['A7e2'] = [
    dict(ax=[-1, 6.9, -2, 4], s=[1, 1], o=1,
         d=[dict(k='O', c=[3, 1], r=3, col='r'), M((3, 1), 'A', 'ne'), M((6, .5), 'B', 'e')]),
    dict(ax=[-1, 10, -1, 3], s=[1, 1], o=1,
         d=[P(pts(lambda x: 3 / x, .95, 10, 200), 'r'), M((3, 1), 'A', 'ne'), M((6, .5), 'B', 'ne'), M((4, 2), 'D', 'ne'),
            T((1.3, 2.35), 'H', 'ne', 'r')])]
F['B2e2'] = [dict(ax=[-.7, 4.7, -.7, 3.7], axes=0, o=1,
                  d=[P([(0, 0), (4, 0), (4, 3), (0, 3)], 'k', z=1, w=2.2),
                     M((0, 0), 'A', 'sw'), M((4, 0), 'B', 'se'), M((4, 3), 'C', 'ne'), M((0, 3), 'D', 'nw'),
                     M((3, 0), 'K', 's'), M((4, 2), 'L', 'e')])]

F['B2e3'] = [dict(svg=(
    '<svg viewBox="0 0 320 250" width="320" style="max-width:100%;height:auto" aria-hidden="true" stroke-linejoin="round">'
    '<rect x="0" y="0" width="320" height="250" fill="#dff1ff" stroke="none" opacity=".55"/>'
    '<path d="M0 232 L70 232 L120 150 L150 162 L190 120 L232 168 L262 232 L320 232 V250 H0Z" fill="#8c9aa8" stroke="var(--ink)" stroke-width="2"/>'
    '<path d="M190 120 L176 138 L190 132 L204 140Z" fill="#fff" stroke="none"/>'
    '<line x1="20" y1="232" x2="300" y2="232" stroke="var(--ink)" stroke-width="1.6" stroke-dasharray="6 4"/>'
    '<ellipse cx="190" cy="48" rx="30" ry="36" fill="#e5484d" stroke="var(--ink)" stroke-width="2"/>'
    '<path d="M168 70 Q190 96 212 70" fill="none" stroke="#fff" stroke-width="3"/>'
    '<line x1="170" y1="78" x2="182" y2="98" stroke="var(--ink)"/><line x1="210" y1="78" x2="198" y2="98" stroke="var(--ink)"/>'
    '<rect x="181" y="98" width="18" height="12" fill="#a0652a" stroke="var(--ink)" stroke-width="1.6"/>'
    '<g stroke="var(--ink)" stroke-width="2" fill="var(--ink)"><line x1="262" y1="228" x2="262" y2="112"/>'
    '<path d="M262 106 l-5 12 h10z"/><path d="M262 234 l-5 -12 h10z"/><line x1="200" y1="110" x2="262" y2="110" stroke-dasharray="3 3" stroke-width="1.2"/></g>'
    '<text x="270" y="172" fill="var(--ink)" font-size="15" font-style="italic" stroke="none">f(t)</text>'
    '<text x="12" y="246" fill="var(--ink)" font-size="12" stroke="none">niveau de la mer</text>'
    '</svg>'))]

F['B4e2'] = [
    dict(ax=[-6.2, 6.2, -5.4, 8.6], axes=0, o=1,
         d=[P([(-5, 0), (5, 0), (5, 6), (-5, 6)], 'y', z=1, f='y', w=2.2),
            dict(k='O', c=[0, 7.1], r=.8, col='y', w=2.6),
            dict(k='A', c=[0, 0], r=5, a=[180, 360], col='k', w=2.2, sec=0),
            dict(k='A', c=[0, 0], r=5, a=[233.13, 306.87], col='k', f='y', sec=1, w=2.2)]),
    dict(ax=[-6, 6, -5, 6.6], s=[1, 1], o=1,
         d=[dict(k='O', c=[0, 0], r=5, col='b'), P([(-5, 0), (5, 0), (5, 6), (-5, 6)], 'r', z=1, w=2.2),
            P([(-3, -4), (0, 0), (3, -4)], 'g', w=2.2),
            M((-3, -4), 'A', 'sw'), M((3, -4), 'B', 'se'), M((5, 0), 'C', 'ne'), M((5, 6), 'D', 'ne'), M((-5, 6), 'E', 'nw'),
            M((-5, 0), 'F', 'nw'), M((0, 0), 'O', 'ne')])]
F['B5e3'] = [dict(ax=[-5, 6, -2, 8], s=[1, 1], o=1, d=[])]

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'figures.json')
    json.dump(F, open(out, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('figures :', sum(len(v) for v in F.values()), 'dans', len(F), 'énoncés →', os.path.normpath(out))
