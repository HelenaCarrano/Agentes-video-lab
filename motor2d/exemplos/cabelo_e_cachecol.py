"""Exemplo: cabelo com inercia + cachecol de um pano so, no mesmo vento, que sopra, para e volta, numa figura que anda.
O corpo aqui e so um apoio em silhueta. Ordem: volta de tras, pescoco e cabeca, volta da frente com a cauda, cabelo."""
import sys, os; sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../..")))
from motor2d.filme import *; from motor2d.cabelo import Cabelo; from motor2d.cachecol import Cachecol
N=144; CORTES=[]; E=4.8; X,Y=800,700
def vento(t): return 300*(1+.15*np.sin(t*1.4))*(1-.85*passo(t,2.,2.8)+.85*passo(t,3.8,4.8))
def corpo(t): return -1.3+1.4*math.cos(2*math.pi*t/.76)      # sobe e desce do passo
_P={}
def pecas():
    if not _P: _P.update(cab=Cabelo(vento,N,corpo=corpo),cach=Cachecol(lambda t:(4.4,15.+corpo(t)),vento,N))
    return _P
def quadro(f):
    p=pecas(); b=corpo(f/24); mapa=lambda q:q*E+[X,Y]; k=("#4a0a0b","#b51f18","#d9523d"); img=np.full((H,W,3),rgbf("#e6e5de"),np.float32)*(1-.10*passo(grade()[0],300,1920))[...,None]
    no=lambda fn:camada(lambda c:(c.translate(X,Y+b*E),c.scale(E,E),fn(c)))
    img=cobre(img,no(lambda c:F(c,curva("-13,27 0,18 14,21 21,36 25,240! -30,240! -22,52"),"#171d1f")))
    p["cach"].atras(img,f,mapa,k)
    img=cobre(img,no(lambda c:(F(c,curva("-3,4 10,6 10,20 -4,20"),"#c9a185"),F(c,curva("-14,-14 -8,-30 6,-31 15,-20 17,-8 19.5,-2 16.5,1 16,9 9,14 0,8 -10,2"),"#dcb79b"),
        F(c,curva("17,-13 15,-25 5,-34 -8,-32 -16,-22 -14,-6 -4,2 3,1 5,-10 12,-20"),"#0e1314"))))
    p["cach"].frente(img,f,mapa,k)
    return cobre(img,camada(lambda c:p["cab"].pinta(c,f,(X,Y+b*E),E)))
