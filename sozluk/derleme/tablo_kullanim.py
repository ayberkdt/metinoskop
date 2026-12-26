"""kullanim, esdizim, istem, taniksiz tabloları."""
import yol
from ortak import *
import numpy as np
def mst(b): return b[:-1]+('mak' if next((c for c in reversed(b[:-1]) if c in S.UNLULER),'e') in 'aıouâû' else 'mek') if b.endswith('-') else b
SOZ=re.compile(r'[a-zçğıöşüâîû]{1,30}(?: [a-zçğıöşüâîû]{2,20})*$')
F=birles('F'); ag=pickle.load(open('ag_sozluk.pkl','rb')); yeni=pickle.load(open('ag_yeni.pkl','rb')); AG={k[0] for k in ag}|{k[0] for k in yeni}
# ---- kullanım
top=collections.defaultdict(lambda:[0]*len(G)); tur=collections.defaultdict(collections.Counter)
# iyelik ya da belirtme ekli biçim ayrı madde değildir: `süreci` 29, `süreç` 47.469
CEKIMLI=dict(x.split('=') for x in 'modeli=model basıncı=basınç bağı=bağ barı=bar cümlesi=cümle pili=pil süreci=süreç dışarısı=dışarı günü=gün sakalı=sakal ısılı=ısıl mili=mil sağı=sağ üsteli=üstel aklı=akıl direnci=direnç yurdu=yurt özeli=özel özeni=özen kazağı=kazak izomeri=izomer polimeri=polimer anamnezi=anamnez blokzinciri=blokzincir sarmalı=sarmal stereotipi=stereotip sacayağı=sacayak nesneli=nesnel keli=kel burcu=burç kırkı=kırk gibisi= tabı= ini= ayırtı='.split())
for (m,t),v in F.items():
    if t not in TURAD or not SOZ.match(m): continue
    if m in CEKIMLI:
        if not (m:=CEKIMLI[m]): continue
        t=next((k[1] for k in F if k[0]==m and k[1] in TURAD),t)
    tur[m][TURAD[t]]+=sum(v)
    for i,n in enumerate(v): top[m][i]+=n
KUL={}
for m,v in top.items():
    n=sum(v); gn=sum(v[gi[g]] for g in GENEL+['akademik']); kac=sum(1 for g in GENEL+['akademik'] if v[gi[g]]>=2)
    bil=m in M_SOZ or m in AG
    if n<5 or not bil and not (gn>=12 and kac>=2 or v[gi['tez']]>=60 and gn>=3): continue
    if len(m)<2 and m!='o': continue
    KUL[m]=(tur[m].most_common(1)[0][0],n,v)
# Türkçe harfleri düşmüş yazım (`basari`, `isletme`) ayrı sözcük değildir: çok daha sık olan doğrusunun yanında tabloya girmez
ZIPF={S.tr_lower(r['madde']):float(r['zipf'] or 0) for r in S.tablo('turkce.tsv.gz')}; katla=lambda w: w.translate(str.maketrans('çğıöşü','cgiosu')); KARDES=collections.defaultdict(list)
for m,(t,n,v) in KUL.items(): KARDES[katla(m)].append((n,m))
HARFSIZ={m for l in KARDES.values() for n,m in l for N,b in [max(l)] if b!=m and all(c in 'çğıöşü' or a==c or (a,c)==('ı','i') for a,c in zip(m,b)) and (m not in M_SOZ and N>=8*n or N>=25*n and ZIPF.get(m,0)<3.3)}-set('yök şi kok omur yasamak'.split())|{'is','isletmek','ask','sik','sah'}  # son beşinin sözlükte başka anlamı var, derlemdeki sayısı `iş`, `işletme`, `aşk`, `şık`, `şah` yazımından gelir
for m in HARFSIZ: del KUL[m]
print('kullanım maddesi',len(KUL),'harfi düşmüş',len(HARFSIZ),sorted(HARFSIZ)[:60])
P=pickle.load(open('palet.pkl','rb')); D3={o['w']:o for o in pickle.load(open('donem3.pkl','rb'))}
KOD={v:k for k,v in TURAD.items()}
def f1(x): return f'{x:.1f}'.rstrip('0').rstrip('.') if x>=0.05 else ''
SUT=['tez','akademik','haber','blog','yorum','mizah','ansiklopedi']; rows=[]
for m in sorted(KUL,key=tr_sira):
    t,n,v=KUL[m]; k=f'{m}/{KOD[t]}'
    yz='/'.join(f"{P[g][k][2]:.2f}" if k in P[g] else '' for g in('akademik','haber','blog')); yz='' if yz=='//' else yz
    o=D3.get(k); dn=''
    if o and (o['lo']>=1.15 or o['hi']<=0.87): dn=f"{o['rr']:.2f} {o['lo']:.2f} {o['hi']:.2f}"
    rows.append([m,t,n]+[f1(1e6*v[gi[g]]/TOP[g]) for g in SUT]+[yz,dn])
