"""İnsan derleminden madde vektörleri: PPMI + SVD. Yalnız türetme çözümünü ayıklamak ve yakın anlam adayını sıralamak için."""
import yol
import numpy as np,scipy.sparse as sp,collections,pickle,time,sys
from scipy.sparse.linalg import svds
G='akademik haber mizah blog yorum ansiklopedi edebiyat hukuk teknik'.split()
t0=time.time(); say=collections.Counter(); D=[]
def madde(x):
    m,t,f=x.split('|',2) if x.count('|')>=2 else (x,'?','')
    if t not in 'NAVDER' : return None
    if t=='V' and '@' in f: return f.split('@')[1]
    return m
for g in G:
    for l in open(f'cozum/{g}.txt',encoding='utf-8'):
        s=[m for m in map(madde,l.split()) if m]
        D.append(s); say.update(s)
V=[w for w,n in say.most_common() if n>=6][:70000]; ix={w:i for i,w in enumerate(V)}; print(len(say),len(V),time.time()-t0)
W=5; r=[];c=[];d=[]
acc=collections.Counter(); M=sp.csr_matrix((len(V),len(V)),dtype=np.float32)
rr=[];cc=[];dd=[]
for n,s in enumerate(D):
    a=np.array([ix.get(w,-1) for w in s],dtype=np.int32)
    for k in range(1,W+1):
        if len(a)<=k: break
        x,y=a[:-k],a[k:]; m=(x>=0)&(y>=0)
        rr.append(x[m]); cc.append(y[m]); dd.append(np.full(m.sum(),1.0/k,dtype=np.float32))
    if len(rr)>400000 or n==len(D)-1:
        R=np.concatenate(rr);C=np.concatenate(cc);X=np.concatenate(dd); M=M+sp.coo_matrix((X,(R,C)),shape=M.shape).tocsr(); rr=[];cc=[];dd=[]
M=M+M.T; print('eş görülme',M.nnz,time.time()-t0)
T=M.sum(); ri=np.asarray(M.sum(1)).ravel(); ci=np.asarray(M.sum(0)).ravel()**0.75; ci=ci/ci.sum()
M=M.tocoo(); v=np.log((M.data/ri[M.row])/ci[M.col]); k=v>0; P=sp.csr_matrix((v[k],(M.row[k],M.col[k])),shape=M.shape,dtype=np.float32)
u,s,_=svds(P,k=200,random_state=0); E=u*np.sqrt(s); E/=np.linalg.norm(E,axis=1,keepdims=True)+1e-9
np.save('vek.npy',E.astype(np.float32)); pickle.dump((V,say),open('vek.pkl','wb')); print('bitti',time.time()-t0)
def yak(w,n=10):
    x=E@E[ix[w]]; o=np.argsort(-x)[1:n+1]; return [(V[i],round(float(x[i]),2)) for i in o]
for w in 'kararlılık yöntem neden önemli artmak yörünge basınç kuram etkilemek'.split():
    if w in ix: print(w,yak(w))
def cos(a,b): return round(float(E[ix[a]]@E[ix[b]]),2) if a in ix and b in ix else None
print([(a,b,cos(a,b)) for a,b in [('mutfak','mut'),('balık','bal'),('balıkçı','balık'),('kararlılık','kararlı'),('ölçüm','ölçmek'),('yakın','yakmak'),('kulak','kul'),('basınç','basmak'),('gözlem','gözlemek'),('sayaç','saymak'),('yörünge','yörü')]])
