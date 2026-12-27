"""yakin.tsv.gz: aynı İngilizce sözcükleri karşılayan ve benzer çevrede geçen Türkçe sözcükler."""
import yol
import collections,math,pickle,re,sys
import numpy as np
import sozluk as S,kullanim as K,turetim as T
from tablo_yaz import yaz,tr_sira
from wordfreq import zipf_frequency as zf
PR=K.profiller(); M=collections.defaultdict(collections.Counter)
DUR=set('one two three first second other many some'.split())
for l in open('hiza/obek.tsv',encoding='utf-8'):
    e,t,n,c,x=l.rstrip('\n').split('\t')
    if ' ' in e or ' ' in t or e in DUR: continue
    t=S.guncel_yazim(t.rstrip('+')); n=int(n)
    if t not in PR: 
        m=S.cozumle(t,1); t=m[0][0] if m and m[0][0] in PR else ''
    if not t or n<4: continue
    M[t][e]+=n
EN=collections.Counter()
for t,c in M.items():
    for e in c: EN[e]+=1
N=len(M); V={}
for t,c in M.items():
    top=sum(c.values())
    if top<12: continue
    w={e:math.sqrt(n/top)*math.log(1+N/EN[e]) for e,n in c.items() if n/top>=0.02}
    z=math.sqrt(sum(x*x for x in w.values())); V[t]={e:x/z for e,x in w.items()}
ters=collections.defaultdict(list)
for t,w in V.items():
    for e,x in w.items(): ters[e].append((t,x))
print(len(V),'sözcük')
vk=pickle.load(open('vek.pkl','rb')); X=np.load('vek.npy',mmap_mode='r')
ix={}
for i,k in enumerate(vk[0]): ix.setdefault(S.guncel_yazim(k),i)
def bag(a,b):
    if a in ix and b in ix:
        u,v=X[ix[a]],X[ix[b]]; return float(u@v/(np.linalg.norm(u)*np.linalg.norm(v)+1e-9))
    return None
MADDE=set(S.dizin_madde()); ESBICIM=set('bank bar start transport logo pop random salt dam feminist kaymakam server'.split()); SOZ=set(S.dizin_madde())|set(S.kok_ozellikleri())|set(T.ag()); INGILIZCE={e for c in M.values() for e in c}
def uyar(a,b):
    x,y=PR[a]['tur'],PR[b]['tur']
    return x==y or {x,y}=={'sıfat','belirteç'}
rows=[]
for a,w in V.items():
    if a not in SOZ or int(PR[a]['sayi'])<20: continue
    s=collections.Counter()
    for e,x in w.items():
        for b,y in ters[e]:
            if b!=a: s[b]+=x*y
    L=[]
    for b,k in s.most_common(40):
        if k<0.18: break
        d=bag(a,b)
        if (a.endswith(('mek','mak')))!=(b.endswith(('mek','mak'))) : continue
        if b not in SOZ or int(PR[b]['sayi'])<20 or (M[b].most_common(1)[0][0]==b and (b not in MADDE or b in ESBICIM or len(b)<3 or (d or 0)<0.28)) or not uyar(a,b): continue
        if (a,b) in {('testi','test'),('posta','post'),('kutsal','kerim')}: continue
        if d is None and k<0.4 or d is not None and (d<0.06 or d<0.12 and k<0.7): continue
        if re.sub(r'l[ıiuü]k$','',b)==a or re.sub(r'l[ıiuü]k$','',a)==b: continue
        p=k if d is None else 0.6*k+0.4*max(0,d)
        if d is not None and d<0.15 and k<0.5: continue
        en=sorted((e for e in w if e in V[b]),key=lambda e:-(w[e]*V[b][e]))[:3]
        L.append((p,b,k,d,en))
    L.sort(reverse=True)
    for p,b,k,d,en in L[:10]: rows.append([a,b,round(100*k),'' if d is None else round(100*d),'; '.join(en)])
rows.sort(key=lambda r:(tr_sira(r[0]),-r[2]))
yaz('yakin.tsv.gz',['a','b','kosut','baglam','en'],rows)
Y=collections.defaultdict(list)
for r in rows: Y[r[0]].append(r)
for w in 'sorun etki önemli artırmak vurgulamak incelemek yöntem bulgu hızlı neden sağlamak ilişki kararlı dayanıklı kritik karmaşık değişim belirgin düzey güçlü zayıf'.split(): print(w,':',', '.join(f'{b} {k}/{d} ({en})' for _a,b,k,d,en in Y[w]))
