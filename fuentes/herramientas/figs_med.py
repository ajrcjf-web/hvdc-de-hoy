exec(open('/home/claude/rebuild/helpers.py').read())
# cadena de medición de armónicos
W,H=1000,400; b=ARROW
b+=T(130,24,'Transductor',11,INK,'middle',700)
opts=[('TC convencional','apto hasta unos 10 kHz, error < 3 %',OK,'✓'),('TT inductivo','apto hasta unos 5 kHz, error < 3 %',OK,'✓'),('TT capacitivo','no apto: resonancias < 200 Hz',RED,'✗'),('Divisor capacitivo o toma','de pasatapas + amplificador',OK,'✓')]
for i,(a,s,c,m) in enumerate(opts):
    y=40+i*72
    b+=R(10,y,240,58,c,'#fff',1.4,4)+T(24,y+24,a,10.5,c,'start',700)+T(24,y+42,s,9,MU)
    b+=f'<circle cx="228" cy="{y+29}" r="11" fill="{c}"/>'+T(228,y+34,m,12,'#fff','middle',700)
    if c==OK: b+=arr(250,y+29,318,200,MU,1.2)
b+=box(320,160,170,80,'Señal','cable apantallado o',DC,'#e7f1fb',11,9,'fibra óptica')
b+=arr(490,200,538,200,INK,1.6)
b+=box(540,140,190,120,'Analizador digital','FFT, promedio de segundos,',PU,'#efedff',11,9,'rango dinámico ≥ 60 dB')
b+=T(635,232,'incertidumbre ≤ 5 % del límite',9,MU,'middle')
b+=arr(730,200,778,200,INK,1.6)
b+=box(780,150,200,100,'Tratamiento','estadística en el tiempo,',INK,'#f4f6f8',11,9,'fondo y límites')
b+=R(320,300,660,56,AC,'#f9ece7',1.4,4)+T(650,322,'Condiciones de operación, con la misma referencia de tiempo (GPS)',10.5,AC,'middle',700)+T(650,340,'potencia activa y reactiva, modo, configuración, ambiente',9,MU,'middle')
b+=L(635,260,635,298,AC,1.2,'4 3')+L(880,250,880,298,AC,1.2,'4 3')
b+=T(500,390,'cada eslabón puede arruinar la medición: un transductor no apto da valores falsos aunque el analizador sea perfecto',9.5,INK,'middle',700)
save('medarmonicos',W,H,b)
# montaje de ruido
W,H=1000,380; b=ARROW
g=300
b+=L(10,g,990,g,INK,1.6)
b+=R(30,140,220,160,MU,'#f4f6f8',1.4,3)+T(140,170,'estación',11,MU,'middle',700)+R(60,200,70,60,AC,'#f9ece7',1.2,3)+T(95,234,'trafo',9,AC,'middle')+R(150,190,80,70,DC,'#e7f1fb',1.2,3)+T(190,229,'válvulas',9,DC,'middle')
for k in range(3):
    b+=f'<path d="M{262+k*14},{200-k*8} q 10,{20+k*8} 0,{40+k*16}" fill="none" stroke="{MU}" stroke-width="1.2"/>'
# microfono
mx=560
b+=L(mx,g,mx,g-0,INK,1.5)+L(mx-18,g,mx,g-130,INK,1.5)+L(mx+18,g,mx,g-130,INK,1.5)+L(mx,g,mx,g-130,INK,1.5)
b+=f'<circle cx="{mx}" cy="{g-142}" r="14" fill="#d9e6f2" stroke="{DC}" stroke-width="1.4"/>'+T(mx+22,g-176,'micrófono con',9.5,DC,'start',700)+T(mx+22,g-162,'pantalla antiviento',9.5,DC,'start',700)
b+=f'<line x1="{mx-40}" y1="{g-142}" x2="{mx-40}" y2="{g}" stroke="{INK}" stroke-width="1" marker-start="url(#ar)" marker-end="url(#ar)"/>'+T(mx-46,g-66,'1,5 m',10,INK,'end',700)
# operador
ox=820
b+=f'<circle cx="{ox}" cy="{g-118}" r="12" fill="#fff" stroke="{INK}" stroke-width="1.5"/>'+L(ox,g-106,ox,g-50,INK,1.6)+L(ox,g-50,ox-14,g,INK,1.6)+L(ox,g-50,ox+14,g,INK,1.6)+L(ox,g-90,ox-20,g-70,INK,1.6)+L(ox,g-90,ox+20,g-70,INK,1.6)
b+=R(ox-36,g-82,22,16,MU,'#fff',1.2,2)+T(ox+28,g-110,'sonómetro, auriculares',9,MU,'start')
b+=f'<line x1="{mx+4}" y1="{g+22}" x2="{ox}" y2="{g+22}" stroke="{INK}" stroke-width="1" marker-start="url(#ar)" marker-end="url(#ar)"/>'+T((mx+ox)/2,g+40,'≥ 3 m; nunca entre el micrófono y la fuente',9.5,INK,'middle',700)
b+=L(mx,g-142,ox-36,g-74,MU,0.8,'3 3')
b+=T(30,40,'antes y después: calibrador acústico',10,INK,'start',700)
b+=T(30,60,'registro: nivel con ponderación A y bandas de octava; tercios de octava para tonos puros (100 Hz y múltiplos)',9.5,MU)
b+=T(30,80,'fondo con la estación desenergizada; ruido ambiente al menos 10 dB por debajo',9.5,MU)
b+=T(30,100,'anotar temperatura, humedad, viento y lluvia; con viento fuerte o lluvia, repetir en otro momento',9.5,MU)
save('medruido',W,H,b)
print('ok')