yaz('kullanim.tsv.gz',['sozcuk','tur','sayi']+SUT+['yapay','donem'],rows)
# ---- eşdizim
sys.path.insert(0,str(VERI.parent.parent/'scripts')); import turetim as TU
IS=birles('IS'); E=collections.defaultdict(collections.Counter)
for (m,h),v in IS.items(): E[m][h]+=sum(v)
belirtme=lambda m: E[m]['a']/max(1,sum(E[m][h] for h in 'nsadlbi'))
NG=len(G); BEL,ADL,EDI,IYE,SAH,BIL,BIR=range(NG,NG+7)
NV=birles('NV')
ig=[gi[g] for g in GENEL]; ia=[gi[g] for g in AKAD]
def iki(v): return sum(v[i] for i in ig),sum(v[i] for i in ia)
KISALTMA=set('ab abd bm nato tbmm trt cnn bbc ntv akp chp mhp hdp ypg pkk imf abs tv dna rna pc cd dvd sms gps usb kdv tl'.split())
HARF=set('be ce de fe ge ke le me ne pe re se te ve ye ze def'.split())
gecer=lambda w: ' ' in w or w in KUL and len(w)>1 and w not in KISALTMA and w not in HARF and any(c in S.UNLULER for c in w)
def tablo(kayit):
    """kayit: (a,b,iliski)->v; ilişki grubunda kenar toplamı. En az üç ayrı belge ister: tek metnin sözü birliktelik sayılmaz."""
    A=collections.defaultdict(lambda:[0,0]); B=collections.defaultdict(lambda:[0,0]); K={}
    for (a,b,il),v in kayit.items():
        if not gecer(a) or b not in KUL and b not in M_SOZ or not gecer(b) and b in KUL: continue
        x,y=iki(v); K[a,b,il]=(x,y,v)
        for d,q in ((A,a),(B,b)): d[q][0]+=x; d[q][1]+=y
    out=[]
    for (a,b,il),(x,y,v) in K.items():
        if x+y<4 or v[BEL]<3 or (a,b) in KOTU: continue
        gx=14+math.log2(2*x/(A[a][0]+B[b][0])) if x>=3 else -9; gy=14+math.log2(2*y/(A[a][1]+B[b][1])) if y>=3 else -9
        out.append((a,b,il,x+y,gx,gy,v))
    return out,A,B
# bağlaç ve zarf gibi çalışan adlar (bu nedenle, bu sayede, bu şekilde): eylemin tümleci değildir
KOTU={('yağmur','yağ')}
ZARF={('neden','i'),('sebep','i'),('amaç','i'),('suret','i'),('vasıta','i'),('itibar','i'),('neden','b'),('sebep','b'),('yüz','b'),('taraf','b'),('taraf','l'),('saye','l'),('şekil','l'),('biçim','l'),('durum','l'),('hâl','l'),('takdir','l'),('anlam','l'),('bağlam','l'),('kapsam','l'),('açı','b'),('bakım','b'),('yan','b'),('yan','l'),('yan','i'),('zaman','l'),('zaman','n'),('hâl','n'),('sonuç','l'),('gün','n'),('yıl','l'),('ay','l'),('sıra','l'),('esna','l'),('süre','l'),('yön','l'),('yön','i'),('boyunca','n'),('neden','l'),('adet','n'),('tane','n'),('kez','n'),('defa','n'),('kere','n')}
ZARF|={('hak','l'),('beraber','l')}|{(a,'n') for a in 'ay hafta saat dakika saniye sene yıl akşam sabah gece öğle süre dönem kişi'.split()}|{(a,'l') for a in 'normal genel gerçek son baş'.split()}
ZARF|={(a,'s') for a,h in ZARF if h=='n'}
DV_AD={k[0]:mst(v[0]) for D in (ag,yeni) for k,v in D.items() if v[1] in('mA','(y)Iş')}
EDILGEN={}
def edilgen(v):
    """Sözlükte ya da derlemde bulunan edilgen madde: yargılamak → yargılanmak."""
    if v not in EDILGEN:
        try: y=TU.edilgen(v[:-3]); y+='mak' if TU.son_unlu(y) in S.KALIN else 'mek'
        except Exception: y=''
        EDILGEN[v]=y if y in KUL or y in M_SOZ else ''
    return EDILGEN[v]
