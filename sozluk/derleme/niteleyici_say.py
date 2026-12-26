"""niteleyici_kur.py'deki elle seçilmiş örneklerin derlemdeki sayısı (kullanım derleminin aynı metinleri)."""
import yol
import re,collections
from pathlib import Path
KUR=Path(__file__).with_name('niteleyici_kur.py')

def say(L):
    P=re.compile(r'(?<!\w)(?:'+'|'.join(sorted(map(re.escape,L),key=len,reverse=True))+')'); c=collections.Counter()
    for f in ['tez','akademik','haber','blog','yorum','mizah','ansiklopedi','edebiyat','teknik','hukuk']:
        for l in open(f'derlem/{f}.txt',encoding='utf-8'):
            for m in P.findall(l.replace('İ','i').replace('I','ı').lower()): c[m]+=1
    return c
if __name__=='__main__':
    s=KUR.read_text(encoding='utf-8'); i=s.index("ELLE='''")+8; b=s[i:s.index("'''",i)]
    K=[x.strip().split(';') for x in b.replace('\n','').split('|')]; c=say([k[4] for k in K]); y=b
    for k in K:
        a=';'.join(k); k2=';'.join([*k[:5],str(c[k[4]])]); assert y.count(a)==1,a; y=y.replace(a,k2)
        if a!=k2: print(a,'→',c[k[4]])
    KUR.write_text(s.replace(b,y),encoding='utf-8')
