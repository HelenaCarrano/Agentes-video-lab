"""Pecas de cenario em coordenadas de mundo (chao dos personagens em y=0, para cima negativo). Cada peca recebe a paleta; nada tem cor fixa de projeto."""
from .desenho import *
PAL=dict(papel="#f0c98f",papel2="#d99a5e",madeira="#3b2a26",madeira_l="#6d4a36",viga="#2a1f22",reboco="#7d6a58",reboco_s="#5a4c46",palha="#b39a63",palha_s="#8d7746",borda="#24485a",borda_l="#d9ad5c",ferro="#33505a",ferro_s="#192c35",ferro_l="#7fa0a4",destaque="#d5432c",destaque_s="#96281f",louca="#f1e8d2",louca_s="#b9ab8c",cha="#6b2d1c",vapor="#fff4dc")
def parede_papel(c,x0,x1,y0,y1,pal=PAL,painel=300,cols=3,lins=7,sem=2):
    """shoji: papel, trama fina e batentes. Separado da trama (use trama()) para a sombra cair no papel, atras da madeira"""
    p=skia.Path(); p.moveTo(x0,y0); p.lineTo(x1,y0); p.lineTo(x1,y1); p.lineTo(x0,y1); p.close(); grad(c,p,pal["papel2"],pal["papel"],y0,y1); r=random.Random(sem)
    for _ in range(260): a,b=r.uniform(x0,x1),r.uniform(y0,y1); risco(c,[V(a,b),V(a+r.uniform(-14,14),b+r.uniform(10,40)),V(a+r.uniform(-22,22),b+r.uniform(30,90))],r.uniform(.8,2.4),"#ffffff" if r.random()<.6 else pal["madeira_l"],.09)
def trama(c,x0,x1,y0,y1,pal=PAL,painel=300,cols=3,lins=7):
    n=round((x1-x0)/painel)
    for i in range(n):
        a=x0+i*painel
        for j in range(1,cols): linha(c,a+painel*j/cols,y0,a+painel*j/cols,y1,4.5,pal["madeira"])
        for j in range(1,lins): linha(c,a,y0+(y1-y0)*j/lins,a+painel,y0+(y1-y0)*j/lins,4.5,pal["madeira"])
    for i in range(n+1):
        a=x0+i*painel; ret(c,a-13,y0,a+13,y1,pal["madeira"]); ret(c,a+7,y0,a+13,y1,pal["madeira_l"]); linha(c,a-1,y0,a-1,y1,1.6,pal["viga"],.8)
    ret(c,x0,y1-34,x1,y1+260,pal["madeira"]); ret(c,x0,y1-34,x1,y1-29,pal["madeira_l"]); ret(c,x0,y0,x1,y0+20,pal["madeira"])
def alto(c,x0,x1,y,pal=PAL,sem=4):
    """viga, bandeira vazada e forro acima das portas"""
    r=random.Random(sem); ret(c,x0,y-900,x1,y,pal["reboco_s"]); ret(c,x0,y-250,x1,y-60,pal["papel2"])
    for i in range(int((x1-x0)/26)): a=x0+i*26; ret(c,a,y-250,a+9,y-60,pal["madeira"])
    b=[V(x0,y-60)]+[V(x0+(x1-x0)*i/14,y-60-(30+70*abs(math.sin(i*1.3+.6)))) for i in range(15)]+[V(x1,y-60)]; F(c,curva(b),pal["madeira"])
    for a,b_,k in((y-60,y,"viga"),(y-300,y-250,"viga")): ret(c,x0,a,x1,b_,pal[k]); ret(c,x0,b_-9,x1,b_,pal["madeira_l"]); [risco(c,[V(q,a+12+20*r.random()),V(q+120,a+14+20*r.random()),V(q+260,a+12+20*r.random())],2,pal["madeira_l"],.6) for q in range(int(x0),int(x1),210)]
