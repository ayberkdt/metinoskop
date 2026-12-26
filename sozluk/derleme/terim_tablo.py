"""terimler tablosunun adayları: süzme, birleştirme, sıralama. Çıktı: terim_son.pkl, hiza/sec.tsv (alan sayımı için)."""
import yol
import pickle,re,json,collections,sys,random
import sozluk as S, turetim as T, kullanim as K
from wordfreq import zipf_frequency as zf
A=pickle.load(open('terim_aday.pkl','rb')); BUY=json.load(open('ozel_ad.json')); YU=json.load(open('yuzey_en.json'))
DUZEN={'crise':'crisis','hypothese':'hypothesis','synthese':'synthesis','axe':'axis','matrice':'matrix','indice':'index','viruse':'virus','gase':'gas','lense':'lens','len':'lens','bia':'bias','biase':'bias','appendice':'appendix','vertice':'vertex','fetuse':'fetus','metastase':'metastasis','sery':'series','specy':'species','subspecy':'subspecies','k-mean':'k-means','diabete':'diabetes','cary':'caries','pancrea':'pancreas','bioga':'biogas','chao':'chaos','fece':'feces','ascite':'ascites','testi':'testis','peni':'penis','pelvi':'pelvis'}
YARD=set('is are was were be been being am has have had do does did can could may might must shall should will would not also as well which that this these those there it its their our his her we they than then when where who whom whose if because while during since'.split())
YOKBAS=set('considered different various changing several many other same such certain given obtained proposed mentioned following above below existing considerable remarkable own whole entire possible necessary available suitable appropriate similar related previous recent present serious considered investigated examined studied determined using used some any all each every both either neither no more most less least much very too so only just even still yet already again about between among over under out up down off through against without within upon toward towards per via said aforementioned relevant'.split())
YOKSON=set('used made obtained determined found carried examined investigated studied given done seen shown observed considered taken called said having being applied performed based using analyzed analysed evaluated aimed according related different various such other same important necessary possible available high low'.split())
KOSUL=set('important significant main basic general great good better best bad new old increasing decreasing increased decreased high low higher lower large small big first second third last next early late long short strong weak full real true modern current'.split())
SAYI=set('th nd rd st zero one two three four five six seven eight nine ten twenty thirty forty fifty sixty hundred thousand million year month week day january february march april may june july august september october november december'.split())
GEO=set('united turkish turkey turk ottoman european europe american america anatolia anatolian istanbul ankara izmir english british england french france german germany greek greece arab arabic iran iranian iraq russia russian syria cyprus aegean marmara sea black mediterranean asian asia africa african italian italy spanish spain japan japanese china chinese india indian islamic muslim republic ataturk seljuk byzantine roman kurdish armenian bulgarian bursa konya adana antalya trabzon erzurum kayseri'.split())
KUR=set('university hospital faculty institute ministry department clinic polyclinic congress conference journal'.split())
def duz(e): return ' '.join(DUZEN.get(w,w) for w in re.sub(r'(?<=[a-z0-9])-(?=[a-z0-9])',' ',e).split())
U={}
CIZGI=collections.Counter()
for (e,t),r in A.items():
    e2=duz(e); k=(e2,t); o=U.get(k); CIZGI[e2,e]+=r['tez']+3*r['makale']; kd=[(e,r['kod'])] if r['kod'] else []
    if o is None: r=dict(r); r['kodlar']=kd; r['kay']=set(r['kay']); r['en']=collections.Counter(r['en']); r['tr']=collections.Counter(r['tr']); U[k]=r
    else:
        for c in('makale','once','tez','topl'): o[c]+=r[c]
        o['kodlar']+=kd; o['tr'].update(r['tr']); o['en'].update(r['en']); o['kay']|=r['kay']; o['puan']=max(o['puan'],r['puan']); o['ters']=max(o['ters'],r['ters']); o['kod']=o['kod'] or r['kod']
BEY=collections.Counter(); TIRELI={e2 for e2,e in CIZGI if '-' in e and ' ' not in e}
for (e,t),r in U.items(): BEY[e]+=r['makale']+(2 if r['kay'] else 0)
PR=K.profiller(); YENI=json.load(open('bilinmeyen_say.json')); bil_=set(YENI)|set(PR)|set(S.dizin_madde())|set(S.kok_ozellikleri())|set(T.ag())
def bil(w):
    return w in bil_ or T.mastar(w) in bil_ or bool(S.cozumle(w,1)) or any(g in bil_ for g in (w[:-1],w[:-2]) if len(g)>=4) or not w.isalpha() and all(bil(x) for x in re.findall(r'[^\W\d_]{2,}',w))
