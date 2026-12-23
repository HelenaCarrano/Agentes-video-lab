"""Pano solto ao vento: cachecol, capa, bandeira, cortina, vela, fita.
Nao se desenha o balanco: simula-se um tecido (rede 3D de pontos, presa numa borda) e a luz sai da direcao de cada pedaco.

    p = Pano(prende, vento, N, comp=236, larg=136)            # simula uma vez e guarda em disco
    p.pinta(img, f, lambda q: q*1.6+[400,900], ("#470a0b","#b01e19","#f07a60"))   # sombra, meio, luz

prende(t) -> (a, b): as duas pontas da borda presa, (x,y,z), t em segundos. Se a figura anda, as pontas andam junto.
vento(t)  -> forca. 0 parado, 80 brisa, 300 vento bom, 420 rajada. Use A MESMA funcao no capim, no cabelo e no som.
Unidades: as da figura, com y para baixo e o vento indo para `para` (-1 esquerda, 1 direita)."""
import os, hashlib, tempfile, inspect
import numpy as np, cv2
FPS=24
def _liga(A,B,l,wa,wb):
    d=B-A; n=np.linalg.norm(d,axis=-1,keepdims=True)+1e-9; c=d*(1-l/n); return A+c*wa,B-c*wb
def simula(prende,vento,N,comp=236.,larg=136.,pregas=.45,peso=1.,abre=.40,para=-1,cai=False,nu=44,nv=15,sub=10,ite=9,sem=3,aquece=60):
    """devolve (N,nu,nv,3). pregas: quanto a borda presa e franzida (1 = esticada). peso: 0.6 bandeira leve, 1 cachecol, 4 cortina (o vento empurra menos; com peso 1 ela voa como lencol).
    abre: o quanto o vento abre a largura. cai=True: comeca pendurado (cortina) em vez de esticado no vento"""
    e=comp/236.; larg=larg/e; r=np.random.default_rng(sem); lu,lv=236./(nu-1),larg/(nv-1); prende_=lambda t:[np.asarray(q,float)/e for q in prende(t)]   # conta sempre no mesmo tamanho: o vento vale igual para qualquer pano
    a,b=prende_(-aquece/FPS); v=np.linspace(0,1,nv)[:,None]; P=np.zeros((nu,nv,3))
    for i in range(nu): P[i]=a+(b-a)*v*(1+i/nu*(2.2*((1-pregas)/.55)))+np.array([para*lu*i*.92,i*.9,0]); P[i,:,2]+=np.sin(v[:,0]*9+i*.35)*5
    if cai:   # nasce pendurado e ja na largura do tecido; nascer esticado da um tranco que joga tudo para cima
        for i in range(nu): g=(pregas+(1-pregas)*min(1,i/9))*larg/(np.linalg.norm(b-a)+1e-9); P[i,:,:2]=((a+b)/2+(b-a)*(v-.5)*(g if i else 1))[:,:2]+[0,lu*i*.98]
    P+=r.normal(0,.4,P.shape); Q=P.copy(); dt=1./(FPS*sub); saida=[]; fa=r.uniform(0,6.28,(6,)); u=np.linspace(0,1,nu)[:,None]; w_=np.linspace(0,1,nv)[None]
    franze=(pregas+(1-pregas)*np.clip(np.arange(nu)/9.,0,1))[:,None,None]*lv
    for f in range(-aquece,N):
        for s in range(sub):
            t=(f+s/sub)/FPS; w=vento(t); vel=P-Q; n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
            W=np.zeros_like(P)   # vento com ondas que correm do lado preso para a ponta
            W[...,0]=para*w*(1+.28*np.sin(u*5-t*4.1+fa[0])+.2*np.sin(w_*4+t*2.3+fa[1]))
            W[...,1]=w*(-.03+abre*(w_-.5)*np.clip(u*2,0,1)+.42*np.sin(u*6.5-t*4.7+fa[2])*(.4+u)+.18*np.sin(u*13-t*8.3+w_*3+fa[3]))
            W[...,2]=w*(.60*np.sin(u*8-t*5.6+w_*2.4+fa[4])+.42*np.sin(w_*8+u*4-t*3.4+fa[5]))
            rel=W-vel/dt*.95; ac=(n*(rel*n).sum(-1,keepdims=True)*2.1+rel*.42)/peso; ac[...,1]+=132.   # empurra mais onde o pano esta de frente para o vento
            P,Q=P+vel*.992+ac*dt*dt,P; a,b=prende_(t+dt); P[0]=a+(b-a)*v; P[0,:,2]+=np.sin(v[:,0]*14)*3.2
            for _ in range(ite):   # os fios nao esticam
                for k in(0,1):
                    p0=P[0].copy(); P[k:-1:2],P[k+1::2]=_liga(P[k:-1:2],P[k+1::2],lu,.5,.5)
                    if k==0: P[1]+=p0-P[0]; P[0]=p0
                for k in(0,1): P[1:,k:-1:2],P[1:,k+1::2]=_liga(P[1:,k:-1:2],P[1:,k+1::2],franze[1:],.5,.5)
                l2=lu*2*.97; A,B=_liga(P[1:-2],P[3:],l2,.12,.12); m=np.linalg.norm(P[3:]-P[1:-2],axis=-1,keepdims=True)<l2; P[1:-2]=np.where(m,A,P[1:-2]); P[3:]=np.where(m,B,P[3:])   # nao dobra em ponta de papel
        if f>=0: saida.append((P*e).astype(np.float32))
    return np.stack(saida)
