"""Terim çiftleri: DergiPark anahtar sözcükleri + açık lisanslı küçük listeler. Çıktı terim_ham.json"""
import yol
import json,re,collections,sqlite3,unicodedata,glob,sys
def low(s): return unicodedata.normalize('NFC',s).replace('I','ı').replace('İ','i').lower().replace('i̇','i')
def lowen(s): return unicodedata.normalize('NFC',s).replace('İ','i').lower().replace('i̇','i').replace('ı','i')
SON='2022-11-30'
con=sqlite3.connect('file:'+yol.HAM+'/v3/dp/seed.db?mode=ro',uri=True)
rows=con.execute("select journal_slug,art_id,date,keywords from articles where length(keywords)>5").fetchall()
TRH=re.compile('[çğışöüÇĞİŞÖÜı]')
TRW=set('ve ile için bir bu türk türkiye'.split()); ENW=set('of and the in for on to with by from as'.split())
# konu sınıflaması: DergiPark'ın kendi listesi, aynı segment çok makalede yinelenir
segc=collections.Counter()
for j,a,d,k in rows: segc.update({s.strip() for s in k.split(';')})
konu={s for s,n in segc.items() if n>=12}
KA={}   # İngilizce konu → Türkçe konu (ardışık konu segmentleri)
ka=collections.defaultdict(collections.Counter)
for j,a,d,k in rows:
    seg=[s.strip() for s in k.split(';')]
    for x,y in zip(seg,seg[1:]):
        if x in konu and y in konu and not TRH.search(x) and TRH.search(y): ka[x][y]+=1
def bol(s): return [x.strip(' .:\u00a0*"“”\'‘’()[]') for x in re.split(r'[,،•\n]| - | – ',s) if x.strip(' .')]
def temizle(t): return re.sub(r'\s+',' ',t).strip(' .,:;-–*"“”')
cift=[]; 
for j,a,d,k in rows:
    seg=[s.strip() for s in k.split(';')]; kon=[s for s in seg if s in konu and TRH.search(s)]
    kalan=[s for s in seg if s not in konu]
    if len(kalan)<2: 
        continue
    if len(kalan)==2: A,B=kalan
    elif len(kalan)%2==0 and all(len(bol(s))==1 for s in kalan):  # her öge ayrı segment: yarısı Türkçe, yarısı İngilizce
        A=','.join(kalan[:len(kalan)//2]); B=','.join(kalan[len(kalan)//2:])
    else:
        uy=[(x,y) for x,y in zip(kalan,kalan[1:]) if len(bol(x))==len(bol(y))>=2]
        if len(uy)!=1: continue
        A,B=uy[0]
    X,Y=bol(A),bol(B)
    if len(X)!=len(Y) or len(X)<2: continue
    ta=len(TRH.findall(A)); tb=len(TRH.findall(B))
    if ta==tb: continue
    if tb>ta: X,Y=Y,X
    if min(ta,tb)>max(ta,tb)*0.34: continue
    cift.append((j,a,(d or '')[:10],[temizle(x) for x in X],[temizle(y) for y in Y],kon))
print(len(cift),'makale',sum(len(c[3]) for c in cift),'çift')
json.dump(cift,open('terim_makale.json','w'),ensure_ascii=False)
P=collections.Counter(); E=collections.Counter(); J=collections.defaultdict(set)
for j,a,d,X,Y,kon in cift:
    for x,y in zip(X,Y):
        p=(low(x),lowen(y)); P[p]+=1; J[p].add(j)
T=collections.defaultdict(collections.Counter); N=collections.defaultdict(collections.Counter)
for (x,y),n in P.items(): T[y][x]+=n; N[x][y]+=n
print(len(P),sum(1 for n in P.values() if n>=2))
for w in ('orbit','sustainability','validity','reliability','content analysis','reliability and validity','convergence','permeability','uncertainty','machine learning','deep learning','satellite','remote sensing','optimization','resilience','self-efficacy','burnout','grounded theory','thematic analysis','structural equation modeling','remittances','covid-19','finite element method','heat transfer','stability','robustness','bias','feature selection','clustering','classification'): print(w,T[w].most_common(5))
