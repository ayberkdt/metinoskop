"""Hizada görülen ama eşiklerde kalan çok sözcüklü terimler: her parçası ayrıca tanıklıysa geri alınır. Çıktı: terim_genis.pkl

terim_kur.py bir karşılığın payına bakar. Karşılığı dağınık terim (`sliding mode control`: kayan kipli, kayma kipli, kayan rejimli …) orada düşer. Burada kanıt
bileşimdir: Türkçe öbeğin her sözcüğü İngilizce öbekteki bir sözcüğün bilinen karşılığı ya da onun türevidir, İngilizcede de karşılıksız sözcük kalmaz."""
import yol
import sys,os,re,json,collections,pickle,unicodedata
import sozluk as S,turetim as T,kullanim as K,yazim_uygula as YZ
from wordfreq import zipf_frequency as zf
def low(s): return unicodedata.normalize('NFC',s).replace('I','ı').replace('İ','i').lower().replace('i̇','i')
DUZ=str.maketrans('âîû','aiu')
def anah(t): return re.sub(r'[^a-zçğıöşü0-9 ]+','',low(t).translate(DUZ).replace('-',' ')).strip()
def yuzey(t):
    w=t.split(); s=w[-1]
    if s.endswith('+'): s=s[:-1]; s=S.ekle(s,'(s)I') if re.search(r'[aeıioöuüâîû]',s) else s
    return ' '.join(w[:-1]+[s])
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'terim_tablo.py'),encoding='utf-8').read(); ns={}
for ad in('YARD','YOKBAS','YOKSON','KOSUL','SAYI','GEO','KUR','DUZEN'): exec(re.search(rf'^{ad}=.*$',src,re.M)[0],ns)
YARD,YOKBAS,YOKSON,KOSUL,SAYI,GEO,KUR,DUZEN=(ns[a] for a in('YARD','YOKBAS','YOKSON','KOSUL','SAYI','GEO','KUR','DUZEN'))
def duz(e): return ' '.join(DUZEN.get(w,w) for w in re.sub(r'(?<=[a-z0-9])-(?=[a-z0-9])',' ',e).split())
SON0,CIZ=pickle.load(open('terim_son.pkl','rb')); EN=collections.defaultdict(list)
if os.path.exists('terim_anlam.pkl'): SON0=[*SON0,*pickle.load(open('terim_anlam.pkl','rb'))]
for e,_t,r,_s in SON0: EN[e].append({'tr':YZ.obek(r['yaz']),'tez':r['tez'],'makale':r['makale'],'kaynak':''})
TR=collections.defaultdict(set)
for (e,t),p in pickle.load(open('ibm.pkl','rb')).items():
    if p>=0.03: TR[duz(e)].add(low(t))
for e,L in EN.items():
    if ' ' not in e:
        for r in L:
            if ' ' not in r['tr']: TR[e].add(r['tr'])
ISLEV=set('ve ile için olan bağlı dayalı tabanlı temelli destekli'.split()); ENDUR=set('of in the for on by to with and based a an from'.split())
def ayni(b,v):
    if b==v: return True
    b=re.sub(r'm[ae]k$','',b)
    if len(b)<3: return v==b
    k=b[:-1] if len(b)>3 else b
    return v.startswith(k) and len(v)-len(b)<=5
def bilesik(e,t):
    """Türkçe öbeğin her sözcüğü İngilizcenin bir sözcüğüne, İngilizcenin her sözcüğü Türkçenin bir sözcüğüne bağlanıyor mu?"""
    ew=[w for w in e.split() if w not in ENDUR]; tw=[w for w in anah(t).split() if w not in ISLEV]
    if not tw or len(tw)<len(ew)-0 and len(ew)>1 and len(tw)<2: return False
    bag={(w,v) for w in ew for v in tw if any(ayni(anah(b),v) for b in TR.get(w,())) or w==v}
    return all(any((w,v) in bag for v in tw) for w in ew) and all(any((w,v) in bag for w in ew) for v in tw)
