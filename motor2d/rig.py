"""Personagem = ficha (dict). Mesmo esqueleto para todos: coluna que dobra, cabeca, dois bracos com cotovelo, pernas ajoelhadas ou em pe.
Origem no chao, embaixo do quadril; olha para +x. Personagem novo = ficha nova em personagens.json, sem codigo."""
import json, os
from .desenho import *
FICHAS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"personagens.json"),encoding="utf-8"))
POSE=dict(base="seiza",tronco=0.,cabeca=0.,abre=1.,olhar=0.,sobr=0.,boca=0.,mao1=(112.,-128.),ang1=20.,gesto1="solta",mao2=(96.,-128.),ang2=20.,gesto2="solta",balanco=0.,fita=0.,resp=0.,passo=0.,obj1=None,obj2=None)
def ficha(nome,**troca):
    f=json.loads(json.dumps(FICHAS["base"])); 
    for d in(FICHAS.get(nome,{}) if isinstance(nome,str) else nome,troca):
        for k,v in d.items(): f[k]={**f[k],**v} if isinstance(v,dict) and isinstance(f.get(k),dict) else v
    return f
def suave_(t): return t*t*(3-2*t)
def ik(S,Q,a,b,lado=1):
    d=Q-S; L=np.hypot(*d); m=min(L,a+b-1.); u=uni(d); Q=S+u*m; x=(a*a-b*b+m*m)/(2*m+1e-6); h=math.sqrt(max(0,a*a-x*x)); return S+u*x+V(-u[1],u[0])*h*lado,Q
