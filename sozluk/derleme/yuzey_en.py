"""İngilizce gövde → en sık yüzey (series, species) ve sözcük sıklığı."""
import yol
import re,collections,json,sys
from hiza_hazirla import kok
TK=re.compile(r"[a-z][a-z'\-]*[a-z]|[a-z]"); Y=collections.defaultdict(collections.Counter)
for l in open(yol.HAM+'/v3/yok_ac/yok.en',encoding='utf-8',errors='replace'):
    for w in TK.findall(l.lower()): Y[kok(w)][w]+=1
O={}
for k,c in Y.items():
    n=sum(c.values())
    if n<3: continue
    O[k]=k if c[k]>=0.15*n else c.most_common(1)[0][0]
json.dump({k:v for k,v in O.items() if k!=v},open(yol.IS+'/yuzey_en.json','w')); D={k:v for k,v in O.items() if k!=v}; print(len(O),len(D)); print(sorted(D.items(),key=lambda x:-sum(Y[x[0]].values()))[:150])
