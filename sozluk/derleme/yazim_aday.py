"""Tablolardaki Türkçe sözcüklerden yazımı şüpheli olanları ve olası doğrusunu çıkarır (elle okunacak aday listesi)."""
import yol
import sys,re,glob,pickle,collections,unicodedata
import sozluk as S, turetim as T
REF=yol.HAM+"/yazim_ref/"
def low(s): return unicodedata.normalize('NFC',s.strip()).replace('I','ı').replace('İ','i').lower()
A={re.sub(r'\s*\(.*?\)','',low(l)) for f in glob.glob(REF+'Turkce-Kelime-Listesi/*.list') for l in open(f,encoding='utf-8',errors='replace')}
Bv={low(l) for l in open(REF+'turkish-word-list/words.txt',encoding='utf-8',errors='replace')}
BEL=pickle.load(open('belirtec.pkl','rb')); say=lambda w: sum(BEL.get(w,(0,0)))
en=T.terim_dizini()[0]; KN=collections.Counter(); ORN=collections.defaultdict(list)
for k,rs in en.items():
    for r in rs:
        for w in re.split(r'[ -]',r['tr']):
            KN[w]+=T.kanit(r)[0]; ORN[w].append((T.kanit(r)[0],k,r['tr']))
tekil=lambda w: re.sub(r'(.)\1',r'\1',w)
def anahtar(w):
    w=w.translate(str.maketrans('âîûıöüşçğ','aiuiouscg')); w=re.sub(r'(.)\1',r'\1',w)
    w=re.sub(r'iy(?=[aeou])','i',w); w=re.sub(r'uv(?=[aeiou])','u',w); w=w.replace('gn','ny').replace('x','ks').replace('ph','f').replace('y','i') if False else w.replace('gn','ny').replace('x','ks').replace('ph','f')
    w=re.sub(r'^inf','enf',w); w=re.sub(r'd$','t',w); w=re.sub(r'b$','p',w); w=re.sub(r'(?<=n)t$','',w); w=re.sub(r'is$','',w) if w.endswith(('ozis','azis','izis')) else w
    return w
KEY=collections.defaultdict(set)
for h in A:
    if ' ' not in h and len(h)>3: KEY[anahtar(h)].add(h)
def tanir(w): return w in A or bool(S.cozumle(w,1)) or T.bilinen(w)
