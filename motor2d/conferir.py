"""Confere o movimento por numero e por tira de quadros. python -m motor2d.conferir video.mp4 pasta_saida [--cortes 50,100]
Aponta: congelado (> 0,6 s sem mudar), salto (um desenho muda muito mais que os vizinhos, fora de corte), corte nao declarado. Gera tira.png com desenhos SEGUIDOS nos trechos mais rapidos.
Nao mede ritmo, graca nem emocao: isso e de quem assiste."""
import sys, os, cv2, numpy as np
def le(v,esc=.25):
    c=cv2.VideoCapture(v); q=[]
    while True:
        ok,i=c.read()
        if not ok: break
        q.append(cv2.resize(i,None,fx=esc,fy=esc,interpolation=cv2.INTER_AREA))
    return q,c.get(cv2.CAP_PROP_FPS) or 24
def confere(v,pasta,cortes=()):
    q,fps=le(v); os.makedirs(pasta,exist_ok=True); g=[cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32) for i in q]; h,w=g[0].shape; av=[]
    d=np.array([0]+[float((np.abs(b-a)>9).mean()*100) for a,b in zip(g,g[1:])]); bl=[]
    for a,b in zip(g,g[1:]): x=(np.abs(b-a)>12).astype(np.float32); bl.append(cv2.resize(x,(6,10),interpolation=cv2.INTER_AREA))
    ini=None
    for i in range(1,len(d)+1):
        if i<len(d) and d[i]<.06: ini=i if ini is None else ini
        else:
            if ini is not None and (i-ini)/fps>.6: av.append(f"CONGELADO {ini/fps:.2f}-{i/fps:.2f}s")
            ini=None
    for i in range(1,len(d)):
        if d[i]>28 and i not in cortes: av.append(f"CORTE NAO DECLARADO em {i/fps:.2f}s (quadro {i})")
    for i in range(3,len(bl)-3): # salto local: um bloco muda muito num desenho e quase nada nos vizinhos
        if any(abs(i+1-c)<4 for c in cortes): continue
        viz=np.max([bl[j] for j in(i-3,i-2,i+2,i+3) if 0<=j<len(bl)],axis=0); s=(bl[i]>.30)&(viz<.05)
        if s.any(): y,x=np.argwhere(s)[0]; av.append(f"SALTO em {(i+1)/fps:.2f}s (quadro {i+1}), perto de x={int((x+.5)/6*w*4)} y={int((y+.5)/10*h*4)}")
    dd=d.copy(); 
    for c in cortes: dd[max(0,c-1):c+2]=0
    L=[]; m=dd.copy()
    for _ in range(3):
        k=int(np.argmax(np.convolve(m,np.ones(12),"same"))); a=max(0,min(len(q)-20,k-10)); L.append(np.hstack([cv2.resize(q[j],(w*2//3,h*2//3)) for j in range(a-a%2,min(len(q),a-a%2+20),2)])); m[max(0,k-16):k+16]=0
    e=min(x.shape[1] for x in L); cv2.imwrite(f"{pasta}/tira.png",np.vstack([x[:,:e] for x in L]))
    print("\n".join(av) if av else "nada apontado"); print("movimento medio por segundo:"," ".join(f"{d[int(s*fps):int((s+1)*fps)].mean():.1f}" for s in range(int(len(q)/fps)))); return av
if __name__=="__main__": confere(sys.argv[1],sys.argv[2],tuple(int(k) for k in sys.argv[4].split(",")) if len(sys.argv)>4 else ())
