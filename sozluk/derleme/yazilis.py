"""terimler.tsv.gz'ye `yazilis` sütununu ekler: özel ad ve kısaltma taşıyan karşılığın metindeki yazımı (`Monte Carlo benzetimi`, `FTIR`, `Avrupa Birliği`).

terim_yaz.py'den sonra, yazilis_say.py bir kez çalıştıktan sonra koşar. Ölçü: cümle ortasında, küçük harfli komşular arasında en sık görülen biçim."""
import yol
import re,sys,csv,gzip,io,json,os,collections,pickle,unicodedata
import sozluk as S, turetim as T
VERI=str(yol.DEPO)+'/sozluk/veri/terimler.tsv.gz'; TAB=str.maketrans({'I':'ı','İ':'i'})
low=lambda s: s.translate(TAB).lower()
with gzip.open(VERI,'rt',encoding='utf-8') as f:
    R=list(csv.reader(f,delimiter='\t',quoting=csv.QUOTE_NONE)); BAS=R.pop(0)
i_tr=BAS.index('tr')
if 'yazilis' in BAS: R=[r[:-1] for r in R]; BAS=BAS[:-1]
SOZ=pickle.load(open('yazilis_soz.pkl','rb')); PAY={}
for k,v in SOZ.items():
    n=sum(v.values()); b=max(v,key=lambda x:(v[x],x)); s=1-v.get(k,0)/n
    if s>=.5 and n>=3: PAY[k]=(b,s,n)
for x in 'Hohmann Lagrange Lambert Kepler Hill Lyapunov Gauss Newton Euler Hall Molniya Tisserand Oberth Clohessy Wiltshire'.split(): PAY.setdefault(low(x),(x,1.0,9))      # derlemde seyrek geçen adlar
anah=lambda t: tuple(x for x in re.split(r'[ -]',t) if x)
P={anah(r[i_tr]) for r in R}; P={k for k in P if any(x in PAY for x in k) and len(k)<=6}; print('sütuna aday',len(P),flush=True)
IYE={}      # `fourier dönüşüm`: özel adın ardından gelen baş sözcük iyelik eki ister; ekli biçim de sayılır
for k in P:
    if 1<len(k)<=5 and k[-2] in PAY and k[-1] not in PAY and T.bilinen(k[-1]) and not k[-1].endswith(('lı','li','lu','lü','sız','siz','suz','süz','mak','mek','ma','me')) and not T.tamlanan_mi(k[-1]) and T.iyelikli(k[-1])!=k[-1]: IYE[k]=(*k[:-1],T.iyelikli(k[-1]))
P|=set(IYE.values())
C=collections.defaultdict(collections.Counter); TOK=re.compile(r'[^\W_]+')
for f in('haber','ansiklopedi','akademik','trdizin','dp_makale','tez'):
    for l in open(f'derlem/{f}.txt',encoding='utf-8',errors='replace'):
        l=unicodedata.normalize('NFC',l); M=[(m.start(),m.end()) for m in TOK.finditer(l)]; w=[low(l[a:b]) for a,b in M]; gor=set()
        for p,x in enumerate(w):
            if x not in PAY: continue
            for i in range(max(0,p-4),p+1):
                for j in range(p+1,min(len(w),i+6)+1):
                    if (i,j) in gor: continue
                    gor.add((i,j)); k=tuple(w[i:j])
                    if k not in P: continue
                    a,b=M[i][0],M[j-1][1]
                    if a<2 or l[a-1] not in ' (' or not re.match(r'[a-zçğıöşüâîû,;(]',l[a-2]) or not re.match(r"[,.;:)'’]| [a-zçğıöşüâîû(]",l[b:b+2]): continue
                    s=l[a:b]
                    if re.fullmatch(r"[^\W_]+(?:[ -][^\W_]+)*",s): C[k][s]+=1
