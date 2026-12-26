"""niteleyici.csv: `X-based`, `X-free` türünden ardıl niteleyicinin Türkçe kuruluşları. Kuruluş listesi elle, sayılar terim tablosundan (27 Aralık 2026).

`terim` o kuruluşu taşıyan ayrı İngilizce terim sayısıdır. Tanığı bulunmayan satır alanda bilinen kuruluştur, sayısı 0'dır."""
import yol
import re,csv,collections
import sys
import sozluk as S,turetim as T
L='''based=tabanlı,dayalı+A,temelli,esaslı,bazlı|aided;assisted;supported=destekli,yardımlı|enhanced=destekli|dependent=bağlı+A,bağımlı+A,bağımlı|independent=bağımsız+DAn,bağımsız|controlled=kontrollü,denetimli|free=+sIz
|resistant=dayanıklı+A,dirençli+A,dirençli|proof=dayanıklı+A,geçirmez|tolerant=dayanıklı+A,toleranslı|sensitive;responsive=duyarlı+A,duyarlı|susceptible=duyarlı+A,yatkın+A|prone=yatkın+A,açık+A|aware=duyarlı+A|specific=özgü+A,özel+A,spesifik
|related;associated=ilgili+lA,ilişkili+lA,bağlı+A,ilişkili|linked=bağlı+A|induced=bağlı+A,kaynaklı|mediated=aracılı,bağlı+A|derived;borne=kaynaklı,türevi|oriented=odaklı,yönelimli,yönelik+A|focused=odaklı|centered;centred=merkezli,odaklı
|directed=yönelik+A|driven=güdümlü,dayalı+A|guided=güdümlü,eşliğinde|weighted=ağırlıklı|dominated=egemen|intensive=yoğun|friendly=dostu|efficient=etkin,verimli|compatible=uyumlu+lA,uyumlu|invariant=değişmeyen+lA,bağımsız+DAn
|like=benzeri|shaped=biçimli,şekilli|wide=çapında|reinforced=takviyeli,donatılı|coated=kaplı,kaplamalı|doped;added=katkılı|loaded=yüklü|covered=kaplı+lA|infected=enfekte+lA|hardened=dayanıklı+A|filled=dolgulu|modified=modifiye|integrated=bütünleşik,tümleşik|rich=zengin+DAn,zengin+cA|poor=fakir+DAn,fakir+cA
|limited=sınırlı|constrained=kısıtlı|averaged=ortalamalı|powered=çalışan+lA|inspired=esinlenen+DAn,esinli+DAn|averse=kaçınan+DAn|neutral=nötr'''
# Terim tablosunda tanığı olmayan kuruluşun örneği elle seçildi, sayısı derlem metninden alındı (derlem_say.py)
ELLE='''aided;yardımlı;;computer aided;bilgisayar yardımlı;6|dependent;bağımlı;(y)A;insulin dependent;insüline bağımlı;22|proof;dayanıklı;(y)A;fire proof;yangına dayanıklı;14|proof;geçirmez;;water proof;su geçirmez;163|tolerant;dayanıklı;(y)A;fault tolerant;hataya dayanıklı;5
|susceptible;duyarlı;(y)A;disease susceptible;hastalığa duyarlı;6|susceptible;yatkın;(y)A;infection susceptible;enfeksiyona yatkın;6|prone;yatkın;(y)A;accident prone;kazaya yatkın;2|prone;açık;(y)A;error prone;hataya açık;10|aware;duyarlı;(y)A;context aware;bağlama duyarlı;6
|related;ilişkili;(y)lA;stress related;stresle ilişkili;23|related;ilişkili;;event related potential;olay ilişkili potansiyel;14|oriented;yönelik;(y)A;result oriented;sonuca yönelik;17|directed;yönelik;(y)A;goal directed;amaca yönelik;550|guided;güdümlü;;laser guided;lazer güdümlü;11|guided;eşliğinde;;ultrasound guided;ultrason eşliğinde;21
|compatible;uyumlu;(y)lA;environment compatible;çevreyle uyumlu;10|invariant;bağımsız;DAn;scale invariant;ölçekten bağımsız;10|shaped;şekilli;;pear shaped;armut şekilli;1|wide;çapında;;genome wide;genom çapında;6|loaded;yüklü;;drug loaded;ilaç yüklü;16|infected;enfekte;(y)lA;virus infected;virüsle enfekte;6|hardened;dayanıklı;(y)A;radiation hardened;radyasyona dayanıklı;3|filled;dolgulu;;particle filled;parçacık dolgulu;1|rich;zengin;CA;oxygen rich;oksijence zengin;14
|poor;fakir;DAn;platelet poor;trombositten fakir;6|poor;fakir;CA;oxygen poor;oksijence fakir;3|limited;sınırlı;;band limited;bant sınırlı;5|averaged;ortalamalı;;time averaged;zaman ortalamalı;10|powered;çalışan;(y)lA;battery powered;pille çalışan;17|inspired;esinlenen;DAn;nature inspired;doğadan esinlenen;5
|inspired;esinli;DAn;nature inspired;doğadan esinli;2|averse;kaçınan;DAn;risk averse;riskten kaçınan;4|neutral;nötr;;carbon neutral;karbon nötr;0|intensive;yoğun;;labor intensive;emek yoğun;118'''
ELLE={(a,b,c):(d,e,int(n)) for a,b,c,d,e,n in (x.strip().split(';') for x in ELLE.replace('\n','').split('|'))}
EK={'A':'(y)A','DAn':'DAn','lA':'(y)lA','sIz':'sIz','cA':'CA','':''}
KARMA={'ve','veya','ile','ya','hem'}
def hali(w,SOZ):
    """Sözcüğün hâl ekleri: `zamana` → (y)A. Tabanı terim tablosunda geçen yabancı sözcük de çözülür (`metisiline`). `''` yalın okunabildiğini gösterir."""
    out={''} if S.dizin_madde().get(w) or w in S.kok_ozellikleri() else set(); taban={m for m,e in S.cozumle(w,8) if m!=w}|{w[:-i] for i in (1,2,3) if w[:-i] in SOZ and len(w)>i+2}
    for m in taban:
        for k in ('(y)A','DAn','(y)lA','CA'):
            if (m+('ç' if m[-1] in S.SERT else 'c')+S.ekle(m,'DA')[-1] if k=='CA' else S.ekle(m,k))==w: out.add(k)
            i=S.ekle(m,'(s)I')
            if k!='CA' and w==S.iyelikten_sonra(i,k,'(s)I') or k=='CA' and w==i+'nc'+w[-1]: out.add(k)
    return out or {''}
