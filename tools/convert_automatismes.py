#!/usr/bin/env python3
"""Convertit le recueil d'automatismes (markdown) en content/automatismes.json.
Usage : python tools/convert_automatismes.py automatismes.md [tools/automatismes_cles.json]

Le markdown contient les énoncés mais PAS les bonnes réponses. Elles viennent de la clé
tools/automatismes_cles.json :
  { "cles":    { "C1.1": "a", "P2-S3.2": "b", "P2-S2.3": "ac" },   # id -> POSITION de la bonne réponse (a = 1re proposition…) ;
                                                                      # plusieurs lettres = plusieurs bonnes réponses (l'élève doit toutes les cocher)
    "options": { "E1.5": { "d": "$1,07$" },                # (facultatif) corrige une proposition fautive de la source
                 "C4.1": { "e": null } } }                  #   null = retire la proposition parasite
  "enonces": { "S3.1": "…" } remplace l'énoncé du .md (utile quand l'énoncé complet vient d'un autre fichier).
Les graphiques / tableaux viennent de tools/automatismes_figures.json (généré par tools/make_figures_auto.py) : champs f (figures) et fa (description).
Identifiants : <thème>.<numéro dans le thème>. Le thème est son code (« C1 ») ; si le même code revient dans
plusieurs semaines (« P2 »), on ajoute la semaine (« P2-S3 »). La lettre de la clé est la position, pas la lettre
imprimée dans la source (certaines sources numérotent e, f, g, h…).

Une question n'est publiée que si : sa réponse est dans la clé, elle a 2 à 4 propositions toutes différentes, elle n'est
pas tronquée. Sinon elle est ignorée et signalée (⚠) — par ex. les questions qui dépendent d'une figure absente du
fichier ne doivent PAS recevoir de réponse devinée. Les thèmes (« ### CODE - Titre ») sont tous publiés, même sans
question : l'appli les affiche « bientôt ».
"""
import re, sys, json, os, html
from collections import Counter

CITE = re.compile(r'\s*\[cite:[^\]]*\]')
W = re.compile(r'^##\s+Semaine\s+(\d+)')
T = re.compile(r'^###\s+([A-Za-z]+\d*)\s*[-–—]\s*(.+?)\s*$')
Q = re.compile(r'^\s*(\d+)\.\s+(.*\S)\s*$')
O = re.compile(r'^\s*[*-]\s+([a-zA-Z])[.)]\s+(.*\S)\s*$')
OBAD = re.compile(r'^\s*[*-]\s+\S')   # une puce qui n'est pas une proposition lisible = ligne tronquée
SEP = re.compile(r'^\s*(-{3,}|\*{3,})\s*$')

def clean(t):
    t = CITE.sub('', t).replace('<<', '«').replace('>>', '»')
    return html.escape(t.strip(), quote=False)   # « < » dans le LaTeX ne doit pas être pris pour une balise

def parse(md):
    themes, qs, cur, week, th, k = [], [], None, 0, None, 0
    for line in md.split('\n'):
        if m := W.match(line): week = int(m.group(1)); continue
        if m := T.match(line):
            th = dict(k=m.group(1), w=week, t=clean(m.group(2))); themes.append(th); k = 0; cur = None; continue
        if th is None or SEP.match(line) or not line.strip(): continue
        if m := Q.match(line):
            k += 1; cur = dict(th=th, n=k, q=clean(m.group(2)), o=[], bad=False); qs.append(cur); continue
        if cur is None: continue
        if m := O.match(line): cur['o'].append((m.group(1).lower(), clean(m.group(2))))
        elif OBAD.match(line): cur['bad'] = True
        elif not cur['o']: cur['q'] += '<br>' + clean(line)     # suite de l'énoncé (ex. liste de fonctions) avant les propositions
    cnt = Counter(t['k'] for t in themes)
    for t in themes: t['c'] = t['k'] if cnt[t['k']] == 1 else '%s-S%d' % (t['k'], t['w'])
    for q in qs: q['id'] = '%s.%d' % (q['th']['c'], q['n'])
    return themes, qs

def convert(path, keyfile):
    md = open(path, encoding='utf8').read()
    key = json.load(open(keyfile, encoding='utf8')) if os.path.exists(keyfile) else {}
    cles, fix, enon = key.get('cles', {}), key.get('options', {}), key.get('enonces', {})
    figf = os.path.join(os.path.dirname(os.path.abspath(keyfile)), 'automatismes_figures.json')   # généré par make_figures_auto.py
    figs = json.load(open(figf, encoding='utf8')) if os.path.exists(figf) else {}
    themes, qs = parse(md)
    out, rep = [], []
    for q in qs:
        o = dict(q['o'])
        for l, t in fix.get(q['id'], {}).items():
            if t is None: o.pop(l, None)
            else: o[l] = t
        opts = [o[l] for l in o]
        if q['bad']: rep.append((q['id'], 'tronquée / proposition illisible')); continue
        if len(opts) < 2: rep.append((q['id'], 'pas de propositions (figure ?)')); continue
        if len(opts) > 4: rep.append((q['id'], '%d propositions (max 4) : retire la proposition en trop dans "options"' % len(opts))); continue
        if len(set(opts)) != len(opts): rep.append((q['id'], 'propositions en double : %s (corrige-les dans "options")' % opts)); continue
        if q['id'] not in cles: rep.append((q['id'], 'pas de bonne réponse dans la clé (figure manquante ou question ambiguë ?)')); continue
        pos = ['abcd'.find(l) for l in cles[q['id']]]
        if not pos or len(set(pos)) != len(pos) or not all(0 <= p < len(opts) for p in pos): rep.append((q['id'], 'lettre(s) de la clé invalide(s)')); continue
        d = dict(id=q['id'], c=q['th']['c'], n=q['n'], q=html.escape(enon[q['id']], quote=False) if q['id'] in enon else q['q'], o=opts, ok=pos[0] if len(pos) == 1 else sorted(pos))
        if q['id'] in figs: d['f'], d['fa'] = figs[q['id']]['f'], figs[q['id']]['fa']
        out.append(d)
    return dict(themes=[dict(c=t['c'], k=t['k'], w=t['w'], t=t['t']) for t in themes], q=out), rep, len(qs)

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    here = os.path.dirname(os.path.abspath(__file__))
    data, rep, total = convert(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'automatismes_cles.json'))
    dest = os.path.join(here, '..', 'content', 'automatismes.json')
    json.dump(data, open(dest, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('Automatismes : %d questions publiées sur %d lues, %d thèmes → %s' % (len(data['q']), total, len(data['themes']), os.path.normpath(dest)))
    for r in rep: print('  ⚠', *r)
