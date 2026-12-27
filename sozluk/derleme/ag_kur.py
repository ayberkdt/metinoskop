"""Türetim ağı: aday çözümleri köken kaydı, anlam yakınlığı ve ek önseliyle seçer."""
import yol
import sys,re,csv,collections,json,pickle,random
import numpy as np
from coz import *
E=np.load('vek.npy'); V,say=pickle.load(open('vek.pkl','rb')); ix={w:i for i,w in enumerate(V)}
def mast(b): return b[:-1]+('mak' if son(b[:-1]) in s.KALIN else 'mek') if b.endswith('-') else b
def cos(a,b):
    a,b=ix.get(a),ix.get(b); return None if a is None or b is None else float(E[a]@E[b])
RX=re.compile(r"([a-zçğıöşüâîû']+)(-?)\s*(?:\([^)]*\))?\s*\+\s*‎?-([a-zçğıöşüâîû]+)(?:-)?(?=[\s.,;(]|$)")
def koken_cozum(k,w,ey):
    """köken metnindeki son taban+ek; ek dizindeki bir eke denk düşerse (taban, ek)."""
    k=re.sub(r'\b[A-ZÇĞİÖŞÜ][a-zçğıöşü]+(?= (?:\([^)]*\) )?\+)',lambda m:s.tr_lower(m.group(0)),k); out=[]
    for m in RX.finditer(k):
        b,h,e=m.groups(); b2=govde(b) if h or re.search('m[ae]k$',b) and govde(b) in EYL else b
        out.append((b2+('-' if h or b2!=b else ''),e))
    return out
aday={}; koken={}
for w,x in L.items():
    for tur in (['eylem'] if 'eylem' in x['tur'] else [])+(['ad'] if x['tur']-{'eylem'} else []):
        g=govde(w) if tur=='eylem' else w
        if tur=='eylem' and not re.search('m[ae]k$',w): continue
        c=coz(g,tur)
        if c: aday[w,tur]=c
        k=x['koken']
        if '+' in k:
            kc=koken_cozum(k,g,tur=='eylem')
            tut=[(b,i) for b,i in c for kb,ke in kc if (b==kb or b.rstrip('-')==kb.rstrip('-')) and any(g.endswith(y) and (y==ke or y in ke or ke in y) for y in next(z['yz'] for z in EK if z['id']==i))]
            tam={kb for kb,_e in kc}   # köken metni tabanı `din`, `gör-` diye yazar: türü tutan taban önce
            if tut: koken[w,tur]=sorted(dict.fromkeys(tut),key=lambda x:(-len(x[0].rstrip('-')),x[0] not in tam,x[1]))
print('adaylı',len(aday),'köken destekli',len(koken))
# ek önseli ve cos dağılımı
poz=collections.Counter(); neg=collections.Counter(); cp=collections.defaultdict(list); cn=collections.defaultdict(list)
YAB=re.compile(r'(?:Borrowed from|borrowed from|From|from) (?:Ottoman Turkish [^,]*, )?(?:from )?(?:Classical Persian|Persian|Arabic|French|Italian|English|Greek|Ancient Greek|Latin|German|Armenian|Mongolian|Venetan|Russian)')
for (w,t),c in aday.items():
    k=L[w]['koken']
    if (w,t) in koken:
        b,i=koken[w,t][0]; poz[i]+=1; v=cos(mast(b),w); 
        if v is not None: cp[i].append(v)
    elif k and '+' not in k:
        for b,i in c[:1]:
            neg[i]+=1; v=cos(mast(b),w)
            if v is not None: cn[i].append(v)
print('%-14s %6s %6s %7s %7s'%('ek','köken+','köken-','cos+','cos-'))
for i,n in poz.most_common(75): print('%-14s %6d %6d %7.2f %7.2f'%(i,n,neg[i],np.median(cp[i]) if cp[i] else -1,np.median(cn[i]) if cn[i] else -1))
pickle.dump((aday,koken,dict(poz),dict(neg)),open('ag_ara.pkl','wb'))
