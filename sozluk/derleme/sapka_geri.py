"""Derlemde düzeltme işareti düşmüş sözcüğü bugünkü yazımına getirir: `rüzgar hızı` → `rüzgâr hızı`, `yapay zeka` → `yapay zekâ`."""
import yol
import sys,re; import sozluk as S
from functools import lru_cache
D=str.maketrans('âîû','aiu')
KOK=set(S.kok_ozellikleri())|set(S.dizin_madde())
SAP={}
for w in KOK:
    if w!=w.translate(D) and ' ' not in w and '-' not in w: SAP.setdefault(w.translate(D),S.guncel_yazim(w))
SAP={k:v for k,v in SAP.items() if v!=k and (k not in KOK or k in ('dahil','mahkum'))}
ELLE={'karlılık':'kârlılık','karlılığ':'kârlılığ','fedakar':'fedakâr','muhafazakar':'muhafazakâr'}
@lru_cache(None)
def geri(w):
    if re.search('[âîû]',w) or len(w)<4: return w
    for a,b in ELLE.items():
        if w.startswith(a): return b+w[len(a):]
    if w in SAP: return SAP[w]
    if w in KOK: return w
    c=S.cozumle(w,1)
    if not c or not re.search('[âîû]',c[0][0]): return w
    m=S.guncel_yazim(c[0][0]); k=m.translate(D); n=min(len(k),len(w))
    while n and k[:n]!=w[:n]: n-=1
    if n<len(k)-1: return w
    return m[:n]+w[n:] if k[:n]==w[:n] else w
def oge(t): return ' '.join('-'.join(geri(y) for y in x.split('-')) for x in t.split(' '))
if __name__=='__main__':
    import collections
    C=collections.Counter()
    for r in S.tablo('terimler.tsv.gz'):
        for w in re.findall(r'\w+',r['tr']):
            g=geri(w)
            if g!=w: C[w,g]+=int(r['makale'] or 0)*3+int(r['tez'] or 0)+1
    print(len(SAP),len(C)); print(' '.join(f'{a}→{b}:{n}' for (a,b),n in C.most_common(260)))
