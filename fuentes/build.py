# Arma el HTML de un capítulo del libro "HVDC de hoy" a partir de sus fuentes.
# uso (desde la carpeta fuentes/): python3 build.py <carpeta> "<encabezado>" "<título>" mapas/mapN.txt
import re, sys, os, gzip, base64
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d, header, title, mapf = sys.argv[1:5]
css = open('libro.css', encoding='utf8').read().replace('HEADER', header)
body = ''.join(open(f'{d}/p{i}.html', encoding='utf8').read() for i in (1, 2, 3) if os.path.exists(f'{d}/p{i}.html'))
mp = {}
for line in open(mapf, encoding='utf8'):
    if line.strip():
        k, v, w = line.split(); mp[k] = (v, w)
def fig(m):
    n = m.group(1); v, w = mp[n]
    if v.endswith(('.png', '.jpg')):
        mt = 'image/png' if v.endswith('.png') else 'image/jpeg'
        return '<img style="display:block;margin:0 auto;width:%s" src="data:%s;base64,%s">' % (w, mt, base64.b64encode(open(v, 'rb').read()).decode())
    svg = (gzip.open(v, 'rt', encoding='utf8') if v.endswith('.gz') else open(v, encoding='utf8')).read()
    svg = re.sub(r'<\?xml[^>]*>\s*', '', svg)
    pre = n + '_'
    svg = re.sub(r'id="([^"]+)"', lambda m: 'id="' + pre + m.group(1) + '"', svg)
    svg = re.sub(r'url\(#([^)]+)\)', lambda m: 'url(#' + pre + m.group(1) + ')', svg)
    svg = re.sub(r'href="#([^"]+)"', lambda m: 'href="#' + pre + m.group(1) + '"', svg)
    return re.sub(r'<svg ', '<svg style="width:%s" ' % w, svg, count=1)
body = re.sub(r'\{\{fig:(\w+)\}\}', fig, body)
html = f'<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n<meta name="author" content="ing. Angel Rojas">\n<style>{css}</style>\n</head>\n<body>\n{body}\n</body>\n</html>'
open(f'{d}/libro.html', 'w', encoding='utf8').write(html)
print('ok', d)
