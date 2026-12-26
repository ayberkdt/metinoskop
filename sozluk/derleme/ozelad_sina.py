"""Özel ad denetiminin insan metnindeki bulguları: kaç yer işaretleniyor, rastgele örnekler. `python ozelad_sina.py 110` her türden 110 satır yazar."""
import yol
import collections,random,sys
import ozelad as O
b=collections.Counter(); yer={True:[],False:[]}; n=0
for f in 'tez akademik haber blog mizah ansiklopedi teknik hukuk edebiyat'.split():
    for l in open(f'derlem/{f}.txt',encoding='utf-8'):
        n+=l.count(' ')
        for w,d,i in O.denetle(l): k="'" in w or '’' in w; b[k]+=1; yer[k].append(f"{w} → {d} | {l[max(0,i-40):i+len(w)+30].strip()}")
print(f"{n/1e6:.1f} milyon sözcük, yanlış ek {b[True]}, unutulmuş kesme {b[False]}, ayrı biçim {len({x.split(' → ')[0] for x in yer[False]})}")
random.seed(2)
for k in (True,False):
    for x in random.sample(yer[k],min(len(yer[k]),int(sys.argv[1]) if len(sys.argv)>1 else 0)): print(x)