pickle.dump({k:dict(v) for k,v in C.items()},open('yazilis_obek.pkl','wb')); print('öbek',len(C),flush=True)
# derlemde soyadı, gazete ya da kitap adı olarak çok geçen sıradan sözcükler: `dawn` → `şafak`, `lightning` → `yıldırım`
KUCUK=set('''acımak aikido akça albatros halhal ceylan soylu bibi peder perçem bank bey demirci kayıkçı bahadır şahin şansölye şah odabaşı uşak fatih yılmaz şafak iblis jale uslu uysal fe efendi coşkun gökdoğan bayraktar saka dede florya tüfekçi akdoğan reis alo kocaman humus şaşmaz han enternasyonal dilmaç cezire adalı fulya hakan kağan krallık buse leopar yıldırım şimşek müge nilüfer yeşilbaş mango andaç öksüz dağcı mersin abdal bülbül açıkgöz odalık afyon ataş paşa alaca hülya pena saban midilli papa terakki resul yalvaç kazak akıncı kuzgun orakçı cumhuriyet karaca gülistan yatağan atıcı sıla sille balyoz polat terzi ahit tanrıcılık tire kalaycı katar üveyik tiran ittihat utku akbaba asuman ahlat hatun pehlivan kipa diyanet
kovanlık arena ataman bombus burger dinar hanter şahbaz parmaksız gong aksungur öküzgözü rahman minimalizm esrâr nebula esasi polo reggae tarkan güvenç yengi watt garipçe böri yogi çağlayan kelvin dadaizm gnostisizm perestroika playboy
aeroelastisite anesteziyoloji odyoloji batolit biyokapasite komet pinter selvi dion ayartma imatinib immunassay ımmunassay multikomponent nefroloji logoterapi lutesyum postyapısalcılık presenteeism telekom nekropolis metaverse kkal halotan bilimdalı
çıngı aba od koala tütüncü vav deh gak anka gat nüd mö ıı ast som alp izotropi'''.split())
KUCUK_CIFT={('chorea','kore'),('pluton','plüton'),('food','aş'),('meal','aş'),('rod','asa'),('ohm','om')}; BUYUK_CIFT={('kazakh','kazak')}
# genel terim büyük harfle yazılmaz: `self-esteem scale` → `benlik saygısı ölçeği`, `dam lake` → `baraj gölü`
KUCUK_BAS=re.compile(r"(?:^| )(?:ölçeği|envanteri|laboratuvarı|tezi|yöneticisi|danışman|danışmanı|adedi|kodu|polikliniği|bilim dalı|amenajmanı|dispanseri|festivali|derneği|yüksekokulu|cezaevi|lalesi|kavramı|kooperatifi|taksonomisi|göçerimi|üssü|amenajmanı)$")
KUCUK_OBEK=set('''uyum ölçeği|merkez kütüphanesi|araştırma kütüphanesi|devlet kütüphanesi|arkeoloji müzesi|etnografya müzesi|sağlık müzesi|deneyim müzesi|baraj gölü|merkez birliği|botanik parkı|tabiat parkı|heykel parkı|araştırma fonu|kredi garanti fonu|para fonu|kalkınma ajansı|bölgesel kalkınma ajansı|enerji ajansı|uzay ajansı|koruma ajansı|kalkınma bankası|ceza mahkemesi|ticaret mahkemesi|asliye ticaret mahkemesi|büyükşehir belediyesi|il müdürlüğü|bölge müdürlüğü|il sağlık müdürlüğü|orman bölge müdürlüğü|millî eğitim müdürlüğü|sağlık müdürlüğü|tıp fakültesi|araştırma enstitüsü|fen bilimleri enstitüsü|sosyal bilimler enstitüsü|sağlık bilimleri enstitüsü|güzel sanatlar lisesi|elektrik ark ocağı|organize sanayi bölgesi|teknoloji geliştirme bölgesi|tolerans bölgesi|uygulama çiftliği|orman çiftliği|orman fidanlığı|rehberlik bürosu|dayanışma vakfı|yardımlaşma ve dayanışma vakfı|sosyal yardımlaşma ve dayanışma vakfı|geliştirme vakfı|menkul kıymetler borsası|ticaret borsası|devlet arşivi|devlet konservatuvarı|devlet tiyatrosu|dünya şampiyonası|özel finans kurumu|elektrik kurumu|güvenlik kurumu|denetleme kurumu|araştırma kurumu|düzenleme kurumu|esirgeme kurumu|dil kurumu|işçi partisi|komünist partisi|sosyalist partisi|millet partisi|dinsel fundamentalizm|hukuki terim|linyit havzası|sağlık ocağı bölgesi|araştırma ormanı|futbol ligi|spor federasyonu|futbol federasyonu|barış antlaşması|ateşkes antlaşması|ticaret antlaşması|vergi kanunu|maden kanunu|kıyı kanunu|öğretim kanunu|usul kanunu|kontrol kanunu|koruma kanunu|korunma kanunu|kontrol yönetmeliği|adliye teşkilatı|emniyet teşkilatı|jandarma teşkilatı|deniz muharebesi|film festivali|liman agorası|yapı kooperatifi|kültür derneği|dağ lalesi|kent konseyi|merkez laboratuvarı|ana bilim dalı|ana bilim dalı danışman|polis akademisi|polis koleji|kadri bilinmemiş|âli cenaplık|federal meclis|yetiştiricileri birliği|zeytin dalı'''.split('|'))
AD_VAR=re.compile(r'\b(?:bem|morse|beck|rathus|rosenberg|coopersmith|hamilton|toronto|ashworth|türkiye|türk)\b')
DUZYAZ={low(x):x for x in 'Golden çeşidi|Mısır filmi|TikTok|Pîrî Mehmed Paşa|Pirizâde İbrâhim|Mevlânâ|Kur’ân|Kur\'ân|UCLA yalnızlık ölçeği|Orta Avrupalı|Doğu Avrupalı|Güney Avrupalı|Donanma Cemiyeti|geç Orta Çağ|Kur’an-ı Kerim|İkinci Meşrutiyet dönemi|Âmil Çelebi|Sierra Leoneli|Sri Lankalı|Fransız Rivierası|Latin karesi|yansız Kalman filtresi|Hall mobilitesi|Orta Çağ tarihi|geleneksel Türk sanat müziği|Beyaz Rus|Hz. Muhammed|II. Aliya|I. Aliya|Kuzey Kamerun|L-tiroksin uygulaması|Kuvayımilliye hareketi'.split('|')}
def adsiz(tr):
    """Öbekte özel ad ya da kısaltma yok: `beck depresyon envanteri`, `epworth uykululuk ölçeği`, `matlab kodu` yazımını korur."""
    if AD_VAR.search(tr): return False
    b=re.split(r'[ -]',bicim(tr)); return not any(x[:1].isupper() and (len(x)>1 and x.isupper() or not S.cozumle(low(x),1)) for x in b)
