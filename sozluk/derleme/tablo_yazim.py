"""Bütün tablolar yazıldıktan sonra koşar: kullanım, eşdizim, istem, yakın anlam ve türetim tablolarında ikinci yazımı TDK yazımına getirir, eşleşen satırları birleştirir.

`metod` satırı `metot` satırına eklenir, `özgüven` satırı `öz güven` adını alır. Türetim ağında ayrı yazılan birleşik (`işbirliği`) tek sözcük olmadığı için çıkar; tanıksız çift listesinde ikinci yazım tanıksızlık ölçemez."""
import yol
import collections
from tablo_yaz import yaz,tr_sira,S
Y={r['bicim']:r['dogru'] for r in S.tablo('yazim.csv') if r['karar']=='tek'}; y=lambda w:Y.get(w,w); top=lambda *x:str(sum(int(a or 0) for a in x) or '')
def oku(ad): R=S.tablo(ad); return list(R[0]),R
def sirala(R,a): return sorted(R,key=lambda r:tr_sira(r[a]))            # kararlı: öbek içindeki sıra değişmez
def birim(x): return '' if not x else f'{x:.0f}' if x>=10 else f'{x:.1f}'.rstrip('0').rstrip('.')
c,R=oku('kullanim.tsv.gz'); D={}; n=0
for r in sorted(R,key=lambda r:r['sozcuk'] in Y):                        # önce ölçünlü biçimler
    k=y(r['sozcuk']); n+=k!=r['sozcuk']
    if (o:=D.get(k)): 
        o['sayi']=top(o['sayi'],r['sayi'])
        for s in c[3:10]: o[s]=birim(float(o[s] or 0)+float(r[s] or 0)) if r[s] else o[s]
    else: D[k]={**r,'sozcuk':k}
yaz('kullanim.tsv.gz',c,[[r[x] for x in c] for r in sirala(D.values(),'sozcuk')]); print('  yazımı değişen',n)
c,R=oku('esdizim.tsv.gz'); D={}; n=0
for r in R:
    k=(y(r['a']),y(r['b']),r['iliski']); n+=k[:2]!=(r['a'],r['b'])
    if (o:=D.get(k)):
        for s in('sayi','akademik','haber','blog','yorum'): o[s]=top(o[s],r[s])
        for s in('guc','guc_akademik'): o[s]=max(o[s],r[s],key=lambda x:float(x or 0))
    else: D[k]={**r,'a':k[0],'b':k[1]}
yaz('esdizim.tsv.gz',c,[[r[x] for x in c] for r in sirala(D.values(),'a')]); print('  yazımı değişen',n)
c,R=oku('istem.tsv.gz'); var={r['eylem'] for r in R}
yaz('istem.tsv.gz',c,[[r[x] for x in c] for r in sirala([{**r,'eylem':y(r['eylem'])} for r in R if r['eylem'] not in Y or Y[r['eylem']] not in var],'eylem')])
c,R=oku('yakin.tsv.gz'); D={}
for r in R:
    k=(y(r['a']),y(r['b']))
    if k[0]!=k[1]: D.setdefault(k,{**r,'a':k[0],'b':k[1]})
yaz('yakin.tsv.gz',c,[[r[x] for x in c] for r in sirala(D.values(),'a')])
c,R=oku('turetim.tsv.gz'); D={}
for r in R:
    if any(' ' in y(r[s]) for s in('sozcuk','taban')) and any(r[s] in Y for s in('sozcuk','taban')): continue
    k=(y(r['sozcuk']),r['tur'],y(r['taban']),r['ek'])
    if k[0]==k[2]: continue
    if (o:=D.get(k)): o['sayi']=top(o['sayi'],r['sayi'])
    else: D[k]={**r,'sozcuk':k[0],'taban':k[2]}
yaz('turetim.tsv.gz',c,[[r[x] for x in c] for r in sirala(D.values(),'sozcuk')])
c,R=oku('taniksiz.tsv.gz'); yaz('taniksiz.tsv.gz',c,[[r[x] for x in c] for r in R if r['ad'] not in Y and r['eylem'] not in Y])
