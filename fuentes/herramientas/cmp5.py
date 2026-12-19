# compara el HTML con el texto del PDF original en orden de lectura (sin rótulos de figuras)
import sys,re,difflib,html,glob
import pymupdf as fitz
n=sys.argv[1]
d=fitz.open(glob.glob(f'/home/claude/hvdc-de-hoy/docs/capitulo-{n}-*.pdf')[0])
parts=[]
for p in d:
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            if l['bbox'][1]<42 or l['bbox'][1]>800: continue
            sz=max(s['size'] for s in l['spans'])
            if sz<8.5: continue
            parts.append(''.join(s['text'] for s in l['spans']))
a=''.join(parts)
s=''.join(open(f'/home/claude/ch{n}/p{i}.html').read() for i in (1,2,3))
s=re.sub(r'\{\{fig:[^}]*\}\}','',s); b=html.unescape(re.sub(r'<[^>]+>','',s))
def norm(t): return re.sub(r'[\W_]+','',t.replace('\u2010','')).lower()
a,b=norm(a),norm(b)
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
k=0
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': continue
    if op=='delete' and re.fullmatch(r'\d{1,2}',a[i1:i2]): continue
    k+=1
    if k<=int(sys.argv[2]): print('  ',op,'ORIG«%s» NUEVO«%s» …%s'%(a[i1:i2][:70],b[j1:j2][:70],a[max(0,i1-30):i1]))
print(f'c{n}: {len(a)} {len(b)} ratio {sm.ratio():.4f} diferencias {k}')
