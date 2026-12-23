"""Cabelo comprido ao vento: poucas mechas LARGAS em S, com inercia. Nao se anima fio por fio.
Cada pedaco da mecha e uma mola que persegue o vento: firme na raiz, mole e atrasada na ponta.

    c = Cabelo(vento, N, corpo=lambda t: altura_do_corpo(t))        # simula uma vez (menos de 1 s para 12 s de video)
    c.pinta(canvas, f, (x, y), escala)                              # (x, y): centro da cabeca na tela, ja com o balanco do corpo

vento(t) -> a MESMA funcao do pano: 0 parado, 300 vento bom. corpo(t) -> sobe e desce do passo, nas unidades da figura.
Unidades: cabeca com uns 40 de altura, y para baixo, figura olhando para +x (cabelo voa para -x). Para virar: c.scale(-1,1)."""
import numpy as np
from .desenho import passo, curva, F, skia
KU=(0.,.14,.34,.56,.80,1.)      # onde, ao longo da mecha, vale cada angulo da lista
# raiz (a partir do centro da cabeca), comprimento, largura, angulos no vento (0 = para tras, 90 = para baixo), altura na massa (0 em cima, 1 embaixo), tom (0 atras .. 2 na frente)
LONGO=(((-10.,-24.5),84,7.5,(58,30,4,-10,4,40),.0,0),
       ((-9.,-21.),88,3.2,(62,36,14,-2,20,50),.12,0),       # fio solto
       ((-3.5,-9.5),66,12.,(66,52,30,12,4,-4),1.,0),
       ((-8.5,-21.),112,16.,(64,36,12,2,26,-6),.3,1),
       ((-4.,-12.),90,3.6,(66,48,22,14,44,80),.9,0),        # fio solto
       ((-4.5,-13.),86,16.,(66,48,24,8,34,64),.75,1),
       ((-6.5,-17.),100,17.,(66,42,18,2,30,60),.52,2))