def lev(a,b):
    if abs(len(a)-len(b))>2: return 9
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[j-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
def tekilles(tr,e):
    w=tr.split(); s=w[-1]
    if BUY.get(e.split()[0],0)>=0.9 or e.split()[0] in GEO: return tr
    m=re.fullmatch(r'(\w{2,}?)l[ae]r([ıi]?)',s)
    if not m or (m.group(2) and len(w)==1): return tr
    g=m.group(1)
    if m.group(2)=='' and g in bil_: return ' '.join(w[:-1]+[g])
    if m.group(2) and g in bil_: return ' '.join(w[:-1]+[S.ekle(g,'(s)I')])
    return tr
nedenler=collections.Counter(); IYI=collections.defaultdict(list)
def ele(e,t,r):
    w=e.split(); tr=r['tr'].most_common(1)[0][0]; tw=tr.split(); kan=r['makale']; liste=bool(r['kay'])
    if not w or len(tr)<2 or len(tr)>60 or len(tw)>6: return 'boy'
    if not re.search('[a-z]',e): return 'harf'
    if r['tez'] and not kan and not liste:
        if any(x in YARD for x in w): return 'yardımcı'
        if e in TIRELI: return '' if r['tez']>=4 and r['tez']/max(1,r['topl'])>=0.05 and not re.search(r'm[ae]k$',tw[-1]) else 'tireli, zayıf'
        if w[0] in SAYI or re.fullmatch('th|nd|rd|st',w[-1]): return 'sayı'
        if len(w)>1:
            if w[0] in YOKBAS or w[-1] in YOKSON: return 'genel'
            if any(x in GEO or x in KUR for x in w) and BEY[e]<3: return 'yer/kurum'
            if (w[0] in KOSUL) and BEY[e]==0: return 'koşullu'
            if re.search(r'm[ae]k$',tw[-1]) and w[0] not in('to',): return 'eylem öbeği'
            if BEY[e]==0 and (r['tez']<5 or r['tez']/max(1,r['topl'])<0.15): return 'zayıf öbek'
            if BEY[e]>0 and r['tez']<4: return 'zayıf öbek'
        else:
            if len(e)<=3 and (zf(e,'en')<3.4 or BUY.get(e,0)>=0.3 or r['tez']<10 or r['tez']/max(1,r['topl'])<0.1 or anah(tr)==e): return 'kısaltma'
            if r['tez']<4: return 'az'
            if r['tez']/max(1,r['topl'])<0.03: return 'düşük pay'
            if BEY[e]==0:
                son=tw[-1]; fiil=bool(re.search(r'm[ae]k$|[ae]n$|[ae]cak$|m[ıiuü]ş$|[ıiuü]lm[ae]$',son)); z=zf(e,'en')
                if e.endswith('ly') or (re.search('(ed|ing)$',e) and (fiil or z>4.0)) or z>=5.0 or (fiil and z>=4.0): return 'genel sözcük'
                if r['tez']/max(1,r['topl'])<0.05: return 'düşük pay'
            if zf(e,'en')<1.5 and zf(YU.get(e,e),'en')<1.5 and BEY[e]==0: return 'bilinmeyen İngilizce'
    if kan==1 and not r['tez'] and not liste:
        if r['puan']<0.8 or len(w)>4 or len(tw)>len(w)+1 or len(w)>len(tw)+2 or (len(w)==1 and (r['puan']<0.9 or len(tw)>2 or zf(e,'en')>=4.5)): return 'tek makale, gevşek'
        if any(x in GEO or x in KUR or x in YARD or x in SAYI for x in w) or re.search(r"\d|[(/#]",tr): return 'tek makale, özel'
        if any(zf(x,'en')<1.2 for x in w): return 'tek makale, bilinmeyen İngilizce'
        if max(BUY.get(x,0) for x in w)>=0.6: return 'özel ad'
        if any(x not in bil_ and not S.cozumle(x,1) for x in re.findall(r"[^\W\d_]{2,}",tr)): return 'bilinmeyen Türkçe'
    if not liste:
        b=[BUY.get(x,0) for x in w]
        if min(b)>=0.6 and (S.tr_lower(tr)==e or lev(anah(tr),e)<=2 or kan<2 and len(w)>1): return 'özel ad'
        if len(w)>1 and any(x>=0.93 and y not in GEO for x,y in zip(b,w)) and kan<2 and len([1 for x in b if x>=0.6])>=2: return 'özel ad'
        if len(w)==1 and b[0]>=0.9 and kan<3: return 'özel ad'
    if anah(tr)==e and not kan and not liste: return 'aynı yazım'
    if any(not bil(x) for x in re.findall(r"[^\W\d_]{2,}",tr) if x not in w) and kan<2 and not liste and r['tez']<8: return 'bilinmeyen Türkçe'
    return ''
def anah(t): return re.sub(r'[^a-zçğıöşü0-9 ]+','',t.translate(str.maketrans('âîû','aiu')).replace('-',' ')).strip()
from terim_geri import geri
SONUC={k:ele(*k,r) for k,r in U.items()}; DUSEN=collections.defaultdict(list)
for (e,t),r in U.items(): DUSEN[SONUC[e,t]].append((r['tez']+3*r['makale'],e,t,r['tez']/max(1,r['topl'])))
GERI=geri({k:DUSEN[k] for k in('genel sözcük','aynı yazım')}); print('geri alınan',len(GERI))
for (e,t),r in U.items():
    n='' if (e,t) in GERI else SONUC[e,t]; nedenler[n or 'kaldı']+=1
    if not n:
        r['yaz']=tekilles(r['tr'].most_common(1)[0][0],e); r['yaz']=' '.join(S.guncel_yazim(x) for x in r['yaz'].split()); IYI[e].append((anah(r['yaz']),r))
print(nedenler)
# aynı İngilizce terimin Türkçe karşılıklarını birleştir ve sırala
SON=[]; 
for e,L in IYI.items():
    L=[(t,r,r['makale']*3+r['tez']+(2 if r['kay'] else 0)) for t,r in L]; L.sort(key=lambda x:-x[2]); tut=[]
    for t,r,s in L:
        w=t.split(); es=None
        for i,(t0,r0,s0) in enumerate(tut):
            v=t0.split()
            if v==w: es=i; break
            if len(v)==len(w) and v[:-1]==w[:-1] and v[-1]!=w[-1]:
                a,b=sorted((v[-1],w[-1]),key=len)
                if len(w)>1 and (S.ekle(a,'(s)I').translate(str.maketrans('âîû','aiu'))==b): es=i; break
            if s<0.34*s0 and lev(t0,t)<=2 and not r['kay'] and r['makale']<2 and any(x not in bil_ for x in w): es=-1; break
        if es==-1: continue
        if es is not None:
            r0=tut[es][1]
            for c in('makale','once','tez'): r0[c]+=r[c]
            r0['kodlar']+=r['kodlar']; r0['kay']|=r['kay']; tut[es]=(tut[es][0],r0,tut[es][2]+s); continue
        tut.append((t,r,s))
    top=tut[0][2]
    for t,r,s in tut[:8]:
        if s<0.04*top and not(r['makale']>=3 or r['kay']): continue
        SON.append((e,t,r,s))
print(len(SON),'satır',len({x[0] for x in SON}),'İngilizce terim'); EB={}
for (e2,e),n in CIZGI.items():
    if e2 not in EB or n>EB[e2][0]: EB[e2]=(n,e)
pickle.dump((SON,{k:v[1] for k,v in EB.items() if v[1]!=k}),open('terim_son.pkl','wb'))
with open('hiza/sec.tsv','w',encoding='utf-8') as o:
    ters={v:k for k,v in DUZEN.items()}; m=0
    for e,t,r,s in SON:
        for x in r['kodlar']: o.write('\t'.join(x)+'\n'); m+=1
    print('alan sayılacak',m)
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 5)
g=lambda x:f"{x[0]} = {x[2]['yaz']} {x[2]['makale']}m {x[2]['tez']}/{x[2]['topl']}"
X=[x for x in SON if x[2]['tez'] and not x[2]['makale'] and not x[2]['kay']]
print(len(X),'yalnız tez\n',' | '.join(map(g,random.sample(X,170))))
X=[x for x in SON if x[2]['makale'] and not x[2]['tez']]; print(len(X),'yalnız makale\n',' | '.join(map(g,random.sample(X,60))))
