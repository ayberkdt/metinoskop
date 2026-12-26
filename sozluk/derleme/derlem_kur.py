"""30 Kasım 2022 öncesi insan metinleri, tür tür. Çıktı: derlem/<tür>.txt, satır başına bir paragraf. Depoya girmez."""
import yol
import csv,re,html,json,glob,sqlite3,collections,sys,os,pathlib,unicodedata,hashlib
csv.field_size_limit(10**9)
OUT=pathlib.Path(yol.IS+'/derlem'); OUT.mkdir(exist_ok=True)
X=pathlib.Path(yol.HAM); SON='2022-11-30'
TR=set("ve bir bu için de da ile çok daha gibi ama ne o olan olarak değil var yok kadar sonra en her ya ise".split())
W=re.compile(r"[^\W\d_]+",re.U)
def low(s): return s.replace('I','ı').replace('İ','i').lower()
def turkce(t,esik=0.07):
    w=W.findall(low(t)); return len(w)>=8 and sum(x in TR for x in w)/len(w)>=esik
def temiz(t):
    t=unicodedata.normalize('NFC',html.unescape(html.unescape(t))); t=re.sub(r'<(script|style|iframe).*?</\1>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<br\s*/?>|</p>|</div>|</li>','\n',t,flags=re.I); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\[/?[a-z_]+[^\]]*\]',' ',t)
    t=re.sub(r'https?://\S+|www\.\S+',' ',t); t=t.replace('\u00ad','').replace('’',"'").replace('‘',"'")
    return t
gor=set(); say=collections.defaultdict(lambda:[0,0])
def yaz(tur,parcalar,h):
    for p in parcalar:
        for s in p.split('\n'):
            s=re.sub(r'\s+',' ',s).strip()
            if len(s)<40: continue
            k=hashlib.md5(low(s).encode()).digest()
            if k in gor: continue
            gor.add(k)
            if not turkce(s): continue
            h.write(s+'\n'); say[tur][0]+=1; say[tur][1]+=len(W.findall(s))
# akademik: DergiPark özetleri
con=sqlite3.connect('file:'+yol.HAM+'/v3/dp/seed.db?mode=ro',uri=True)
with open(OUT/'akademik.txt','w') as h, open(OUT/'akademik-sonra.txt','w') as h2:
    for d,a in con.execute("select date,abstract from articles order by rowid"):
        if not a or not d: continue
        a=re.split(r'\b(?:Abstract|ABSTRACT|SUMMARY|Summary)\b',a)[0]
        yaz('akademik' if d<=SON else 'akademik-sonra',[temiz(a)],h if d<=SON else h2)
    for f in sorted(glob.glob(str(X/'yontu-derlem/tr/insan2/akademik/*.txt'))): yaz('akademik',[temiz(open(f).read())],h)
with open(OUT/'haber.txt','w') as h:
    for y in ('2016','2017','2018'):
        for r in csv.DictReader(open(X/f'v3/nayn/nayn.co-{y}.csv',encoding='utf-8',errors='replace')): yaz('haber',[temiz(r['Content'] or '')],h)
    for f in sorted(glob.glob(str(X/'yontu-derlem/tr/insan2/haber/*.txt'))): yaz('haber',[temiz(open(f).read())],h)
with open(OUT/'mizah.txt','w') as h:
    for r in csv.DictReader(open(X/'v3/satire/TurkishSatiricalNewsDataset/satirical-zaytung.csv',encoding='utf-8')):
        if r['timestamp'][:10]<=SON: yaz('mizah',[temiz(r['content'] or '')],h)
with open(OUT/'blog.txt','w') as h:
    for r in json.load(open(yol.HAM+"/kisisel_ham.json")):
        if r['tarih'] and r['tarih']<=SON: yaz('blog',[temiz(r['text'])],h)
    for f in sorted(glob.glob(str(X/'yontu-derlem/tr/insan2/blog/*.txt'))): yaz('blog',[temiz(open(f).read())],h)
with open(OUT/'yorum.txt','w') as h:
    for f in glob.glob(str(X/'v3/yorum_ac/**/reviews.*'),recursive=True): yaz('yorum',(temiz(l) for l in open(f,encoding='utf-8',errors='replace')),h)
with open(OUT/'ansiklopedi.txt','w') as h:
    for f in ['v3/tquad/train-v0.1.json','v3/tquad/dev-v0.1.json']+[str(p.relative_to(X)) for p in (X/'v3/wiki-qa/data').rglob('*.json')]:
        try: d=json.load(open(X/f,encoding='utf-8'))
        except Exception: continue
        yaz('ansiklopedi',(temiz(p['context']) for a in d.get('data',[]) for p in a.get('paragraphs',[])),h)
with open(OUT/'edebiyat.txt','w') as h:
    yaz('edebiyat',[temiz(open(X/'oyku/mini-gpt-tr/data/edebiyat.txt',encoding='utf-8').read())],h)
    for p in (X/'oyku/sesli-klasikler').rglob('*.json'):
        def gez(o):
            if isinstance(o,str): yield o
            elif isinstance(o,list):
                for x in o: yield from gez(x)
            elif isinstance(o,dict):
                for x in o.values(): yield from gez(x)
        try: yaz('edebiyat',(temiz(s) for s in gez(json.load(open(p,encoding='utf-8'))) if len(s)>60),h)
        except Exception: pass
with open(OUT/'hukuk.txt','w') as h:
    for f in sorted(glob.glob(str(X/'yontu-derlem/tr/insan2/hukuk/*.txt'))): yaz('hukuk',[temiz(open(f).read())],h)
with open(OUT/'teknik.txt','w') as h:
    for f in sorted(glob.glob(str(X/'yontu-derlem/tr/insan/teknik/*.txt'))): yaz('teknik',[temiz(open(f).read())],h)
for k,(n,w) in say.items(): print(f'{k:16} {n:>8} paragraf {w:>10,} sözcük')
