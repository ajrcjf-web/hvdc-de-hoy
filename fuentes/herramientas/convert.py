# Reconstruye las fuentes HTML de un capítulo a partir de su PDF etiquetado (Chrome).
# uso: python3 convert.py <pdf> <N> <dir_salida>
import sys, re, html, os, statistics, collections
import pdfplumber, pymupdf as fitz

src, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.makedirs(out, exist_ok=True)
pdf = pdfplumber.open(src)
mu = fitz.open(src)

# ---------- caracteres por (página, mcid)
chars = collections.defaultdict(list)
untagged = collections.defaultdict(list)
for p in pdf.pages:
    for c in p.chars:
        c['pg'] = p.page_number
        if c.get('mcid') is None:
            untagged[p.page_number].append(c)
        else:
            chars[(p.page_number, c['mcid'])].append(c)

# ---------- enlaces por página
links = collections.defaultdict(list)
for i, pg in enumerate(mu):
    for l in pg.get_links():
        if l.get('uri'):
            links[i + 1].append((fitz.Rect(l['from']), l['uri']))

# ---------- fondos de recuadros por página
def hexc(t):
    return '%02x%02x%02x' % tuple(round(x * 255) for x in t)
BORDER = {'2c7a4b': 'sim', '0b6a8f': 'key2', '5b6876': 'ej'}
boxes = collections.defaultdict(list)   # pg -> [(rect, cls, fill)]
for i, pg in enumerate(mu):
    fills = [(fitz.Rect(d['rect']), hexc(d['fill'])) for d in pg.get_drawings() if d.get('fill') and d['type'] == 'f']
    for r, f in fills:
        if r.width > 250 and r.height > 18 and f not in BORDER and f != 'ffffff':
            # borde izquierdo: rect angosto oscuro con la misma altura
            cls = None
            for r2, f2 in fills:
                if f2 in BORDER and abs(r2.y0 - r.y0) < 2 and abs(r2.y1 - r.y1) < 2 and r2.x0 < r.x0:
                    cls = BORDER[f2]
            boxes[i + 1].append((r, cls or 'key2', f))

def esc(s):
    return html.escape(s, quote=False)

# ---------- render de texto en línea
def leaf_chars(n):
    cs = []
    for pg, m in n.get('mcrs') or []:
        cs += chars.get((pg, m), [])
    return cs