# Geçişli eylemin önünde çoğul ya da iyelikli geçtiğinde nesnesi değil öznesi olan adlar (`sonuçlar gösteriyor`): öbek sayılmaz, tabloya girmez
OZNE=set('sonuç bulgu araştırma çalışma arkadaş kız kedi köpek oğul hasta yönetici aday anne baba çocuk bakanlık adam veli üye aile bebek müdür kardeş öğretmen öğrenci erkek kadın çoğunluk müfettiş ekip görevli doktor başkan sevgili kişi kullanıcı misafir hükümet bayan şirket yetkili yatırımcı vatandaş futbolcu devlet halk insan komşu firma saldırgan yeğen hayvan ajans yazar araştırmacı uzman katılımcı gazete polis mahkeme'.split())
def topla(X):
    """Ad–eylem birlikteliği, geçtiği biçimle: iyelikli tümleç (`hoşuna gitmek`), edilgen eylem (`mahkemede yargılanmak`), geçişli eylemin öznesi (`araştırma gösteriyor`)."""
    o={}; ek=lambda k,x: o.__setitem__(k,[p+q for p,q in zip(o[k],x)] if k in o else list(x))
    adsi=collections.defaultdict(lambda:[0,0])  # yalnız adlaşmış biçimiyle geçen eylem (tepkime, anahtarlama): öbeği eylem değil, addır
    for (a,h,v),x in X.items(): q=adsi[v]; q[0]+=x[ADL]; q[1]+=sum(x[:NG])
    iyb=collections.defaultdict(lambda:[0,0])   # adın tamlama dışında iyelikli geçme payı: sayı, peş, hoş yüksek; köprü, masa düşük
    for (a,h,v),x in X.items():
        if h in 'nsadlbip': p=iyb[a]; p[0]+=x[IYE]+x[SAH]; p[1]+=sum(x[:NG])-x[BIL]
    def iyelikli(a,t):
        """Ad bu eylemle iyelik ekiyle mi geçiyor? Tamlamanın başı olduğu yerler kanıt sayılmaz."""
        n=sum(t[:NG])-t[BIL]; g=iyb[a]; return (t[IYE]+t[SAH]+2*g[0]/max(1,g[1]))/(n+2)>=.6
    bir=lambda t: '1' if t[BIR]>=.7*sum(t[:NG]) else ''
    n=collections.defaultdict(dict)
    for (a,h,v),x in X.items():
        if h in 'nsadlbip' and (a,h) not in ZARF and v!='değil': n[a,v][h]=x
    for (a,v),D in n.items():
        if adsi[v][0]>=.85*adsi[v][1]: continue
        if 'n' in D or 's' in D:
            bos=[0]*(NG+7); x,y=D.get('n',bos),D.get('s',bos); t=[p+q for p,q in zip(x,y)]; top_=sum(t[:NG]); oz=sum(y[:NG])/top_
            if t[ADL]>=.85*top_ and top_-t[ADL]<8: ad_v[a,v]=t   # `deniz ulaştırması` eylem öbeği değil, tamlamadır
            elif oz>=.6 and a in OZNE and belirtme(v)>=.25: pass
            else: ek((a,v,'n3' if iyelikli(a,t) and belirtme(v)<.25 else bir(t)+'n'),t)
        if 'p' in D:   # analizi yapıldı → analizi yapmak; devre dışı bırakıldı → … dışı bırakmak
            t=D['p']; top_=sum(t[:NG]); a_=sum(D['a'][:NG]) if 'a' in D else 0
            if a=='dış': ek((a,v,'n3'),t)
            elif iyelikli(a,t) and sum(t[i] for i in ig)>=.5*top_ and edilgen(v) and a_<.15*top_: ek((a,edilgen(v),'n3'),t)
            else: D['a']=[p+q for p,q in zip(D['a'],t)] if 'a' in D else t
        for h in 'adlbi':
            if h not in D: continue
            t=D[h]; top_=sum(t[:NG]); iy=iyelikli(a,t); e=t[EDI]/top_; w,g=v,h+'3' if iy else bir(t)+h
            if h=='a' and belirtme(v)<.08: ek((a,v,'n3'),t); continue   # canı sıkılıyor: geçişsiz eylemde belirtme değil, iyelikli öznedir
            if e>=.65 and edilgen(v):
                if h!='a': w=edilgen(v)
            ek((a,w,g),t)
    return o
