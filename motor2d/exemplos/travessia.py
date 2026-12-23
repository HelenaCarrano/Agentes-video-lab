"""Exemplo: personagem e cenario novos so com pecas do motor. Ela atravessa a neve com a lanterna; a raposa so mexe a cabeca. 4 s em ciclo."""
import sys, os; sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../..")))
from motor2d.filme import *; from motor2d.rig import *; from motor2d.cenario import *
N=96; CORTES=[]; ELA,RAP=Boneco("viajante"),Bicho("raposa"); PN=PAL_NOITE
CICLO=32; PASSADA=184*.95     # quadros por ciclo (dois passos) e quanto ela anda nele: a perna abre 46 para cada lado, o pe no chao nao pode escorregar
def anda(f): return -300+PASSADA*dois(f)/CICLO
def ela(f):
    d=dois(f); ph=d/CICLO; a=math.sin(2*math.pi*ph); at=math.sin(2*math.pi*(ph-.12)); s2=math.sin(4*math.pi*(ph-.1))
    return dict(base="pe",passo=ph%1 or 1e-6,tronco=5+1.2*s2,cabeca=-3-1.4*s2+gesto(d,[(0,0),(46,-9),(80,2)],.2,5),mao1=(96+10*at,-452+5*s2),mao2=(30-34*a,-440),gesto1="segura",ang1=6,balanco=9+6*at,fita=8*at,abre=.85*piscada(d,(20,72)),obj1=lambda c,q,g:lanterna_mao(c,q,-7*at,e=1.0))
def quadro(f):
    d=dois(f); x=anda(f); cam=Camera(-60+PASSADA*f/CICLO*.8,-430-10*suave(f/96),1.0+.05*suave(f/96)); L=(x+130,-330)
    img=no_mundo(cam,lambda c:(ceu(c,-3000,3000,-2600,200),lua(c,190,-1010,130)),.12)[...,:3]
    img=cobre(img,no_mundo(cam,lambda c:monte(c,-60,-120,900,640),.25)); img=cobre(img,no_mundo(cam,lambda c:(colina(c,-2200,2400,-170,30,PN["monte_l"],PN["monte"],900,1.),[pinheiro(c,-1200+i*150+40*math.sin(i*3),-150+20*math.sin(i*2),300+90*math.sin(i*1.7),sem=i) for i in range(18)]),.5))
    img=papel(img,1.); img=cobre(img,(no_mundo(cam,lambda c:(portal(c,420,-40,1.15),pinheiro(c,-560,-30,760,sem=40),pinheiro(c,860,-30,680,sem=41)),.8)))
    img=cobre(img,no_mundo(cam,lambda c:(colina(c,-2000,2600,-34,10,PN["neve"],PN["neve_s"],1500,.6),[pegada(c,-300+PASSADA*(i/2-3)+(46*.95),6+(5 if i%2 else -3),PN["neve_ss"],.9) for i in range(40) if -300+PASSADA*(i/2-3)+90<x])),mapa_luz(cam,(L[0],30),420,quente="#ffd18c",frio="#7fa2b0",degraus_=4,forca=1.08))
    p=ela(f); r=dict(cabeca=gesto(d,[(0,-6),(30,8),(62,-2)],.2,4),orelha=mola(d,[(0,0),(26,1),(44,0)],4,.4),rabo=8*math.sin(tres(f)*.07),abre=piscada(d,(56,)))
    def gente(c):
        sombra_chao(c,lambda:(c.scale(.95,.95),ELA.desenha(c,p)),x,10,1.3,-.16,k=PN["ceu"],a=.42); sombra_chao(c,lambda:(c.scale(-.9,.9),RAP.desenha(c,**r)),500,34,-1.3,-.16,k=PN["ceu"],a=.42)
        with estado(luz=(.75,.35),rim="#ffd791"): c.save(); c.translate(x,10); c.scale(.95,.95); ELA.desenha(c,p); c.restore()
        with estado(luz=(-.8,-.2),rim="#ffd791"): c.save(); c.translate(500,34); c.scale(-.9,.9); RAP.desenha(c,**r); c.restore()
    img=cobre(img,no_mundo(cam,gente),mapa_luz(cam,L,520,quente="#ffe0ae",frio="#86a3b0",forca=1.08)); img=brilho(img,cam,L,210,"#ffb95e",.45)
    img=cobre(img,no_mundo(cam,lambda c:colina(c,-2000,2600,330,34,PN["neve_s"],PN["neve_ss"],1800,2.4),1.4,5.)); img=cobre(img,no_mundo(cam,lambda c:nevasca(c,f,-1300,1500,-1600,700),1.1)); img=cobre(img,no_mundo(cam,lambda c:nevasca(c,f,-1300,1500,-1600,900,16,11.,3.,sem=8),1.5,5.))
    return vinheta(papel(img,.45,0),.25)
