# Reemplaza un renglón de texto dentro de una figura extraída (SVG con texto en trazos).
# uso: python3 patchfig.py <N> <archivo de parches>
# cada línea del archivo: figura|texto viejo (renglón completo o parte)|texto nuevo del renglón
import sys, re, glob, html
import pymupdf as fitz
N = sys.argv[1]
src = glob.glob(f'/home/claude/hvdc-de-hoy/docs/capitulo-{N}-*.pdf')[0]
d = fitz.open(src)
H = d[0].rect.height
for line in open(sys.argv[2], encoding='utf8'):
    if not line.strip() or line.startswith('#'): continue
    fig, old, new = line.rstrip('\n').split('|')
    path = f'/home/claude/rebuild/fig{N}/{fig}.svg'
    svg = open(path, encoding='utf8').read()
    m = re.search(r'matrix\(1,0,0,-1,(-?[\d.]+),(-?[\d.]+)\)', svg)
    x0 = -float(m.group(1)); y0 = H - float(m.group(2))
    W = float(re.search(r'width="([\d.]+)"', svg).group(1)); Hh = float(re.search(r'height="([\d.]+)"', svg).group(1))
    clip = fitz.Rect(x0, y0, x0 + W, y0 + Hh)
    pno = int(open(f'/tmp/ext{N}.txt').read().split(fig + ' ', 1)[1].split()[0]) - 1
    p = d[pno]
    found = 0
    for b in p.get_text('dict', clip=clip)['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans'])
            if old not in t: continue
            s0 = l['spans'][0]
            bb = fitz.Rect(l['bbox'])
            if not clip.contains(bb): continue
            # color de fondo: muestra a la izquierda y a la derecha del renglón
            pix = p.get_pixmap(clip=fitz.Rect(bb.x0 - 3, bb.y0, bb.x1 + 3, bb.y1), dpi=288)
            cols = [pix.pixel(1, pix.height // 2), pix.pixel(pix.width - 2, pix.height // 2)]
            bg = '#%02x%02x%02x' % cols[0][:3]
            full = new
            col = '#%06x' % s0['color']
            bold = 'Bold' in s0['font']
            ox, oy = s0['origin']
            rect = f'<rect x="{bb.x0 - x0 - 0.6:.2f}" y="{bb.y0 - y0 - 0.3:.2f}" width="{bb.width + 1.2:.2f}" height="{bb.height + 0.6:.2f}" fill="{bg}"/>'
            txt = f'<text x="{ox - x0:.2f}" y="{oy - y0:.2f}" font-family="Liberation Sans, Arial, sans-serif" font-size="{s0["size"]:.2f}" font-weight="{700 if bold else 400}" fill="{col}">{html.escape(full)}</text>'
            svg = svg.replace('</svg>', rect + txt + '</svg>')
            found += 1
    open(path, 'w', encoding='utf8').write(svg)
    print(fig, repr(old), '→', repr(new), 'renglones:', found)
