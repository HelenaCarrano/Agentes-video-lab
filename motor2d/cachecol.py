"""Cachecol de UM pano so: da duas voltas no pescoco e a mesma malha sai pelo ombro e voa.
Gola desenhada separada da cauda sempre parece colada; aqui a cauda e simulada presa exatamente na borda onde a volta acaba.

    k = Cachecol(pescoco, vento, N)                 # pescoco(t) -> (x, y) da base do pescoco, nas unidades da figura
    k.atras(img, f, mapa, cores)                    # 1. antes do pescoco
    ...pescoco e cabeca...
    k.frente(img, f, mapa, cores)                   # 2. depois; o cabelo solto vem por cima

Angulo da volta: 0 = frente, 90 = lado de quem olha, 180 = nuca. Figura olhando para +x, vento para -x."""
import numpy as np
from .desenho import passo
from .pano import Pano, desenha, cola, FPS
NV=15; FIM=np.radians(360+134)      # onde o pano deixa o pescoco: atras do ombro de ca
def volta(phi,v,t=0.):
    """ponto do pano em torno do pescoco. phi anda ao longo do cachecol; v (0..1) vai da borda de cima a de baixo"""
    k=np.clip(phi/(2*np.pi),0,1.4); a=phi                                                 # k: 0 = volta de dentro, 1 = volta de fora
    rx=9.4+3.1*k; rz=7.4+3.4*k; h=8.4+1.4*k; y0=6.4*k+(3.0+1.2*k)*np.cos(a)+(2.6+.6*k)*np.sin(a)   # cai na frente e do lado de quem olha: a boca abre
    y0=y0+3.6*passo(phi,2.45*np.pi,FIM); h=h-2.4*passo(phi,2.35*np.pi,FIM)                # antes de soltar, o pano aperta e desce para o ombro
    si=.25+.75*np.abs(np.sin(a))**1.2                                                     # na silhueta a dobra some, senao serrilha
    d=1.05*np.sin(2*np.pi*(1.15*v+.16*np.sin(a+k)+.30*k)+.2*np.sin(t*2.))*passo(np.minimum(v,1-v),-.05,.30)*si   # uma dobra larga por volta, nao muitas miudas
    r=(2.9-.7*np.clip(np.cos(a),0,1)**2)*np.sin(np.pi*np.clip(v*.90+.05,0,1))**.8-2.*(1-v)**3+d
    return np.stack([(rx+r)*np.cos(a),y0+(v-.5)*h,(rz+r)*np.sin(a)],-1)
def faixa(p0,p1,n,t=0.): return volta(np.linspace(p0,p1,n)[:,None]*np.ones((1,NV)),np.linspace(0,1,NV)[None]*np.ones((n,1)),t)
class Cachecol:
    def __init__(s,pescoco,vento,N,comp=150.,larg=52.,cai=30.,**k):
        """cai: o quanto a cauda desce em diagonal, para passar por baixo do cabelo"""
        s.p=lambda t:np.array([*pescoco(t),0.],float); s.vento=vento; s.cai=cai; B=volta(np.full(2,FIM),np.array([0.,1.]))
        s.cauda=Pano(lambda t:tuple(z+s.p(t) for z in B),vento,N,comp=comp,larg=larg,**{"pregas":.36,**k})
    def malha(s,f):
        """volta de fora + cauda numa malha so, com a emenda alisada para a dobra atravessar sem vinco"""
        f=int(np.clip(f,0,len(s.cauda.malhas)-1)); t=f/FPS; n=30; C=s.cauda.malhas[f].astype(float)-s.p(t); C[...,1]+=(s.cai*np.linspace(0,1,len(C))**.72*min(1.,s.vento(t)/300.))[:,None]
        V=faixa(2*np.pi-.55,FIM,n,t); V=V+(C[0]-V[-1])[None]*passo(np.arange(n)/(n-1),.42,1.)[:,None,None]; J=np.concatenate([V,C[1:]]); a,c=n-7,n+9; S=J.copy()
        for _ in range(10): S[a:c]=(S[a-1:c-1]+2*S[a:c]+S[a+1:c+1])/4
        return (S+s.p(t)).astype(np.float32)
    def atras(s,img,f,mapa,cores): return cola(img,*desenha((faixa(np.pi-.35,2*np.pi+.35,26,f/FPS)+s.p(f/FPS)).astype(np.float32),mapa,[_escurece(k,.5) for k in cores],alfa=(1.,1.)))
    def frente(s,img,f,mapa,cores):
        """a volta de fora vira cauda; a de dentro cai por cima dela"""
        cola(img,*desenha(s.malha(f),mapa,cores,alfa=(1.,.88))); return cola(img,*desenha((faixa(-.55,np.pi+.45,30,f/FPS)+s.p(f/FPS)).astype(np.float32),mapa,cores,alfa=(1.,1.)))
def _escurece(k,f): return "#"+"".join(f"{int(int(k[i:i+2],16)*f):02x}" for i in(1,3,5))
