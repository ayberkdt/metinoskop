"""Türetme motorunun geriye dönük sınaması: gerçek bir terim, kendisi sayımdan çıkarılınca, tabanının adayları içinde kaçıncı sırada?

Küme A: açık eklerle kurulmuş bütün tek sözcüklü terimler. Küme B: bunların hiçbir sözlükte bulunmayanları, yani yeni kurulmuş olanlar."""
import yol
import sys,collections,math
import sozluk as S,turetim as T
from tablo_kalip import ornekler,kavramlar
VAR={(r['taban'],tuple(r['kalip'].split(' '))) for r in S.tablo('kaliplar.csv')}
O=[x for x in ornekler() if (x[2],x[3]) in VAR and all(T.islek(e)=='açık' for e in x[3])]
DAY=collections.defaultdict(set)
for r in S.tablo('turetim.tsv.gz'): DAY[r['sozcuk']].add(r['dayanak'])
SOZLUK={S.tr_lower(r['madde']) for r in S.tablo('turkce.tsv.gz')}|{r['kok'] for r in S.tablo('kokler.tsv.gz')}
B=[x for x in O if x[0] not in SOZLUK]
N={(r['taban'],tuple(r['kalip'].split(' '))):int(r['terim']) for r in S.tablo('kaliplar.csv')}; cift,top,genel=T.ek_gecisi()
def puan(z,p,tur,once,ey,loo):
    """Motorun puanı; sınanan terim kendi kalıbının ve ek geçişinin sayımından düşülür."""
    if loo==z: n=N[tur,z]; p+=math.log(max(n-1,0)+.25)-math.log(n+.25)
    if not once: return p
    pay=genel.get((ey,z[0]),.0005); c=max(cift.get((once,z[0]),0)-(loo==z),0)
    return p+math.log(max((c+12*pay)/(top.get(once,0)+12)/pay,1e-3))
def sina(K):
    s=collections.Counter(); k=collections.Counter()
    for w,t,tur,z,_v in K:
        once=T.son_ek(t); L=[(puan(zz,p,tur,once,tur.startswith('geçiş'),z),zz,kv) for zz,kv,p in T.kaliplar()[tur]]
        L.sort(key=lambda x:(-x[0],x[1])); i=[x[1] for x in L].index(z); kv=kavramlar(z,tur)[0]; j=[x[1] for x in L if kv in x[2]].index(z)
        for q in (1,3,5,10): s[q]+=i<q
        for q in (1,3): k[q]+=j<q
    n=len(K); return ' '.join(f'ilk{q} %{100*s[q]/n:.1f}' for q in (1,3,5,10))+' | kavram verilince '+' '.join(f'ilk{q} %{100*k[q]/n:.1f}' for q in (1,3))
if __name__=='__main__':
    O=[x for x in O if x[2]]; print('terim ve taban çifti',len(O),sina(O))
