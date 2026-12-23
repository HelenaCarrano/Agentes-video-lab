"""Traco, forma com sombra de cel automatica, textura de impressao, luz. Coordenadas: x direita, y para baixo."""
import skia, cv2, numpy as np, math, random
W,H=1080,1920
EST=dict(luz=(.8,-.6),sil=None,tinta="#14202a",linha=1.35,rim=None)      # estado do desenho; use com `estado(...)`
class estado:
    def __init__(s,**k): s.k=k
    def __enter__(s): s.a=dict(EST); EST.update(s.k)
    def __exit__(s,*_): EST.clear(); EST.update(s.a)
def cor(h,a=1.): return skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),int(max(0,min(1,a))*255))
def rgbf(h): return np.array([int(h[i:i+2],16)/255 for i in(5,3,1)],np.float32)   # BGR 0..1
def mistura(a,b,t): return "#"+"".join(f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}" for i in(1,3,5))
def tinta(k,a=1.,b=0,w=0):
    p=skia.Paint(AntiAlias=True,Color=cor(EST["sil"] or k,1. if EST["sil"] else a))
    if b: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap)
    return p
def V(x,y): return np.array([x,y],float)
def gira(q,g,o=(0,0)):
    a=math.radians(g); d=np.asarray(q,float)-o; return np.array([o[0]+d[0]*math.cos(a)-d[1]*math.sin(a),o[1]+d[0]*math.sin(a)+d[1]*math.cos(a)])
def uni(v): return v/(np.hypot(*v)+1e-6)
def pts(txt,m=None):
    """'x,y x,y! ...' -> [(ponto,quina)], passando pela transformacao m"""
    o=[]
    for t in txt.split(): q=np.array([float(k) for k in t.strip("!").split(",")]); o.append((m(q) if m else q,t.endswith("!")))
    return o
def curva(l,fecha=True,m=None):
    if isinstance(l,str): l=pts(l,m)
    l=[(np.asarray(a[0],float),a[1]) if isinstance(a,tuple) and isinstance(a[1],(bool,np.bool_)) else (np.asarray(a,float),False) for a in l]
    n=len(l); p=[a[0] for a in l]; q=[a[1] for a in l]; R=skia.Path(); R.moveTo(*map(float,p[0]))
    for i in range(n if fecha else n-1):
        a,b=p[i],p[(i+1)%n]; pa=p[(i-1)%n] if fecha or i else a; pb=p[(i+2)%n] if fecha or i+2<n else b; k=np.hypot(*(b-a))
        ta=np.zeros(2) if q[i] else (b-pa)*.18; tb=np.zeros(2) if q[(i+1)%n] else (pb-a)*.18
        ta*=min(1,.55*k/(np.hypot(*ta)+1e-6)); tb*=min(1,.55*k/(np.hypot(*tb)+1e-6)); R.cubicTo(*map(float,(*(a+ta),*(b-tb),*b)))
    if fecha: R.close()
    return R
def amostra(l,n=28,m=None):
    p=[a[0] for a in pts(l,m)] if isinstance(l,str) else [np.asarray(a,float) for a in l]
    if len(p)==2: return [p[0]+(p[1]-p[0])*i/n for i in range(n+1)]
    p=np.asarray([2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]); s=len(p)-3; u=np.linspace(0,s,n+1); i=np.minimum(u.astype(int),s-1); t=(u-i)[:,None]; a,b,c,d=p[i],p[i+1],p[i+2],p[i+3]
    return list(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
PERF={"ambos":lambda t:math.sin(math.pi*t)**.7,"ponta":lambda t:(1-t)**.75,"cheio":lambda t:1.,"mecha":lambda t:min(1,t*4+.3)*(1-t**1.6)**.9,"pano":lambda t:.75+.45*t,"rabo":lambda t:1. if t<.88 else math.sqrt(max(0,1-((t-.88)/.12)**2)),"fumaca":lambda t:math.sin(math.pi*t**.8)**.8}
def fita(l,w,perfil="ambos",m=None,n=28):
    p=np.asarray(amostra(l,n,m)); q=np.pad(p,((1,1),(0,0)),"edge"); d=q[2:]-q[:-2]; d/=np.hypot(d[:,0],d[:,1])[:,None]+1e-6
    if perfil not in _PF or len(_PF[perfil])!=n+1: _PF[perfil]=np.array([PERF[perfil](i/n) for i in range(n+1)])
    h=np.stack([-d[:,1],d[:,0]],1)*(w*_PF[perfil]/2)[:,None]; P=skia.Path(); P.addPoly([skia.Point(*z) for z in np.vstack([p+h,(p-h)[::-1]]).tolist()],True); return P
_PF={}
def F(c,p,k,a=1.,b=0): c.drawPath(p,tinta(k,a,b))
def risco(c,l,w,k=None,a=1.,perfil="ambos",m=None,b=0): c.drawPath(fita(l,w,perfil,m),tinta(k or EST["tinta"],a,b))
def ret(c,x0,y0,x1,y1,k,a=1.,b=0): c.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),tinta(k,a,b))
def linha(c,x0,y0,x1,y1,w,k=None,a=1.): c.drawLine(x0,y0,x1,y1,tinta(k or EST["tinta"],a,0,w))
def grad(c,p,k0,k1,y0,y1,a0=1.,a1=1.): c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[cor(k0,a0),cor(k1,a1)])))
def nanquim(c,p,w=1.,sem=0,k=None,a=.85):
    """contorno a tinta: engrossa, afina e as vezes levanta do papel"""
    if EST["sil"]: return
    e=EST["linha"]*w; m=skia.PathMeasure(p,False); pt=tinta(k or EST["tinta"],a)
    while True:
        L=m.getLength(); n=max(2,int(L/5)); f=sem*1.7+L*.013; ant=None
        for i in range(n+1):
            q=m.getPosTan(L*i/n); q=q[0] if isinstance(q,(tuple,list)) else q; u=L*i/n; z=.5*math.sin(u*.031+f)+.32*math.sin(u*.083+f*2.3)+.18*math.sin(u*.21+f*3.1)
            if ant is not None and z>-.90: c.drawLine(ant[0],ant[1],q.x(),q.y(),tinta(k or EST["tinta"],a,0,e*(.78+.34*z)))
            ant=(q.x(),q.y())
        if not m.nextContour(): return
