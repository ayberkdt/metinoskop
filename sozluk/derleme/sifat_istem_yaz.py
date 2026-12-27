"""sifat-istem.csv: tümleç alan sıfatlar, adlar ve ilgeçler. İstediği hâl, o hâldeki kullanımı, bütün kullanımı ve örnekleri.

Sözcükler önündeki adın hâl dağılımından seçildi (`sifat_istem.py`), örnekler sayımda en sık geçen adlardan elle alındı (27 Aralık 2026)."""
import yol
import pickle,collections,csv,sys
import sozluk as S
L={'yonelme':('d','(y)A','''dayalı=problem,performans,veri,bulgu|dönük=ihracat,gelecek,uygulama|aykırı=hukuk,anayasa,kural,ahlak|bağlı=zaman,sıcaklık,doz,koşul|bağımlı=doz,zaman,dış,insülin|duyarlı=çevre,ışık,sıcaklık,antibiyotik|dirençli=antibiyotik,kuraklık,korozyon,stres
|dayanıklı=deprem,su,ısı,aşınma|dayanıksız=deprem,aşınma,ısı|toleranslı=tuz,kuraklık,hasar|özgü=alan,bölge,ülke,kişi|uygun=amaç,standart,kural,koşul|elverişli=tarım,kullanım,üretim|müsait=kullanım,yerleşim,gelişme|tâbi=işlem,vergi,denetim,test
|maruz=şiddet,radyasyon,eleştiri,yük|mahsus=insan,zat|mazhar=övgü,ilgi,güven|layık=ödül,görev,övgü|endeksli=döviz,enflasyon,dolar|muktedir=yapma,yönetme|koşut=gelişme,değişim,yaş|paralel=gelişme,eksen,lif|dik=yüzey,düzlem,kıyı|teğet=eğri,yüzey,yörünge
|bitişik=duvar,yapı,sınır|yapışık=yüzey,duvar|gömülü=zemin,toprak,parafin|takılı=priz,şarj,bilgisayar|doygun=su,gaz,kireç|denk=dönem,gün,yıl|eşit=sıfır,değer,sayı|eş değer=petrol,enerji|yakın=sınır,yüzey,sıfır|mahkûm=yalnızlık,açlık,ölüm|saygılı=çevre,doğa,karar
|meyilli=düşme,artırma|eğilimli=hastalık,suç|yatkın=akıl,hata,enfeksiyon|düşkün=özgürlük,rahat,eğlence|muhtaç=yardım,bakım,destek|mecbur=çalışma,gitme,söyleme|müdahil=dava,olay,sorun|talip=iktidar,görev,yönetim|adapte=koşul,sistem,hayat|entegre=sistem,süreç,ekonomi
|yenik=zaman,heyecan,merak|sadık=metin,plan,ilke|içkin=toplum,metin,siyaset|alışkın=ortam,yöntem|alışık=kullanma,görme|dâhil=kapsam,program,süreç|aşina=kavram,konu,ses|mensup=aile,sınıf,mezhep|üye=örgüt,birlik,sendika|kayıtlı=oda,nüfus,sicil
|tepkili=karar,uygulama|hazır=kullanım,görev,tüketim|hazırlıklı=deprem,kriz,afet|istekli=öğrenme,katılma,çalışma|hevesli=öğrenme,konuşma|razı=kader,ödeme|meraklı=tarih,edebiyat,sanat|hayran=ses,renk|kayıtsız=sorun,çağrı,acı|münhasır=şahıs,bölge
|açık=halk,kamu,yorum,yenilik|kapalı=basın,trafik,yorum|zararlı=sağlık,çevre,doğa|yararlı=sağlık,toplum,kamu|zıt=görüş,anlayış|sahip=özellik,önem,yapı|hâkim=konu,dil,bölge|borçlu=halk,millet|minnettar=öğretmen,aile|âşık=kız,insan|kırgın=arkadaş,millet
|hasret=bahar,uyku,ses|nazır=deniz,boğaz,göl|şahit=olay,çaba|tanık=olay,değişim|engel=gelişme,ilerleme|kefil=borç,kişi|angaje=iktidar,ideoloji
|göre=sonuç,haber,yöntem|yönelik=amaç,gelecek,çözüm|ait=dönem,sınıf,tür|karşı=hastalık,risk,saldırı|ilişkin=konu,süreç,sorun|dair=gelecek,hayat,ilişki|rağmen=çaba,gelişme|karşın=çaba,gelişme|doğru=batı,kuzey,son|kadar=gün,son,yıl|dek=bugün,son,ölüm
|değin=bugün,gün,yıl|nazaran=eski,yöntem|ilaveten=analiz,parametre|istinaden=karar,madde,kanun|binaen=ihtiyaç,önem|hitaben=öğrenci,halk'''),
'cikma':('b','DAn','''bağımsız=zaman,mekân,platform,dil|yoksun=destek,dayanak,özgürlük|mahrum=hak,imkân,eğitim|muzdarip=hastalık,dert|ibaret=bölüm,madde,sayfa|müteşekkil=bölüm,beyit|muaf=vergi,harç,askerlik|haberdar=gelişme,olay,yenilik|habersiz=durum,gelecek
|sorumlu=iş,ekonomi,güvenlik|hoşnut=durum,hizmet,iş|memnun=hizmet,ürün,sonuç|şikâyetçi=durum,sorun|emin=kalite,başarı|umutlu=gelecek,proje|ümitli=gelecek,sezon|uzak=göz,merkez,kaygı|ayrı=aile,eş|kopuk=halk,bağlam,hayat|farklı=grup,sıfır
|farksız=gölge,su|üstün=rakip,yöntem|zengin=trombosit,protein,vitamin|fakir=besin,demir,yağ
|dolayı=özellik,neden|ötürü=neden,hata|itibaren=tarih,gün,yıl|beri=gün,yıl,çağ|sonra=işlem,savaş,ölüm|önce=uygulama,tarih|fazla=yarı,yüz|yana=barış,özgürlük,çözüm|dışarı=ev,pencere|içeri=kapı,pencere'''),
'vasita':('i','(y)lA','''ilgili=konu,olay,sağlık|alakalı=konu,iş|ilişkili=hastalık,stres,sağlık|ilintili=konu,kavram|bağlantılı=konu,olay|bağıntılı=eylem,oran|irtibatlı=örgüt,kişi|uyumlu=literatür,çevre,doğa|uyumsuz=eş,sistem|bağdaşık=amaç,anlam|barışık=çevre,doğa,toplum
|karakterize=bulgu,nöbet|çevrili=deniz,duvar,dağ|kaplı=kar,orman,film|dolu=örnek,sürpriz,belirsizlik|meşgul=iş,oyun|enfekte=virüs,parazit|yaşıt=insanlık,tarih|orantılı=güç,sayı,büyüklük|tutarlı=veri,bulgu,hipotez|sınırlı=alan,süre,konu
|yükümlü=görev,ispat|özdeş=eser|ilişkisiz=yaş,cinsiyet|karşılaştırılabilir=değer,sonuç|kıyaslanabilir=değer,standart|birlikte=aile,arkadaş|beraber=arkadaş,eş'''),
'bulunma':('l','DA','''görevli=okul,hastane|konuşlu=sınır,üs|yerleşik=bölge,merkez|asılı=duvar,hava|tanımlı=aralık,uzay|çözünebilir=su,asit|hemfikir=konu,görüş|mutabık=konu,husus|ısrarcı=karar,konu|kararlı=konu|başarılı=sınav,ders|uzman=alan,konu|deneyimli=alan,sektör|etkili=süreç,oluşum|saklı=bellek,dosya''')}
YAZIM={'eş değer':'eşdeğer','ilaveten':'ilâveten','şikâyetçi':'şikayetçi'}  # çözümleyicinin yazdığı madde
TUR={**{w:'ad' for w in 'üye şahit tanık engel kefil talip'.split()},'doğru':'ilgeç','dışarı':'belirteç','içeri':'belirteç'}
def satirlar():
    c,on=pickle.load(open('sifat_hal.pkl','rb')); top=collections.Counter(); hal=collections.Counter(); out=[]
    ilgec=collections.Counter()
    for (g,w,t,h),n in c.items(): top[w]+=n; hal[w,h]+=n; ilgec[w]+=n*(t=='P')
    for h,(k,ark,s) in L.items():
        for x in s.replace('\n','').split('|'):
            w,o=x.strip().split('='); q=YAZIM.get(w,w); var={a for a,_ in on.get((q,k),())}
            for a in o.split(','):
                if a not in var: print('tanığı listede yok:',a,w)
            out.append((w,TUR.get(w) or ('ilgeç' if ilgec[q]>top[q]/2 else 'sıfat'),h,hal[q,k],top[q],'; '.join(f'{S.ekle(a,ark)} {w}' for a in o.split(','))))
    return out
if __name__=='__main__':
    R=satirlar()
    with open(S.VERI/'sifat-istem.csv','w',encoding='utf-8',newline='') as f:
        y=csv.writer(f,lineterminator='\n'); y.writerow('sozcuk tur hal sayi toplam ornekler'.split()); y.writerows(R)
    print(len(R))
