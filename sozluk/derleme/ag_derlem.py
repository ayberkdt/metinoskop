"""Sözlüklerde bulunmayan, derlemde yeterince geçen türevler: `kararlılık`, `yakınsaklık`, `sürdürülebilirlik`."""
import yol
import sys,pickle,collections,re,random
from ag_kur import *
from ag_karar import *
import coz as C
S=pickle.load(open('ag_sozluk.pkl','rb')); R=pickle.load(open('sayim_F.pkl','rb')); G=R['G']
import json
trd=collections.Counter()
for g in ('trdizin','akademik-sonra'):
    for l in open(f'cozum/{g}.txt',encoding='utf-8'):
        for x in l.split():
            p=x.split('|')
            if len(p)>=3 and p[1] in 'NAV':
                trd[p[0],p[1]]+=1
                if '@' in p[2]: trd[p[2].split('@')[1].rstrip('!'),'N']+=1
top=collections.Counter(); tur=collections.Counter()
for (m,t),v in R['F'].items():
    if t in 'NAV': top[m,t]+=sum(v); tur[m,t]=sum(1 for q in v if q)
for k,n in trd.items(): top[k]+=n; tur[k]+=1
Z=pickle.load(open('sayim_tez_F.pkl','rb'))
for (m,t),v in Z['F'].items():
    if t in 'NAV': top[m,t]+=v[0]; tur[m,t]+=1+(v[0]>=25)   # yalnız tezde ama yeterince sık geçen de alınır
URET=set('lIk lI CI sIz sAl lAş lAn lAştIr lA mA (y)IcI (y)AbIlIr DAş CIk (I)msI (I)m (y)Iş'.split())
yeni={}; dizi=collections.deque()
aday2=[(n,m,t) for (m,t),n in top.items() if n>=8 and tur[m,t]>=2 and m not in L and re.fullmatch(r'[a-zçğıöşüâîû]{4,28}',m)]
aday2.sort(key=lambda x:len(x[1])); print('sözlük dışı aday',len(aday2))
def ekle_(m,t,b,i): 
    yeni[m,t]=(b,i,'derlem')
    if t=='eylem': C.EYL.add(govde(m))
    else: C.AD.setdefault(m,set()).add('sıfat' if i in('lI','sIz','sAl','(y)AbIlIr','(I)msI') else 'ad')
for n,m,t in aday2:
    tt='eylem' if t=='V' else 'ad'; g=govde(m) if tt=='eylem' else m
    c=[(b,i) for b,i in C.coz(g,tt) if (i in URET and m not in YOK.get(i,())) or (i in YALNIZ and m in YALNIZ[i])]
    # çatı ekleri yalnız zincirin parçasıysa: sürdürülebilir → sürdür-ül-ebilir
    if not c and tt=='ad' and re.search(r'(abilir|ebilir|abilirlik|ebilirlik)$',m):
        c=[(b,i) for b,i in C.coz(m,'ad') if i in('(y)AbIlIr','lIk')]
    if not c: continue
    c.sort(key=lambda x:(-len(x[0].rstrip('-')),-poz.get(x[1],0))); b,i=c[0]
    if i=='CI' and b[-1] in 'ıiuü' and any(q[1]=='(y)IcI' for q in c): b,i=next(q for q in c if q[1]=='(y)IcI')   # konuşucu, gidici
    if len(b.rstrip('-'))<3 and i in('lA','lAn','lAş','(I)m','CIk'): continue
    ekle_(m,tt,b,i)
print('yeni',len(yeni),collections.Counter(v[1] for v in yeni.values()).most_common())
pickle.dump(yeni,open('ag_yeni.pkl','wb')); random.seed(5)
print(' '.join(f"{m}={yeni[m,t][0]}+{yeni[m,t][1]}" for m,t in random.sample(sorted(yeni),min(260,len(yeni)))))
