"""Camera, luz, camadas e saida em video. Uma cena e um modulo com N, quadro(f)->BGR float e, se quiser, CORTES."""
import sys, os, subprocess, importlib.util, multiprocessing as mp
from .desenho import *
from .tempo import *
class Camera:
    """par (paralaxe): 1 = plano dos personagens; <1 mais longe, >1 mais perto. ref = ponto em que todas as camadas coincidem"""
    def __init__(s,x,y,z,giro=0.,ref=(0,-520)): s.x,s.y,s.z,s.g,s.ref=float(x),float(y),float(z),giro,ref
    def aplica(s,c,par=1.):
        z=s.z**(.55+.45*par); c.translate(W/2,H/2); c.rotate(s.g); c.scale(z,z); c.translate(-(s.ref[0]+(s.x-s.ref[0])*par),-(s.ref[1]+(s.y-s.ref[1])*par))
    def tela(s,p,par=1.): z=s.z**(.55+.45*par); q=gira(V(*p)-V(s.ref[0]+(s.x-s.ref[0])*par,s.ref[1]+(s.y-s.ref[1])*par),s.g); return q*z+V(W/2,H/2)
def no_mundo(cam,fn,par=1.,desfoque=0.):
    r=camada(lambda c:(cam.aplica(c,par),fn(c))); 
    if desfoque>.4: # borra com a cor ja multiplicada pelo alfa; sem isso nasce um halo escuro na borda
        a=r[...,3]; p=cv2.multiply(r,cv2.merge([a,a,a,np.ones_like(a)])); e=max(1,min(4,int(desfoque/1.6)))
        if e>1: p=cv2.resize(cv2.GaussianBlur(cv2.resize(p,(W//e,H//e),interpolation=cv2.INTER_AREA),(0,0),desfoque/e),(W,H),interpolation=cv2.INTER_LINEAR)
        else: p=cv2.GaussianBlur(p,(0,0),desfoque)
        r=p; r[...,:3]/=np.maximum(r[...,3:],1e-4)
    return r
def mapa_luz(cam,pos,raio,quente="#ffd9a0",frio="#5f7488",forca=1.15,degraus_=0,sem=77,par=1.):
    """multiplica a camada: perto da fonte fica quente e claro, longe fica frio. degraus_>0 = luz em faixas de gravura"""
    e=2 if degraus_ else 4; y,x=(g[::e,::e]+(e-1)/2 for g in grade()); q=cam.tela(pos,par); r=raio*cam.z; d2=((x-q[0])/r)**2+((y-q[1])/(r*.82))**2; t=np.exp(-d2*.9)   # campo suave: calcula menor e amplia
    if degraus_:
        n=_ruido(sem)[::e,::e]; v=t*degraus_+(n-.5)*.42; b=np.floor(v); t=np.clip((b+passo(v-b,.30,.70))/degraus_,0,1)
    a,b=rgbf(frio),rgbf(quente)*forca; return cv2.resize((a+(b-a)*t[...,None]).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
_R={}
def _ruido(sem):
    if sem not in _R: _R[sem]=fbm(7,14,sem)
    return _R[sem]
def brilho(img,cam,pos,raio,k="#ffcf80",forca=.5,par=1.):
    y,x=(g[::4,::4]+1.5 for g in grade()); q=cam.tela(pos,par); r=raio*cam.z; g=np.exp(-(((x-q[0])/r)**2+((y-q[1])/r)**2)*1.6)[...,None]*rgbf(k)*forca
    g=cv2.resize((1-np.clip(g,0,.95)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); return 1-cv2.multiply(1-np.clip(img,0,1).astype(np.float32),g)
def sombra_chao(c,fn,x,y,dx=.85,dy=-.26,k="#0d1a22",a=.45,b=2.5):
    """sombra projetada: a mesma figura, deitada no chao para o lado oposto a luz. dx>0 cai para a esquerda"""
    c.saveLayerAlpha(None,int(255*a)); m=skia.Matrix(); m.setAll(1,dx,x,0,dy,y,0,0,1); c.concat(m)
    with estado(sil=k): fn()
    c.restore()
_V={}
def vinheta(img,f=.22):
    if f not in _V: y,x=grade(); d=np.sqrt(((x-W/2)/(W*.75))**2+((y-H/2)/(H*.68))**2); _V[f]=cv2.merge([(1-f*np.clip(d-.45,0,1)**1.5*1.7).astype(np.float32)]*3)
    return cv2.multiply(np.asarray(img,np.float32),_V[f])
def _carrega(arq):
    s=importlib.util.spec_from_file_location("cena",arq); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
_M=None
def _ini(arq):
    global _M; cv2.setNumThreads(1); _M=_carrega(arq)
def _faz(f): return (np.clip(_M.quadro(f),0,1)*255).astype(np.uint8).tobytes()
def renderiza(arq,saida,a=0,b=None,procs=4,som=None):
    b=b or _carrega(arq).N; e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-crf","16","-preset","fast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",saida],stdin=subprocess.PIPE)
    with mp.get_context("spawn").Pool(procs,_ini,(arq,)) as p:
        for q in p.imap(_faz,range(a,b),chunksize=2): e.stdin.write(q)
    e.stdin.close(); return e.wait()
if __name__=="__main__":   # python -m motor2d.filme CENA.py saida.mp4 [ini fim]  |  python -m motor2d.filme CENA.py folha.png f1 f2 ...
    arq,s,*r=sys.argv[1:]
    if s.endswith(".mp4"): sys.exit(renderiza(arq,s,*map(int,r)))
    with mp.get_context("spawn").Pool(4,_ini,(arq,)) as p: L=[np.frombuffer(q,np.uint8).reshape(H,W,3) for q in p.map(_faz,map(int,r),chunksize=1)]
    cv2.imwrite(s,L[0] if len(L)==1 else np.hstack([cv2.resize(q,(360,640),interpolation=cv2.INTER_AREA) for q in L]))
