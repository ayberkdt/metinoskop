"""Kök özelliklerinin düzeltmeleri: sözlük kaydı, Vikisözlük notu ve 40 milyon sözcüklük derlem birlikte. Çıktı: sozluk/veri/cekim.csv

`ekle` ve `çıkar` satırları kökün ses özelliğini değiştirir. `ikili` satırı değiştirmez, yaygın kullanılan ikinci biçimi bildirir."""
import yol
import csv,pickle,sys
R=str(yol.DEPO); sys.path.insert(0,R+'/scripts')
open(R+'/sozluk/veri/cekim.csv','w',encoding='utf-8').write('madde,islem,ozellik,sayi,oteki,dayanak\n')
import sozluk as s
BEL=pickle.load(open(yol.IS+'/belirtec.pkl','rb')); n=lambda w: sum(BEL.get(w,(0,0)))
K=s.kok_ozellikleri(); VIKI={r['madde'] for r in s.tablo('turkce.tsv.gz') if r['cekim'].startswith('-') and r['tur']!='eylem'}
EKLE={'yumuşama':'epizot alkaloit absürt varak barok klik lep polisakkarit ağıt slayt natürmort greyfurt marmelat otostop antrasit süet podösüet külot kurut çinekop smaç zangoç tayt peksimet kantat aparkat hüthüt gömüt çaşıt ayıt kamarot',
 'ünlü düşmesi':'ritim nesih ıtır medih fehim','ince ek':'ziraat sülûk kaşkol deccal asetal kreol semifinal oktrol',
 'birleşik iyelik':'halkevi gözlemevi işbaşı kartopu suçiçeği kuşburnu ertesi milletvekilliği başkası diğeri hangisi neresi bazısı öbürü ötekisi yekdiğeri kâffesi cümlesi topu herbiri dışarısı güvenoyu halkoyu kuşdili sacayağı külkedisi koçbaşı balıketi gündönümü kasımpatı tepebaşı masabaşı köşebaşı çıbanbaşı dersbaşı çavdarmahmuzu koçboynuzu telyazısı tecimevi tesviyeruhu superisi silmetaşı sidikyolu saraypatı saksıgüzeli sabahyıldızı peribacası pekmezköpüğü pekmezkefi papağanyemi minaregölgesi kızkalbi kızevi köpekmemesi kuşkuşu koyunyünü kaynanadili kandamlası kadıngöbeği kadındüğmesi kadınbudu itdirseği horozkarası gündüzsefası gözevi gözdemiri gökevi giyimevi gelinkuşağı gecesefası faredişi elkızı ebekuşağı ebebulguru dünyaevi doyumevi domuztırnağı denizayısı cinsaçı cadısüpürgesi böcekkabuğu bityeniği beşikörtüsü beyinorağı ağızotu ayıkulağı atbalığı âdemotu yumurtakökü yereşeği yaprakkurusu çadıruşağı'}
CIKAR={'ünlü düşmesi':'avuç','ince ek':'zanaat','birleşik iyelik':'binbaşı yüzbaşı onbaşı bölükbaşı subaşı elebaşı semazenbaşı yiğitbaşı kuşçubaşı mimarbaşı turnacıbaşı çeşnicibaşı yârenbaşı kervanbaşı kamçıbaşı oymakbaşı barbaşı borazancıbaşı'}
EYLEM='sarfetmek terketmek'
IKILI={'yumuşama':'blok stok analog tereddüt ebat nohut hibrit gasp veliaht karbondioksit karbonmonoksit peroksit hidroksit aldehit zıt','ünlü düşmesi':'cebir panzehir nakış','ince ek':'portal'}
AR=("(y)I","(y)A","(n)In")
def bicim(k,o):
    ek=k not in K; t,a=K.setdefault(k,({'ad'},set())); K[k]=(t,o)
    try: return [s.ekle(k,x) for x in AR]
    finally:
        if ek: del K[k]
        else: K[k]=(t,a)
def cevir(o,oz,koy):
    o=set(o)
    if koy: o.add(oz); o.discard({'yumuşama':'yumuşamaz'}.get(oz,''))
    else: o.discard(oz); o|={'yumuşamaz'} if oz=='yumuşama' else set()
    return o
def yumusak(k): return s.yumusar(k,*K[k])
out=[]
def say(k,yeni,eski):
    q=[(a,b) for a,b in zip(bicim(k,yeni),bicim(k,eski)) if a!=b]
    return sum(n(a) for a,_ in q),sum(n(b) for _,b in q)
for islem,T in (('ekle',EKLE),('çıkar',CIKAR)):
    for oz,l in T.items():
        for k in l.split():
            o=K.get(k,(0,set()))[1]; a,b=say(k,cevir(o,oz,islem=='ekle'),o)
            if k in ('kurut','tayt'): a=b=0  # `kurudu`, `taydı` başka sözcüğün biçimidir
            d=' + '.join(x for x,v in (('Vikisözlük',k in VIKI),('derlem',a>b and a>=4)) if v) or 'kural'
            out.append((k,islem,oz,a,b,d))
for k in EYLEM.split(): out+=[(k,'ekle','yumuşama',0,0,'kural'),(k,'ekle','geniş zaman -Ar',0,0,'kural')]
for oz,l in IKILI.items():
    for k in l.split():
        o=K[k][1]; var=yumusak(k) if oz=='yumuşama' else oz in o; a,b=say(k,cevir(o,oz,not var),o)
        out.append((k,'ikili',oz,a,b,'derlem'))
with open(R+'/sozluk/veri/cekim.csv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow('madde islem ozellik sayi oteki dayanak'.split()); w.writerows(sorted(out,key=lambda r:(r[1],r[2],r[0])))
print(len(out)); [print(*r) for r in out if r[5]=='derlem']