def desenha(malha,mapa,cores,luz=(.55,-.62,.56),alfa=(.97,.80),ss=2):
    """uma malha -> (x0,y0,cor ja multiplicada,alfa). mapa: (n,2) da figura -> tela. alfa: (preso, ponta), a ponta e mais transparente"""
    m=cv2.resize(malha,(malha.shape[1]*5,malha.shape[0]*4),interpolation=cv2.INTER_CUBIC); n=np.cross(np.gradient(m,axis=0),np.gradient(m,axis=1)); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; L=np.array(luz)/np.linalg.norm(luz)
    s=(n*L).sum(-1); lum=np.clip(.10+.66*np.abs(s)**1.25+.30*np.clip(-s*np.sign(n[...,2]),0,1),0,1)   # luz que bate + luz que atravessa
    p=mapa(m[...,:2].reshape(-1,2)).reshape(*m.shape[:2],2); x0,y0=np.floor(p.reshape(-1,2).min(0)-8).astype(int); x1,y1=np.ceil(p.reshape(-1,2).max(0)+8).astype(int); h,w=(y1-y0)*ss,(x1-x0)*ss
    C=np.zeros((h,w,3),np.float32); A=np.zeros((h,w),np.float32); q=np.round((p-[x0,y0])*ss*16).astype(np.int32); a,b,c=[np.array([int(k[i:i+2],16)/255 for i in(5,3,1)],np.float32) for k in cores]
    nu,nv=m.shape[:2]; u=np.linspace(0,1,nu)
    for o in np.argsort((m[:-1,:-1,2]+m[1:,1:,2])*.5,axis=None):   # do fundo para a frente
        i,j=divmod(int(o),nv-1); l=float(lum[i,j]); k=a+(b-a)*l*2 if l<.5 else b+(c-b)*(l*2-1); g=np.array([q[i,j],q[i,j+1],q[i+1,j+1],q[i+1,j]])
        cv2.fillConvexPoly(C,g,tuple(map(float,k)),cv2.LINE_8,4); cv2.fillConvexPoly(A,g,float(alfa[0]+(alfa[1]-alfa[0])*u[i]*(.3+.7*l)),cv2.LINE_8,4)   # cor opaca numa camada, transparencia na outra: sem emenda
    M=(A>0).astype(np.float32); C=cv2.GaussianBlur(C,(0,0),1.5)/np.maximum(cv2.GaussianBlur(M,(0,0),1.5),1e-3)[...,None]; A=cv2.GaussianBlur(A,(0,0),.9); t=(x1-x0,y1-y0)
    return x0,y0,cv2.resize(C*A[...,None],t,interpolation=cv2.INTER_AREA),cv2.resize(A,t,interpolation=cv2.INTER_AREA)
def cola(img,x,y,cor,alfa):
    h,w=alfa.shape; a,b,c,d=max(0,x),max(0,y),min(img.shape[1],x+w),min(img.shape[0],y+h)
    if c>a and d>b: s=(slice(b-y,d-y),slice(a-x,c-x)); img[b:d,a:c]=img[b:d,a:c]*(1-alfa[s][...,None])+cor[s]
    return img
class Pano:
    def __init__(s,prende,vento,N,**k):
        """a simulacao guarda memoria de um quadro para o outro, e o render e paralelo: por isso ela roda inteira antes e vai para o disco"""
        k_=dict(k); t=np.linspace(-k_.get("aquece",60)/FPS,N/FPS,97); chave=repr((N,sorted(k_.items()),[np.round(np.asarray(prende(z),float),3).tolist() for z in t],[round(float(vento(z)),3) for z in t]))+inspect.getsource(simula)
        arq=os.path.join(tempfile.gettempdir(),"pano2d-"+hashlib.sha1(chave.encode()).hexdigest()[:16]+".npy")
        if not os.path.exists(arq): tmp=f"{arq}.{os.getpid()}.npy"; np.save(tmp,simula(prende,vento,N,**k)); os.replace(tmp,arq)
        s.malhas=np.load(arq)
    def pinta(s,img,f,mapa,cores,**k): return cola(img,*desenha(s.malhas[int(np.clip(f,0,len(s.malhas)-1))],mapa,cores,**k))
