#!/usr/bin/env python3
"""Convertit les annales (markdown) en content/qcm_bac.json et content/exos_bac.json.
Usage : python tools/convert_annales.py annales1.md [annales2.md ...]   (pip install mistune)"""
import re, sys, json, html, os, mistune

MD = mistune.create_markdown(plugins=['table', 'strikethrough'])
TAG2 = re.compile(r'`2nde`'); TAGC = re.compile(r'`Chapitre : ([^`]+)`'); TAGR = re.compile(r'`Région : ([^`]+)`')
LET = re.compile(r'^\s*(✅\s*)?(?:\*\*)?([a-dA-D])[.)](?:\*\*)?\s*(.*)$', re.S)

def protect(t):
    store = []
    def sub(m): store.append(m.group(0)); return '@@M%d@@' % (len(store) - 1)
    t = re.sub(r'\$\$.+?\$\$', sub, t, flags=re.S)
    t = re.sub(r'\$[^$\n]+?\$', sub, t)
    return t, store

def tree_html(body):
    """Arbre pondéré ASCII (nœuds « proba ── événement ») -> arbre HTML/SVG lisible. None si format inconnu."""
    nodes = []
    for l in body.split('\n'):
        if '──' not in l: continue
        m = re.match(r'^([\s/\\<]*)(.*?)\s*──\s*(.*?)\s*$', l)
        if not m: return None
        pre, prob, lab = m.groups()
        start = len(pre) if prob else l.index('──')
        nodes.append((1 if start <= 5 else 2, prob.strip(), lab.strip()))
    l1 = [n for n in nodes if n[0] == 1]; l2 = [n for n in nodes if n[0] == 2]
    if len(l1) < 1 or len(l2) != 2 * len(l1): return None
    f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
    e = lambda t: html.escape(t, quote=False)
    y2 = [(i + .5) * 100 / len(l2) for i in range(len(l2))]
    y1 = [(y2[2 * j] + y2[2 * j + 1]) / 2 for j in range(len(l1))]
    r0 = sum(y1) / len(y1); X0, X1, X2 = 5, 40, 86
    lines, spans = [], ['<span class="tr" style="left:%s%%;top:%s%%"></span>' % (X0, f(r0))]
    def edge(xa, ya, xb, yb, prob, lab):
        lines.append('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (f(xa), f(ya), f(xb), f(yb)))
        ask = prob in ('', '...', '…')
        spans.append('<span class="tp%s" style="left:%s%%;top:%s%%">%s</span>' % (' ask' if ask else '', f((xa + xb) / 2 + (0 if ask else 0)), f((ya + yb) / 2), '…' if ask else '$' + e(prob) + '$'))
        spans.append('<span class="tn" style="left:%s%%;top:%s%%">$%s$</span>' % (f(xb), f(yb), e(lab)))
    for j, n in enumerate(l1):
        edge(X0, r0, X1, y1[j], n[1], n[2])
        for k in (0, 1): c = l2[2 * j + k]; edge(X1, y1[j], X2, y2[2 * j + k], c[1], c[2])
    return '<div class="ptw"><div class="pt" role="img" aria-label="Arbre pondéré"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">%s</svg>%s</div></div>' % (''.join(lines), ''.join(spans))

def render(t, store):
    h = MD(t.strip())
    def tr(m):
        r = tree_html(html.unescape(m.group(1))) if '──' in m.group(1) else None
        return r or m.group(0)
    h = re.sub(r'<pre><code[^>]*>(.*?)</code></pre>', tr, h, flags=re.S)
    return re.sub(r'@@M(\d+)@@', lambda m: html.escape(store[int(m.group(1))], quote=False), h).strip()

def inline(t, store):
    h = render(t, store)
    m = re.fullmatch(r'<p>(.*)</p>', h, re.S)
    return m.group(1) if m and '<p>' not in m.group(1) else h

def tags(line):
    ch = [c.strip() for g in TAGC.findall(line) for c in g.split('+')]
    return bool(TAG2.search(line)), [c for c in ch if c and c != '…'], (TAGR.findall(line) or [''])[0]

def strip_tags(t):
    return re.sub(r'[ \t]*`(?:2nde|Chapitre : [^`]+|Région : [^`]+)`', '', t)

def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

def parse_options(region):
    lines = region.split('\n'); opts = []
    if any(re.match(r'^\* (✅ )?\*\*[a-dA-D][.)]\*\*', l) for l in lines):
        cur = None
        for l in lines:
            m = re.match(r'^\* (✅ )?\*\*([a-dA-D])[.)]\*\*\s?(.*)$', l)
            if m: cur = {'l': m.group(2).lower(), 'ok': bool(m.group(1)), 't': m.group(3)}; opts.append(cur)
            elif cur is not None: cur['t'] += '\n' + re.sub(r'^  ', '', l)
        return opts
    hdr = None
    for l in lines:
        if not l.startswith('|') or re.match(r'^\|[\s:|-]+\|?\s*$', l): continue
        ps = []
        for c in cells(l):
            m = LET.match(c); ps.append((m.group(2).lower(), bool(m.group(1)), m.group(3).strip()) if m else (None, False, c))
        if all(p[0] for p in ps):
            idx = []
            for p in ps: opts.append({'l': p[0], 'ok': p[1], 't': p[2]}); idx.append(len(opts) - 1)
            hdr = idx if all(not p[2] for p in ps) else None
        elif hdr:
            for j, p in enumerate(ps):
                if j < len(hdr): opts[hdr[j]]['t'] = p[2]
            hdr = None
    return opts

def parse_qcm(block, pid, store_map, report):
    head, _, body = block.partition('\n')
    body = re.split(r'(?m)^(?:#{1,3}\s|-{3,}\s*$)', body, maxsplit=1)[0]  # stop au titre « DEUXIÈME PARTIE » qui suit la dernière question
    n2, ch, reg = tags(head); num = re.search(r'Question (\d+)', head).group(1)
    lines = body.split('\n'); start = None
    for i, l in enumerate(lines):
        if re.match(r'^\* (✅ )?\*\*[a-dA-D][.)]\*\*', l) or (l.startswith('|') and any(LET.match(c) for c in cells(l))):
            start = i; break
    if start is None: report.append((pid, 'pas de propositions')); return None
    stmt, region = '\n'.join(lines[:start]), '\n'.join(lines[start:])
    opts = parse_options(region)
    if len(opts) != 4 or sum(o['ok'] for o in opts) != 1 or any(not o['t'].strip() for o in opts):
        report.append((pid, 'propositions non exploitables (figure ?)')); return None
    return {'id': pid, 'reg': reg, 'n': int(num), 'n2': n2, 'ch': ch, 'q': inline_or_block(stmt, store_map),
            'o': [inline(o['t'], store_map) for o in opts], 'ok': [o['ok'] for o in opts].index(True)}

def inline_or_block(t, store): return render(t, store)

def convert(files):
    qcm, exos, report = [], [], []
    for fi, path in enumerate(files):
        prefix = chr(65 + fi); text = open(path, encoding='utf8').read()
        text, store = protect(text)
        parts = re.split(r'(?m)^## (Sujet \d+ : .*)$', text)
        for k in range(1, len(parts), 2):
            sno = re.search(r'Sujet (\d+)', parts[k]).group(1); label = parts[k].split(':', 1)[1].strip()
            sec = parts[k + 1]; sid = '%s%s' % (prefix, sno)
            m = re.search(r'(?m)^#### Exercice', sec)
            p1, p2 = (sec[:m.start()], sec[m.start():]) if m else (sec, '')
            # --- QCM
            ctx = ''
            for b in re.split(r'(?m)^#### ', p1)[1:]:
                if b.startswith('Questions'):
                    ctx = b.partition('\n')[2].strip(); continue
                if not b.startswith('Question'): continue
                num = re.search(r'Question (\d+)', b).group(1); pid = '%sq%s' % (sid, num)
                q = parse_qcm(b, pid, store, report)
                if q:
                    q['reg'] = q['reg'] or label
                    if ctx and int(num) >= 7: q['q'] = render(ctx, store) + q['q']
                    qcm.append(q)
            # --- Exercices
            for b in re.split(r'(?m)^#### ', p2)[1:]:
                m = re.match(r'Exercice (\d+) \((\d+(?:[.,]\d+)?) points?\)', b)
                if not m: continue
                body = b.partition('\n')[2]
                chs, n2all = [], []
                for l in body.split('\n'):
                    n2, ch, _ = tags(l)
                    for c in ch:
                        if c not in chs: chs.append(c)
                out, corr, lines, i = [], [], body.split('\n'), 0
                while i < len(lines):
                    l = lines[i]
                    if l.startswith('> **Correction'):
                        blk = []
                        while i < len(lines) and lines[i].startswith('>'): blk.append(re.sub(r'^> ?', '', lines[i])); i += 1
                        corr.append('\n'.join(blk)); out += ['', '@@C%d@@' % (len(corr) - 1), '']; continue
                    out.append(l); i += 1
                h = render(strip_tags('\n'.join(out)), store)
                for ci, c in enumerate(corr):
                    ch_html = render(re.sub(r'^\*\*Correction\.\*\*\s*', '', c), store)
                    h = h.replace('<p>@@C%d@@</p>' % ci, '<div class="corr"><button class="btn alt" onclick="tc(this)">Voir la correction</button><div class="cb" hidden>%s</div></div>' % ch_html)
                if '@@C' in h: report.append(('%se%s' % (sid, m.group(1)), 'correction non insérée'))
                first = re.sub(r'<[^>]+>', ' ', re.search(r'<p>(.*?)</p>', h, re.S).group(1)) if '<p>' in h else ''
                first = re.sub(r'\s+', ' ', html.unescape(first)).strip()
                exos.append({'id': '%se%s' % (sid, m.group(1)), 'reg': label, 'n': int(m.group(1)), 'pts': m.group(2), 'ch': chs, 'r': first[:110] + ('…' if len(first) > 110 else ''), 'h': h, 'nc': len(corr)})
    return qcm, exos, report

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    q, e, rep = convert(sys.argv[1:])
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content')
    json.dump(q, open(os.path.join(out, 'qcm_bac.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(e, open(os.path.join(out, 'exos_bac.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('QCM :', len(q), '| exercices :', len(e), '| corrections :', sum(x['nc'] for x in e))
    for r in rep: print('  ⚠', *r)