def tatame(c,x0,x1,y0,y1,pal=PAL,fuga=(60,-760),larg=430,sem=5):
    """esteiras em perspectiva, trama que engrossa perto e bordas de tecido"""
    fx,fy=fuga; r=random.Random(sem); p=skia.Path(); p.moveTo(x0,y0); p.lineTo(x1,y0); p.lineTo(x1,y1); p.lineTo(x0,y1); p.close(); F(c,p,pal["palha"])
    X=lambda x,y:fx+(x-fx)*(y-fy)/(0-fy); filas=[y0,-128,30,300,y1+60]
    c.save(); c.clipPath(p,doAntiAlias=True)
    for j,(a,b) in enumerate(zip(filas,filas[1:])):
        for i in range(-6,8):
            u0=fx+(i+(.5 if j%2 else 0))*larg; u1=u0+larg; q=skia.Path(); q.moveTo(X(u0,a),a); q.lineTo(X(u1,a),a); q.lineTo(X(u1,b),b); q.lineTo(X(u0,b),b); q.close(); F(c,q,mistura(pal["palha"],pal["palha_s"],.10+.42*((i*3+j*5)%4)/3))
            y=a
            while y<b: y+=2.6+4.6*(y-y0)/(y1-y0)+r.random(); s=r.uniform(.0,.7); linha(c,X(u0+larg*s,y),y,X(u0+larg*min(1,s+r.uniform(.15,.5)),y),y,1.1+1.2*(y-y0)/(y1-y0),pal["palha_s"] if r.random()<.75 else pal["louca"],.34)
        e=5+13*(a-y0)/(y1-y0); ret(c,x0,a-e*.5,x1,a+e*.5,pal["borda"]); linha(c,x0,a+e*.32,x1,a+e*.32,1.3,pal["borda_l"],.7)
        for i in range(-6,8):
            u=fx+(i+(.5 if j%2 else 0))*larg; q=skia.Path(); q.moveTo(X(u-9,a),a); q.lineTo(X(u+9,a),a); q.lineTo(X(u+9,b),b); q.lineTo(X(u-9,b),b); q.close(); F(c,q,pal["borda"])
    c.restore()
def lanterna(c,x,y,e=1.,pal=PAL,acesa=1.):
    """andon: lanterna de chao. A posicao dela e a mesma que se passa para mapa_luz"""
    c.save(); c.translate(x,y); c.scale(e,e); ret(c,-64,-14,64,0,pal["madeira"]); ret(c,-64,-14,64,-10,pal["madeira_l"])
    F(c,curva("-46,-214! 46,-214! 52,-26! -52,-26!"),mistura(pal["papel2"],"#fff0c2",acesa)); c.save(); c.clipPath(curva("-46,-214! 46,-214! 52,-26! -52,-26!")); F(c,curva("-26,-150 0,-176 26,-150 34,-90 0,-48 -34,-90"),"#fffbe6",.9*acesa,12); c.restore()
    for a,b in((-46,-52),(-15,-17),(15,17),(46,52)): linha(c,a,-222,b,-10,7 if abs(a)>20 else 3.4,pal["madeira"])
    for t in(-214,-120,-28): linha(c,-52,t,52,t,6 if t!=-120 else 3.4,pal["madeira"])
    c.restore()
def chaleira(c,q,ang=0.,pal=PAL,e=1.):
    """q = ponto da alca onde a mao segura"""
    c.save(); c.translate(float(q[0]),float(q[1])); c.rotate(ang); c.scale(e,e); risco(c,"-40,38 -40,6 -18,-1 18,-1 40,8 42,38",8,pal["ferro_s"],1,"cheio")
    forma(c,curva("38,64 66,50 86,18! 101,23! 92,62 48,92"),pal["ferro"],pal["ferro_s"],6,.9,2); p=curva("-44,38! 46,38! 66,66 52,100 26,110! -26,110! -52,100 -64,66")
    def d(): [c.drawCircle(-46+i*13+(j%2)*6.5,60+j*11,2.5,tinta(pal["ferro_l"],.75)) for i in range(8) for j in range(3)]
    forma(c,p,pal["ferro"],pal["ferro_s"],13,1,3,d); forma(c,curva("-34,38 -28,27 28,27 36,38"),pal["ferro"],pal["ferro_s"],4,.8,4); c.drawCircle(0,23,6.5,tinta(pal["destaque"])); c.restore()
BICO=(94,19)     # ponta do bico, em relacao a q, antes do giro
def tripe(c,x,y,pal=PAL):
    F(c,curva(f"{x-60},{y-10}! {x+60},{y-10}! {x+54},{y+2}! {x-54},{y+2}!"),pal["ferro_s"]); [linha(c,x+a,y-4,x+a*1.12,y+12,7,pal["ferro_s"]) for a in(-44,44)]
def xicara(c,x,y,e=1.,k=None,ks=None,pal=PAL,cheia=True):
    k=k or pal["louca"]; ks=ks or pal["louca_s"]; c.save(); c.translate(x,y); c.scale(e,e); forma(c,curva("-27,-40! 27,-40! 25,-18 14,-5! 13,0! -13,0! -14,-5! -25,-18"),k,ks,9,.9,3); c.drawOval(skia.Rect.MakeLTRB(-27,-46,27,-34),tinta(ks)); c.drawOval(skia.Rect.MakeLTRB(-23,-44,23,-35.5),tinta(pal["cha"] if cheia else ks)); risco(c,"-24,-24 0,-20 24,-25",2.4,pal["borda"],.8,"cheio"); c.restore()
