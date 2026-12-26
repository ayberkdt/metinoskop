"""Ham sözcük sayımı: bütün insan metinleri ve tez özetleri. Çıktı: belirtec.pkl {sözcük: [genel, bilimsel]}"""
import yol
import re,collections,pickle,unicodedata,os
TAB=str.maketrans({'I':'ı','İ':'i'})
B=re.compile(r"[a-zçğıöşüâîûA-ZÇĞİÖŞÜÂÎÛ]+(?:-[a-zçğıöşüâîûA-ZÇĞİÖŞÜÂÎÛ]+)*")
O=collections.defaultdict(lambda:[0,0])
for f,k in (('haber',0),('blog',0),('yorum',0),('mizah',0),('edebiyat',0),('ansiklopedi',0),('hukuk',0),('teknik',0),('akademik',1),('trdizin',1),('dp_makale',1),('tez',1)):
    c=collections.Counter()
    for l in open(f'derlem/{f}.txt',encoding='utf-8',errors='replace'):
        c.update(B.findall(unicodedata.normalize('NFC',l).translate(TAB).lower()))
    for w,n in c.items(): O[w][k]+=n
    print(f,sum(c.values()),len(c),flush=True)
pickle.dump({w:tuple(v) for w,v in O.items() if v[0]+v[1]>=2},open('belirtec.pkl','wb'))