def forma(c,p,k,som=None,ks=8.,w=1.,sem=0,dentro=None,rim=1.):
    """preenche, poe a sombra dura do lado oposto a luz e contorna. A luz vem de EST['luz'] e vale para qualquer personagem"""
    F(c,p,k)
    if EST["sil"]: return
    lx,ly=EST["luz"]; c.save(); c.clipPath(p,doAntiAlias=True)
    if dentro: dentro()
    if som and ks:
        q=skia.Path(p); q.offset(lx*ks,ly*ks); c.save(); c.clipPath(q,skia.ClipOp.kDifference,True); c.drawPaint(tinta(som,.92)); c.restore()
    if EST["rim"] and rim:
        q=skia.Path(p); q.offset(-lx*3.4*rim,-ly*3.4*rim); c.save(); c.clipPath(q,skia.ClipOp.kDifference,True); c.drawPaint(tinta(EST["rim"],.85)); c.restore()
    c.restore()
    if w: nanquim(c,p,w,sem)
def lasca(c,r,x,y,l,w,k,a=1.): F(c,curva([V(x-l,y),V(x-l*.2,y-w),V(x+l,y+r.uniform(-w,w)*.3),V(x+l*.1,y+w)]),k,a)
# ---------------- raster
_yx=None
def grade():
    global _yx
    if _yx is None: _yx=np.mgrid[0:H,0:W].astype(np.float32)
    return _yx
def passo(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fbm(sx,sy,sem,o=5):
    r=np.random.default_rng(sem); a=np.zeros((H,W),np.float32); t=0
    for k in range(o): n=r.random((int(sy*2**k)+3,int(sx*2**k)+3)).astype(np.float32); a+=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)*.55**k; t+=.55**k
    return a/t
def camada(fn):
    s=skia.Surface(W,H); c=s.getCanvas(); c.clear(0); fn(c); return s.toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255
def cobre(img,r,luz=None):
    """poe a camada RGBA sobre a imagem; so mexe nas linhas onde ha tinta"""
    a=r[...,3]; l=np.flatnonzero(cv2.reduce(a,1,cv2.REDUCE_MAX)[:,0]>0)
    if not len(l): return img
    z=slice(l[0],l[-1]+1); a=cv2.merge([a[z]]*3); k=np.ascontiguousarray(r[z][...,:3])
    if luz is not None: k=cv2.multiply(k,luz[z])
    b=np.ascontiguousarray(img[z],np.float32); o=np.array(img,np.float32); o[z]=cv2.add(b,cv2.multiply(cv2.subtract(k,b),a)); return o
_T={}
def papel(img,forca=1.,lascas=1.):
    """textura de impressao, parada na tela. lascas: tinta que falhou (use so no cenario, nunca em pele)"""
    if not _T:
        r=np.random.default_rng(8); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.8); _T["g"]=g/g.std(); _T["m"]=fbm(4,7,3)-.5
        l=cv2.GaussianBlur(r.normal(0,1,(H//40,W)).astype(np.float32),(0,0),.7); _T["v"]=cv2.resize(l,(W,H),interpolation=cv2.INTER_CUBIC)*passo(fbm(3,2,19),.45,.68); _T["f"]=passo(fbm(60,100,5,3),.74,.80)*passo(fbm(3,5,23),.5,.7)
    k=(forca,lascas); g=np.asarray(img,np.float32)
    if k not in _T: _T[k]=cv2.merge([(1+forca*(.10*_T["m"]+.016*_T["g"]+.022*_T["v"]*lascas)).astype(np.float32)]*3)
    o=cv2.multiply(g,_T[k])
    if lascas: esc=1-passo(cv2.cvtColor(g,cv2.COLOR_BGR2GRAY),.35,.7); o=o+cv2.merge([(lascas*forca*_T["f"]*(.08*esc-.05*(1-esc))).astype(np.float32)]*3)
    return np.clip(o,0,1)
