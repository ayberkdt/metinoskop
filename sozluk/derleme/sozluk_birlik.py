"""Türetim ağının sözcük evreni: açık lisanslı sözlükler + insan derleminde yeterince geçen maddeler."""
import yol
import sys,re,csv,collections,json,pickle
import sozluk as s
from motor import *
TURLER={'ad','sıfat','eylem','belirteç','sayı','adıl','ünlem','ilgeç','belirleyici','bağlaç','yansıma'}
def govde(w): return re.sub('m[ae]k$','',w)
def evren():
    L=collections.defaultdict(lambda:{'tur':set(),'kay':set(),'koken':'','dil':'','n':0,'anlam':''})
    for r in s.tablo('turkce.tsv.gz'):
        w=s.tr_lower(r['madde'])
        if ' ' in w or not re.fullmatch(r"[a-zçğıöşüâîû-]+",w) or w.startswith('-') or w.endswith('-') or r['madde']!=w: continue
        x=L[w]; x['tur'].add(r['tur']); x['kay'].add('v')
        if r['koken'] and not x['koken']: x['koken']=r['koken']
        x['dil']=x['dil'] or r['koken_dili']; x['anlam']+=' '+r['anlam_en']
    for r in s.tablo('kokler.tsv.gz'):
        w=r['kok']
        if re.fullmatch(r"[a-zçğıöşüâîû]+",w) and r['tur']!='ikileme': L[w]['tur'].add(r['tur']); L[w]['kay'].add('z')
    return L
if __name__=='__main__':
    L=evren(); print(len(L)); c=collections.Counter(t for x in L.values() for t in x['tur']); print(c)