PRETO=dict(tons=("#0b0f10","#0e1314","#111718"),luz="#3a4543",meia="#2c3634",sombra="#050708")
class Cabelo:
    def __init__(s,vento,N,mechas=LONGO,corpo=lambda t:0.,fps=24,n=40,sub=6,antes=5.):
        s.mechas=mechas; s.n=n; u=np.linspace(0,1,n); s.u=u; m=len(mechas); al=np.array([M[4] for M in mechas])[:,None]; s.co=np.array([M[1] for M in mechas],float); la=np.array([M[2] for M in mechas]); fino=(la<.3*la.max()).astype(float)[:,None]
        jan=np.hanning(13)/np.hanning(13).sum(); A=np.array([np.convolve(np.pad(np.interp(u,KU,M[3]),6,"edge"),jan,"valid") for M in mechas])
        k=(7.5-3.9*u**.7)**2; d=2*(.95-.30*u)*np.sqrt(k); dt=1/(fps*sub); th=None; om=np.zeros((m,n)); s.th=[]
        for q in range(int(-antes*fps*sub),N*sub+1):
            t=q*dt; w=passo(np.array([min(1.25,vento(t-.40*z)/300.) for z in u[::3]]),-.12,.80); w=np.interp(u,u[::3],w)[None]      # o vento chega depois na ponta
            onda=(4+31*u**1.15)*(.86+.14*np.sin(.53*t+1.))*np.sin(5.6*u-3.1*t-.75*al+.35*np.sin(.41*t))      # uma onda larga so, da raiz para a ponta e das mechas de cima para as de baixo
            onda=onda+(.6+3.2*u)*np.sin(7.5*u-4.1*t-1.1*al+2.)*.7+4.5*np.sin(1.05*t-.5*al)*(.4+u)             # detalhe pequeno + a massa inteira que respira
            onda=onda+(al-.5)*5*np.sin(.8*t+.6)*u+fino*5*u*np.sin(3.5*t-6*u+al*5)                            # as mechas abrem e fecham devagar; fio solto brinca mais
            T=np.radians((84+4*np.sin(5*u+al*3))*(1-w)+A*w+onda*(.16+.84*w))                                 # sem vento, a mesma mecha pende
            if th is None: th=T.copy()
            viz=np.zeros_like(th); viz[:,1:-1]=th[:,:-2]+th[:,2:]-2*th[:,1:-1]; viz[:,-1]=th[:,-2]-th[:,-1]
            acb=(corpo(t+.02)-2*corpo(t)+corpo(t-.02))/4e-4
            om=om+((T-th)*k-d*om+viz*220.-acb*np.cos(th)/s.co[:,None]*.45)*dt; th=th+om*dt
            if q>=0 and q%sub==0: s.th.append(th.copy())
        s.th=np.array(s.th)
        # o sobe e desce do passo se dissolve ao longo do fio: a raiz acompanha a cabeca, a ponta flutua. Sem isso a cabeleira treme
        s.cb=np.array([[corpo(f/fps-.30*z)*(1-.92*passo(z,0.,.75))-corpo(f/fps) for z in u] for f in range(N+1)])
    def linha(s,i,f):
        """linha do meio da mecha i no quadro f, a partir da raiz dela"""
        f=int(np.clip(f,0,len(s.th)-1)); a=s.th[f,i]; P=np.zeros((s.n,2)); P[1:]=np.cumsum(np.c_[-np.cos(a),np.sin(a)][:-1]*(s.co[i]/(s.n-1)),0); P[:,1]+=s.cb[f]; return P+np.array(s.mechas[i][0])
    def largura(s,i): u=s.u; return s.mechas[i][2]*.5*(.62+.38*passo(u,0,.22))*np.clip(1-u**1.75,0,1)**1.15      # afina tarde e devagar: ponta curta parece garra
    def pinta(s,c,f,em=(0,0),e=1.,cores=PRETO):
        """pinta no canvas do skia, das mechas de tras para as da frente. A luz e uma pincelada que corre DENTRO da mecha"""
        c.save(); c.translate(*map(float,em)); c.scale(e,e)
        for i in sorted(range(len(s.mechas)),key=lambda j:s.mechas[j][5]):
            P,h=s.linha(i,f),s.largura(i); g=poligono(contorno(P,h)); F(c,g,cores["tons"][s.mechas[i][5]])
            if s.mechas[i][2]<5: continue
            c.save(); c.clipPath(g,doAntiAlias=True)
            for v,esp,u0,u1,k,op in((-.42,.95,.10,.86,"luz",.55),(.30,.75,.22,.80,"meia",.55),(.92,.55,.06,.74,"sombra",.7)): F(c,poligono(pincel(P,h,v,esp,u0,u1)),cores[k],op,.55)
            c.restore()
        c.restore()
def poligono(p): g=skia.Path(); g.addPoly([skia.Point(*map(float,q)) for q in p],True); return g
def contorno(P,h,a=-1.,b=1.):
    """fita entre as fracoes a e b da largura"""
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-6; N=np.c_[-T[:,1],T[:,0]]; return np.vstack([P+N*(h*b)[:,None],(P+N*(h*a)[:,None])[::-1]])
def pincel(P,h,v,esp,u0,u1):
    """pincelada na posicao v (-1..1) da largura, nascendo e morrendo fina"""
    u=np.linspace(0,1,len(P)); k=np.sin(np.pi*np.clip((u-u0)/(u1-u0),0,1))**.8*esp/np.maximum(h,.6); i=(u>=u0)&(u<=u1); return contorno(P[i],h[i],(v-k)[i],(v+k)[i])
def mede(cab,N,corpo=lambda t:0.,fps=24):
    """suavidade em numeros, na ponta das mechas largas: (amplitude, trocas de sentido por segundo, % de energia acima de 1 Hz). Compare antes e depois de mexer"""
    R=[]
    for i,M in enumerate(cab.mechas):
        if M[2]<5: continue
        y=np.array([cab.linha(i,f)[-1,1]+corpo(f/fps) for f in range(N)]); S=np.abs(np.fft.rfft((y-y.mean())*np.hanning(N)))**2; q=np.fft.rfftfreq(N,1/fps); R.append((np.ptp(y),(np.diff(np.sign(np.diff(y)))!=0).sum()*fps/N,100*S[q>1].sum()/S.sum()))
    return np.array(R)
