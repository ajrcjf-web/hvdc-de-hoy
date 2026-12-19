import pymupdf as fitz, re, sys, os
src,prefix,out=sys.argv[1],sys.argv[2],sys.argv[3]
os.makedirs(out,exist_ok=True)
d=fitz.open(src)
for pno in range(len(d)):
    p=d[pno]
    blocks=p.get_text('dict')['blocks']
    lines=[]
    for b in blocks:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']); sz=max(s['size'] for s in l['spans'])
            lines.append((fitz.Rect(l['bbox']),t,sz))
    caps=[(r,t) for r,t,sz in lines if re.match(r'Figura %s\.\d+\.'%prefix,t.strip()) and sz>=8.9]
    draws=[fitz.Rect(dr['rect']) for dr in p.get_drawings()]
    for cr,t in caps:
        num=re.match(r'Figura (\d+\.\d+)\.',t.strip()).group(1)
        # body text lines (size>=9.4) above caption
        above=[r for r,tt,sz in lines if sz>=8.9 and r.y1<=cr.y0-1 and r.y0>40]
        top=max([r.y1 for r in above],default=40)
        # also previous caption
        reg=fitz.Rect(0,top+1,p.rect.width,cr.y0-1)
        items=[r for r in draws if r.intersects(reg) and r.y0>=top-0.5 and r.y1<=cr.y0+0.5]
        items+=[r for r,tt,sz in lines if sz<8.9 and r.y0>=top and r.y1<=cr.y0 and r.y0>40]
        bb=fitz.Rect(items[0])
        for r in items[1:]: bb|=r
        bb=fitz.Rect(bb.x0-1,bb.y0-1,bb.x1+1,bb.y1+1)
        nd=fitz.open(); np_=nd.new_page(width=bb.width,height=bb.height)
        np_.show_pdf_page(np_.rect,d,pno,clip=bb)
        svg=np_.get_svg_image(text_as_path=True)
        open(f'{out}/{num}.svg','w').write(svg)
        print(num,pno+1,[round(x) for x in bb],round(bb.width/476.9*100,1))
