# Lector del árbol de estructura de un PDF etiquetado, con la página correcta de cada MCID.
import re
import pymupdf as fitz

def _parse(doc, obj):
    """devuelve objeto python simple de una cadena PDF de pymupdf"""
    return obj

def load(path):
    doc = fitz.open(path)
    pagexref = {doc[i].xref: i + 1 for i in range(len(doc))}
    cat = doc.pdf_catalog()
    t, v = doc.xref_get_key(cat, 'StructTreeRoot')
    root = int(v.split()[0])

    def key(x, k):
        return doc.xref_get_key(x, k)

    def kids_of(xref, pg):
        """lee /K de un objeto (xref) y devuelve lista de items"""
        t, v = key(xref, 'K')
        return parse_k(t, v, xref, pg)

    def parse_k(t, v, owner, pg):
        out = []
        if t == 'int':
            out.append(('mcid', pg, int(v)))
        elif t == 'xref':
            out.append(('ref', int(v.split()[0]), pg))
        elif t == 'array':
            for tok in re.findall(r'\d+ 0 R|<<.*?>>|\d+', v):
                if tok.endswith(' R'):
                    out.append(('ref', int(tok.split()[0]), pg))
                elif tok.startswith('<<'):
                    m = re.search(r'/MCID (\d+)', tok); p = re.search(r'/Pg (\d+) 0 R', tok)
                    if m: out.append(('mcid', pagexref.get(int(p.group(1)), pg) if p else pg, int(m.group(1))))
                else:
                    out.append(('mcid', pg, int(tok)))
        elif t == 'dict':
            m = re.search(r'/MCID (\d+)', v); p = re.search(r'/Pg (\d+) 0 R', v)
            if m: out.append(('mcid', pagexref.get(int(p.group(1)), pg) if p else pg, int(m.group(1))))
        return out

    def node(xref, pg):
        t, v = key(xref, 'Type')
        if v == '/MCR':
            tp, pv = key(xref, 'Pg'); mt, mv = key(xref, 'MCID')
            p = pagexref.get(int(pv.split()[0]), pg) if tp == 'xref' else pg
            return ('mcid', p, int(mv))
        if v == '/OBJR':
            return None
        st, sv = key(xref, 'S')
        typ = sv.lstrip('/') if sv else 'NonStruct'
        tp, pv = key(xref, 'Pg')
        if tp == 'xref': pg = pagexref.get(int(pv.split()[0]), pg)
        n = {'type': typ, 'mcrs': [], 'children': []}
        for it in kids_of(xref, pg):
            if it[0] == 'mcid':
                n['mcrs'].append((it[1], it[2]))
            else:
                c = node(it[1], it[2])
                if c is None: continue
                if isinstance(c, tuple):
                    n['mcrs'].append((c[1], c[2]))
                else:
                    # mantener orden: si ya hay mcrs propios mezclados con hijos, convertirlos en hojas
                    if n['mcrs']:
                        n['children'].append({'type': 'NonStruct', 'mcrs': n['mcrs'], 'children': []}); n['mcrs'] = []
                    n['children'].append(c)
        if n['mcrs'] and n['children']:
            n['children'].append({'type': 'NonStruct', 'mcrs': n['mcrs'], 'children': []}); n['mcrs'] = []
        return n

    top = []
    for it in kids_of(root, None):
        if it[0] == 'ref':
            c = node(it[1], None)
            if c and not isinstance(c, tuple): top.append(c)
    return top
