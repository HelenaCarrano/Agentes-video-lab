"""Tempo da animacao. Tudo e funcao pura do quadro: nada guarda estado, entao os quadros renderizam em paralelo.
Chaves: [(quadro, valor), ...]. Valor pode ser numero ou tupla."""
import math, numpy as np
FPS=24
def dois(f): return f-f%2      # personagem: um desenho a cada 2 quadros
def tres(f): return f-f%3      # vapor, chama, neve
def suave(t): t=min(1.,max(0.,t)); return t*t*(3-2*t)
def _v(x): return np.asarray(x,float) if isinstance(x,(tuple,list,np.ndarray)) else float(x)
def poses(f,ks):
    """entra e sai devagar entre as chaves; duas chaves iguais = pose segurada"""
    if f<=ks[0][0]: return _v(ks[0][1])
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if f<b: return _v(x)+(_v(y)-_v(x))*suave((f-a)/(b-a))
    return _v(ks[-1][1])
def degraus(f,ks):
    v=ks[0][1]
    for a,x in ks:
        if f>=a: v=x
    return v
def mola(f,ks,freq=2.2,amort=.55):
    """vai ate o alvo, passa do ponto e assenta. freq baixa e amort baixo = pano, fita, cabelo; freq alta e amort ~.7 = corpo"""
    w=2*math.pi*freq/FPS; wd=w*math.sqrt(1-amort**2); y=_v(ks[0][1]); ant=y
    for a,x in ks[1:]:
        t=f-a; x=_v(x)
        if t>0: y=y+(x-ant)*(1-math.exp(-amort*w*t)*(math.cos(wd*t)+amort*w/wd*math.sin(wd*t)))
        ant=x
    return y
def gesto(f,ks,antecipa=.14,q=7,freq=2.0,amort=.68):
    """mola com antecipacao: q quadros antes de cada mudanca, vai um pouco para o lado contrario"""
    n=[ks[0]]; ant=_v(ks[0][1])
    for a,x in ks[1:]: x=_v(x); n+=[(a-q,ant-(x-ant)*antecipa),(a,x)]; ant=x
    return mola(f,n,freq,amort)
def arrasto(fn,f,atraso=5,ganho=1.):
    """quanto um pedaco solto fica para tras: diferenca entre a pose de antes e a de agora"""
    return ganho*(fn(f-atraso)-fn(f))
def arco(f,a,b,p0,p1,altura=60.):
    """mao e objeto andam em arco, nunca em linha reta. altura>0 sobe"""
    t=suave((f-a)/(b-a)); p0,p1=_v(p0),_v(p1); q=p0+(p1-p0)*t; q[1]-=altura*4*t*(1-t); return q
def respira(f,per=62,fase=0.): return .5-.5*math.cos(2*math.pi*(tres(f)/per+fase))
def piscada(f,quando,seg=4):
    """meio fechado, fechado, meio, aberto. devolve o fator que multiplica a abertura do olho"""
    for a in quando:
        t=f-a
        if 0<=t<2 or 2+seg<=t<4+seg: return .4
        if 2<=t<2+seg: return 0.
    return 1.