class Boneco:
    def __init__(s,nome,**troca): s.f=ficha(nome,**troca)
    # ---------- esqueleto
    def monta(s,p):
        p={**POSE,**p}; f=s.f; L=f["tronco"]; e=f["cabeca"]; q=V(0,-f["quadril"][p["base"]]+(0 if p["base"]=="seiza" else abs(math.sin(p["passo"]*2*math.pi))*7)); C=[q]; n=16
        ang=lambda u:p["tronco"]*(.45+.75*u)+f.get("postura",0)*(u-.3)
        for i in range(int(n*1.3)): g=math.radians(ang((i+.5)/n)); C.append(C[-1]+V(math.sin(g),-math.cos(g))*L/n*(1+.018*p["resp"]))
        def T(d,u=None):
            if u is None: d,u=d
            i=min(max(u*n,0),len(C)-1.001); k=int(i); o=C[k]+(C[k+1]-C[k])*(i-k); g=math.radians(ang(u)); return o+V(math.cos(g),math.sin(g))*d
        N=T(0,1.); ga=ang(1.)*.55+p["cabeca"]; o=N+gira(V(5,24-22*f["pescoco"]),ang(1.)*.8+p["cabeca"]*.35)
        def K(v): return o+gira(np.asarray(v,float)*e,ga)
        S1,S2=T(-4,.86),T(16,.86); A,B=f["braco"]
        E1,W1=ik(S1,V(*p["mao1"]),A,B); E2,W2=ik(S2,V(*p["mao2"]),A,B)
        return p,T,K,(S1,E1,W1),(S2,E2,W2)
    def boca(s,p): return s.monta(p)[2]((60,-62))
    def mao(s,p,q=1): return s.monta(p)[2+q][2]
    def objeto(s,p,q=1):
        """ponto exato onde o objeto fica na mao. Use para largar/pegar sem salto e para saber se a mao alcanca o alvo"""
        _,E,M=s.monta(p)[2+q]; v=uni(M-E); x={"segura":(19,2),"palma":(24,-9),"solta":(22,0)}[{**POSE,**p}[f"gesto{q}"]]
        return M+gira(np.array(x)*s.f["mao"],math.degrees(math.atan2(v[1],v[0]))*.4+{**POSE,**p}[f"ang{q}"])
    # ---------- desenho
    def desenha(s,c,p):
        p,T,K,b1,b2=s.monta(p); f=s.f; k=f["cores"]; s.k=k
        s.costas(c,T,K,p); s.braco(c,b2,p,2)
        if p["base"]=="pe": s.pernas_pe(c,T,p)
        s.pescoco(c,T,K); s.tronco(c,T,p)
        if p["base"]=="seiza": s.pernas_seiza(c,T,p)
        s.cabeca(c,K,p); s.braco(c,b1,p,1); s.asa(c,T)
    def costas(s,c,T,K,p):
        k=s.k
        if s.f["no_obi"]: # laco do obi nas costas
            forma(c,curva([(T(-52,.34),False),(T(-92,.40),False),(T(-112,.22),False),(T(-98,.02),False),(T(-56,.02),False)]),k["obi"],k["obi_s"],9,1,21); risco(c,[T(-60,.18),T(-84,.21),T(-106,.20)],3,k["obi_s"])
    def pescoco(s,c,T,K):
        k=s.k; w=s.f.get("pescoco_l",1.); p=curva([(K((-20*w,-64)),False),(T(-20*w,1.03),False),(T(-22*w,.90),True),(T(30*w,.82),True),(T(17*w,1.0),False),(K((26*w,-46)),True)]); forma(c,p,k["pele"],k["pele_s"],0,.7,3)
        F(c,curva([(K((-6,-62)),True),(K((40,-40)),True),(T(17*w,1.02),False),(T(-6,1.0),False)]),k["pele_s"],.9)
    def tronco(s,c,T,p):
        k=s.k; f=s.f; g=f["largura"]; r=1+.03*p["resp"]
        cost=[(-60,.0),(-65,.25),(-68*r,.5),(-62*r,.72),(-44,.90),(-23,1.0)]; fr=[(17,.99),(36,.90),(48*r,.70),(48*r,.45),(46,.2),(48,.0)]
        P=curva([(T(d*g,u),u in(0.,1.,.99)) for d,u in cost+fr]); forma(c,P,k["roupa"],k["roupa_s"],15,1,5)
        c.save(); c.clipPath(P,doAntiAlias=True)
        F(c,fita([T(-26*g,1.02),T(-2*g,.93),T(22*g,.74),T(40*g,.42),T(46*g,.2)],25,"cheio"),k["gola2"]); F(c,fita([T(-24*g,1.05),T(2*g,.96),T(25*g,.78),T(42*g,.48),T(50*g,.25)],15,"cheio"),k["gola"])
        if f["obi"]:
            a,b=f["obi"]; F(c,curva([(T(-90*g,a),True),(T(0,a-.02),False),(T(80*g,a),True),(T(80*g,b),True),(T(0,b-.015),False),(T(-90*g,b),True)]),k["obi"]); F(c,curva([(T(-90*g,a),True),(T(-30*g,a-.01),True),(T(-24*g,b-.01),True),(T(-90*g,b),True)]),k["obi_s"]); m=(a+b)/2
            risco(c,[T(-80*g,m),T(0,m-.012),T(60*g,m)],5,k["cordao"],1,"cheio"); risco(c,[T(-80*g,b),T(0,b-.015),T(60*g,b)],2.4,k["obi_s"],.9,"cheio")
        c.restore(); risco(c,[T(-23*g,1.03),T(-8*g,1.0),T(8*g,.93)],12,k["gola"],1,"ponta")
    def asa(s,c,T):
        k=s.k; f=s.f; g=f["largura"]; a=f["asa"]
        if a: forma(c,curva([(T(-24,1.04),True),(T(-64*a,.99),False),(T(-98*a,.88),True),(T(-70*g,.60),False),(T(-52*g,.30),True),(T(-20*g,.30),True),(T(-16*g,.7),False),(T(6,.98),True)]),k["roupa"],k["roupa_s"],12,1,8)
    def estampa(s,c,o,g,n,r=26,sem=1):
        if not s.f["estampa"] or EST["sil"]: return
        R=random.Random(sem)
        for i in range(n):
            q=o+gira(V(R.uniform(-1,1)*r*1.7,R.uniform(-1,1)*r),g); e=R.uniform(3.2,5.4); [c.drawCircle(float(q[0]+e*math.cos(j*1.2566+i)),float(q[1]+e*math.sin(j*1.2566+i)),e*.72,tinta(s.k["estampa"],.9)) for j in range(5)]; c.drawCircle(float(q[0]),float(q[1]),e*.4,tinta(s.k["obi"]))
    def pernas_seiza(s,c,T,p):
        k=s.k; q=T(0,0); o=q[0]
        F(c,curva("-148,-22 -168,-14 -172,0! -120,0! -118,-24"),k["tabi"]); nanquim(c,curva("-148,-22 -168,-14 -172,0! -120,0! -118,-24"),.8,2)
        P=curva([V(o-62,q[1]-10),V(-112,-74),V(-146,-32),(V(-150,0),True),(V(168,0),True),V(196,-12),V(196,-44),V(158,-84),V(92,-116),V(o+48,q[1]-16)])
        def d():
            F(c,curva("-160,-10! 40,-7 210,-12! 210,4! -160,4!"),k["forro"]); s.estampa(c,V(138,-52),20,7,30,4); s.estampa(c,V(-96,-36),0,4,20,9)
            for t in("-46,-104 20,-92 96,-60 172,-40","-90,-74 -20,-58 60,-30 130,-16","-112,-44 -90,-22 -40,-12"): risco(c,t,3.4,k["roupa_s"],.9)
        forma(c,P,k["roupa"],k["roupa_s"],13,1,4,d)
        if s.f["obi"]: # fecha a cintura por cima das pernas
            g=s.f["largura"]; F(c,curva([(T(-61*g,.10),True),(T(0,.075),False),(T(47*g,.09),True),(T(50*g,-.02),True),(T(0,-.06),False),(T(-62*g,-.02),True)]),k["roupa"])
    def pernas_pe(s,c,T,p):
        """saia longa; passo 0..1 e a fase da caminhada (um ciclo = dois passos)"""
        k=s.k; g=s.f["largura"]; ph=p["passo"]*2*math.pi; a=math.sin(ph); an=p["passo"]!=0; l=p["balanco"]; q=T(0,0)
        def pe(u):   # metade do ciclo plantado (recua na mesma velocidade em que o corpo avanca, nao escorrega), metade no ar
            u%=1
            if u<.5: return 46-184*u,0.,-16*max(0,1-u/.08)+20*max(0,(u-.38)/.12)
            z=(u-.5)*2; return -46+92*suave_(z),30*math.sin(math.pi*z**.8),34*(1-z)-22*z
        B=-54 if an else -26
        for x,sb,g_ in([pe(p["passo"]+.25),pe(p["passo"]-.25)] if an else [(-16,0,0),(22,0,0)]):
            m=lambda z,x=x,sb=sb,g_=g_:V(x,-sb)+gira(V(*z),g_,V(24,0) if g_>0 else V(-22,0)); f_=curva("-13,-84! 13,-84! 14,-32 40,-15 43,-7! -26,-7! -20,-34",m=m); F(c,f_,k["tabi"]); nanquim(c,f_,.7,3); F(c,curva("-30,-8! 45,-8! 45,0! -30,0!",m=m),k["cordao"])
        r=abs(a) if an else 0; h=lambda x,y:V(x-l*1.1*(1+y/abs(q[1])) if y<0 else x-l*1.1,y); w=1
        P=curva([(T(-60*g,.06),False),h(-72*g,q[1]*.72),h(-60-14*r,q[1]*.36),(h(-52-32*r,B-6*r),True),h(-4,B+9),(h(54+34*r,B-10*r),True),h(60+26*r,q[1]*.34),h(60*g+8*r,q[1]*.72),(T(47*g,.06),False)])
        def d(): s.estampa(c,h(24,-110),0,9,52,4); F(c,curva([(h(-100,B-15-6*r),True),h(-4,B-6),(h(100,B-14-10*r),True),(h(100,B+20),True),(h(-100,B+20),True)]),k["forro"]); [risco(c,[T(dx,.0),h(dx*1.1+8*a,q[1]*.5),h(dx*1.3+34*a,B-14)],3.2,k["roupa_s"],.8) for dx in(-26,14)]; risco(c,[T(30,.05),h(40,q[1]*.5),h(34+30*a,B-14)],4,k["gola2"],.9)
        forma(c,P,k["roupa"],k["roupa_s"],14,1,4,d)
    def braco(s,c,b,p,q):
        S,E,M=b; k=s.k; f=s.f; g=f["manga"]; u,v=uni(E-S),uni(M-E); n=lambda z:V(z[1],-z[0]) if z[0]>=-.2 else V(-z[1],z[0]); nu,nv=n(u),n(v); d=gira(V(0,1),p["balanco"]*(1 if q==1 else 1.2)); esc=lambda a:mistura(a,k["fundo"],.24) if q==2 else a
        a=p[f"ang{q}"]; X=M; s.maozinha(c,X,math.degrees(math.atan2(v[1],v[0]))*.4+a,p[f"gesto{q}"],esc,p[f"obj{q}"])
        w=M-v*8; r=max(16,min(g["cai"],-6-float(w[1])));   # o pano encosta no chao, nao atravessa
        h=min(1,abs(float(v[0]))*1.25); ab=nv*-26*(1-h); de=d*r*max(h,.10)   # braco na vertical: o pano escorre junto do antebraco, nao faz ponta no cotovelo
        P=curva([(S+nu*30*g["l"],False),(E+uni(nu+nv)*24*g["l"],False),(w+nv*17*g["l"],True),(w-nv*19*g["l"],True),(w-nv*14+ab+d*r*.98-v*3,False),(w-nv*10+ab+d*r-v*34*h,False),(E-v*4+de*.72,False),(S-nu*26*g["l"]+u*34,False),(S-nu*31*g["l"],False)])
        def det():
            s.estampa(c,w+d*r*.55-v*26,p["balanco"],6,24,6+q); risco(c,[E+nv*8,E+de*.4-v*4,E+de*.7+v*6],3.4,esc(k["roupa_s"]),.9); F(c,fita([w-nv*18,w-nv*14+d*r*.5,w-nv*12+d*r],13,"cheio"),esc(k["forro"]))
        if EST["sil"] or float(u@-v)>.35:   # em sombra ou com o braco bem dobrado o contorno unico se cruza: une braco, antebraco e pano
            P=fita([S,E],58*g["l"],"cheio"); L=[]
            for a_,b_,l0,l1 in((E,w,56,36),): n_=V(-v[1],v[0])*g["l"]/2; q_=skia.Path(); q_.moveTo(*map(float,a_+n_*l0)); [q_.lineTo(*map(float,z)) for z in(b_+n_*l1,b_-n_*l1,a_-n_*l0)]; q_.close(); L.append(q_)
            for o_,r_ in((E,28.5),(S,29)): q_=skia.Path(); q_.addCircle(float(o_[0]),float(o_[1]),r_*g["l"]); L.append(q_)
            L.append(curva([E+u*-8,w,w+d*r*.72-v*10,E+de*.5+d*12]))
            for q_ in L: P=skia.Op(P,q_,skia.PathOp.kUnion_PathOp) or P
        forma(c,P,esc(k["manga"]),esc(k["roupa_s"]),14,1,6+q,det); F(c,fita([w+nv*17*g["l"],w-nv*19*g["l"]],7,"cheio"),esc(k["gola2"]))
    def maozinha(s,c,o,g,tipo,esc,obj):
        k=s.k; e=s.f["mao"]; m=lambda q:o+gira(q*e,g); L=lambda t,w=.8,j=1:forma(c,curva(t,m=m),esc(k["pele"]),esc(k["pele_s"]),3.5,w,j)
        if EST["sil"]:   # em sombra, dedo solto vira garra: mao inteira, limpa
            F(c,curva("-16,-11 8,-12 30,-8 38,1 30,9 8,12 -16,11",m=m),k["pele"])
            if obj: obj(c,m(V(24,-7)),g)
        elif tipo=="segura":
            L("8,6 16,16 26,14 28,4",.7,3)
            if obj: obj(c,m(V(19,2)),g)
            L("-14,-10 4,-14 20,-13 30,-7 32,2 27,9 14,8 2,12 -14,11"); [risco(c,t,1.7,esc(k["pele_s"]),1,"ponta",m) for t in("30,-4 20,-3 15,-1","30,2 21,3 16,4")]
        elif tipo=="palma":
            L("-14,-9 6,-9 24,-7 44,-9 54,-6 52,-1 34,5 16,11 -14,10"); L("8,-6 16,-17 26,-21 29,-16 20,-6",.7,3)
            if obj: obj(c,m(V(24,-9)),g)
        else:
            L("-14,-10 8,-13 24,-10 42,-3 54,6 50,11 36,8 22,12 6,12 -14,10"); L("8,8 18,15 30,17 31,12 20,5",.7,3); [risco(c,t,1.7,esc(k["pele_s"]),1,"ponta",m) for t in("50,9 38,3 28,0","42,10 32,6 24,4")]
            if obj: obj(c,m(V(22,0)),g)
    # ---------- cabeca (raio ~62 em torno de (0,-98))
    def cabeca(s,c,K,p):
        k=s.k; f=s.f; b=p["boca"]
        if f["cabelo"]=="coque": s.coque_tras(c,K,p)
        P=curva("30,-160 49,-134 55,-114 53,-102 59,-91 65,-81 58,-74 60,-68 57,-63.5 58,-58 53,-52 51,-43 41,-36 22,-41 2,-56 -20,-80 -26,-120 0,-156",m=K)
        forma(c,P,k["pele"],k["pele_s"],0,.8,11,lambda:F(c,curva("-20,-84! 2,-64 24,-49 50,-40! 40,-26! -20,-40!",m=K),k["pele_s"],.85),rim=.8)
        if not EST["sil"]:
            risco(c,"56,-63.5 51,-62.5 47,%.1f"%(-63-b*2.5),1.9,k["boca"],.9,"ponta",K); F(c,curva("30,-82 40,-84 46,-78 38,-73 30,-76",m=K),k["rubor"],.30,3); s.olho(c,K,p)
            sb=p["sobr"]; risco(c,f"31,{-116-3*sb:.1f} 42,{-121-5*sb:.1f} 53,{-119-4*sb:.1f}",2.8,k["cabelo_s"],.95,"mecha",K)
            F(c,curva("-10,-98 -18,-96 -17,-80 -8,-70 -2,-76 0,-90",m=K),k["pele"]); nanquim(c,curva("-10,-98 -18,-96 -17,-80 -8,-70 -2,-76 0,-90",m=K),.6,2); risco(c,"-6,-92 -12,-86 -7,-77",1.8,k["pele_s"],1,"ambos",K)
        getattr(s,"cab_"+f["cabelo"])(c,K,p)
    def olho(s,c,K,p):
        k=s.k; a=p["abre"]
        if a<.12: risco(c,"31,-99 40,-93 51,-97",3.4,k["cilio"],1,"mecha",K); risco(c,"34,-97 31,-93",1.6,k["cilio"],1,"ponta",K); return
        t=-97-10*a; P=curva(f"31,-97! 37,{t+1:.1f} 47,{t+.5:.1f} 52,-101! 50,-94 40,-92",m=K); F(c,P,k["branco"]); c.save(); c.clipPath(P,doAntiAlias=True); x=45+p["olhar"]*3; y=-99.5
        F(c,curva(f"{x-5},{y} {x-2},{y-9} {x+3},{y-9} {x+5},{y} {x+3},{y+8} {x-2},{y+8}",m=K),k["iris"]); F(c,curva(f"{x-1.5},{y} {x+.5},{y-6} {x+3},{y} {x+.5},{y+5}",m=K),k["cilio"]); q=K((x-1.5,y-5)); c.drawCircle(float(q[0]),float(q[1]),1.7*s.f["cabeca"],tinta("#ffffff")); F(c,curva(f"28,{t-6:.1f}! 56,{t-6:.1f}! 54,{t+4.5:.1f} 32,{t+5:.1f}",m=K),k["pele_s"],.55); c.restore()
        risco(c,f"28,-95.5 35,{t:.1f} 45,{t-1:.1f} 54,-102.5",4.0,k["cilio"],1,"mecha",K); risco(c,"38,-91.5 46,-92",1.2,k["cilio"],.5,"ambos",K)
    def massa(s,c,K,txt,fios,luz=None,sem=13):
        k=s.k; P=curva(txt,m=K)
        def d():
            if luz: F(c,curva(luz,m=K),k["cabelo_l"],.85)
            [risco(c,t,w,k["cabelo_s"],.85,"mecha",K) for t,w in fios]
        forma(c,P,k["cabelo"],k["cabelo_s"],9,.9,sem,d)
    def coque_tras(s,c,K,p):
        k=s.k; g=p["fita"]; o=V(-46,-148)
        for i,(a,l,w) in enumerate(((198,98,11),(216,80,10))): # duas pontas de fita: cada segmento atrasa mais que o anterior
            q=[o]; 
            for j in range(5): q.append(q[-1]+gira(V(l/5,0),a-22+18*math.sin(j*1.35+i*2)+g*(.35+.32*j)*(1 if i else 1.15)))
            forma(c,fita([K(z) for z in q],w*s.f["cabeca"],"pano"),k["fita"],k["fita_s"],0,.7,30+i)
        for t in("-34,-62 -46,-46 -44,-30 -52,-18","-26,-58 -32,-44 -28,-32"): risco(c,[K(z+V(-g*.10*max(0,z[1]+62)*.2,0)) for z,_ in pts(t)],4,k["cabelo_s"],1,"ponta")
    def cab_coque(s,c,K,p):
        k=s.k; g=p["fita"]
        P="-34,-150 -62,-140 -88,-160 -92,-190 -70,-212 -40,-208 -22,-186 -22,-160"
        s.massa(c,K,P,[("-30,-152 -66,-150 -80,-176 -62,-198 -40,-186 -46,-170 -58,-172",3.2),("-26,-168 -34,-196 -58,-206",2.6),("-40,-154 -70,-158 -86,-182",2.4)],"-60,-204 -42,-202 -32,-188 -44,-190",17)
        s.massa(c,K,"52,-134! 46,-152 24,-170 -8,-172 -42,-156 -60,-122 -54,-86 -36,-58 -20,-56! -16,-72 -20,-94 -8,-104 6,-104! 14,-112 24,-128 38,-138",[("48,-140 20,-156 -14,-160 -42,-150",3.),("36,-138 8,-146 -40,-146",2.6),("20,-126 -8,-134 -44,-142",2.8),("4,-106 -20,-122 -46,-138",2.8),("-18,-90 -36,-112 -50,-134",2.6),("-24,-62 -44,-92 -54,-124",2.6)],"30,-160 6,-166 -20,-160 -30,-152 -4,-157 24,-152",13)
        for t,w in(("40,-146 54,-134 60,-114 57,-98",5.),("30,-150 48,-138 52,-120",3.4),("6,-106 12,-88 6,-68 12,-50",5.5),("2,-104 4,-84 -2,-66",3.4)): risco(c,[K(z+V(-g*.05*(z[1]+150)*.12,0)) for z,_ in pts(t)],w*s.f["cabeca"],k["cabelo"],1,"mecha")
        lac=s.f["laco"]
        for a in((lac+158),(lac+22)): # laco: duas alcas e o no
            q=V(-46,-150); m=lambda z,a=a:K(q+gira(z,a)); forma(c,curva("0,0! 12,-15 34,-15 38,-2 26,9 10,8",m=m),k["fita"],k["fita_s"],5,.8,int(a)); risco(c,"4,-1 18,-5 28,-4",2.4,k["fita_s"],1,"ponta",m)
        forma(c,curva("-53,-156 -45,-160 -38,-153 -41,-143 -50,-142 -55,-148",m=K),k["fita"],k["fita_s"],3,.8,3)
        risco(c,"-104,-204 -60,-190 -12,-172",4.4*s.f["cabeca"],k["grampo"],1,"cheio",K); q=K((-106,-205)); F(c,skia.Path().addCircle(float(q[0]),float(q[1]),7*s.f["cabeca"]) or skia.Path(),k["fita"]); c.drawCircle(float(q[0]),float(q[1]),7*s.f["cabeca"],tinta(k["fita"]))
    def cab_chonmage(s,c,K,p):
        k=s.k; s.massa(c,K,"24,-162! 0,-166 -36,-154 -58,-122 -54,-86 -38,-62! -20,-62! -16,-76 -20,-98 0,-108! 8,-124 14,-146",[("10,-130 -20,-138 -46,-144",2.6),("-16,-84 -38,-104 -50,-128",2.6)])
        forma(c,fita("-50,-150 -60,-166 -46,-178 -16,-178 16,-170",19*s.f["cabeca"],"rabo",K),k["cabelo"],k["cabelo_s"],4,.8,4); forma(c,fita("-52,-172 -66,-178 -78,-174",15*s.f["cabeca"],"rabo",K),k["cabelo"],k["cabelo_s"],4,.8,5); risco(c,"-44,-186 -46,-168",7,k["fita"],1,"cheio",K)
    def cab_capuz(s,c,K,p):
        k=s.k; g=p["fita"]*.1; s.massa(c,K,f"58,-122! 66,-150 40,-190 -14,-200 -66,-176 {-88-g:.0f},-120 {-80-g*2:.0f},-60 {-52-g*2:.0f},-22 -10,-14! 0,-50 6,-96 26,-124",[("50,-150 10,-172 -40,-162 -66,-110",3.4),("20,-120 -10,-110 -20,-60",3.)],"34,-182 0,-192 -40,-180 -10,-184")
    def cab_curto(s,c,K,p):
        s.massa(c,K,"56,-120! 52,-150 24,-170 -10,-172 -44,-156 -62,-120 -62,-78 -50,-44 -26,-36! -14,-60 -18,-92 0,-100! 12,-84! 22,-122! 34,-108! 42,-132! 48,-114!",[("20,-164 -20,-150 -46,-110 -48,-60",3.),("10,-160 0,-130 4,-106",2.6)],"20,-162 -8,-164 -30,-152 -4,-156")
