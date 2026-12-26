"""etiket.txt'yi yeniden yazar: çözümleyicinin tanımadığı alan sözcükleri de öbeğe girebilir. girdi.txt ve hizalama değişmez."""
import yol
import collections,re,json,sys
from hiza_hazirla import TK,kok,lowen,etiket
G=json.load(open('bilinmeyen.json')); KAT=str.maketrans('ışğçöüâîû','isgcouaiu')
# tarama hatası: işareti düşmüş biçim (çalısma) tanınan bir biçimle aynı okunuyor ve ondan çok seyrekse alınmaz
BIL=collections.Counter(); 
with open('cozum/tez.txt',encoding='utf-8') as C, open('cozum/tez_yuzey.txt',encoding='utf-8') as Y:
    for t,y in zip(C,Y):
        X=t.split(); W=y.split()
        if len(X)==len(W): BIL.update(w for x,w in zip(X,W) if '|?|' not in x and '|.|' not in x)
FB=collections.Counter()
for w,n in BIL.items(): FB[w.translate(KAT)]+=n
B=collections.Counter()
for w in G: B[w]=0
hata={w for w in G if FB[w.translate(KAT)]>0}
ENG=set('the and for this that with from are was were which their been have has not between these than also'.split())
print('bilinmeyen gövdeli',len(G),'tarama hatası sayılan',len(hata)); print(sorted(hata,key=lambda w:-FB[w.translate(KAT)])[:40])
SIF=re.compile(r'(?:ik|[ae]l|[ae]r|if|[oö]z|iv|id|ier|ent|ant)$'); T='\x01'; n=k=0
def yeni(w):
    if w in ENG or w in hata: return w,w,0
    g=G.get(w)
    if not g: return w,w,0
    h,iye=g; ad=not SIF.search(h) and (w==h or re.search(r'n?[ıiuü]n$',w))
    return w,h+('+' if iye else ''),7|(8 if ad else 0)
with open(yol.HAM+'/v3/yok_ac/yok.en',encoding='utf-8',errors='replace') as E, open('cozum/tez.txt',encoding='utf-8') as C, open('cozum/tez_yuzey.txt',encoding='utf-8') as Y, open('hiza/etiket.txt','w',encoding='utf-8') as et:
    for i,(e,t,y) in enumerate(zip(E,C,Y)):
        ew=[kok(w) for w in TK.findall(lowen(e))]; X=t.split(); W=y.split()
        if len(X)!=len(W) or not(3<=len(ew)<=70 and 3<=len(X)<=60) or not 0.4<len(ew)/len(X)<3.2: continue
        ee=[]
        for x,w in zip(X,W):
            p=x.split('|')
            if len(p)<3: ee.append(w+T+w+T+'0'); continue
            m,tt,f=p[0],p[1],'|'.join(p[2:])
            if tt=='?': a,b,z=yeni(w.lower()); k+=z>0
            else: a,b,z=etiket(m,tt,f,w)
            ee.append(f'{a}{T}{b or a}{T}{z}')
        et.write(' '.join(ee)+'\n'); n+=1
print(n,'cümle',k,'kazanılan simge')