def vapor(c,x,y,f,ini,alto=420.,forca=1.,fim=None,vento=30.,pal=PAL,larg=30.):
    """fios que nascem na boca da xicara, sobem, enrolam e se desfazem. Desenho em tres"""
    t=f-f%3
    for n in range(40):
        b=ini+n*13; v=t-b
        if v<0 or v>66 or (fim and b>fim): continue
        u=v/66.; r=random.Random(n*7+3); s=1 if n%2 else -1; base=y-alto*(1-(1-u)**1.5)*.80; comp=alto*(.20+.42*u); q=[]
        for i in range(8): w=i/7; q.append(V(x+r.uniform(-9,9)+s*(9+46*(u+.25*w))*math.sin(w*3.9+v*.055+r.random()*2)*(.25+w)+vento*(u+w*.4)**2,base-comp*w))
        c.drawPath(fita(q,larg*(.45+1.1*u),"fumaca"),tinta(pal["vapor"],.62*forca*math.sin(math.pi*min(1,u*1.02))**.8,1.6+5*u))
def fio(c,p0,p1,ini,fim,larg,k,f):
    """liquido caindo em parabola; ini/fim 0..1 dizem que trecho ja existe"""
    if fim-ini<.03: return
    q=[V(p0[0]+(p1[0]-p0[0])*(ini+(fim-ini)*i/6)**.62,p0[1]+(p1[1]-p0[1])*(ini+(fim-ini)*i/6)) for i in range(7)]; risco(c,q,larg*(1+.12*math.sin(f*1.9)),k,1,"cheio"); risco(c,q,larg*.3,"#ffe9b8",.8,"ambos")
def poeira(c,f,x0,x1,y0,y1,n=30,k="#ffeec4",sem=9):
    t=f-f%3; r=random.Random(sem)
    for i in range(n): x=x0+(r.uniform(0,x1-x0)+t*.4)%(x1-x0); y=y1-(r.uniform(0,y1-y0)+t*(.3+.5*r.random()))%(y1-y0); c.drawCircle(x,y,1+2.4*r.random(),tinta(k,.15+.5*math.sin(t*.07+i*1.7)**2))
# ---------------- exterior
PAL_NOITE=dict(ceu="#16303f",ceu2="#3f6f7c",lua="#f0e2bd",monte="#2b5361",monte_l="#5f8d95",mata="#12262f",mata_l="#1d3a45",neve="#dfe6e0",neve_s="#8fb0b8",neve_ss="#5d8793",tronco="#1b1a20",flor="#d5432c",portal="#d5432c",portal_s="#8f2a22",vapor="#eef3ec")
def ceu(c,x0,x1,y0,y1,pal=PAL_NOITE):
    p=skia.Path(); p.moveTo(x0,y0); p.lineTo(x1,y0); p.lineTo(x1,y1); p.lineTo(x0,y1); p.close(); grad(c,p,pal["ceu"],pal["ceu2"],y0,y1)
def lua(c,x,y,r,pal=PAL_NOITE): c.drawCircle(x,y,r*1.5,tinta(pal["lua"],.16,r*.35)); c.drawCircle(x,y,r,tinta(pal["lua"])); [c.drawCircle(x+a*r,y+b*r,e*r,tinta(pal["neve_s"],.22)) for a,b,e in((-.3,-.2,.22),(.25,.3,.30),(.4,-.35,.13))]
def monte(c,x,y,l,h,pal=PAL_NOITE,sem=3):
    r=random.Random(sem); E=[V(x-l*(1-i/8)**.85,y-h*(i/8)**1.7) for i in range(9)]; D=[V(x+l*(i/8)**1.15,y-h*(1-i/8)**1.7) for i in range(1,9)]; P=curva(E+D); F(c,P,pal["monte"]); c.save(); c.clipPath(P,doAntiAlias=True)
    for i in range(16): a=x+(i/15-.5)*l*.62; k=h*(.24+.30*r.random()); F(c,curva([(V(x+(a-x)*.2-l*.05,y-h*1.05),True),(V(x+(a-x)*.2+l*.05,y-h*1.05),True),V(a*.5+x*.5+l*.03,y-h+k*.6),(V(a+r.uniform(-1,1)*l*.03,y-h+k),True),V(a*.5+x*.5-l*.03,y-h+k*.6)]),pal["neve_s"] if a<x else pal["neve"],.92)
    c.restore()
