INK='#18222d'; MU='#5b6876'; AC='#d9582b'; DC='#2f6bc4'; PU='#6b4fa0'; OK='#2c7a4b'; RED='#c0342b'; GR='#d5dbe1'
FONT="Liberation Sans, Arial, sans-serif"
ARROW=(f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
       f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>')
def esc(t): return str(t).replace('&','&amp;').replace('<','&lt;')
def T(x,y,t,s=10,c=INK,a='start',w=400,extra=''):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{s}" fill="{c}" text-anchor="{a}" font-weight="{w}" {extra}>{esc(t)}</text>'
def L(x1,y1,x2,y2,c=INK,w=1,dash=''):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}/>'
def R(x,y,w,h,c=INK,fill='#fff',sw=1.3,rx=4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'
def box(x,y,w,h,t1,t2='',c=INK,fill='#f4f6f8',s1=10.5,s2=9,t3=''):
    o=R(x,y,w,h,c,fill,1.3,4)
    if t3: o+=T(x+w/2,y+h/2-9,t1,s1,c,'middle',700)+T(x+w/2,y+h/2+5,t2,s2,MU,'middle')+T(x+w/2,y+h/2+17,t3,s2,MU,'middle')
    elif t2: o+=T(x+w/2,y+h/2-2,t1,s1,c,'middle',700)+T(x+w/2,y+h/2+11,t2,s2,MU,'middle')
    else: o+=T(x+w/2,y+h/2+4,t1,s1,c,'middle',700)
    return o
def arr(x1,y1,x2,y2,c=INK,w=1.4): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#ar)"/>'
def save(name,W,H,body,out='fig'):
    import os; os.makedirs(out,exist_ok=True)
    open(f'{out}/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>')
