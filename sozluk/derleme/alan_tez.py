"""Tez cümlelerine bilim alanı: naif Bayes puanı ±4 cümlelik pencerede toplanır; emin değilse -1. Çıktı hiza/alan_no.txt (girdi.txt sırasıyla)."""
import yol
import pickle,numpy as np,collections,time
from alan import madde
AL,ix,T,pr=pickle.load(open('alan.pkl','rb')); T=T.astype(np.float32); t0=time.time()
S=[]; P=[0]; buf=[]; W=[]
def bosalt():
    a=np.fromiter((j for r in buf for j in r),dtype=np.int32); n=np.array([len(r) for r in buf]); out=np.zeros((len(buf),T.shape[0]),np.float32)
    X=T.T[a] if len(a) else np.zeros((0,T.shape[0]),np.float32); s=np.repeat(np.arange(len(buf)),n); 
    for k in range(T.shape[0]): out[:,k]=np.bincount(s,weights=X[:,k],minlength=len(buf))
    S.append(out); buf.clear()
for l in open('cozum/tez.txt',encoding='utf-8'):
    buf.append([ix[w] for w in set(madde(l)) if w in ix])
    if len(buf)>=50000: bosalt()
bosalt(); S=np.vstack(S); print(S.shape,f'{time.time()-t0:.0f} sn')
C=np.vstack([np.zeros((1,S.shape[1]),np.float64),np.cumsum(S,0,dtype=np.float64)]); n=len(S); i=np.arange(n); a=np.maximum(i-4,0); b=np.minimum(i+5,n); X=C[b]-C[a]+pr
X-=X.max(1,keepdims=True); p=np.exp(X); p/=p.sum(1,keepdims=True); k=p.argmax(1); em=p.max(1)>=0.8; k=np.where(em,k,-1)
print('emin payı',em.mean(),{AL[j]:int((k==j).sum()) for j in range(len(AL))})
no=np.loadtxt('hiza/no.txt',dtype=int); np.savetxt('hiza/alan_no.txt',k[no],fmt='%d'); np.save('tez_alan.npy',k.astype(np.int8)); print(len(no))