def kucuk_mu(en,tr):
    if (en,tr) in BUYUK_CIFT: return False
    return tr in KUCUK or (en,tr) in KUCUK_CIFT or tr in KUCUK_OBEK or ' ' in tr and bool(KUCUK_BAS.search(tr)) and adsiz(tr)
def bicim(tr,en=''):
    k=anah(tr)
    if tr in DUZYAZ: return DUZYAZ[tr]
    if tr=='ağrı' and en=='agri': return 'Ağrı'
    if k not in P: return tr
    v=C.get(k)
    if v:
        n=sum(v.values()); b=max(v,key=lambda x:(v[x],x))
        if n>=3 or v[b]>=2:
            if low(b)==b or b.isupper() and len(b)>6 and ' ' in b: return tr
            # boşluk ve tire tablodaki gibi kalır; metinden yalnız harflerin büyüklüğü alınır. Sıradan sözcük ancak hep büyükse büyür: `Avrupa Birliği`, `Monte Carlo simülasyonu`
            H=[re.split(r'[ -]',x) for x in v]; ay=re.findall(r'[ -]',tr); out=[]
            for i,x in enumerate(k):
                d=collections.Counter()
                for h,s in zip(H,v): d[h[i]]+=v[s]
                e=max(d,key=lambda z:(d[z],z)); siradan=bool(S.cozumle(x,1)) and PAY.get(x,(x,0,0))[1]<.9
                out.append(x if siradan and 1-d.get(x,0)/n<.85 else e)
            return ''.join(x+(ay[i] if i<len(ay) else '') for i,x in enumerate(out))
    out=[]
    for x in k:
        b,s,n=PAY.get(x,(x,0,0)); bilinir=bool(S.cozumle(x,1))
        out.append(b if s>=.97 and n>=5 or s>=.85 and not bilinir else x)
    ay=re.findall(r'[ -]',tr); return ''.join(x+(ay[i] if i<len(ay) else '') for i,x in enumerate(out))
def kapali(s): return s.replace('İ','i').replace('I','i').replace('ı','i').lower()
YENI={}; birlesen=0; sira=[]
iyelenen=0
for r in R:
    q=anah(r[i_tr])
    if q in IYE and sum(C[IYE[q]].values())>=2: r[i_tr]=r[i_tr][:len(r[i_tr])-len(q[-1])]+IYE[q][-1]; iyelenen+=1
    if r[i_tr][:1]=='ı' and 'i'+r[i_tr][1:] in KUCUK: r[i_tr]='i'+r[i_tr][1:]      # `ımatinib`: cümle başındaki büyük I'dan
    y=r[i_tr] if kucuk_mu(r[0],r[i_tr]) else bicim(r[i_tr],r[0]); k=(T.en_kok(r[0]),kapali(y)) if re.search(r'[A-ZÇĞİÖŞÜ]',y) else (r[0],r[i_tr])
    if k in YENI:
        o=YENI[k]; birlesen+=1; m,t=BAS.index('makale'),BAS.index('tez')
        o[m]=str((int(o[m] or 0)+int(r[m] or 0)) or ''); o[t]=str((int(o[t] or 0)+int(r[t] or 0)) or '')
        continue
    q=[*r,'' if y==r[i_tr] else y]; YENI[k]=q; sira.append(q)
buf=io.StringIO(); w=csv.writer(buf,delimiter='\t',lineterminator='\n',quoting=csv.QUOTE_NONE,quotechar=None,escapechar=None); w.writerow([*BAS,'yazilis']); w.writerows(sira)
with open(VERI,'wb') as f:
    with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0,compresslevel=9) as g: g.write(buf.getvalue().encode('utf-8'))
print('iyelik eki konan',iyelenen,'satır',len(R),'→',len(sira),'birleşen',birlesen,'yazılışı ayrı',sum(q[-1]!='' for q in sira),os.path.getsize(VERI)//1024,'KB')