def pinheiro(c,x,y,h,pal=PAL_NOITE,sem=1,neve=1.):
    r=random.Random(sem); ret(c,x-h*.02,y-h*.2,x+h*.02,y+4,pal["tronco"])
    for i in range(6):
        t=i/6; b=y-h*(.10+.72*t); w=h*.25*(1-t*.82); P=curva([(V(x-w,b+h*.03),True),V(x-w*.45,b-h*.05),(V(x+r.uniform(-4,4),b-h*.24),True),V(x+w*.45,b-h*.05),(V(x+w,b+h*.03),True),V(x+w*.4,b-h*.005),V(x-w*.4,b-h*.005)]); F(c,P,pal["mata_l"] if i%2 else pal["mata"])
        if neve: F(c,curva([(V(x-w,b+h*.03),True),V(x-w*.5,b-h*.055),V(x-w*.1,b-h*.13),V(x-w*.2,b-h*.06),V(x-w*.5,b-h*.01)]),pal["neve_s"],.95); F(c,curva([(V(x+w,b+h*.03),True),V(x+w*.5,b-h*.055),V(x+w*.1,b-h*.13),V(x+w*.25,b-h*.05),V(x+w*.55,b)]),pal["neve"],.95)
def colina(c,x0,x1,y,amp,k,ks,base,fase=0.,sem=2):
    """banco de neve: borda clara, sombra embaixo"""
    f=lambda x:y+amp*(math.sin(x*.0031+fase)+.45*math.sin(x*.0083+fase*2)); L=[V(x,f(x)) for x in np.linspace(x0,x1,26)]; p=curva(L+[(V(x1,base),True),(V(x0,base),True)]); F(c,p,k); c.save(); c.clipPath(p,doAntiAlias=True); r=random.Random(sem)
    F(c,curva([q+V(0,26+18*math.sin(i*1.7+fase)) for i,q in enumerate(L)]+[(V(x1,base),True),(V(x0,base),True)]),ks,.35)
    for _ in range(46): a=r.uniform(x0,x1); b=f(a)+r.uniform(12,max(20,base-y)); lasca(c,r,a,b,r.uniform(20,90),r.uniform(1,4),ks,.45)
    c.restore(); return f
def portal(c,x,y,e=1.,pal=PAL_NOITE):
    c.save(); c.translate(x,y); c.scale(e,e)
    for s in(-1,1): forma(c,curva(f"{s*150-15},0! {s*140-12},-420! {s*140+12},-420! {s*150+15},0!"),pal["portal"],pal["portal_s"],7,.8,3+s); ret(c,s*150-19,-26,s*150+19,4,pal["tronco"])
    forma(c,curva("-176,-352! 176,-352! 176,-328! -176,-328!"),pal["portal"],pal["portal_s"],6,.8,5); ret(c,-11,-420,11,-350,pal["portal_s"]); forma(c,curva("-226,-470! 0,-452 226,-470! 214,-420! 0,-412 -214,-420!"),pal["portal"],pal["portal_s"],9,.8,6); F(c,curva("-236,-488! 0,-468 236,-488! 228,-466! 0,-450 -228,-466!"),pal["neve"]); c.restore()
def nevasca(c,f,x0,x1,y0,y1,n=90,tam=3.,vento=1.6,k="#eef3ec",sem=5):
    t=f-f%2; r=random.Random(sem)
    for i in range(n): v=r.uniform(1.6,3.6); y=y0+(r.uniform(0,y1-y0)+t*v*tam*.5)%(y1-y0); x=x0+(r.uniform(0,x1-x0)-t*vento*v*.5+12*math.sin(t*.05+i))%(x1-x0); c.drawCircle(x,y,tam*r.uniform(.4,1.1),tinta(k,.85))
def pegada(c,x,y,k,e=1.): F(c,curva([V(x-15*e,y),V(x-4*e,y-5*e),V(x+17*e,y-2*e),V(x+10*e,y+4*e),V(x-6*e,y+4*e)]),k,.7)
def lanterna_mao(c,q,ang=0.,pal=PAL,e=1.):
    """pende de q; ang = balanco"""
    c.save(); c.translate(float(q[0]),float(q[1])); c.rotate(ang); c.scale(e,e); linha(c,0,0,0,34,2.4,pal["madeira"]); forma(c,curva("-16,36! 16,36! 34,58 34,98 16,120! -16,120! -34,98 -34,58"),"#ffdf9a","#e8a552",5,.8,3); [risco(c,[V(-33,a),V(0,a+4),V(33,a)],1.6,pal["destaque"],.7,"cheio") for a in(60,78,96)]; ret(c,-17,32,17,39,pal["madeira"]); ret(c,-15,118,15,125,pal["madeira"]); c.restore()
