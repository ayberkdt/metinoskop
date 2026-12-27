"""İki tür karşılığı tabloya geri alır; ikisi de terim_kur.py ile terim_tablo.py'nin pay eşiğinde düşmüştü.

1. Alana özgü ikinci anlam: `attitude` tezlerde 5.441 kez `tutum`dur, 38 kez `yönelim`, ama o 38'in çoğu mühendisliktedir. Payı küçük diye düşen karşılık, ağır bastığı alan asıl
karşılığınkinden farklıysa tabloya döner.
2. Çok kullanılan sözcüğün öteki karşılıkları: `factor` → `unsur` (823), `etmen` (662); `cost` → `masraf`, `gider`; `stage` → `safha`, `kademe`. En az 20 kez hizalanan ve kendi hizalamalarının en az onda biri bu İngilizce sözcüğe giden karşılık alınır, yazım yanlışı ve eylem çekimi elenir.

Girdi: hiza/obek.tsv, terim_son.pkl, alan sayımı. Çıktı: terim_anlam.pkl"""
import yol
import sys,re,os,collections,pickle,subprocess,unicodedata
import sozluk as S,turetim as T
def low(s): return unicodedata.normalize('NFC',s).replace('I','ı').replace('İ','i').lower().replace('i̇','i')
DUZ=str.maketrans('âîû','aiu'); anah=lambda t: re.sub(r'[^a-zçğıöşü0-9 ]+','',low(t).translate(DUZ).replace('-',' ')).strip()
def yuzey(t):
    w=t.split(); s=w[-1]
    if s.endswith('+'): s=s[:-1]; s=S.ekle(s,'(s)I') if re.search(r'[aeıioöuüâîû]',s) else s
    return ' '.join(w[:-1]+[s])
SON,CIZ=pickle.load(open('terim_son.pkl','rb')); EN=collections.defaultdict(list)
for e,t,r,s in SON: EN[e].append((r['makale']*3+r['tez'],t,r))
KOD=list(T.ALANLAR); TT=collections.Counter(); H=collections.defaultdict(list)
for l in open('hiza/obek.tsv',encoding='utf-8'):
    e,t,n,c,x=l.rstrip('\n').split('\t'); TT[t]+=int(n)
    if ' ' not in e and '-' not in e and int(n)>=8 and e in EN: H[e].append((int(n),t,int(c)))
