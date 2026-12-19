# correcciones de la revisión cruzada sobre las fuentes reconstruidas
import re
def edit(n, pairs, regex=False):
    for i in (1, 2, 3):
        f = f'/home/claude/ch{n}/p{i}.html'; s = open(f).read(); o = s
        for a, b in pairs:
            s = re.sub(a, b, s) if regex else s.replace(a, b)
        if s != o: open(f, 'w').write(s)
def count(n, pat):
    return sum(len(re.findall(pat, open(f'/home/claude/ch{n}/p{i}.html').read())) for i in (1, 2, 3))

# 1. remisiones a la estación de ejemplo
edit(4, [('la de la sección 3.3:', 'la de la sección 3.2:'), ('la estudiamos en detalle en la sección 3.3:', 'la estudiamos en detalle en la sección 3.2:')])
# 2. transformador de 1100 MVA y 273 kV
edit(9, [('Un transformador de interfaz de 1000 MVA', 'Un transformador de interfaz de 1100 MVA'),
         ('es de 275 kV entre fases (valor ilustrativo), el valor de cresta fase-tierra es 275 × √2 / √3 ≈ 225 kV. El devanado ve entonces una tensión que oscila entre unos 37 kV y unos 488 kV',
          'es de unos 273 kV entre fases, como en la estación de ejemplo (capítulo 4, sección 4.3), el valor de cresta fase-tierra es 273 × √2 / √3 ≈ 223 kV. El devanado ve entonces una tensión que oscila entre unos 40 kV y unos 485 kV')])
# 3. potencia de cortocircuito de la red B
edit(6, [('potencia de cortocircuito de 15 GVA con toda la red en servicio. Para el bipolo de 2000 MW, el SCR es 15/2 = 7,5: una red fuerte.',
          'potencia de cortocircuito de 10 GVA con toda la red en servicio, como en los capítulos 10 y 11. Para el bipolo de 2000 MW, el SCR es 10/2 = 5: una red fuerte.')])
# 4. figura 8.4: barra de FPT/DPT
edit(8, [('Las duraciones son ilustrativas. La planificación del commissioning',
          'Las duraciones son ilustrativas. La barra de FPT/DPT muestra solo las pruebas formales; el trabajo off-site completo, desde que el software se instala en el hardware, dura de uno a tres años (capítulo 10). La planificación del commissioning')])
# 5. Hällsjön
edit(1, [('Hellsjön', 'Hällsjön')])
# 6. pruebas de protecciones en sitio
edit(8, [('las pruebas de protecciones, en el capítulo 7 (sección 7.14);', 'las pruebas de protecciones, en el capítulo 7 (sección 7.14) y, en sitio, en el capítulo 11;')])
edit(9, [('y en las pruebas de sitio (capítulo 7, sección 7.14).', 'y en las pruebas de sitio (capítulo 7, sección 7.14, y capítulo 11).')])
# 7. TB 697 capítulo 10
edit(5, [('El CIGRE TB 697 (capítulo 10) e IEEE 1378 describen', 'El capítulo 10 del CIGRE TB 697 e IEEE 1378 describen')])
# 8. transformador de interfaz
for n in (4, 6, 7):
    edit(n, [(r'([Tt])ransformador(es)? del convertidor', lambda m: m.group(1) + 'ransformador' + (m.group(2) or '') + ' de interfaz')], regex=True)
edit(4, [('Entre el patio AC y el convertidor está el <b>transformador de interfaz</b> <i>(converter transformer, interface transformer)</i>.',
          'Entre el patio AC y el convertidor está el <b>transformador de interfaz</b> <i>(interface transformer)</i>, también llamado transformador del convertidor <i>(converter transformer)</i>.')])
# 9. reactor de rama
for n in (4, 9):
    edit(n, [(r'([Rr])eactor(es)? de brazo', lambda m: m.group(1) + 'eactor' + (m.group(2) or '') + ' de rama')], regex=True)
# 10. enclavamiento (sin tocar las direcciones #interbloqueo)
for n in (4, 10):
    edit(n, [(r'(?<!#)([Ii])nterbloqueo(s?)', lambda m: ('E' if m.group(1) == 'I' else 'e') + 'nclavamiento' + m.group(2))], regex=True)
# 11. pasatapas del transformador
edit(9, [('en la derivación de prueba del pasamuros,', 'en la derivación de prueba del pasatapas,')])
for n in range(1, 11):
    print(n, 'convertidor:', count(n, r'ransformador(?:es)? del convertidor'), 'brazo:', count(n, r'eactor(?:es)? de brazo'), 'interbloq:', count(n, r'(?<!#)nterbloque'), 'Hellsj:', count(n, 'Hellsj'))
