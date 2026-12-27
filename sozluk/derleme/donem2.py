"""Uzunluktan arındırılmış dönem ölçümü: dergiye göre katmanlı oran oranı (Mantel–Haenszel), makale yeniden örneklemesiyle %95 aralık."""
import yol
import json,collections,math,sys,pickle,random
import numpy as np
meta=json.load(open('dp_meta.json')); L=open('cozum/dp_makale.txt',encoding='utf-8').read().split('\n')[:len(meta)]
def parcala(l):
    c=collections.Counter(); prev=None; n=0
    for x in l.split():
        p=x.split('|')
        if len(p)<3 or p[1] in '.?': prev=None; continue
        n+=1
        if p[1]=='E': prev=None; continue
        m,t,f=p[0],p[1],'|'.join(p[2:]); k=m+'/'+t
        if t=='V' and '@' in f: c[f.split('@')[1].rstrip('!')+'/N']+=1
        c[k]+=1
        if prev: c[prev.split('/')[0]+' '+k]+=1
        prev=k
    return c,n
D=[(m[0],m[2])+parcala(l) for m,l in zip(meta,L)]
def donem(d): return 0 if '2019-01-01'<=d<='2022-11-30' else 1 if d>='2024-01-01' else 2 if '2014'<=d[:4]<='2018' else 3
N=collections.Counter((j,donem(d)) for j,d,_,_ in D); J=sorted({j for j,_ in N if N[j,0]>=15 and N[j,1]>=15}); ji={j:i for i,j in enumerate(J)}
S=[(ji[j],donem(d),c,n) for j,d,c,n in D if j in ji and donem(d)<3]
print('dergi',len(J),'önce',sum(1 for s in S if s[1]==0),'sonra',sum(1 for s in S if s[1]==1),'ortalama uzunluk',[round(np.mean([s[3] for s in S if s[1]==k])) for k in (2,0,1)])
top=collections.Counter()
for _,p,c,_ in S:
    if p<2: top.update(c)
V=[w for w,n in top.items() if n>=45]; vi={w:i for i,w in enumerate(V)}; print('birim',len(V))
import scipy.sparse as sp
r=[];c=[];v=[]
for i,(j,p,cc,n) in enumerate(S):
    for w,k in cc.items():
        if w in vi: r.append(i);c.append(vi[w]);v.append(k)
X=sp.csr_matrix((v,(r,c)),shape=(len(S),len(V)),dtype=np.float64); jd=np.array([s[0] for s in S]); pd=np.array([s[1] for s in S]); nn=np.array([s[3] for s in S],float)
def oran(w,a=0,b=1):
    """w: makale ağırlıkları. MH hız oranı: Σ b_j T0_j/T_j / Σ a_j T1_j/T_j"""
    nj=len(J); Wa=sp.csr_matrix((w*(pd==a),(jd,np.arange(len(S)))),shape=(nj,len(S))); Wb=sp.csr_matrix((w*(pd==b),(jd,np.arange(len(S)))),shape=(nj,len(S)))
    A=(Wa@X).toarray(); B=(Wb@X).toarray(); T0=np.asarray(Wa@nn).ravel(); T1=np.asarray(Wb@nn).ravel(); T=T0+T1+1e-9
    return ((B*(T0/T)[:,None]).sum(0)+0.5)/((A*(T1/T)[:,None]).sum(0)+0.5), A.sum(0)/T0.sum()*1000, B.sum(0)/T1.sum()*1000
one=np.ones(len(S)); rr,h0,h1=oran(one); rt,he,_=oran(one,2,0)
rng=np.random.default_rng(0); B=[]
for _ in range(200):
    B.append(np.log(oran(rng.multinomial(len(S),np.ones(len(S))/len(S)).astype(float))[0]))
B=np.array(B); lo,hi=np.exp(np.percentile(B,[2.5,97.5],axis=0))
nd0=np.asarray((X[pd==0]>0).sum(0)).ravel(); nd1=np.asarray((X[pd==1]>0).sum(0)).ravel()
out=[dict(w=V[i],rr=float(rr[i]),lo=float(lo[i]),hi=float(hi[i]),h0=float(h0[i]),h1=float(h1[i]),egilim=float(rt[i]),nd0=int(nd0[i]),nd1=int(nd1[i])) for i in range(len(V))]
pickle.dump(out,open('donem2.pkl','wb'))
f=lambda o:f"{o['w']} {o['rr']:.1f}[{o['lo']:.1f}–{o['hi']:.1f}] {o['h0']:.2f}→{o['h1']:.2f}‰ e{o['egilim']:.1f}"
tek=[o for o in out if ' ' not in o['w']]; ik=[o for o in out if ' ' in o['w']]
print('TEK artan'); print(' | '.join(map(f,sorted([o for o in tek if o['lo']>=1.45],key=lambda o:-o['lo'])[:130])))
print('TEK azalan'); print(' | '.join(map(f,sorted([o for o in tek if o['hi']<=0.72],key=lambda o:o['hi'])[:110])))
print('İKİLİ artan'); print(' | '.join(map(f,sorted([o for o in ik if o['lo']>=1.6],key=lambda o:-o['lo'])[:90])))
print('İKİLİ azalan'); print(' | '.join(map(f,sorted([o for o in ik if o['hi']<=0.66],key=lambda o:o['hi'])[:80])))
