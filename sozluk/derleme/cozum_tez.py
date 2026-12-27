"""Koşut tez derleminin Türkçe yüzünü çözümler: cozum/tezz.txt (madde|TÜR|özellik) ve cozum/tezz_yuzey.txt (yüzey biçimleri), simge simge eş."""
import yol
import cozum as C,zeyrek,time
from multiprocessing import Pool
A=None
def isle(l):
    global A
    if A is None: A=zeyrek.MorphAnalyzer()
    a,b=[],[]
    try: P=A.disambiguate(l.strip()[:1500])
    except Exception: return '',''
    for p in P:
        try: x=C.madde(p.formatted) if p.formatted else None
        except Exception: x=None
        w=C.low(p.word).replace(' ','_')
        a.append((x or f'{w}|?|').replace(' ','_')); b.append(w or '_')
    return ' '.join(a),' '.join(b)
if __name__=='__main__':
    t=time.time(); n=0
    with Pool(2) as pool, open('derlem/tez.txt',encoding='utf-8',errors='replace') as h, open('cozum/tezz.txt','w',encoding='utf-8') as o, open('cozum/tezz_yuzey.txt','w',encoding='utf-8') as y:
        for a,b in pool.imap(isle,h,chunksize=1000): o.write(a+'\n'); y.write(b+'\n'); n+=a.count(' ')+1
    print('tez',n,f'{time.time()-t:.0f} sn',flush=True)
