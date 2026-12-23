"""Exemplo: tres panos com a mesma peca, so trocando numeros. Cachecol, bandeira e cortina, no mesmo vento, que sopra, para e volta."""
import sys, os; sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../..")))
from motor2d.filme import *; from motor2d.pano import Pano
N=96; CORTES=[]
def vento(t): return 300*(1+.15*np.sin(t*1.4))*(1-.8*passo(t,1.3,2.)+.8*passo(t,2.7,3.3))
_P={}
def panos():
    if not _P:
        _P["cachecol"]=Pano(lambda t:((9,-141,0),(-9,-120,5)),vento,N,comp=236,larg=136)
        _P["bandeira"]=Pano(lambda t:((0,0,0),(0,150,0)),vento,N,comp=300,larg=165,pregas=1.,peso=.7,abre=.15)
        _P["cortina"]=Pano(lambda t:((0,0,0),(300,0,0)),lambda t:vento(t)*.42,N,comp=300,larg=330,pregas=.9,peso=4.,abre=0.,cai=True)
    return _P
def quadro(f):
    p=panos(); img=np.full((H,W,3),rgbf("#eceae3"),np.float32); img=mistura_chao(img)
    p["cachecol"].pinta(img,f,lambda q:q*2.2+[800,620],("#470a0b","#b01e19","#f07a60"))
    img[700:1240,858:868]=rgbf("#23292a"); p["bandeira"].pinta(img,f,lambda q:q*1.9+[858,715],("#14282e","#3f6a70","#b9d2cc"))
    img[1290:1300,220:860]=rgbf("#23292a"); p["cortina"].pinta(img,f,lambda q:q*1.75+[270,1298],("#6b4a1c","#cf9a45","#ffe6ae"),alfa=(.95,.86))
    return img
def mistura_chao(img): y,x=grade(); return img*(1-.10*passo(y,300,1920))[...,None]
