"""Büyük harf sayımı, 1. geçiş: cümle ortasında, küçük harfli komşular arasında her sözcüğün hangi biçimde yazıldığı. Çıktı: yazilis_soz.pkl"""
import yol
import re,collections,pickle,unicodedata
R=re.compile(r"(?<=[a-zçğıöşüâîû,;(] )[^\W_]+(?:-[^\W_]+)*(?= [a-zçğıöşüâîû(]|[,.;:)'’])")
C=collections.Counter()
for f in('haber','blog','ansiklopedi','akademik','trdizin','dp_makale','tez'):
    for l in open(f'derlem/{f}.txt',encoding='utf-8',errors='replace'): C.update(R.findall(unicodedata.normalize('NFC',l)))
TAB=str.maketrans({'I':'ı','İ':'i'}); D=collections.defaultdict(collections.Counter)
for w,n in C.items(): D[w.translate(TAB).lower()][w]+=n
pickle.dump({k:dict(v) for k,v in D.items() if sum(v.values())>=2},open('yazilis_soz.pkl','wb'))
B={k:(max(v,key=v.get),1-v.get(k,0)/sum(v.values()),sum(v.values())) for k,v in D.items()}
L=sorted(((n,k,b,s) for k,(b,s,n) in B.items() if s>=.5 and n>=5),reverse=True); print(len(D),len(L)); print(' '.join(f'{b}:{n}:{s:.2f}' for n,k,b,s in L[:60]+L[3000:3060]))
