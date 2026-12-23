"""Folha de modelo de um personagem: python -m motor2d.ficha NOME saida.png
Poses, expressoes e silhueta, para aprovar ANTES de animar."""
import sys
from .rig import *
def folha(nome):
    b=(Bicho if "focinho" in FICHAS.get(nome,{}) else Boneco)(nome); pap="#e8dbb9"
    def d(c):
        ret(c,0,0,W,H,pap)
        def poe(x,y,e,fn): c.save(); c.translate(x,y); c.scale(e,e); fn(); c.restore()
        if isinstance(b,Bicho):
            for x,y,k in((300,560,{}),(800,560,dict(orelha=1,rabo=30,abre=.6)),(300,1100,dict(cabeca=-14,abre=0)),(800,1100,dict(cabeca=16,estica=14,arrepio=1))): poe(x,y,2.4,lambda:b.desenha(c,**k))
            with estado(sil="#24485a"): poe(520,1750,2.4,lambda:b.desenha(c))
            return
        poe(270,640,1.25,lambda:b.desenha(c,{})); poe(760,640,1.25,lambda:b.desenha(c,dict(tronco=22,cabeca=14,abre=0,mao1=(215,-60),mao2=(200,-60),balanco=-8,fita=20)))
        poe(210,1330,.86,lambda:b.desenha(c,dict(base="pe",mao1=(70,-470),mao2=(80,-470)))); poe(500,1330,.86,lambda:b.desenha(c,dict(base="pe",passo=.25,tronco=5,mao1=(60,-440),mao2=(120,-470),balanco=10,fita=-16)))
        with estado(sil="#24485a"): poe(850,1330,1.15,lambda:b.desenha(c,dict(mao1=(150,-260),mao2=(130,-200),gesto1="segura")))
        for i,k in enumerate((dict(abre=.75),dict(abre=0),dict(abre=1.1,sobr=1,boca=-1),dict(abre=.5,boca=1.5,cabeca=8))):
            c.save(); c.clipRect(skia.Rect.MakeLTRB(i*270+6,1400,i*270+264,1900)); ret(c,0,1400,W,1900,"#dccba4"); poe(i*270+110,2330,2.0,lambda:b.desenha(c,k)); c.restore()
    return papel(camada(d)[...,:3],.8,0)
if __name__=="__main__": cv2.imwrite(sys.argv[2],(folha(sys.argv[1])*255).astype(np.uint8))
