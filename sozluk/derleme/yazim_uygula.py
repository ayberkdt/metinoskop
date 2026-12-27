"""Yazım katmanını Türkçe öbeğe uygular: `metod` → `metot`, `hammaddesi` → `ham maddesi`. yazim.json'u yazim_kur.py yazar."""
import yol
import json,os,sys,re
import turetim as T
HARITA={a:b for a,(b,k) in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'yazim.json'),encoding='utf-8')).items() if k=='tek'}
BELLEK={}
def iyelikli_mi(w):
    """`veri tabanı`, `kireç taşı`: tamlama zaten iyelik eki almış; ikincisi gelmez. `ön yargı` bu değildir."""
    return not T.sayi(w) and any(T.iyelikli(w[:-i])==w and T.bilinen(w[:-i]) for i in(1,2,3) if len(w)>i+1)
def sozcuk(w):
    if w in BELLEK: return BELLEK[w]
    c=HARITA.get(w)
    if c is None:
        for i in(1,2,3):
            b=w[:-i]
            for h in (b,b[:-1]+{'d':'t','b':'p','ğ':'k','c':'ç'}.get(b[-1:],'?')):        # `hibridi`, `elektrodu`: yumuşamış gövde
                if len(h)>4 and h in HARITA and T.iyelikli(h)==w:
                    k=HARITA[h].split(); c=' '.join(k[:-1]+[k[-1] if len(k)>1 and iyelikli_mi(k[-1]) else T.iyelikli(k[-1])]); break
            if c: break
    BELLEK[w]=c or w
    return BELLEK[w]
YER=set('üst alt ön öz son çok tek iç dış ara yarı ana orta art geri eş'.split())
def ayir(x):
    """`üst-bilişsel` → `üst bilişsel`: yer ve sayı bildiren ilk sözcük tireyle bağlanmaz. `alt-orta`, `iç-dış` iki uçtur, kalır."""
    a,_,b=x.partition('-'); return f'{a} {b}' if a in YER and b not in YER and '-' not in b and len(b)>3 and (T.bilinen(b) or T.sayi(b)>=5) else x
def obek(t):
    t=' '.join(ayir(x) for x in t.split(' '))
    parca=lambda y: sozcuk(y) if ' ' not in sozcuk(y) else y       # `metal-yarıiletken`: tireli birleşiğin içine boşluk girmez
    return ' '.join('-'.join(parca(y) for y in x.split('-')) if sozcuk(x)==x and '-' in x else sozcuk(x) for x in t.split(' '))
