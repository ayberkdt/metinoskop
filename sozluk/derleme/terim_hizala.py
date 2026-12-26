"""DergiPark anahtar sözcüklerinden Türkçe–İngilizce terim çiftleri. Yalnız ölçüm ve sayım; özet metni depoya girmez."""
import yol
import sqlite3,re,collections,json,sys,unicodedata
c=sqlite3.connect('file:'+yol.HAM+'/v3/dp/seed.db?mode=ro',uri=True)
rows=c.execute("select journal_slug,art_id,date,keywords,title,title_en from articles").fetchall()
def low(s): return unicodedata.normalize('NFC',s).replace('I','ı').replace('İ','i').lower()
def lowen(s): return unicodedata.normalize('NFC',s).replace('İ','i').lower().replace('i̇','i')
TRH=re.compile('[çğışöüÇĞİŞÖÜı]')
ENW=set('of and the in for on to with by from as'.split())
yap=collections.Counter(); cift=[]
for j,a,d,k,t,te in rows:
    if not k: yap['boş']+=1; continue
    seg=[s.strip() for s in k.split(';')]
    lst=[[x.strip(' .\u00a0*"“”') for x in re.split(r'[,،]| - | – |•|\n',s) if x.strip(' .')] for s in seg]
    ok=False
    for i in range(len(lst)-1):
        A,B=lst[i],lst[i+1]
        if len(A)==len(B)>=2:
            ta=bool(TRH.search(seg[i])); tb=bool(TRH.search(seg[i+1]))
            if ta and not tb: cift.append((j,a,d or '',A,B)); ok=True; break
            if tb and not ta: cift.append((j,a,d or '',B,A)); ok=True; break
    yap['eş' if ok else ('tek' if len(seg)==1 else 'eşit değil')]+=1
print(yap,len(cift),sum(len(x[3]) for x in cift))
say=collections.Counter(); kay=collections.defaultdict(set)
for j,a,d,A,B in cift:
    for x,y in zip(A,B):
        p=(low(x),lowen(y))
        if 2<=len(x)<=60 and 2<=len(y)<=70: say[p]+=1; kay[p].add(j)
print(len(say),sum(1 for v in say.values() if v>=2),sum(1 for v in say.values() if v>=3))
for p,n in say.most_common(60)[::3]: print(n,p)
json.dump([(j,a,d,A,B) for j,a,d,A,B in cift],open('kw_cift.json','w'),ensure_ascii=False)