if __name__=='__main__':
    SOZ={w for r in S.tablo('terimler.tsv.gz') for w in r['tr'].split()}
    TR=S.tablo('terimler.tsv.gz'); C=collections.defaultdict(dict)
    for r in TR:
        w=r['en'].split()
        for i,x in enumerate(w[1:],1):
            if w[i+1:i+2] in (['care'],['circuit'],['current'],['to'],['with'],['by'],['on']) or w[i-1]=='and' or w[i-1].endswith('ly') and x!='friendly': continue  # `intensive care`, `integrated circuit`: niteleyici ardındaki adındır
            C[x].setdefault(r['en'],[]).append((r,i))
    rows=[]
    for x in L.replace('\n','').split('|'):
        en,ks=x.split('=')
        for k in ks.split(','):
            tr,_,h=k.partition('+'); h=EK[h]; t=collections.Counter()
            for e in en.split(';'):
                for term,rs in C.get(e,{}).items():
                    for r,i in rs:
                        q=r['tr'].split(); n=max(T.kanit(r)[0],1)
                        if h=='sIz': ok=any(re.search(r's[ıiuü]z$',y) and S.cozumle(y,4) for y in q[:i])
                        else: ok=any(y==tr and j and q[j-1] not in KARMA and h in hali(q[j-1],SOZ) for j,y in enumerate(q))
                        if ok and n>t[r['en'],r['tr']]: t[r['en'],r['tr']]=n
            u=t.most_common(); u=[x for x in u if all(len(y)>3 for y in ' '.join(x[0]).split())][:1] or u[:1];  # örnekte `efs`, `ph` türünden kısaltma sona kalır
            d=ELLE.pop((en.split(';')[0],tr,h),None)
            if not u and not d: raise SystemExit(f'tanığı yok: {en} {tr} {h}')
            rows.append((en.replace(';',', '),tr,h,len({a for a,_ in t}),sum(t.values()),*(u[0][0] if u else d[:2]),d[2] if d and not u else ''))
    with open(S.VERI/'niteleyici.csv','w',encoding='utf-8',newline='') as f:
        y=csv.writer(f,lineterminator='\n'); y.writerow('en tr ek terim sayi ornek_en ornek_tr derlem'.split()); y.writerows(rows)
    print(len(rows),'kullanılmayan elle kayıt:',list(ELLE)); print('\n'.join(' | '.join(map(str,r)) for r in rows))