ELLE_AL={('attitude','yönelim'),('sentence','hüküm'),('reserve','karşılık'),('strain','şekil değiştirme'),('deformation','şekil değiştirme')}      # ters payı düşük ama gerçek anlamlar
# okunup elenenler: bağlamdan gelen sözcük, birleşiğin yarısı, bozuk madde
KOTU={tuple(x.split(': ')) for x in '''needed: ihtiyaç; needed: ihtiyaç var; required: ihtiyaç var; high: lise; high: ortaöğretim; secondary: ortaokul; secondary: orta öğretim; secondary: orta dereceli; time: tim; usa: us; fir: fır; ai: aı; urban: urba; water: sularında; water: sulu ortam; like: tıpkı; money: karapara; test: hektolitre; item: soruluk; examine: incelemek amaç; heat: ısıl işlem; heat: ısıtılma; school: anabilim; fatty: yağlanma; range: arasında değişen; ranged: arasında değişen; range: normal eklem; range: mer; university: yükseköğretim; special: has; capital: başkentlik; capital: ilk yatırım; house: halkevi; network: paylaşım ağı; prime: başbakanlık; randomly: random yöntem; randomly: random yol; randomly: tesadüfi örnekleme; slightly: az miktar; private: dershane; segment: soket; site: yetişme; village: köylü; response: mukabele; monitoring: monitör; monitoring: görüntülenme; citizenship: yurttaş; derivative: vadeli işlem; heating: yakacak; height: boyuna; increasing: sürekli artan; people: huzurevi; security: kıymet; work: çalı; zone: zona; accelerated: akse; building: apartman; combining: uyuşma; language: diller yüksek; principal: vekâlet; survival: sürdürebilme; word: dizim; arbitrary: keyif; blast: anlık basınç; controlled: kumanda; determine: koymak amaç; draw: çizilme; growth: katılaştırma; involvement: gereken ilgi; schema: sema; soldier: erbaş; take: alabilme; testing: denenme; trade: esnaf; traditional: düz anlatım; turkey: iki ülke; diet: yemin; employee: isçi; maker: koyucu; living: ikamet; protection: esirgeme; title: ünvan; currency: güncellik; deep: dip; equity: eder; post: posta; train: yetiştirilme; old: yaslı; density: birim hacim; personal: şahıs; land: tapu; room: ameliyathane; room: daire; reproductive: döl; large: bol; letter: akreditif; speech: sesli ifade; payment: ödenme; exchange: döviz kuru; differentiate: ayırt; predictive: yordam; prediction: yordam; removal: çıkarılma; belonging: familya; force: yürürlük; force: kolluk; analyzing: çözümlenme; analyze: çözümlenme; analysis: çözümlenme; analysing: çözümlenme; physical: beden; event: vak; potential: pota; mean: lama; following: pekmez; foreign: dışişleri; interior: içişleri; social: ssk; ordered: sipariş; proving: kanıtlama; published: yayımlanma; small: az olma; specification: hakkında yönetmelik; while: yalnızca; mouth: şap; believe: kanı; cross: kesitli; cast: alçı model; conductive: iletim tipi; end: iki uç; fact: zira; food: toplu beslenme; integrate: bütünleştirilme; interface: karşılıklı girişim; level: yılsonu; multiple: çok zaman; official: erkân; point: bakımından; religious: imam hatip; starting: kalkış; time: dönem dönem; unrelated: akrabalık; writing: yazarlık; emission: yayınlanma; spring: esneme; fixed: fiske; layer: yumurtacı tavuk; operation: çalışabilme; operation: çalıştırılma; operate: çalıştırılma; infrastructure: donatım; filling: dolma; predict: öngörülme; realization: gerçeklenme; describe: betimlenme; examining: irdelenme; continue: sürdürülme; deficit: kısıntı; deficit: kısıntılı; increasing: sürekli artan; generalization: yaygınlaştırılma; monitoring: denetlenme; limiting: kısıtlayan; corporation: anonim ortaklık; company: anonim ortaklık; study: etüd; convenience: kolayda; department: dal; strain: değiştirme; deformation: değiştirme'''.split('; ')}
bil=lambda w: T.bilinen(w) or T.sayi(w)>=20
KOTU|={tuple(x.split(': ')) for x in '''school: lise; international: ulus; fact: aslında; fact: nitekim; design: tasannu; recent: yakın zaman; ground: yeraltı; written: kalem; main: en önemli; different: faklı; external: dışarı; number: âdet; together: birarada; left: terk; washing: çamaşır; tensile: kopma; load: yüklem; detection: sezi; removal: arıtım; difference: faklılık; storage: saklanma; sediment: katı madde; cellular: cep; factor: etme; contrast: akis; contrary: tersine; randomly: tesadüfî; native: anadil; oil: zeytinyağı; based: kurulu; thus: nitekim; type: tipi; title: baslık; difference: farlılık; fifth: besinci; determine: saptamak amaç; foreign: yurtdışı; current: şimdi; current: yürürlük; contrast: aksine; winter: kışın; run: vade; outside: dışında kalan; introduction: girme; priority: ön plan; ton: tonluk; process: sureci; respect: itibar; future: yarın; search: aranma; increasing: yükselen; saline: şali; rat: raf; land: yeryüzü; fact: oluş; control: kont; volume: hacı; use: kul; threshold: esik; cord: kor; case: takdir; court: şer; unlike: tersine; contrast: tersine; scheme: sema; religion: dine; recent: yakın dönem; popular: rağbet; increasing: hızla artan; course: elbette; company: aş; student: ö; specific: has; patient: has; natural: do; job: işte; work: işte; heading: baslık; entry: girme; month: aylık süre; year: yıllık süre; overcome: üste; network: ağı; low: az olma; help: vasıta; help: aracılık; diagnosis: tan; past: dün; total: top; head: bas; design: tasa; lost: kaybetme; loss: kaybetme; research: arasta; examination: bakı; drive: sürme; promising: ümit; promising: vaat; promising: gelecek vaat; while: esna; however: yine; still: yine; wherea: oysa; decreased: düşüş; guided: eşlik; lead: öncülük; include: ihtiva; abdominal: abdomen; fetal: fetüs; maker: yapıcı; musical: musiki; shoot: yeşil aksam; live: can; little: biraz; magazine: magazin; mean: anlam; way: biçim; registered: tescil; increasing: gittikçe; help: yardım'''.split('; ')}
DUR=set('aynı zaman|ayn|beraberinde|saye|üzeri|el|elde|elde edilme|elde etme|giderek artan|gittikçe artan|sıra|sırasıyla|vb|yy|tc|ht|kc|ko|it|a|er|dü|sis|res|bey|tek tek|ardından|yalan|bura|kaç|ora|ala|dok|sure|yas|tas|çal|çalı|çalım|yak|karı|ge|basar|eriş|yasa|kel me|sitem|gurup|is|çapa|aside|vak|kur|tuzla|sekil|yemin|saç|hâl|iken|ise|yarı|pek|ağda|sit|nol|sart|karsı|yurt'.split('|'))
def oteki(e,n,t):
    y=yuzey(t); w=y.split()
    if n<20 or n/TT[t]<0.10 or (e,y) in KOTU or any(x in DUR for x in (y,*w)) or any(not T.bilinen(x) for x in w): return False
    if re.search(r'm[ae]$',y) and (e.endswith('ing') or any(re.search(r'm[ae]$|m[ae]k$',m) and m[:4]==y[:4] for _k,m,_r in EN[e]) or re.search(r'(?:[ıiuü]l|[ıiuü]n|[ae]n|[ae]l)m[ae]$',y)): return False
    return not any(m[:5]==y[:5] and len(y)>4 for _k,m,_r in EN[e])
