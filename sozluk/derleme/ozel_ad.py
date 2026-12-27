"""İngilizce sözcüğün cümle içinde büyük harfle yazılma oranı: özel ad elemesi için."""
import yol
import re,collections,json,sys
from hiza_hazirla import kok
TK=re.compile(r"[A-Za-z][A-Za-z'\-]*[A-Za-z]|[A-Za-z]"); B=collections.Counter(); T=collections.Counter()
for l in open(yol.HAM+'/v3/yok_ac/yok.en',encoding='utf-8',errors='replace'):
    if sum(c.isupper() for c in l)>0.35*max(1,sum(c.isalpha() for c in l)): continue
    for i,m in enumerate(TK.finditer(l)):
        w=m.group(0); k=kok(w.lower())
        if i==0: continue
        T[k]+=1; B[k]+=w[0].isupper()
R={k:round(B[k]/n,3) for k,n in T.items() if n>=5 and B[k]/n>=0.4}
json.dump(R,open(yol.IS+'/ozel_ad.json','w')); print(len(T),len(R)); print(list(R.items())[:60])