ad_v={}
T=tablo(topla(NV))[0]
AN=birles('AN'); NN=birles('NN'); SONTAKI=set('saye gerek vasıta suret itibar esna sıra taraf uğur münasebet vesile doğrultu bakım'.split()); BELIRLEYEN=set('çeşit tür cins var yok herhangi tüm bütün bazı diğer aynı başka öteki türlü çeşitli hangi her birçok çoğu birkaç belirli belli sözkonusu bir ilk tek asıl adet birtakım kimi hiçbir böyle söz'.split()); az=lambda v: sum(v[:NG])
HAFIF=set('kılınma kılma bırakma bırakılma tutma tutulma sayılma bulma olma olmama bulunma kalma etme yapma edilme yapılma gelme görünme olmaması'.split())
# Bütün cümleyi ya da zamanı niteleyen belirteç, önündeki sıfatın derecesini bildirmez
TUMCEDEN=set('''ise ayrıca özellikle sadece yine sonra önce öncelikle bence hemen artık bile zaten henüz dolayısıyla böylece hâlâ böyle ayrı bakımından bugün şimdi tekrar hariç aslında hep hâlen yalnızca nasıl işte neden belki çoğunlukla
iken öyle sonunda üstelik bazen başta yalnız sanki yarın beraberinde boşuna dün âdeta ardından nitekim sabah tabii elbette gece asla böylelikle dâhil sırasıyla şimdilik tıpkı tersine acaba falan keşke zamanında gündüz mutlaka şimdiden yok
gene hızla muhtemelen dayalı var anında derhâl maalesef ta tez ezbere boyuna açıkçası birden er hele kısacası niye mesela satın aksine beraber birlikte hoş nihayet rahat tek herhâlde keza peki evet aniden aylık ilk niçin resmen sırf sularında
yıllarca genelde genellikle düpedüz yeni günübirlik oral katı sessiz mükemmel boş usul silik uzun sık açık sert hızlı'''.split())
KONUSMA=set('evet hayır dayalı hariç iken demek acaba açıkçası indirim herhâlde peki aç'.split())
HAFIF_AD=set('etme edilme olma olmama etmeme edilmeme kılma olunma'.split()); SURE=set('an vakit zaman kez defa kere sonra önce şey gün ay yıl'.split())
PARCA=set('in ın un ün nin nın nun nün'.split()); YER=set('yan orta ara üst alt iç dış ön arka karşı yer el göz'.split())
# Hem ad hem sıfat olan sözcük, baş ad iyelik ekiyle geçiyorsa tamlama kurar: elektronik endüstrisi
# Neredeyse hep sıfat olan sözcük tamlama kurmaz: `büyük çoğunluğu` sıfat tamlamasıdır, `derin devleti` ek yanılması
KKO=S.kok_ozellikleri(); sp=collections.defaultdict(lambda:[0,0])
for (a,b),x in AN.items(): sp[a][0]+=az(x)
for (a,b),x in NN.items(): sp[a][1]+=az(x)
sifatca=lambda a: 'sıfat' in KKO.get(a,((),))[0] and sp[a][0]>=4*sp[a][1]
for (a,b),x in list(AN.items()):
    if 'ad' in KKO.get(a,((),))[0] and not sifatca(a) and az(x)>=5 and x[IYE]>=.75*az(x) and (a,b) not in NN: NN[a,b]=AN.pop((a,b))
for a,b in [k for k in NN if sifatca(k[0])]: del NN[a,b]
for ad_,il_,X in (('AN','sıfat',AN),('NN','tamlama',NN),('DV','belirteç',None),('DA','derece',None)):
    if X is None: X=birles(ad_)
    if ad_=='AN': X={(a,b):x for (a,b),x in X.items() if b not in HAFIF and a not in BELIRLEYEN and not ((a,b) in NN and az(NN[a,b])>2*az(x))}
    if ad_=='NN': X={(a,b):x for (a,b),x in X.items() if not (re.search(r'(?:[ıiuü]l|[ıiuü]?n)m[ae]$|m[ae]m[ae]$',b) and b not in M_SOZ) and b not in SONTAKI and not ((a,b) in AN and az(AN[a,b])>=az(x)) and (b not in DV_AD or (a,DV_AD[b]) in ad_v or (a,'n',DV_AD[b]) not in NV and (a,'s',DV_AD[b]) not in NV)}   # `karar verilmesi` tamlama değil, eylem öbeğidir
    if ad_=='DA': X={k:x for k,x in X.items() if k[0] not in TUMCEDEN}
    if ad_=='NN': X={(a,b):x for (a,b),x in X.items() if a not in HAFIF_AD and not (a in SURE and b in ('el','yan','göz')) and not (a in PARCA and b in YER)}
    if ad_=='DV': X={k:x for k,x in X.items() if k[0] not in KONUSMA}
    if ad_=='DV': X={('tabi' if a in('tabiî','tabii') and b in('tutmak','tutulmak','olmak','kılmak') else a,b):x for (a,b),x in X.items()}
    T+=tablo({(a,b,il_):x for (a,b),x in X.items()})[0]