BUY=json.load(open('ozel_ad.json')); YASAK=set('and the in for on by to with from a an or as at than'.split()); UC=set('based titled highest lowest best mean regarding causing determining containing including having affecting concerning belonging showing cm mm kg'.split()); bil=lambda w: T.bilinen(w) or T.sayi(w)>=5
def eylemdir(w):
    """İngilizce sözcüğün en olası karşılığı eylemse (`determine`) öbek ad öbeği değildir."""
    L=EN.get(w,()); return bool(L) and not w.endswith(('ing','ed')) and re.search(r'm[ae]k$',max(L,key=T.kanit)['tr']) is not None
ORTAC=set('based aided assisted supported oriented focused centered centred driven controlled weighted free resistant sensitive dependent like induced type scale reinforced coated doped powered guided'.split())     # `web based` → `web tabanlı`: karşılığı sıfattır
def genel(e):
    w=e.split()
    return (any(x in YARD or x in SAYI or x in YASAK for x in w) or w[0] in YOKBAS or w[-1] in YOKSON or any(x in GEO or x in KUR for x in w) or w[0] in KOSUL 
            or eylemdir(w[0]) or w[-1] in UC-ORTAC or w[0] in UC or w[-1]=='of' or w[0]=='of')
def ozel_uyar(e,t):
    """Özel ad ve tek harf iki dilde aynı duruyorsa hizalama güvenilirdir: `kruskal wallis test` → `kruskal wallis testi`. Karşılıksız kalmışsa öbek alınmaz."""
    tw=set(anah(t).split()); return all(x in tw for x in e.split() if (BUY.get(x,0)>=0.6 or len(x)<2) and x!='a')
def dogru_bicim(e,t):
    """Türkçe öbek kendi başına durabiliyor mu? Tamlayan yalın, baş sözcük ad ya da onun iyelik eklisi olmalı: `buharı geçirgenliği`, `kavramsal düzeyde`, `ventriküler septal` parçadır."""
    w=t.split(); s=w[-1]; tab=[m for m,_ek in S.cozumle(s,4) if T.iyelikli(m)==s or m==s] if not bil(s) else [s]
    if not tab or anah(t)==e or any(re.search(r"[^a-zçğıöşüâîû'-]",x) for x in w): return False
    if T.niteleme_turu(tab[0]) in 'Ss' and not (e.split()[-1] in ORTAC and re.search(r'l[ıiuü]$|s[ıiuü]z$|benzeri$|duyarlı$',s)): return False
    for x in w[:-1]:
        if x in ISLEV or all(y in e.split() for y in x.split('-')): continue      # özel ad iki dilde aynı
        if bil(x) and not any(T.iyelikli(m)==x and bil(m) for m,_ek in S.cozumle(x,4) if m!=x): continue
        return len(w)>2 and x!=w[0] and bool(S.cozumle(x,1))      # üç sözcüklüde iç iyelik olağandır: `iş gücü verimliliği`
    return True
VAR={(e,anah(r['tr'])) for e,L in EN.items() for r in L}
CE={}; HAM=[]
for l in open('hiza/obek.tsv',encoding='utf-8'):
    e,tr,n,c,x=l.rstrip('\n').split('\t'); CE[e]=int(c)
    if ' ' in e.strip() or '-' in e: HAM.append((e,tr,int(n),int(c)))
uz=collections.Counter()
for e,c in CE.items():
    w=e.split()
    if len(w)>=3:
        for k in(' '.join(w[1:]),' '.join(w[:-1])):
            if k in CE: uz[k]=max(uz[k],c)
PARCA={duz(e) for e in CE if ' ' in e and uz[e]/CE[e]>=0.6}      # neredeyse hep daha uzun bir terimin içinde geçiyor
SIFAT=re.compile(r'(?:al|ic|ous|ive|ary|ed|able|ible|less)$')
def tamla_(e,t,ekli):
    """Zincirin ortasından alınan öbekte baş sözcüğün iyelik eki düşmüştür (`uçuş kontrol sistemi` → `uçuş kontrol`). Tek başına duran terimde ek yerine konur."""
    w=t.split(); s=w[-1]
    if len(w)<2 or YZ.iyelikli_mi(s) or T.iyelikli(s)==s or not bil(s) or re.search(r'm[ae]$',s) or T.tamlanan_mi(s): return t
    if e.split()[-1] in ORTAC or T.SIFATSI.search(s) and 'sıfat' in T.taban_coz(s)[2]: return t      # `lif takviyeli`: sıfat iyelik eki almaz
    if T.niteleme_turu(w[-2]) in 'Aa' and T.iyelik_payi(w[-2],e.split()[-2],s)>=(0.5 if ekli else 0.7): return ' '.join(w[:-1]+[T.iyelikli(s)])
    return t
