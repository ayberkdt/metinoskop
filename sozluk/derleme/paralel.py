"""DergiPark kayıtlarından koşut (Türkçe–İngilizce) başlık ve özet çiftleri."""
import yol
import sqlite3,re,collections,json,html
con=sqlite3.connect('file:'+yol.HAM+'/v3/dp/seed.db?mode=ro',uri=True)
TR=set("ve bir bu için ile olarak olan daha gibi da de çok en ise ya her göre arasında üzerine".split()); EN=set("the of and in to is that with for was were this are as by on from which it an be".split())
W=re.compile(r"[^\W\d_]+",re.U)
def low(s): return s.replace('I','ı').replace('İ','i').lower()
def dil(t):
    w=W.findall(t.lower()); 
    if len(w)<4: return '?'
    a=sum(x in TR for x in w)/len(w); b=sum(x in EN for x in w)/len(w); c=len(re.findall('[çğışöüıÇĞİŞÖÜ]',t))/max(1,len(t))
    if b>=0.12 and b>a: return 'en'
    if a>=0.04 or c>0.03: return 'tr' if b<0.06 else '?'
    return '?'
basl=[]; ozet=[]; say=collections.Counter()
for j,a,d,t,te,ab in con.execute("select journal_slug,art_id,date,title,title_en,abstract from articles"):
    d=(d or '')[:10]
    if t and te and low(t)!=low(te):
        x,y=t,te
        cx=len(re.findall('[çğışöüıÇĞİŞÖÜ]',x)); cy=len(re.findall('[çğışöüıÇĞİŞÖÜ]',y))
        if cx>cy: basl.append((d,j,x,y))
        elif cy>cx: basl.append((d,j,y,x))
    if ab:
        ab=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',ab)))
        s=re.split(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ"“])',ab); tr=[x for x in s if dil(x)=='tr']; en=[x for x in s if dil(x)=='en']
        nt=sum(len(x.split()) for x in tr); ne=sum(len(x.split()) for x in en)
        say['tr' if nt>40 and ne<=40 else 'en' if ne>40 and nt<=40 else 'iki' if nt>40 and ne>40 else 'yok']+=1
        if nt>40 and ne>40 and 0.5<nt/ne<1.6: ozet.append((d,j,tr,en))
print(len(basl),'başlık çifti',say,len(ozet),'koşut özet'); print(collections.Counter(d[:4] for d,*_ in ozet).most_common(12))
json.dump(basl,open('basliklar.json','w'),ensure_ascii=False); json.dump(ozet,open('ozetler.json','w'),ensure_ascii=False)
for b in basl[1000:1004]: print(b)
o=ozet[500]; print(o[0],o[1],o[2][:3],o[3][:3])