def collect(n):
    """lista de (char, href) en orden"""
    res = []
    if n.get('mcrs'):
        for c in leaf_chars(n):
            res.append((c, None))
    for ch in n.get('children', []):
        sub = collect(ch)
        if ch['type'] == 'Link':
            href = None
            cs = [c for c, _ in sub if c['text'].strip()]
            if cs:
                c0 = cs[len(cs) // 2]
                pt = fitz.Point((c0['x0'] + c0['x1']) / 2, (c0['top'] + c0['bottom']) / 2)
                for r, u in links[c0['pg']]:
                    if r.contains(pt):
                        href = u
            sub = [(c, href) for c, _ in sub]
        res += sub
    return res

def style_of(c, base):
    fn = c['fontname']
    st = set()
    if 'Bold' in fn: st.add('b')
    if 'Italic' in fn or 'Oblique' in fn: st.add('i')
    if 'Mono' in fn: st.add('code')
    if c.get('_sub') is not None:
        st.add('sub' if c['_sub'] else 'sup')
    return st

def render(items):
    if not items: return ''
    sizes = [c['size'] for c, _ in items if c['text'].strip()]
    base = statistics.median(sizes) if sizes else 11
    # bandas de línea: para sub/sup comparar con chars de tamaño normal cercanos
    normal = [c for c, _ in items if c['size'] >= 0.93 * base]
    for c, _ in items:
        c['_sub'] = None
        if c['size'] < 0.9 * base and c['text'].strip():
            near = [x for x in normal if x['pg'] == c['pg'] and abs(x['top'] - c['top']) < base * 1.2]
            if near:
                nb = statistics.median([x['bottom'] for x in near]); nt = statistics.median([x['top'] for x in near])
                if c['bottom'] > nb + 0.8: c['_sub'] = True
                elif c['top'] < nt - 0.8 and c['bottom'] < nb - 0.8: c['_sub'] = False
    out_s = []
    cur = (frozenset(), None)
    buf = ''
    prev = None
    def flush():
        nonlocal buf
        if not buf: return
        st, href = cur
        s = esc(buf)
        for t in ('code', 'sub', 'sup', 'i', 'b'):
            if t in st: s = f'<{t}>{s}</{t}>'
        if href: s = f'<a href="{esc(href)}">{s}</a>'
        out_s.append(s); buf = ''
    for c, href in items:
        t = c['text']
        sep = ''
        if prev is not None:
            newline = (c['pg'] != prev['pg']) or (c['top'] > prev['bottom'] - 1 and c['x0'] < prev['x0'])
            if newline:
                if buf.endswith('\u2010'):
                    buf = buf[:-1]
                elif not buf.endswith(' ') and t != ' ' and not (prev['text'] in '-–' ):
                    sep = ' '
            else:
                gap = c['x0'] - prev['x1']
                if gap > 0.2 * c['size'] and t != ' ' and prev['text'] != ' ':
                    sep = '\u00a0'
        st = frozenset(style_of(c, base)) if t.strip() else cur[0]
        key = (st, href)
        if key != cur:
            # los espacios no cambian estilo
            flush(); cur = key
        buf += sep + t
        prev = c
    flush()
    s = ''.join(out_s)
    s = re.sub(r'</(b|i|sub|sup)>(\s*)<\1>', r'\2', s)
    for _ in range(2):
        s = re.sub(r'<(b|i|sub|sup)>([^<]*?)([ \u00a0]+)</\1>', r'<\1>\2</\1>\3', s)
    s = re.sub(r'\s+', lambda m: ' ' if '\n' in m.group(0) else m.group(0), s)
    return s.strip()

def text(n):
    return ''.join(c['text'] for c, _ in collect(n))

def first_char(n):
    for c, _ in collect(n):
        if c['text'].strip(): return c
    return None

# ---------- etiquetas de recuadros: recuperar mayúsculas/minúsculas
KNOWN = {}
for f in os.listdir('/mnt/user-data/uploads'):
    if f.endswith('.html'):
        for m in re.finditer(r'<span class="t">([^<]+)</span>', open('/mnt/user-data/uploads/' + f, encoding='utf8').read()):
            KNOWN[html.unescape(m.group(1)).upper()] = html.unescape(m.group(1))
ACR = set()
def label_case(s):
    s = s.strip()
    if s in KNOWN: return KNOWN[s]
    words = s.split(' ')
    outw = []
    for i, w in enumerate(words):
        core = re.sub(r'[^\wÁÉÍÓÚÑÜ]', '', w)
        if core in ACR or re.fullmatch(r'[A-Z]{2,}\d*|\d+\w*', core or 'x'):
            outw.append(w if core in ACR else w.lower() if not core.isupper() else w)
        else:
            outw.append(w.lower())
    r = ' '.join(outw)
    return r[:1].upper() + r[1:]

# ---------- caminar el árbol y producir bloques
blocks = []   # dicts: kind, html, pg, y, x
def add(kind, h, n=None, c=None, **kw):
    c = c or (first_char(n) if n else None)
    blocks.append(dict(kind=kind, html=h, pg=c['pg'] if c else 0, y=c['top'] if c else 0,
                       x=c['x0'] if c else 0, c=c, **kw))

def list_kind(n):
    # buscar marcador no etiquetado a la izquierda del primer ítem
    li = next((ch for ch in n.get('children', []) if ch['type'] == 'LI'), None)
    c = first_char(li) if li else None
    if not c: return 'ul'
    ms = [u for u in untagged[c['pg']] if abs(u['top'] - c['top']) < 3 and u['x1'] <= c['x0'] + 1 and c['x0'] - u['x0'] < 30]
    mt = ''.join(u['text'] for u in sorted(ms, key=lambda u: u['x0']))
    return 'ol' if re.search(r'\d', mt) else 'ul'

def walk(n, ctx):
    t = n['type']
    if t in ('H1', 'H2', 'H3', 'H4'):
        add(t.lower(), re.sub(r'</?b>', '', render(collect(n))), n); return
    if t == 'P':
        add('p', render(collect(n)), n); return
    if t == 'L':
        k = list_kind(n)
        items = []
        for li in n.get('children', []):
            if li['type'] != 'LI': continue
            kids = li.get('children', [])
            if any(ch['type'] in ('P', 'L', 'Table') for ch in kids):
                sub = []
                for ch in kids:
                    if ch['type'] == 'L':
                        tmp = blocks[:]; blocks.clear(); walk(ch, ctx); sub += [b['html'] for b in blocks]; blocks[:] = tmp
                    elif ch['type'] == 'P':
                        fc = first_char(ch)
                        sub.append(('<p class="sol">%s</p>' if fc and 'DejaVu' in fc['fontname'] else '<p>%s</p>') % render(collect(ch)))
                    else:
                        sub.append(render(collect(ch)))
                items.append(' '.join(sub))
            else:
                items.append(render(collect(li)))
        plain = [re.sub(r'<[^>]+>', '', it) for it in items]
        if plain and all(re.match(r'\s*\d+\s', x) for x in plain) and not all(re.match(r'\s*\d+\.\s', x) for x in plain):
            k = 'ol class="steps"'; items = [re.sub(r'^\s*\d+\s*', '', it, count=1) for it in items]
        elif plain and all(re.match(r'\s*\d+\.\s', x) for x in plain):
            k = 'ol'; items = [re.sub(r'^\s*(?:<b>)?\d+\.(?:</b>)?\s*', '', it, count=1) for it in items]
        elif plain and all(re.match(r'\s*[•·◦▪–-]\s', x) for x in plain):
            k = 'ul'; items = [re.sub(r'^\s*[•·◦▪–-]\s*', '', it, count=1) for it in items]
        else:
            k = 'ul'
        add('list', '', n, lk=k, items=items); return
    if t == 'Table':
        rows = []
        tcap = [x for x in n.get('children', []) if x['type'] == 'Caption']
        kinds = [x['type'] for x in n.get('children', [])]
        capfirst = bool(tcap) and kinds.index('Caption') < min([kinds.index(k) for k in ('TR', 'THead', 'TBody') if k in kinds] or [99])
        for tr in [x for x in n.get('children', []) if x['type'] == 'TR'] + [y for x in n.get('children', []) if x['type'] in ('THead', 'TBody') for y in x.get('children', []) if y['type'] == 'TR']:
            cells = []
            for cell in tr.get('children', []):
                if cell['type'] in ('TH', 'TD'):
                    c = first_char(cell)
                    cells.append((cell['type'].lower(), render(collect(cell)), c['x0'] if c else None, c['size'] if c else None))
            rows.append(cells)
        add('table', '', n, rows=rows, tcap=render(collect(tcap[0])) if tcap else None, capfirst=capfirst); return
    if t == 'Figure':
        cap = None
        for ch in n.get('children', []):
            if ch['type'] == 'Caption': cap = ch
        if cap is None:
            # buscar caption en profundidad
            def find(x):
                if x['type'] == 'Caption': return x
                for y in x.get('children', []):
                    r = find(y)
                    if r: return r
            cap = find(n)
        ch = render(collect(cap)) if cap else ''
        add('figure', ch, cap or n); return
    # contenedor genérico o hoja
    if n.get('mcrs') or t == 'Link':
        add('leaf', render(collect(n)), n, raw=text(n), node=n); return
    for ch in n.get('children', []):
        walk(ch, ctx)

import structtree
for n in structtree.load(src):
    walk(n, {})

# acrónimos en mayúsculas usados en el cuerpo
for b in blocks:
    for w in re.findall(r'\b[A-Z][A-Z0-9]{1,}\b', re.sub(r'<[^>]+>', '', b.get('html', ''))):
        ACR.add(w)

# ---------- asignar recuadros
def box_of(b):
    c = b['c']
    if not c: return None
    pt = fitz.Point(c['x0'] + 1, (c['top'] + c['bottom']) / 2)
    for i, (r, cls, f) in enumerate(boxes[c['pg']]):
        if r.contains(pt): return (c['pg'], i, cls, f)
    return None
for b in blocks:
    b['box'] = box_of(b) if b['kind'] != 'figure' else None

# ---------- emitir HTML
H = []
i = 0
# portada: bloques en página 1
cov = [b for b in blocks if b['pg'] == 1]
rest = [b for b in blocks if b['pg'] != 1]
kick = next(b for b in cov if b['kind'] == 'leaf' and 'CAPÍTULO' in b['html'].upper())
h1 = next(b for b in cov if b['kind'] == 'h1')
leaves = [b for b in cov if b not in (kick, h1)]
# formula = primer leaf después del h1; sub = p; autor = leaves finales
sub = next((b for b in leaves if b['kind'] == 'p'), None)
ih = cov.index(h1); isub = cov.index(sub) if sub else len(cov)
fl = [b for b in cov[ih + 1:isub] if b['kind'] == 'leaf']
items = []
for g in fl: items += collect(g['node'])
formula = dict(html=render(items), c=fl[0]['c'])
au = [b for b in cov[isub + 1:] if b['kind'] == 'leaf']
fsize = formula['c']['size']
k_txt = re.sub(r'(?i)cap[íi]tulo', 'Capítulo', kick['html'])
k_txt = sys.argv[4] if len(sys.argv) > 4 else 'Capítulo %d · Transmisión HVDC' % N
H.append('<section class="cover">\n  <div class="top">\n    <div class="k">%s</div>\n    <h1>%s</h1>\n    <div class="f" style="font-size:%.1fpt">%s</div>\n    <p class="sub">%s</p>\n  </div>\n  <div class="au">%s<span>%s</span></div>\n</section>\n' % (
    k_txt, h1['html'], fsize, formula['html'], sub['html'] if sub else '', re.sub(r'</?b>','',au[0]['html']), au[1]['html'] if len(au) > 1 else ''))

H.append('\n<section class="chap" style="break-before:page">\n')
cur_box = None
sec_ctx = ''
prev_pg_bottom = {}
figc = 0
j = 0
def close_box():
    global cur_box
    if cur_box is not None:
        H.append('</div>\n'); cur_box = None
while j < len(rest):
    b = rest[j]
    bx = b['box']
    if bx != cur_box:
        close_box()
        if bx is not None:
            cls = bx[2]
            # fondo del recuadro de ecuación clave
            H.append('<div class="box %s">' % cls)
            cur_box = bx
    k = b['kind']
    if k == 'h2':
        if b['html'].strip() == 'Contenido':
            H.append('<h2 class="ct" style="font-size:16pt">Contenido</h2>\n')
            nb = rest[j + 1]
            if nb['kind'] == 'list':
                H.append('<ul class="toc">\n' + ''.join('<li class="s">%s</li>\n' % re.sub(r'^(\d+\.\d) ', r'\1 &nbsp;', it.replace('\u00a0', '&nbsp;')) for it in nb['items']) + '</ul>\n')
                j += 2; continue
        elif H and isinstance(H[-1], str) and H[-1].startswith('<div class="n">'):
            H.append('<h2 class="ct">%s</h2>\n' % b['html'])
        else:
            H.append('<h2>%s</h2>\n' % b['html'])
    elif k in ('h3', 'h4'):
        sec_ctx = re.sub(r'<[^>]+>', '', b['html'])
        H.append('\n<%s>%s</%s>\n' % (k, b['html'], k))
    elif k == 'p':
        c = b['c']; raw = re.sub(r'<[^>]+>', '', b['html'])
        cls = ''
        if c and 'DejaVu' in c['fontname']:
            cls = ' class="sol"'
        elif c and c['size'] < 10.5 and 'Serif' in c['fontname']:
            cls = ' class="small"'
            if re.match(r'Tabla \d+\.\d+\.', raw): cls = ' class="small" style="margin-top:-4pt"'
        elif c and 'DejaVu' in c['fontname']:
            cls = ' class="sol"'
        H.append('<p%s>%s</p>\n' % (cls, b['html']))
    elif k == 'leaf':
        c = b['c']; raw = b['raw'].strip()
        if not raw: j += 1; continue
        if re.fullmatch(r'(?i)cap[íi]tulo \d+', raw):
            H.append('<div class="n">Capítulo %s</div>\n' % re.search(r'\d+', raw).group(0))
        elif c and 'Bold' in c['fontname'] and 'Sans' in c['fontname'] and raw == raw.upper() and c['size'] < 10.5:
            H.append('<span class="t">%s</span>\n' % esc(label_case(raw)))
        elif re.fullmatch(r'\(\d+\.\d+\)', raw):
            # cierra ecuación: el leaf anterior fue la matemática
            grp = []
            while H and isinstance(H[-1], tuple) and H[-1][1]['pg'] == b['pg'] and abs(H[-1][1]['y'] - b['y']) < 22:
                grp.insert(0, H.pop()[1])
            if grp:
                items = []
                for g in grp: items += collect(g['node'])
                m = render(items)
                big = statistics.median([c['size'] for c, _ in items if c['text'].strip()]) >= 13.5
                H.append('<div class="eq%s"><span class="m">%s</span><span class="k">%s</span></div>\n' % (' key' if big else '', m, raw))
            else:
                H.append('<div class="eq"><span class="k">%s</span></div>\n' % raw)
        elif re.fullmatch(r'Capítulo \d+', raw):
            H.append('<div class="n">%s</div>\n' % raw)
        else:
            H.append(('M', b))
    elif k == 'list':
        low = sec_ctx.lower()
        if 'respuestas' in low or 'fuentes' in low:
            H.append('<ol class="ex small">\n')
            tag = 'ol'
        elif 'preguntas' in low:
            H.append('<ol class="ex">\n'); tag = 'ol'
        else:
            H.append('<%s>\n' % b['lk']); tag = b['lk'].split()[0]
        for it in b['items']:
            H.append('<li>%s</li>\n' % it)
        H.append('</%s>\n' % tag)
    elif k == 'table':
        rows = b['rows']
        sz = statistics.median([cl[3] for r in rows for cl in r if cl[0] == 'td' and cl[3]] or [8.8])
        capt = '<p class="small" style="margin-top:-4pt">%s</p>\n' % b['tcap'] if b.get('tcap') else ''
        if b.get('capfirst'): H.append(capt.replace('margin-top:-4pt', 'margin-bottom:-4pt'))
        H.append('<table style="font-size:%.1fpt;line-height:1.3">\n' % sz)
        # anchos de columna por posiciones x de la primera fila
        xs = [cl[2] for cl in rows[0]] if rows else []
        for ri, r in enumerate(rows):
            H.append('<tr>' + ''.join('<%s>%s</%s>' % (cl[0], re.sub(r'</?b>', '', cl[1]) if cl[0] == 'th' else cl[1], cl[0]) for cl in r) + '</tr>\n')
        H.append('</table>\n')
        if not b.get('capfirst'): H.append(capt)
    elif k == 'figure':
        close_box()
        num = re.search(r'Figura (\d+)\.(\d+)', b['html'])
        name = 'f%s_%s' % (num.group(1), num.group(2)) if num else 'fX%d' % j
        cap = re.sub(r'^<b>(Figura \d+\.\d+\.)</b>', r'<b>\1</b>', b['html'])
        H.append('<figure>{{fig:%s}}<figcaption>%s</figcaption></figure>\n' % (name, cap))
    j += 1
close_box()
H.append('</section>\n')
# hojas sueltas consecutivas (mismo renglón) -> un párrafo
HH = []
k2 = 0
while k2 < len(H):
    if isinstance(H[k2], tuple):
        grp = [H[k2][1]]
        while k2 + 1 < len(H) and isinstance(H[k2 + 1], tuple):
            k2 += 1; grp.append(H[k2][1])
        items = []
        for g in grp: items += collect(g['node'])
        HH.append('<!--m-->%s<!--/m-->' % render(items))
    else:
        HH.append(H[k2])
    k2 += 1
s = ''.join(HH)
# leaves sueltos que no fueron ecuaciones: como párrafos
s = re.sub(r'<!--m-->(.*?)<!--/m-->', r'<p>\1</p>\n', s, flags=re.S)
s = s.replace('<!--m-->', '')
# separar en p1 (hasta primer h3), p2, p3 (por h3)
parts = re.split(r'(?=\n<h3>)', s)
p1 = parts[0]; restp = parts[1:]
half = len(restp) // 2
p2 = ''.join(restp[:half]); p3 = ''.join(restp[half:])
if p3.rstrip().endswith('</section>') is False: pass
for i, t in enumerate((p1, p2, p3), 1):
    open(f'{out}/p{i}.html', 'w').write(t)
print('bloques', len(blocks), 'cajas', sum(len(v) for v in boxes.values()))