R=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,collections.Counter(),[]])); YAZ=collections.defaultdict(collections.Counter)
for ham,t,n,c in HAM:
    if n<3 or ' ' not in t.strip(): continue
    e=duz(ham)
    if ' ' not in e or genel(e): continue
    if e in PARCA and e.split()[-1] not in ORTAC and (n<10 or SIFAT.search(e)): continue
    y=YZ.obek(yuzey(t)); g=anah(y).split(); a=' '.join(g[:-1])+' '+(anah(YZ.obek(t.rstrip('+'))).split()[-1])
    r=R[e][a]; r[0]+=n; r[1]=max(r[1],c); r[2][y]+=n; r[3].append((ham,t)); YAZ[e][ham]+=n
SON={}
for e,L in R.items():
    en_cok=max([r[0] for r in L.values()]+[x['tez']*0.8 for x in EN.get(e,())]); o=[]
    for a,(n,c,y,kod) in L.items():
        t=y.most_common(1)[0][0]
        if n<0.25*en_cok or re.search(r'm[ae]k$',t) or not bilesik(e,t) or not ozel_uyar(e,t) or not dogru_bicim(e,t): continue
        t=' '.join(S.guncel_yazim(w) for w in tamla_(e,t,len(y)>1).split())
        if any((e,anah(z)) in VAR for z in(*y,t)) or any(anah(t)==anah(z[1]) for z in o): continue
        o.append((n,t,c,kod))
    if o: SON[e]=sorted(o,key=lambda x:(-x[0],x[1]))[:6]
yeni=[e for e in SON if e not in EN]; print(len(SON),'terim',sum(map(len,SON.values())),'çift; tabloda hiç olmayan terim',len(yeni),Counter_:=collections.Counter(len(e.split()) for e in yeni))
satir=[(e,anah(t),dict(en=collections.Counter(YAZ[e]),yaz=t,makale=0,tez=n,topl=c,kay=set(),kodlar=kod),n) for e,L in SON.items() for n,t,c,kod in L]
pickle.dump((satir,{e:y.most_common(1)[0][0] for e,y in YAZ.items() if '-' in y.most_common(1)[0][0]}),open('terim_genis.pkl','wb'))
import os,subprocess
os.makedirs('hiza_g',exist_ok=True)
for f in('durak_en.txt','alan_no.txt','girdi.txt','hiza.txt','etiket.txt'):
    if not os.path.lexists('hiza_g/'+f): os.symlink(os.path.abspath('hiza/'+f),'hiza_g/'+f)
with open('hiza_g/sec.tsv','w',encoding='utf-8') as o:
    for k in sorted({k for s in satir for k in s[2]['kodlar']}): o.write('\t'.join(k)+'\n')
if '--alan' in sys.argv: subprocess.run(['hiza/alan_say','hiza_g'],check=True)
if __name__=='__main__':
    import random; random.seed(int(next((a for a in sys.argv[1:] if a.isdigit()),'11')))
    print('YENİ TERİM: '+' | '.join(f"{e} = "+', '.join(f'{x[1]} {x[0]}' for x in SON[e])+f' /{SON[e][0][2]}' for e in random.sample(sorted(yeni),min(150,len(yeni)))))
    for w in ("sliding mode control","reference frame","inertial navigation","fault detection","flight control","turbine blade","drag force","lift coefficient","attitude control","sensor fusion","supersonic flow","trajectory optimization","aeroelastic analysis","statistical package"): print(w,[x[:3] for x in SON.get(w,())])