def uygun(e,n,t):
    y=yuzey(t); w=y.split(); a=anah(y)
    if n/TT[t]<0.07 and (e,t) not in ELLE_AL or len(w)>2 or a==e or re.search(r'm[ae]k$|[ae]rek$|l[ae]r$',w[-1]) or any(not bil(x) for x in w): return False
    if len(w)==1 and T.niteleme_turu(w[0]) in 'Ss' and all(T.niteleme_turu(m.split()[-1]) not in 'Ss' for _k,m,_r in EN[e][:1]): return False
    for _k,m,_r in EN[e]:
        if a==m or a in m.split() or any(len(v)>3 and any(x.startswith(v[:max(4,len(v)-2)]) for x in a.split()) for v in m.split()): return False
        if len(w)==2 and any(x in m.split() for x in a.split()): return False
    return True
ADAY={(e,t):(n,c) for e,L in H.items() for n,t,c in L if uygun(e,n,t)}
print('aday',len(ADAY))
os.makedirs('hiza_a',exist_ok=True)
for f in('durak_en.txt','alan_no.txt','girdi.txt','hiza.txt','etiket.txt'):
    if not os.path.lexists('hiza_a/'+f): os.symlink(os.path.abspath('hiza/'+f),'hiza_a/'+f)
if '--alan' in sys.argv:
    with open('hiza_a/sec.tsv','w',encoding='utf-8') as o:
        for k in sorted(ADAY): o.write('\t'.join(k)+'\n')
        for e in sorted({k[0] for k in ADAY}):       # asıl karşılığın alan dağılımı da gerekir
            for k in EN[e][0][2]['kodlar'][:1]: o.write('\t'.join(k)+'\n')
    subprocess.run(['hiza/alan_say','hiza_a'],check=True)
AL={tuple(l.split('\t')[:2]):list(map(int,l.rstrip('\n').split('\t')[2:])) for l in open('hiza_a/alan_say.tsv',encoding='utf-8')}
SEC=[]
for (e,t),(n,c) in ADAY.items():
    v=AL.get((e,t)); k=EN[e][0][2]['kodlar']; m=AL.get(tuple(k[0])) if k else None
    if not v or not m or sum(v)<6 or not sum(m): continue
    p=[x/sum(v) for x in v]; q=[x/sum(m) for x in m]; i=max(range(13),key=lambda j:p[j])
    if (e,yuzey(t)) not in KOTU and ((e,t) in ELLE_AL or p[i]>=0.4 and p[i]>=2.5*q[i] and q[i]<0.25): SEC.append((n,e,yuzey(t),KOD[i],round(100*p[i]),round(100*q[i]),EN[e][0][2]['yaz'],(e,t),c))
alinan={x[7] for x in SEC}; n0=len(SEC)
SEC+=[(n,e,yuzey(t),'öteki',0,0,EN[e][0][2]['yaz'],(e,t),c) for (e,t),(n,c) in ADAY.items() if (e,t) not in alinan and oteki(e,n,t)]
SEC.sort(key=lambda x:(-x[0],x[1],x[2])); print('seçilen',n0,'alana özgü,',len(SEC)-n0,'öteki karşılık')
pickle.dump([(e,anah(y),dict(en=collections.Counter({e:n}),yaz=' '.join(S.guncel_yazim(w) for w in y.split()),makale=0,tez=n,topl=c,kay=set(),kodlar=[k]),n) for n,e,y,_a,_p,_q,_m,k,c in SEC],open('terim_anlam.pkl','wb'))
if __name__=='__main__': print(' | '.join(f'{e}: {y} {n} [{a}{p}, asılda {q}] (asıl {m})' for n,e,y,a,p,q,m,k,c in SEC))
