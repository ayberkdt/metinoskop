"""Tablolardaki maddeleri düzeltme işaretinin bugünkü yazımına çevirir, çakışan satırları birleştirir."""
import yol
import sys,gzip,collections,csv
import sozluk as S
from tablo_yaz import yaz,tr_sira
DUSMUS={'dahil':'dâhil','mahkum':'mahkûm','sükunet':'sükûnet','hakim':'hâkim','zekalı':'zekâlı','şikayetçi':'şikâyetçi','rüzgarlı':'rüzgârlı','hâsıl':'hasıl','fâni':'fani','metrûk':'metruk'}
def G(w):
    """Eski yazımı bugünküne, derlemde şapkası düşmüş yazımı doğrusuna getirir."""
    w=S.guncel_yazim(w)
    if w in DUSMUS: return DUSMUS[w]
    for a,b in (('karlılık','kârlılık'),('karlılığ','kârlılığ'),('fedakar','fedakâr'),('muhafazakar','muhafazakâr'),('imkansız','imkânsız')):
        if w.startswith(a): return b+w[len(a):]
    return w
def oku(ad): return S.tablo.__wrapped__(ad) if hasattr(S.tablo,'__wrapped__') else S.tablo(ad)
f=lambda x: float(x) if x else 0.0
def sayi(x,n=1): return (f'{x:.{n}f}'.rstrip('0').rstrip('.') if x else '')
def birlestir(ad,anahtar,topla,buyuk,siralama,ondalik={}):
    rows=oku(ad); bas=list(rows[0]); once=len(rows); K={}
    for r in rows:
        r=dict(r)
        for k in anahtar: r[k]=G(r[k]) if ' ' not in r[k] else ' '.join(G(x) for x in r[k].split())
        key=tuple(r[k] for k in anahtar+[x for x in ('tur','iliski','ek','ikinci') if x in r and x not in anahtar])
        if key not in K: K[key]=r; continue
        o=K[key]; a,b=(o,r) if f(o.get('sayi') or 0)>=f(r.get('sayi') or 0) else (r,o); y=dict(a)
        for c in topla: y[c]=sayi(f(a[c])+f(b[c]),ondalik.get(c,0)) or ('0' if c=='gorulen' else '')
        for c in buyuk: y[c]=a[c] if f(a[c])>=f(b[c]) else b[c]
        K[key]=y
    out=sorted(K.values(),key=siralama); yaz(ad,bas,[[r[c] for c in bas] for r in out]); print('   ',once,'→',len(out))
if __name__=='__main__':
    T=['tez','akademik','haber','blog','yorum','mizah','ansiklopedi']
    birlestir('kullanim.tsv.gz',['sozcuk'],['sayi']+T,[],lambda r:(tr_sira(r['sozcuk']),r['tur']),{t:1 for t in T})
    birlestir('esdizim.tsv.gz',['a','b'],['sayi','akademik','haber','blog','yorum'],['guc','guc_akademik'],lambda r:(tr_sira(r['a']),-int(r['sayi']),r['b'],r['iliski']))
    birlestir('taniksiz.tsv.gz',['ad','eylem'],['beklenen','gorulen'],[],lambda r:(tr_sira(r['ad']),tr_sira(r['eylem'])),{'beklenen':1})
    birlestir('istem.tsv.gz',['eylem'],['sayi'],[],lambda r:tr_sira(r['eylem']))
    birlestir('turetim.tsv.gz',['sozcuk','taban','ikinci'],[],[],lambda r:(tr_sira(r['sozcuk']),r['tur']))