print('ham birliktelik',len(T))
grp=lambda il:'eylem' if len(il)<3 else il
sec=set()
for yon in (0,1):
    d=collections.defaultdict(list)
    for r in T: d[r[yon],grp(r[2])].append(r)
    for k,x in d.items():
        for j,esik in ((4,3.6),(5,3.9)):
            x.sort(key=lambda r:-r[j])
            for r in x[:26 if yon==0 else 22]:
                if r[j]>=esik: sec.add(r[:3])
        x.sort(key=lambda r:-r[3])
        for r in x[:8]:
            if r[3]>=12 and max(r[4],r[5])>=1.5: sec.add(r[:3])
rows=[]
for a,b,il,n,gx,gy,v in T:
    if (a,b,il) in sec and (n>=8 or max(gx,gy)>=6) and (b!='olmak' or len(il)>2 or max(gx,gy)>=5.5):   # az geçen çift ancak çok sıkıysa girer
        ak=sum(v[i] for i in ia); rows.append([a,b,il,n,f'{gx:.1f}' if gx>-9 else '',f'{gy:.1f}' if gy>-9 else '',ak or '',v[gi['haber']] or '',v[gi['blog']] or '',v[gi['yorum']] or ''])
rows.sort(key=lambda r:(tr_sira(r[0]),-r[3],tr_sira(r[1]),r[2]))
yaz('esdizim.tsv.gz',['a','b','iliski','sayi','guc','guc_akademik','akademik','haber','blog','yorum'],rows)
print(collections.Counter(r[2] for r in rows))
# ---- istem
rows=[]; AD=['yalin','ozne','belirtme','yonelme','bulunma','cikma','vasita']
for m in sorted(E,key=tr_sira):
    if m not in KUL or not re.search('m[ae]k$',m): continue
    c=E[m]; n=sum(c[h] for h in 'nsadlbi'); pn=n+sum(x for k,x in c.items() if k.startswith('p:'))
    if n<20: continue
    il=[(x,k[2:]) for k,x in c.items() if k.startswith('p:') and x>=5 and x/pn>=0.03]; il.sort(reverse=True)
    rows.append([m,n]+[f'{c[h]/n:.3f}'.rstrip('0').rstrip('.') if c[h] else '' for h in 'nsadlbi']+[', '.join(f'{k} %{100*x/pn:.0f}' for x,k in il[:4])])
yaz('istem.tsv.gz',['eylem','sayi']+AD+['ilgec'],rows)
# ---- tanıksız ad + eylem: tür tür beklenen toplam
ad=collections.defaultdict(lambda:np.zeros(len(G))); ey=collections.defaultdict(lambda:np.zeros(len(G))); goz=collections.Counter(); N=np.zeros(len(G))
for (a,h,v),x in NV.items():
    if a not in KUL or v not in KUL: continue
    x=np.array(x[:NG],float); ad[a]+=x; ey[v]+=x; goz[a,v]+=int(x.sum()); N+=x
As=[a for a in ad if ad[a].sum()>=150 and KUL[a][0]=='ad' and len(a)>2]; Vs=[v for v in ey if ey[v].sum()>=250 and re.search('m[ae]k$',v)]
Am=np.array([ad[a] for a in As]); Vm=np.array([ey[v] for v in Vs]); B=(Am/np.maximum(N,1))@Vm.T; print('aday',B.shape)
rows=[]
for i,j in zip(*np.where(B>=12)):
    o=goz[As[i],Vs[j]]
    if o==0 or B[i,j]>=30 and o/B[i,j]<=0.08: rows.append([As[i],Vs[j],f'{B[i,j]:.0f}',o])
rows.sort(key=lambda r:(tr_sira(r[0]),-float(r[2])))
yaz('taniksiz.tsv.gz',['ad','eylem','beklenen','gorulen'],rows)
pickle.dump({'KUL':KUL},open('tablo/kul.pkl','wb'))
