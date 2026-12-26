"""Yapım eklerinin işlekliği: insan derleminde tür (V), simge (N), bir kez geçen (n1), P=n1/N (Baayen) ve sözlük dışı tür."""
import yol
import sys,pickle,collections,re
from ag_kur import *
from ag_karar import *
import coz as C
S=pickle.load(open('ag_sozluk.pkl','rb')); Y=pickle.load(open('ag_yeni.pkl','rb')); R=pickle.load(open('sayim_F.pkl','rb'))
F=collections.Counter()
for (m,t),v in R['F'].items():
    if t in 'NAVD': F[m,'eylem' if t=='V' else 'ad']+=sum(v)
if len(sys.argv)>1:
    Z=pickle.load(open('sayim_tez_F.pkl','rb'))
    for (m,t),v in Z['F'].items():
        if t in 'NAVD': F[m,'eylem' if t=='V' else 'ad']+=v[0]
A={}
for k,v in list(S.items())+list(Y.items()): A[k]=v[1],v[0]
# derlemde az geçen, ağda olmayanlar: aynı çözüm kuralıyla
SAY=set('lIk lI CI sIz sAl lAş lAn lAştIr mA (y)IcI (y)AbIlIr (I)msI lA CA'.split()); az=collections.defaultdict(list)
for (m,t),n in F.items():
    if (m,t) in A or m in L or n>7 or not re.fullmatch(r'[a-zçğıöşüâîû]{4,30}',m): continue
    g=govde(m) if t=='eylem' else m
    for b,i in C.coz(g,t):
        if m in YOK.get(i,()) or i in YALNIZ: continue
        tb=mast(b); fb=F[tb,'eylem' if b.endswith('-') else 'ad']
        if fb<20 or len(b.rstrip('-'))<3: continue
        A[m,t]=(i,b); az[i].append((m,n)); break
V=collections.Counter();N=collections.Counter();n1=collections.Counter();D=collections.Counter()
for (m,t),(i,b) in A.items():
    n=F[m,t]
    if n==0: continue
    V[i]+=1;N[i]+=n; n1[i]+=n==1; D[i]+= m not in L
soz=collections.Counter(v[1] for v in S.values())
hepsi=sum(n1.values())
print('%-13s %7s %7s %9s %6s %8s %6s %7s'%('ek','sözlük','derlem','simge','bir','P×1000','P*','sözdışı'))
out={}
for x in EK:
    i=x['id']; P=1000*n1[i]/N[i] if N[i] else 0; out[i]=(soz[i],V[i],N[i],n1[i],P,D[i]); print('%-13s %7d %7d %9d %6d %8.2f %6.3f %7d   %s'%(i,soz[i],V[i],N[i],n1[i],P,n1[i]/hepsi,D[i],' '.join(m for m,n in sorted(az[i],key=lambda q:-q[1])[:7]) if i not in SAY else ''))
pickle.dump((out,dict(az)),open('verim_tez.pkl' if len(sys.argv)>1 else 'verim.pkl','wb'))
