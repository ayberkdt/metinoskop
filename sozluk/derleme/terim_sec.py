"""Terim çiftlerini IBM Model 1 ile sınar; kayıt: en, tr, makale sayısı, dergi sayısı, önce/sonra, güven puanı."""
import yol
import json,re,collections,math,sys,time,unicodedata,pickle
import zeyrek
from baslik_terim import low,lowen
A=zeyrek.MorphAnalyzer(); ON={}
def lem(w):
    if w in ON: return ON[w]
    try: a=A._parse(w); r=low(a[0].dict_item.lemma) if a else w
    except Exception: r=w
    ON[w]=re.sub('m[ae]k$','',r) if len(r)>5 else r; return ON[w]
WR=re.compile(r"[^\W_]+",re.U)
def tt(s): return [lem(w) for w in WR.findall(low(s))]
STOP=set('the of and in a an to for on with by from as at'.split())
def et(s):
    out=[]
    for w in WR.findall(lowen(s)):
        if w in STOP: continue
        for a,b in (('ies','y'),('sses','ss'),('s','')):
            if w.endswith(a) and len(w)>4 and not w.endswith(('ss','us','is')): w=w[:-len(a)]+b; break
        out.append(w)
    return out
K=json.load(open('terim_makale.json')); B=json.load(open('basliklar.json'))
P=collections.defaultdict(lambda:[0,0,set()])
for j,a,d,X,Y,kon in K:
    for x,y in zip(X,Y):
        x,y=low(x).strip(),lowen(y).strip()
        if not(2<=len(x)<=70 and 2<=len(y)<=80) or not re.search('[a-zçğıöşü]',x): continue
        r=P[y,x]; r[0 if d<='2022-11-30' else 1]+=1; r[2].add(j)
print(len(P))
t0=time.time(); D=[(et(e),tt(t),1.0*min(sum(v[:2]),20)) for (e,t),v in P.items()]
gor=set()
for d,j,x,y in B:
    if (x,y) in gor: continue
    gor.add((x,y)); e,t=et(y),tt(low(x))
    if 2<=len(e)<=22 and 2<=len(t)<=22: D.append((e,t,1.0))
T=None
for it in range(6):
    c=collections.defaultdict(float); n=collections.defaultdict(float)
    for e,t,w in D:
        ee=e+['∅']
        for f in t:
            if T is None: z=[1.0/len(ee)]*len(ee)
            else:
                z=[T.get((x,f),1e-6) for x in ee]; s=sum(z); z=[q/s for q in z]
            for x,q in zip(ee,z): c[x,f]+=w*q; n[x]+=w*q
    T={k:v/n[k[0]] for k,v in c.items() if v/n[k[0]]>1e-4}
print('ibm',len(T),time.time()-t0)
Tr=collections.defaultdict(float); nn=collections.defaultdict(float)
for (x,f),p in T.items(): nn[f]+=p
def benzer(a,b):
    ka=re.sub('[^a-z]','',a.translate(str.maketrans('çğıöşü','cgiosu'))); kb=re.sub('[^a-z]','',b)
    if not ka or not kb: return a==b
    o=0
    for i in range(min(len(ka),len(kb))):
        if ka[i]!=kb[i]: break
        o+=1
    return o>=4 or ka==kb or (o>=3 and min(len(ka),len(kb))<=5)
def puan(e,t):
    E,F=et(e),tt(t)
    if not E or not F: return 0
    s=0
    for f in F: s+=max([1.0 if benzer(f,x) else min(1.0,T.get((x,f),0)*4) for x in E])
    r=0
    for x in E: r+=max([1.0 if benzer(f,x) else min(1.0,T.get((x,f),0)*4) for f in F])
    return round((s/len(F)+r/len(E))/2,2)
out=[]
for (e,t),(a,b,J) in P.items(): out.append((e,t,a,b,len(J),puan(e,t)))
json.dump(out,open('terim_puan.json','w'),ensure_ascii=False); pickle.dump(T,open('ibm.pkl','wb'))
import random; random.seed(6)
for lo,hi in ((0,0.05),(0.05,0.2),(0.2,0.35),(0.35,0.5),(0.5,0.7),(0.7,1.01)):
    S=[o for o in out if lo<=o[5]<hi and o[2]+o[3]==1]; print(lo,hi,len(S),[(o[0],o[1],o[5]) for o in random.sample(S,12)])
S=[o for o in out if o[2]+o[3]>=2]; print('≥2',len(S),sum(1 for o in S if o[5]<0.2),[(o[0],o[1],o[2]+o[3],o[5]) for o in random.sample([o for o in S if o[5]<0.2],25)])