class Bicho:
    """bicho sentado: gato, raposa. Orelha, cabeca e rabo mexem separados"""
    def __init__(s,nome,**troca): s.f={**FICHAS[nome],**troca}
    def desenha(s,c,cabeca=0.,orelha=0.,rabo=0.,abre=1.,olhar=0.,estica=0.,arrepio=0.):
        f=s.f; k=f["cores"]; e=estica; R=random.Random(3)
        q=[V(-52,-12)]; tam=f["rabo"]
        for j in range(6): q.append(q[-1]+gira(V(tam*.17,0),186+j*(17+rabo*.45)+rabo*.7))
        forma(c,fita(q,f["rabo_l"]*(1+.9*arrepio),"fumaca" if f["focinho"]>20 else "rabo"),k["pelo"],k["pelo_s"],5,.9,2)
        if f["focinho"]>20: F(c,fita(q[4:],f["rabo_l"]*.55,"ponta"),k["claro"])
        P=curva([V(-62,0),V(-78,-30),V(-70,-72),V(-42,-112-e),V(-8,-134-e*1.4),V(20,-128-e*1.4),V(36,-92-e*.6),(V(40,0),True)])
        def d():
            F(c,curva("6,-140! 44,-130! 48,0! 16,0! 10,-60"),k["claro"]); [F(c,curva(m),k["mancha"]) for m in f["manchas"]]
        forma(c,P,k["pelo"],k["pelo_s"],9,.9,4,d); forma(c,curva("-66,0! -72,-26 -50,-52 -20,-50 -4,-26 -2,-8 10,-6 12,0!"),k["pelo"],k["pelo_s"],6,.9,6); 
        for x in(16,34): forma(c,curva([V(x-9,-70),(V(x-9,-8),False),V(x-6,0),V(x+13,0),V(x+14,-8),V(x+7,-14),V(x+8,-70)]),k["claro"],k["claro_s"],4,.8,x)
        F(c,curva("6,-98 24,-104 42,-96! 42,-62! 8,-62!"),k["claro"])
        m=lambda z:gira(z+V(10,-128-e*1.6),cabeca,V(6,-120-e*1.4)); z=f["focinho"]; o=orelha
        for x,s2 in((-22,1),(18,-1)): # orelhas
            t=V(x-6*s2+(-16 if s2>0 else 6)*o,-62-f["orelha"]+8*abs(o)); forma(c,curva([(V(x-15,-34),True),(t,True),(V(x+15,-38),True)],m=None) if 0 else curva([(m(V(x-15,-34)),True),(m(t),True),(m(V(x+15,-38)),True)]),k["mancha"] if s2>0 else k["pelo"],k["pelo_s"],4,.9,5+x); F(c,curva([(m(V(x-7,-38)),True),(m(t*.8+V(x,-38)*.2),True),(m(V(x+7,-40)),True)]),k["dentro"],.8)
        P=curva([V(-38,-14),V(-34,-40),V(-6,-52),V(24,-46),V(40+z*.2,-26),V(44+z,-8),V(40+z*.85,2),V(16,10),V(-20,8)]); P=curva([m(V(*w)) for w in((-38,-14),(-34,-40),(-6,-52),(24,-46),(40+z*.2,-26),(44+z,-9),(40+z*.8,2),(16,10),(-20,8))])
        def d2(): F(c,curva([m(V(*w)) for w in((8,14),(14,-12),(34,-14),(60+z,-16),(60+z,14))]),k["claro"]); F(c,curva([(m(V(-44,-60)),True),(m(V(-2,-62)),True),(m(V(-8,-34)),False),(m(V(-24,-22)),False),(m(V(-44,-20)),True)]),k["mancha"])
        forma(c,P,k["pelo"],k["pelo_s"],6,.9,9,d2)
        if not EST["sil"]:
            for x in(4,28):
                w=m(V(x,-20))
                if abre<.15: risco(c,[m(V(x-7,-20)),m(V(x,-16)),m(V(x+7,-20))],2.8,k["olho"])
                else: F(c,curva([m(V(x-6,-20)),m(V(x,-20-7*abre)),m(V(x+6,-20)),m(V(x,-14))]),k["iris"]); F(c,curva([m(V(x-2.4+olhar*2,-20)),m(V(x+olhar*2,-20-6*abre)),m(V(x+2.4+olhar*2,-20)),m(V(x+olhar*2,-15))]),k["olho"]); w=m(V(x-1.5,-23)); c.drawCircle(float(w[0]),float(w[1]),1.3,tinta("#ffffff"))
            F(c,curva([m(V(40+z,-12)),m(V(46+z,-10)),m(V(41+z,-5))]),k["nariz"]); [risco(c,[m(V(34+z,-4+j)),m(V(52+z,-8+4*j)),m(V(66+z,-8+7*j))],1.1,k["claro_s"]) for j in(0,2)]
        if f["coleira"]: F(c,fita([m(V(-22,10)),m(V(4,18)),m(V(28,10))],8,"cheio"),k["coleira"]); w=m(V(10,22)); c.drawCircle(float(w[0]),float(w[1]),5,tinta(k["sino"]))
