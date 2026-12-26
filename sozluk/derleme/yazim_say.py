"""Yazım çiftlerinin bütün derlemde kaç kez geçtiği (yalın biçim). Çıktı: yazim_say.json"""
import yol
import json,re,collections,unicodedata,pickle
C=json.load(open('yazim_ham.json')); BEL=pickle.load(open('belirtec.pkl','rb'))
HED={tuple(b.split()) for p in C.items() for b in p if ' ' in b}; ILK=collections.defaultdict(set)
for t in HED: ILK[t[0]].add(t)
TAB=str.maketrans({'I':'ı','İ':'i'}); B=re.compile(r"[a-zçğıöşüâîûA-ZÇĞİÖŞÜÂÎÛ]+"); N=collections.Counter()
for f in('haber','blog','yorum','mizah','edebiyat','ansiklopedi','hukuk','teknik','akademik','trdizin','dp_makale','tez'):
    for l in open(f'derlem/{f}.txt',encoding='utf-8',errors='replace'):
        w=B.findall(unicodedata.normalize('NFC',l).translate(TAB).lower())
        for i,x in enumerate(w):
            if x in ILK:
                for t in ILK[x]:
                    if tuple(w[i:i+len(t)])==t: N[' '.join(t)]+=1
s=lambda w: N[w] if ' ' in w else sum(BEL.get(w,(0,0)))
json.dump({a:[s(a),s(b)] for a,b in C.items()},open('yazim_say.json','w'),ensure_ascii=False)
