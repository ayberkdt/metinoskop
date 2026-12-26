# Ton ve anlatı

Yazımı düzgün, bilgisi doğru bir metin neden yine de yapay zekâ gibi tınlar? Bu dosya soruyu en çok anı, deneme, kişisel blog, gönderi ve öyküde yanıtlar, çünkü ton orada en açık duyulur. Bilimsel ve teknik metinde yalnızca [Türlere göre ton](#türlere-göre-ton) bölümü gerekir.

Araç: `python scripts/ses-profili.py metin.md --tur kişisel`. Her işaretin altında metindeki sözü gösterir (`bulunan: …`). Öykü için `--tur öykü`, yüklem ekleri için `--zaman`.

Kurallar [Türlere göre ton](#türlere-göre-ton) bölümünde biter. Ondan sonrası ölçümün kanıtıdır, düzenlerken okunması gerekmez.

## İçindekiler

- [Özet](#özet)
- [Bir metin üzerinde](#bir-metin-üzerinde)
- [Anlatıda on yedi iz](#anlatıda-on-yedi-iz)
- [Tavır: sözcük değil duruş](#tavır-sözcük-değil-duruş)
- [Zaman eki katmanı](#zaman-eki-katmanı)
- [Öykü ve kurgu](#öykü-ve-kurgu)
- [Yazma kipi: nottan anlatıya](#yazma-kipi-nottan-anlatıya)
- [Türlere göre ton](#türlere-göre-ton)
- [Veri ve yöntem](#veri-ve-yöntem)
- [Ölçüm](#ölçüm)
- [Model farkları](#model-farkları)
- [Sınırlılıklar](#sınırlılıklar)
- [Kaynaklar](#kaynaklar)

## Özet

**Yapay anlatı her şeyi bağlar ve her şeyi vurgular.** Bir zaman sözüyle açılır, sabah ışığını ve kahveyi koyar, duyguyu bedene yazar, okurun görmediği eşyayı `o eski kasa` diye gösterir, her adımı `ilk`, `tek` ve `en` yapar. Eşit boylu dört paragraf kurar, bir şeyin farkına varır ve dersini söyleyip kapanır. Hiçbir uç açık kalmaz.

**İnsan anlatısı eşit davranmaz.** Önemsediği yerde uzar, gerisini tek cümleyle geçer. Kişinin adını, tarihi, fiyatı verir. Ayraç açıp laf arasına girer, fikrini düz söyler ve iş bittiği yerde susar.

**Model samimi yazarken yazı dilinden kaçar.** `İle`, `ancak`, `yani` neredeyse kaybolur, `olarak` ile `olan` yarıya iner, yerlerini `şey`, `bile`, `sanki`, `bazen` alır. İnsan aynı yazıda ikisini karıştırır. Bu karışıklık düzeltilecek bir kusur değildir.

**Önce kalacağı seç, sonra seyrelt.** Yazarın duygusu, yargısı, olaydan çıkardığı düşünce, kendi benzetmesi ve şakası kalır, yalnız sarmalayıcısı atılır (`O an anladım ki`, `itiraf edeyim`, `Şimdi geriye dönüp baktığımda`). Olaya bağlanmayan, her yazıya uyan özdeyiş silinir. Öteki izler tek başınaysa yerinde durur, yığıldıkları yerde seyrekleşir. v2.1 izleri tek tek sildiriyordu, kör karşılaştırmada Claude Sonnet'in blog düzenlemesi öteki sürümlere kaybetti ([İzleri silerken giden ses](#izleri-silerken-giden-ses)).

**Çare samimiyet eklemek değildir.** Çekince, övgü, soru ve ünlem iki tarafta aynı sıklıktadır, metne `işte` serpmek insan sesi vermez. `Meğer` ile `kahve`yi silmek de yetmez: paragraflar eşit, son cümle ders ise metin aynı tınlar. Düzenleme bu yüzden yapıdan sözcüğe iner: kapanış, paragraf ağırlığı, zaman şeridi, sahne ve duygu, sonra cümle, en son sözcük.

Buradaki her iz insan metninde de vardır. Ölçüt yığılmadır: üç dört iz aynı yazıda birleşiyorsa ton hazır kalıptan geliyordur.

## Bir metin üzerinde

**Önce**

> Geçen hafta sonu uzun süredir ertelediğim bir şeyi yaptım ve ilk kez tek başıma kampa gittim. Sabahın ilk ışıklarıyla yola çıktığımda içimde tuhaf bir heyecan vardı.
>
> Kamp alanına vardığımda beni sessiz bir orman karşıladı. Çadırı kurmaya başladığımda ellerim titriyordu. İlk denemede direkler devrildi, ikincisinde ip koptu. Üçüncü denemede çadır nihayet ayakta kaldı.
>
> Akşam olduğunda ateşin başına oturdum. Yıldızlar sanki başımın hemen üstündeydi. O an fark ettim ki şehirde bu sessizliği hiç duymamıştım.
>
> Şimdi geriye dönüp baktığımda o gecenin bana çok şey öğrettiğini görüyorum. Meğer insan yalnız kalmaktan değil, kendini dinlemekten korkuyormuş.

**Sonra**

> Uzun süredir erteliyordum, geçen hafta sonu ilk kez tek başıma kampa gittim. Sabah erken yola çıktım, içimde tuhaf bir heyecan vardı.
>
> Çadırı kurarken ellerim titriyordu. İlk denemede direkler devrildi, ikincisinde ip koptu, üçüncüsünde çadır ayakta kaldı.
>
> Akşam ateşin başına oturdum, yıldızlar sanki başımın hemen üstündeydi. Şehirde bu sessizliği hiç duymamıştım. İnsan yalnız kalmaktan değil, kendini dinlemekten korkuyormuş.

| Metinde | Ne oldu |
|---|---|
| dört eşit paragraf | üçe indi, çadır bölümü kısaldı ([Eşit paragraflar](#eşit-paragraflar)) |
| `ertelediğim bir şeyi yaptım`, `Şimdi geriye dönüp baktığımda` | iskelet gitti, erteleme bilgisi kaldı ([Zaman şeridi](#zaman-şeridi)) |
| `Sabahın ilk ışıklarıyla`, `beni sessiz bir orman karşıladı`, yıldızlar | üç sahneden biri kaldı ([Dekor](#dekor), [Eşya konuşur, anlatıcı dinler](#eşya-konuşur-anlatıcı-dinler)) |
| `içimde tuhaf bir heyecan`, `ellerim titriyordu` | ikisi de kaldı: biri duygu, biri tek belirti ([Duygu bedende](#duygu-bedende)) |
| `çıktığımda`, `vardığımda`, `başladığımda`, `olduğunda` | gitti ([Her cümle bir ulaçla açılıyor](#her-cümle-bir-ulaçla-açılıyor)) |
| `O an fark ettim ki`, `o gecenin bana çok şey öğrettiğini görüyorum`, `Meğer` | gitti: düşüncenin sarmalayıcısı ([Aydınlanma](#aydınlanma), [Nostaljik `o`](#nostaljik-o)) |
| `yalnız kalmaktan değil, kendini dinlemekten korkuyormuş` | kaldı: yazının tek düşüncesi ([Kapanış dersi](#kapanış-dersi)) |

Son düşünce de silinseydi geriye olay dökümü kalırdı. Altı uzun örnek: [Ton örnekleri](ton-ornekleri.md).

## Anlatıda on yedi iz

Sıra, düzenleme sırasıdır: yapı, sahne ve duygu, cümle ve vurgu, içerik ve ses. Her izde neyin **kalacağı** da yazılıdır. Metinde tek başına duran iz düzeltilmez.

### Kapanış dersi

Son üç cümlede ders ya da genelleme sözü insan yazılarının %28'inde, yapay yazıların %67'sinde geçiyor. Yapay kapanış dört yoldan gelir: `Bazen` ya da `insan` ile kurulan genelleme, `Meğer X, Y'ymiş` buluşu, `X değil, Y` ile kendini yeniden tanımlama, bir de küçük gelecek planı (`Bakalım`, `Şimdi sırada`). İnsan yazısı çoğu kez son olguyla, bağlantıyla, notla ya da soruyla biter. %23'ünün sonunda veda, teşekkür ya da okura çağrı vardır (yapayda %8).

Yazarın bu olaydan çıkardığı düşünce yalın sözle kalır. Sarmalayıcısı, hayat ya da insan hakkındaki ikinci genelleme ve olaya bağlanmayan açılış özdeyişi (`Bazı kararlar vardır, insanı değiştirir`) gider.

**Önce**

> Kursu bitirdim, sertifikam çekmecede duruyor. O an anladım ki asıl kazanç belge değil, altı ay boyunca her salı evden çıkabilmekmiş. Şimdi geriye dönüp baktığımda hayatın bize sabrı küçük adımlarla öğrettiğini görüyorum.

**Sonra**

> Kursu bitirdim, sertifikam çekmecede duruyor. Asıl kazancım belge değil, altı ay boyunca her salı evden çıkabilmek oldu.

İlk düşünce bu kursa ait, ikincisi her yazıya olduğu gibi taşınabilir ([Görüş ambalajı](turkce-oruntuler.md#görüş-ambalajı)). **Kalır:** yazarın yargısı (`Bir daha asfaltta koşmam, dizim üç gün şişti`), olaya tam oturan atasözü, kendi vedası ve teşekkürü. Düşüncenin olaya bağlı olup olmadığından emin değilsen silme.

### Eşit paragraflar

Paragraf boyunun oynaklığı insanda %63, yapay yazıda %21. Bu, sözcük listesine dayanmayan ölçüler içinde en keskin farktır ve haber, blog ile hukuk metninde de aynı yöndedir. Yapay yazı her paragrafa aynı yeri ayırır, tek cümlelik paragrafı neredeyse hiç kurmaz.

Paragrafı taşıdığı iş büyütür. Geçiştirilen gün bir cümledir, asıl olay on cümle. Kaynakta bir bölüm ötekilerden önemliyse onu uzun bırak, ötekileri birleştir ya da kısalt. **Yapma:** oynaklığı artırmak için paragraf bölmek, vurgu için cümleyi tek başına bırakmak ([Slogan gibi kısa cümleler](turkce-oruntuler.md#slogan-gibi-kısa-cümleler)).

### Zaman şeridi

Zaman ya da sıra sözüyle (`sonra`, `artık`, `ilk`, `ikinci`) açılan paragraf %4'ten %27'ye çıkıyor. İlk cümlede zaman bildiren söz insan yazılarının %17'sinde, yapay yazıların %65'inde var (`Geçen hafta uzun süredir ertelediğim…`). `İlk sabah`, `İlk denemede`, `İlk günler` diye açılan cümle metinlerin %15'inden %54'üne çıkıyor. İskelet hep aynıdır: başta zorlandım, zamanla alıştım, şimdi mutluyum.

**Önce**

> Başlarda her gün unutuyordum. Zamanla alışmaya başladım. Şimdi ise on sayfa okumadan güne başlamıyorum.

**Sonra**

> On sayfa okumadan güne başlamıyorum. İlk zamanlar her gün unutuyordum.

Yazı, okurun merak edeceği şeyle açılır, geriye gerektiğinde döner. Değişen yalnız anlatının nereden başladığıdır: hangi olayın önce olduğu yüklemden ve zaman sözünden anlaşılmaya devam eder (`İlk zamanlar … unutuyordum`). Standart düzeyde bu yer değiştirme paragraf içinde kalır, paragrafların yeri ancak derin düzeyde ya da yazma kipinde değişir. Öyküde ve edebî metinde anlatma sırası da yazarındır, dokunulmaz. **Kalır:** gerçek tarih, saat, süre, olayın sırasını değiştiren zaman sözü ve yazarın gerçekten saydığı şeyin sırası (`ilk hatam`, `ikinci hatam`).

### Dekor

Sahne ve duyu sözcüğü 1.000 sözcükte 4,8'den 32,8'e çıkıyor. İlk 174 sözcükte çay ya da kahve insan yazılarının %3'ünde, yapay yazıların %51'inde geçiyor. Kahve konulu istem çıkarılınca oran %50'dir. Sabah, akşam ya da gece %14'e karşı %81.

**Önce**

> Sabahın ilk ışıkları pencereden süzülürken kahvemi demleyip bilgisayarın başına geçtim. Dışarıda ince bir yağmur vardı. Hata günlüğünü açtım. Bağlantı her gece 03.10'da kopuyordu.

**Sonra**

> Sabah kahvemi demleyip hata günlüğünü açtım. Bağlantı her gece 03.10'da kopuyordu.

Yapılan iş kaldı, ışık ile yağmur gitti. Test: ayrıntı çıkınca olay, kişi ya da yazarın tavrı değişiyor mu? **Kalır:** yalnız bu yazıya ait ayrıntı (`annemin sapı kırık cezvesi`), olayı etkileyen hava ve yer, edebî metnin kurduğu atmosfer.

### Nostaljik `o`

`O eski kasa`, `o tok ses`, `o tanıdık koku`, `o an`. İşaret eden `o` 2,6'dan 13,4'e çıkıyor, edebî anlatıda bile 2,4. Türkçede `o`, metinde geçmiş ya da iki tarafın bildiği şeyi gösterir. Yapay yazı okurun hiç görmediği eşyayı `o` ile gösterir ve ortak bir anı varmış gibi davranır. En açık biçimi `hissettiğim o dinginlik`, `unuttuğum o şiir` kalıbıdır: 185 insan yazısının hiçbirinde yok, yapay yazıların %16'sında var.

**Önce**

> Dolaptan o eski fotoğraf makinesini çıkardım. O tanıdık deklanşör sesi beni o yaz tatiline götürdü.

**Sonra**

> Dolaptan eski fotoğraf makinesini çıkardım. Deklanşör sesi bana bir yaz tatilini hatırlattı.

**Kalır:** kişi zamiri `o`, metinde anılmış şeyi gösteren `o gün`, `o yüzden`, `o kadar`.

### Duygu bedende

İnsan yazısında duygunun adı (`korktum`, `mutluyum`, `hissettim`) beden sözcüğünün (`kalbim`, `içim`, `nefes`, `gülümsedim`) beş katıdır: 6,3'e karşı 1,2. Yapay yazıda ikisi yaklaşır: 14,6'ya karşı 10,9. Model duyguyu hem iki kat anar hem de bedene taşır. İngilizce kurguda da yön budur: insan yazarların %29'u duyguyu çoğunlukla adıyla verir, modellerin %8'i. Yaygın yazma öğüdü "duyguyu söyleme, göster" der, model bu öğüdü fazlasıyla tutar.

**Önce**

> Adımı okuduklarında kalbim hızla çarpmaya başladı, ellerim titredi, boğazım düğümlendi. Derin bir nefes alıp sahneye çıktım.

**Sonra**

> Adımı okuduklarında ellerim titredi. Sahneye çıktım.

Bir belirti yeter, metinde zaten tek belirti varsa dokunulmaz. Kaynak duygunun adını veriyorsa (`korktum`) ad kalır ve bedene çevrilmez. **Yapma:** kaynakta adı olmayan duyguya ad koymak, yazarın söylediği duyguyu nötrlemek.

### Aydınlanma

`Fark ettim`, `anladım`, `meğer`, `itiraf edeyim` 1.000 sözcükte 1,4'ten 6,2'ye çıkıyor. Haber değeri fark etmede değil, fark edilen şeydedir.

**Önce**

> Günlerce uğraştıktan sonra fark ettim ki sorun kodda değil önbellekteymiş. Meğer sunucu eski dosyayı veriyormuş.

**Sonra**

> Günlerce uğraştım. Sorun kodda değil önbellekteymiş, sunucu eski dosyayı veriyormuş.

Sonradan öğrenmeyi `-mIş` zaten taşıyor. **Kalır:** bilginin nereden ve ne zaman geldiğini söyleyen söz (`bunu fişe bakınca anladım`).

### Her cümle bir ulaçla açılıyor

`-DIğIndA`, `-IncA`, `-ken` 1.000 sözcükte 8,2'den 21,1'e çıkıyor, edebî anlatıda 3,9. Türkçe olayları sıralamak için bunlara muhtaç değildir, art arda gelen iki `-DI` sırayı kendisi kurar.

**Önce**

> Eve vardığımda kutuyu açtım. Kutuyu açtığımda içinden yanlış kablonun çıktığını gördüm. Mağazayı aradığımda kimse cevap vermedi.

**Sonra**

> Eve varınca kutuyu açtım, içinden yanlış kablo çıktı. Mağazayı aradım, kimse cevap vermedi.

**Kalır:** eş zamanlılığı, koşulu ve alışkanlığı taşıyan ulaç (`köprüden geçerken telefon çekmiyor`).

### Her cümlede küçük dönüş

`Ama` 4,0'dan 9,2'ye çıkıyor, edebî anlatıda 1,1. `Ama`, `Ve`, `Sonra`, `Şimdi` ile açılan cümle %6'dan %14'e çıkıyor. Yapay yazı her olayı küçük bir gerilimle kurar: beklenti, `ama`, dönüş. İnsan olayları `ve`, `bu` ve virgülle dizer, `ama`yı gerçekten ters giden şeye saklar.

**Önce**

> Erken kalkacaktım ama alarm çalmadı. Geç kaldım ama otobüsü yakaladım. Yağmur yağıyordu ama şemsiyem yoktu. Ama bunların hiçbiri keyfimi kaçırmadı.

**Sonra**

> Erken kalkacaktım, alarm çalmadı. Geç kaldım ama otobüsü yakaladım. Yağmur yağıyordu, şemsiyem yoktu. Hiçbiri keyfimi kaçırmadı.

**Kalır:** beklentiyi gerçekten bozan `ama` (`geç kaldım ama yakaladım`).

### Her şey ilk, tek ve en

`İlk kez`, `tek bir`, `tam da`, `en çok`, `sadece` kişisel yazıda 9,6'dan 21,5'e, blogda 8,6'dan 18,4'e çıkıyor, edebî anlatıda 7,2. `Küçük` metinlerin %8'inden %41'ine yükseliyor. Vurgu her cümleye dağılınca hiçbir şey öne çıkmaz.

**Önce**

> Tam da o sırada telefon çaldı. Tek bir cümle bile kuramadan hat kesildi. Sadece üç dakika sonra yeniden aradı ve özür diledi.

**Sonra**

> O sırada telefon çaldı. Bir cümle kuramadan hat kesildi. Üç dakika sonra yeniden aradı ve özür diledi.

**Kalır:** kapsamı bildiren sözcük (`yalnızca Android'de`), gerçek sıra (`ilk sürüm`), yazarın gerçek tercihi (`en sevdiğim albüm`). Bunlar vurgu değil bilgidir.

### `En çok sevdiğim şey` iskeleti

`En çok hoşuma giden şey`, `aradığım şey`, `canımı sıkan tek şey`. İnsan yazılarının %4'ünde, yapay yazıların %21'inde geçiyor. Cümle önce bir boşluk açar, sonra onu doldurur. Kuruluş İngilizce `what I liked most was` cümlesine benzer (çıkarım).

**Önce**

> En çok hoşuma giden şey bataryanın iki gün dayanması oldu. Beklemediğim şey ise fişinin kısalığıydı.

**Sonra**

> En çok bataryanın iki gün dayanması hoşuma gitti. Fişi beklediğimden kısaydı.

**Kalır:** okurun gerçekten sorduğu soruya verilen cevap, kaynakta kurulmuş karşıtlık (`aradığım telefon değil, şarj aletiydi`).

### Eşya konuşur, anlatıcı dinler

`Beni` ve `bana` 1.000 sözcükte 2,3'ten 6,6'ya çıkıyor. Asıl fark kimin konuştuğundadır. Bu sözcüklerin geçtiği cümleler okunup sınıflandı: insan yazılarında anlatıcıya bir şey yapan, cümlelerin %48'inde bir kişidir, %37'sinde eşya, olay ya da duygu. Yapay yazıda kişi %20'ye iner, eşya ve olay %72'ye çıkar. Klavye ritim gösterir, kitap sabır öğretir, koku çocukluğa götürür.

**Önce**

> Yeni klavye bana yazmayı yeniden sevdirdi. Tuşların sesi beni şaşırttı. Yerleşimi farklı olduğu için ilk hafta bana sabretmeyi öğretti.

**Sonra**

> Yeni klavyeyle yazmayı yeniden sevdim. Tuşların sesine şaşırdım. Yerleşimi farklı olduğu için ilk hafta sabretmeyi öğrendim.

**Kalır:** kişinin yaptığı (`annem bana sordu`), konusu gerçekten eşya olan cümle (`saat bana uyku puanı veriyor`), yazarın kendi benzetmesi.

### Cümle hep orta boyda

Yapay yazı uzun cümleyi de çok kısa cümleyi de azaltır. En uzun cümle ortalama 27,3 sözcükten 19,4'e, cümle boyu sapması 6,7'den 4,2'ye iniyor. Altı sözcük ve altındaki cümle %30'dan %21'e düşüyor.

**Önce**

> Otobüs Bolu'da bozuldu. Şoför bizi bir dinlenme tesisine indirdi. Orada üç saat yeni otobüsü bekledik. Yeni otobüs geldiğinde hava kararmıştı.

**Sonra**

> Otobüs Bolu'da bozuldu, şoför bizi bir dinlenme tesisine indirdi, orada üç saat yeni otobüsü bekledik. Geldiğinde hava kararmıştı.

Art arda gelen küçük olaylar tek cümlede akar, sonuç kısa kalır. Uzunluğu rastgele oynatma.

### Ad ve tarih yok

Özel ad 58,1'den 8,7'ye, rakam 21,1'den 1,0'a düşüyor. Yazıyla küçük sayı artıyor (2,5 → 8,6): `üç gün`, `kırk dakika`, `iki satır`. `Saatlerce`, `haftalarca`, `yıllardır` metinlerin %15'inden %41'ine çıkıyor. Model gerçek adı ve süreyi bilmediği için ya genel konuşur (`yakın bir arkadaşım`, `küçük bir kasaba`) ya da ad uydurur.

Kaynakta ad, tarih, fiyat, marka varsa genel söze çevirme. Yoksa uydurma. Yazma kipinde metnin dışında sor, düzenlemede eksikliği tek satırla bildir. **Kalır:** kaynağın bilerek adsız bıraktığı kişi.

### Olay var, yorum yok

Yüklemi `-DI` ile biten cümle %26'dan %42'ye çıkar, ad yüklemli ya da eksiltili cümle %39'dan %25'e iner. Yapay yazı olayı olaya ekler. İnsan arada durup fikrini söyler. Bu izin kanıtı ötekilerden zayıftır: insan yazıları olay anlatanlara daraltılınca fark kayboldu.

**Önce**

> Kulaklığı bir hafta kullandım. Sesini beğendiğimi hissettim. Fiyatının yüksek olduğunu düşündüm. Yine de aldığım için mutluluk duydum.

**Sonra**

> Kulaklığı bir hafta kullandım. Sesini beğendim, fiyatı yüksek. Yine de aldığıma sevindim.

`Hissettim`, `düşündüm`, `duydum` yargıyı olaya çeviriyordu. **Yapma:** kaynakta olmayan görüşü eklemek, `bence`yi ve çekinceyi silmek.

### Sarıldığı ve bıraktığı sözler

Samimi yazması istenen model yazı dilinin bağ sözcüklerini bırakır, belirsiz ve duygulu küçük sözlere sarılır.

| Bıraktığı | insan → yapay (metin) | Sarıldığı | insan → yapay (metin) |
|---|---|---|---|
| `ile` | %52 → %7 | `şey` | %44 → %77 |
| `olarak`, `olan` | %60 → %28 | `her` | %40 → %67 |
| `ancak`, `fakat` | %39 → %7 | `İlk` ile açılan cümle | %15 → %54 |
| `zaten`, `neyse`, `falan`, `bi` | %30 → %9 | `bile` | %17 → %42 |
| `yani` | %20 → %2 | `saatlerce`, `yıllardır` | %15 → %41 |
| `çok` (1.000 sözcükte) | 8,5 → 4,3 | `küçük` | %8 → %41 |
|  |  | `bazen` | %5 → %36 |
|  |  | `sanki` | %5 → %29 |
|  |  | `gibi geldi`, `gibi hissettim` | %2 → %16 |

İnsan aynı yazıda iki dili karıştırır: bir cümlede `ancak`, ötekinde `falan` vardır. Düz bağ sözcüklerinin (`ile`, `olarak`, `olan`, `ancak`, `fakat`, `yani`, `bu`) toplamı 32,3'ten 11,0'a iniyor, edebî anlatıda bile 20,1. Fark, insan tarafı olay anlatan yazılara daraltılınca da kalıyor. Bu iz için de kural önce korumadır.

**Kaynak**

> Telefonu iki yıl kullandım, ancak geçen ay ekranı kırıldı. Yani bir şikâyetim yoktu, kırılmasa değiştirmezdim. Kamerası ile aram pek iyi değildi, onun dışında çok sağlam bir cihazdı.

**Yanlış sonra**

> Bu telefonla tam iki yıl geçirdim ama geçen ay ekranı kırıldı. Aslında hiçbir şeyinden şikâyetçi değildim, kırılmasa değiştirmezdim. Bir tek kamerasıyla anlaşamadık, onun dışında bana hep güven verdi.

**Doğru sonra:** kaynak olduğu gibi kalır. Yanlış sürüm her sözü biraz daha "samimi" yapmış, `ancak`ı `ama`ya, `çok sağlam`ı `bana güven verdi`ye çevirmiş, `tam` ile `hiçbir şey`i eklemiştir.

`İle`, `olarak`, `ancak`, `çok` ve `yani` kişisel yazıda dolgu ya da çeviri kokusu sayılmaz. Sağ sütundaki sözler birikmişse kaynaktaki karşılığı yaz: `şey` yerine adını, `saatlerce` yerine süresini. **Yapma:** oranı yükseltmek için bağ sözcüğü ya da `yani` eklemek.

### Yan yol yok

Ayraç 1.000 sözcükte 4,8, yapay yazıda 0,0. Gülücük 1,7'ye karşı 0,0. İnsan laf arasına girer, konudan sapar, kendi sözünü düzeltir, takılır. İngilizce kurguda da alaycı ton %36'dan %13'e, kayıtlar arası gidip gelen söz varlığı %56'dan %19'a düşüyor.

Bu iz için kural korumadır. Düzenlerken şunu "dağınıklık" sayma:

> Paketi üçüncü kargo firması getirdi (öncekileri hiç anlatmayayım) ve komşuya bırakmış. Neyse, konu o değil.

`Neyse`, ayraç içi söz, gülücük ve yarım şaka yazarın sesidir. **Yapma:** metne yan yol ya da şaka eklemek.

### İzleri silerken giden ses

Kalıbı silmek tek başına insan sesi vermez, geriye daha düz bir metin kalabilir. Kör karşılaştırma bunu gösterdi (22 Aralık 2026). Claude Sonnet aynı blog yazısını üç `SKILL.md` sürümüyle dörder kez düzenledi, sürümü bilmeyen Claude Opus çiftleri karşılaştırdı.

| Düzenlemede | v0.4.1 ve v2 öncesi (8 metin) | v2.1 (4 metin) |
|---|---|---|
| açılış ve kapanış özdeyişi silindi | 8 | 4 |
| yazarın duygu cümlesi kaldı | 8 | 0 |
| olaydan çıkan düşünce kaldı | 6 | 0 |
| kaynaktan kalan sözcük | %73–84 | %54–68 |
| hakemin seçtiği (8 karşılaştırma) | 8 | 0 |

Tek metin sınandı ve insan okur yoktu, bu yüzden oranlar eşik değildir ([Kör A/B ölçümü](../evals/README.md#v041-v2-öncesi-ve-v21)). Dört yeni blog metninde hakem tercihi bu kadar ayrışmadı: v2.1, v0.4.1'e 3–5 yenildi. Düşünceyi tutan v2.1.1 de yanında yapay kalıbı bıraktığı yerde çift kaybetti ([yinelenen ölçüm](../evals/README.md#v211-ve-yinelenen-ölçüm)). Kalıpla birlikte en kolay şunlar gider:

| Giden | Neden gider | Nasıl kalır |
|---|---|---|
| duygu cümlesi (`ellerim titriyordu`) | beden listesinde görünür | tek belirti yığın değildir |
| olaydan çıkan düşünce | kapanış dersi sanılır | sarmalayıcısı atılır, kendisi yalın sözle kalır |
| düz yargı (`En kötüsü düzensizlikti`) | ders cümlesiyle karıştırılır | ders her yazıya, yargı yalnız bu yazıya uyar |
| yinelenen ana sözcük (`ilk hatam`, `ikinci hatam`) | aynı sözcük tekrar sanılır | yazının omurgası olan sözcük kalır |
| `bu`, `ancak`, `yani` | dolgu listesinde görünür | önceki cümleye bağlıyorsa kalır |
| uzun cümle | akıcılık için bölünür | tek ilişki taşıyorsa bölünmez |

Düzenlemeden sonra `--kaynak` ile iki sürümü karşılaştır. Araç önce karşılığı kalmayan kaynak cümlelerini ve eksilen duygu sözlerini sıralar: aralarında duygu, yargı, düşünce ya da tek sonuç varsa geri koy. Ardından ölçülere bakar, birinde "yapay zekâ yönüne taşıdı" diyorsa kaynağın o cümlesine dön. Oran yalnız metin kısaldığı için yükseldiyse araç bunu ayrıca söyler, orada iş yoktur.

**Düzenleme malzeme getirmez.** Kaynak yapay üretimse ve ad, tarih, sayı taşımıyorsa metin düzenlemeyle kişisel olmaz. Altı yazılık denemede paragraf dengesi, işaret eden `o` ve aydınlanma sözü insana yaklaştı, ad, sayı, yineleme ve bağ sözcüğü yerinde kaldı ([Ton örnekleri](ton-ornekleri.md#ne-değişti-ne-değişmedi)). Eksikliği metnin dışında tek satırla bildir.

## Tavır: sözcük değil duruş

"Daha samimi yap" isteğine ilk akla gelen çare metne `işte`, ünlem ve övgü serpmektir. Ölçüm bunu desteklemiyor: çekince, övgü, yergi, soru ve ünlem iki tarafta birbirine yakındır. Konuşma sözcüğü insanda daha çoktur, ama fark eşiğin altındadır ve birkaç sözden gelir (`yani`, `zaten`). Yazarın ağzından çıkmışsa kalır, çıkmamışsa eklenmez.

| Ölçüt olmayan | kişisel (insan → yapay) | AUC | blog (insan → yapay) | AUC |
|---|---|---|---|---|
| konuşma sözcüğü (`yani`, `işte`, `zaten`, `neyse`) | 5,9 → 3,2 | 0,42 / 0,37 | 5,1 → 3,1 | 0,42 / 0,45 |
| çekince (`sanırım`, `belki`, `bence`) | 3,9 → 3,3 | 0,47 / 0,60 | 2,6 → 1,7 | 0,41 / 0,60 |
| olumlu yargı (`güzel`, `harika`, `keyifli`) | 6,2 → 6,8 | 0,59 / 0,51 | 4,5 → 2,8 | 0,42 / 0,51 |
| olumsuz yargı (`kötü`, `berbat`, `maalesef`) | 3,3 → 4,2 | 0,54 / 0,64 | 2,2 → 2,9 | 0,55 / 0,63 |
| benzetme (`gibi`, `sanki`, `adeta`) | 5,3 → 7,9 | 0,64 / 0,58 | 4,8 → 4,5 | 0,50 / 0,47 |
| soru cümlesi (% cümle) | 2,7 → 1,0 | 0,43 / 0,53 | 2,4 → 3,0 | 0,54 / 0,65 |
| ünlem cümlesi (% cümle) | 0,8 → 0,7 | 0,48 / 0,53 | 0,7 → 0,4 | 0,48 / 0,49 |

Fark, yazarın okura karşı duruşundadır.

- **Öğüt.** Blogda okura seslenen biçim (`sen`, `siz`, `-sIn`) 7,7'den 15,9'a çıkıyor. İnsan ne yaptığını ve ne olduğunu yazar, yapay yazı okura ne yapacağını söyler.
- **Selam ve veda.** İnsan kişisel yazılarının %10'u selamla açılır, %23'ü vedayla, teşekkürle ya da çağrıyla kapanır. Yapay yazıda %2 ve %8. Yazarın kendi selamı sızıntı değildir, silinmez.
- **Kendine dönüklük.** `Kendime`, `kendimi` kişisel yazıda 1,7'den 4,7'ye çıkıyor, `biz` ve birinci çoğul yüklem 16,5'ten 6,5'e iniyor. İnsan yazısında daha çok başkaları vardır.
- **Kılavuzda ters yön.** Teknik belgede insan yazar okura `siz` diye seslenir (9,5), yapay metin edilgene ve geniş zamana kaçar (0,6).

**Önce**

> Bisikletimi kapının önünde kilitsiz bıraktım ve sabah yerinde yoktu. O günden beri iki kilit kullanıyorum. Sen de bisikletini sakın kilitsiz bırakma, çünkü bir dakika bile yeter. Unutma, önlem almak pişman olmaktan her zaman iyidir.

**Sonra**

> Bisikletimi kapının önünde kilitsiz bıraktım, sabah yerinde yoktu. O günden beri iki kilit kullanıyorum, sen de kilitsiz bırakma.

Çağrı yazarındır, bir kez kaldı. Gerekçesi ile özdeyişi olayın söylediğini yineliyordu. **Kalır:** kılavuz adımı, mektubun muhatabı, yazarın açık çağrısı (`deneyen varsa yazsın`).

## Zaman eki katmanı

Anlatı tek zamanlı değildir. Edebî metinlerde yüklemlerin yalnız %22'si `-DI`'dır, gerisi artalan, alışkanlık ve yorumdur. Yapay kişisel yazıda `-DI` %42'ye çıkar. Yapay haberde olaydan önce olmuş işi bildiren `-mIştI` %5,9'dan %0,5'e düşer, artalan ana çizgiye katılır.

Eki metindeki zaman sözü seçtirir. İşlevler, Türkçe öykülerde ekleri inceleyen Kaygısız'la (2024) uyumludur: `-DI` ön planı taşır, `-mIştI` olay çizgisi açılmadan artalanı verir, `-Iyordu` çizgi açıldıktan sonra durumu anlatır, `-ArdI` alışkanlık bildirir.

| Metinde | Ek | Örnek |
|---|---|---|
| olay çizgisi, art arda işler | `-DI` | `Kapıyı açtı, içeri girdi.` |
| `bir gün önce`, `daha önce`, `çoktan` | `-mIştI` | `Raporu bir gün önce göndermişti.` |
| `o sırada`, `hâlâ`, `bir yandan` | `-Iyordu` | `Yağmur hâlâ yağıyordu.` |
| `her sabah`, `genelde`, geçmişte alışkanlık | `-ArdI` | `Her sabah dokuzda gelirdi.` |
| duyulan, sonradan anlaşılan | `-mIş` | `Bizden önce aramışlar.` |
| anlatıcının bugünkü yorumu, genel geçer söz | `-Ir`, `-Iyor`, ad yüklemi | `Bu kapı kışın şişer.` |

**Önce**

> Toplantı başladı. Ayşe raporu bir gün önce gönderdi, kimse okumadı. Ayşe konuştu, biz not aldık. Her toplantıda böyle oldu.

**Sonra**

> Toplantı başladı. Ayşe raporu bir gün önce göndermişti, kimse okumamıştı. Ayşe konuştu, biz not aldık. Her toplantıda böyle olurdu.

`Bir gün önce` önceliği, `her toplantıda` alışkanlığı gösteriyor, iki ek oradan geldi. `Konuştu` ve `aldık` için dayanak yok, kaldılar. **Yapma:** çeşitlilik için ek değiştirmek. Ayrıntı: [Geçmiş içinde zaman ilişkileri](zamansal-ankraj-ve-rapor-kipi.md#geçmiş-içinde-zaman-ilişkileri), türlere göre dağılım: [Ek seçimi ölçümü](zamansal-ankraj-ve-rapor-kipi.md#ek-seçimi-ölçümü).

`ses-profili.py metin.md --tur kişisel --zaman` her cümlenin ekini sırayla yazar. "Zaman eklerini düzelt" dendiğinde önce bu haritaya bakın.

## Öykü ve kurgu

İngilizcede 10.239 insan öyküsü ile beş modelin 51.336 öyküsü karşılaştırıldı (StoryScope, Russell ve ark. 2026). Aşağıdaki oranlar, yayımlanan özellik tablosundan bu depo için sayıldı ([`storyscope-ozeti.csv`](storyscope-ozeti.csv)). Etiketleri insan değil bir model verdi.

| İngilizce kurguda | insan | yapay |
|---|---|---|
| duygu çoğunlukla beden duyumu ve eğretilemeyle verilir | %39 | %81 |
| duygu çoğunlukla adıyla verilir | %29 | %8 |
| duygu çoğunlukla davranışla verilir | %33 | %11 |
| anlatıcı temayı, dersi ya da olayın anlamını açıkça söyler | %52 | %76 |
| başkişi olgunlaşarak ya da aydınlanarak değişir | %44 | %68 |
| olay içsel bir kavrayışla çözülür | %27 | %47 |
| kurulan beklenti karşılanır | %53 | %73 |
| baskın ton alaycı ya da iğneleyici | %36 | %13 |
| baskın ton içten ya da lirik | %40 | %71 |
| söz varlığı kayıtlar arasında gidip gelir | %56 | %19 |
| marka ya da popüler kültür adı geçer | %41 | %14 |
| başka bir yapıt ya da kişi adıyla anılır | %50 | %27 |
| mekân kokuyla kurulur | %57 | %82 |
| diyalog temayı tartışır | %34 | %59 |
| yan olay yok | %58 | %79 |
| yedi ya da daha çok adlı kişi | %35 | %16 |
| başkişiye karşı tutum ahlakça karışık | %58 | %38 |
| birkaç cümleye yayılan eğretileme | %40 | %83 |

Türkçede ölçülmüş bir öykü derlemi yok, ama iki nitel çalışma aynı yeri gösteriyor. Dervişcemaloğlu ve Yılmaz (2025a) ChatGPT'ye Türkçe komutla yazdırılan 20 anlatının çoğunun istenmediği hâlde olumlu duygu, öğüt ya da hayat dersiyle bittiğini, mekânın işlevsiz arka plan kaldığını ve kişilerin sesinin birbirinden ayrılmadığını bildirir. Aynı yazarlar (2025b) anlatıcı ile kişinin sesini iç içe geçiren serbest dolaylı söylemi 20 metnin 10'unda, tek tük cümlelerde bulur. İngilizcede model öyküleri tekdüze olumlu ve gerilimsizdir (Tian ve ark. 2024).

**Yazarken** (kullanıcı öykü istediğinde):

- Tema söylenmez. Diyalogda da söylenmez, kişiler isteklerini konuşur.
- Herkes aynı düzgün cümleyle konuşmaz. Yaş, yer ve iş konuşmada duyulur.
- Yer adıyla ve işleviyle vardır: kapı şişer, otobüs gelmez, asansör üçte kalır.
- Bir beklenti boşa çıkar, bir soru açık kalır. Kişi olgunlaşmak zorunda değildir.
- Duygu adıyla ya da davranışla verilir. Aynı eğretileme metni baştan sona taşımaz.

**Düzenlerken** olay sırası, bakış açısı ve son değişmez ([Kenar türler › Edebî ve anlatı metni](kenar-turler.md#edebî-ve-anlatı-metni)). Yazarın kurduğu atmosfer, yineleme ve ders ona aittir.

## Yazma kipi: nottan anlatıya

Kullanıcı birkaç not verip anı, gönderi ya da konuşma metni istediğinde iz en kolay ilk taslakta oluşur, çünkü boşluğu hazır sahne doldurur.

1. Notlardaki adı, günü, yeri, sayıyı ve aksayan şeyi say. Metnin malzemesi bunlardır.
2. Olayla aç. Hava, sabah ve kahve notta yoksa metinde de yoktur.
3. Duyguyu kullanıcı yazdıysa yaz. Yazmadıysa yaşantı uydurma.
4. Dokuyu ilk taslakta kur: ana sözcüğü yinele, küçük işleri tek uzun cümlede bağla, önemsiz kısmı tek cümleyle geç, samimi olsun diye `ile`, `ancak`, `bu yüzden`den kaçma. İnsan yazısı bu dördünde ayrılır, paragraf dengesi dışındakiler düzenlemeyle sonradan gelmez.
5. Notun bilgisini al, dilini bırak. Eksik eylemi, eki ve bağı aşağıdaki tablodaki gibi tamamla.
6. Notların sırasını koru. En sevilen şey, söylenen söz ya da aksama hangi olayın yanındaysa orada anlatılır.
7. Not nerede bitiyorsa orada bitir.
8. Blog yazısına olayı söyleyen kısa bir başlık koy, kullanıcı yalnız gövde istediyse koyma.
9. Eksik ayrıntı metni engelliyorsa metinden sonra `---` ile tek soru sor. Notta açık olanı sorma.

| Notta | Metinde | Tamamlanan |
|---|---|---|
| `12 kutu, 3'ü kırık` | 12 kutudan 3'ü kırık çıktı. | sayının eylemi |
| `resme ara vermedim, ayda 2 tuval` | Resme ara vermedim, ayda 2 tuval bitiriyorum. | sayının eylemi |
| `yağmur başladı, içeri kaçtık` | Yağmur başlayınca içeri kaçtık. | iki olayın bağı |
| `ilk gün 40 dk sürdü. sonra 25` | İlk gün 40 dakika sürdü, sonra süreyi 25'e indirdim. | önceki değer |
| `usta baktı, kayış kopuk` | Usta baktı, kayış kopmuş. | duyulanın eki |

Tamamlanan yalnız dil bilgisidir. Nedeni, duyguyu ve yargıyı not söylemediyse metin de söylemez.

**Not**

> 12 ekim paz, Defne'yle Ayvalık. tekne turu iptal, rüzgâr. 2 tost 1 ayran. dönüş otobüsünde klima bozuk, 3 saat

**Metin**

> **Teknesiz Ayvalık**
>
> 12 Ekim Pazar günü Defne'yle Ayvalık'a gittik. Tekne turu rüzgâr yüzünden iptal oldu. 2 tost yiyip 1 ayran içtik, dönüşte kliması bozuk otobüste 3 saat yol gittik.

Notta olmayan hayal kırıklığı, manzara ve kapanış dersi yazılmadı. Kullanıcı daha uzun metin istiyorsa malzeme istenir, dolgu eklenmez.

## Türlere göre ton

| Tür | Kulağa yapay gelen | insan → yapay |
|---|---|---|
| akademik | Her özet `sonuç olarak` ile kapanır, her bulgu `-mIştIr` ya da `-mAktAdIr` ile bildirilir, ad ve sayı azalır, sıralama üçe tamamlanır | `sonuç olarak` geçen özet %3 → %74, `-mIştIr` %43,1 → %56,5, `-mAktA` %20,2 → %30,3, özel ad 65,8 → 25,9, `X, Y ve Z` 12,5 → 25,3 |
| haber | Haber öykü gibi sahnelenir (`sabah saatlerinde`), artalan ana olaya katılır | sahne 3,3 → 13,8, ilk cümlede zaman sözü %14 → %47, `-mIştI` %5,9 → %0,5, `-DI` %59,6 → %75,0, düz bağ sözcüğü 23,5 → 13,9 |
| blog | Okura akıl verir, karşıtlık kurar, iki noktayla merak uyandırır, her cümle ulaçla açılır | seslenme 7,7 → 15,9, `X değil, Y` 0,3 → 2,7, cümle içinde iki nokta 3,5 → 8,0, `ilk`–`tek`–`en` 8,6 → 18,4, zaman ulacı 7,3 → 15,3 |
| teknik | Her cümle geniş zamanla biter, `ve` çoğalır, `bu`, `ile`, `ancak`, okura seslenme, ad yüklemi ve `-DIr` azalır | `-Ir` %34,1 → %67,6, `-DIr` %15,7 → %3,6, `ve` 23,1 → 36,8, seslenme 9,5 → 0,6, düz bağ sözcüğü 43,3 → 22,1 |
| hukuk | Uzun hüküm cümlesi orta boya iner | en uzun cümle 63,5 → 32,5 sözcük |

Haber, rapor ve makalede çare aynıdır: kaynağın sayısı, adı ve artalanı yerinde kalır, sahne eklenmez. Kişisel yazının yan yolu ve şakası bu türlere taşınmaz.

## Veri ve yöntem

**Kişisel yazı.** İnsan tarafı 185 blog yazısıdır. GitHub'daki 31 kişisel blogdan alındı, hepsi 30 Kasım 2022'den eskidir, yazar başına en çok 12 yazı girdi. Adresleri, sürümleri ve özetleri [`blog-kaynaklar.csv`](blog-kaynaklar.csv) dosyasındadır. Metinler depoya konmadı, `scripts/blog-derlemi.py indir` aynı kümeyi yeniden kurar. Yapay taraf yontu-derlem'in 350 kişisel blog cevabıdır: 50 istem, yedi model (Claude Opus 5.5, GPT-6.2 Sol, Gemini 3.8 Flash, DeepSeek V4 Pro, Qwen4 Max, Mistral Large 4, Grok 4.7).

**Öykü tabanı.** Kamu malı 58 metin: Ömer Seyfettin, Kenan Hulusi Koray ve Sabahattin Ali. Yapay öykü karşılığı yoktur. Bu sütun, kişisel yazıda iz sayılan özelliğin edebî anlatıda olağan olup olmadığını gösterir.

**Ölçü.** Yöntem [İnsan–yapay zekâ ölçümü](insan-yz-olcumu.md#veri-ve-yöntem) ile aynıdır. Kişisel yazıda insan metinleri yazara göre, yapay metinler isteme göre bölündü: ayrılmış bölmedeki yazarları ve istemleri ölçütü seçen bölme görmedi. Paragraf ve kapanış ölçüleri metnin bütününden, ötekiler ilk 174 sözcükten alındı. Bu dosyadaki sayılar [`insan-yz-olcumu.csv`](insan-yz-olcumu.csv), [`sayim-olcumu.csv`](sayim-olcumu.csv) ve [`yuklem-eki-olcumu.csv`](yuklem-eki-olcumu.csv) dosyalarından gelir.

**Bağımsız olmayan ölçüler.** İşaret eden `o`, `ilk`–`tek`–`en` vurgusu, `ama`, düz bağ sözcüğü, `beni`–`bana` ve sözcük tablosundaki satırlar metinler okunduktan ve sözcük oranları iki bölmede tarandıktan sonra eklendi. Ayrılmış bölme bunlar için bağımsız sınama değildir. Dayanakları farkın büyüklüğüdür, ölçüt olanlar yedi modelin yedisinde aynı yöndedir. `Şey` önce konuşma sözcükleri arasında sayılıyordu. Tek başına ters yönde çıktığı için o listeden ayrıldı.

**Elle sınıflama.** `Beni` ya da `bana` geçen cümlelerde özneyi, bu depoyu düzenleyen ajan tek okumada kişi, eşya ya da olay ve belirsiz diye ayırdı: insan yazılarındaki 75 cümlenin tümü, yapay yazılardaki 378 cümleden rastgele 100'ü. İkinci okuyucu yoktur, oranlar kaba sayılmalıdır.

**Sağlamlık.** Yapay tarafta yalnız teknik konulu istemler (yazılım, sunucu, sunum) bırakıldığında bütün ölçütler yönünü korudu. İnsan tarafında yalnız geçmiş zaman ağırlıklı 56 yazı bırakıldığında ad yüklemi dışındakiler korudu, ad yüklemi farkı kayboldu (AUC 0,50): o fark, insan yazılarının daha az olay anlatmasından gelir. Otel yorumunda (MAiDE-up, GPT-4) yineleme, cümle boyu, zaman ulacı ve adı konmuş duygu aynı yönde çıktı. Sahne, beden, aydınlanma, `o`, `ilk`–`tek`–`en`, `ama` ve düz bağ sözcüğü orada ayırmadı ya da ters çıktı (GPT-4 `ile`, `olarak`, `ancak` sözcüklerini insandan çok kullanıyordu): bunlar anlatının ve 2026 modellerinin izidir, her metne taşınmaz.

## Ölçüm

AUC, rastgele bir yapay metnin değerinin rastgele bir insan metnininkinden büyük olma olasılığıdır (0,5 fark yok). Tablodaki özelliklerin hepsi ölçüttür: fark iki bölmede de aynı yöndedir ve en az beş model ailesinde görülür.

| Özellik | insan | yapay | AUC (geliştirme / ayrılmış) | model ailesi | öykü (insan) |
|---|---|---|---|---|---|
| paragraf boyu oynaklığı (%) | 63,1 | 21,4 | 0,04 / 0,02 | 7/7 | 114,5 |
| tek cümlelik paragraf (%) | 21,5 | 0,4 | 0,16 / 0,12 | 7/7 | 39,2 |
| sahne ve duyu sözcüğü (1.000 sözcükte) | 4,8 | 32,8 | 0,91 / 0,93 | 7/7 | 17,0 |
| içerik kökü yinelemesi (%) | 16,0 | 7,2 | 0,08 / 0,06 | 7/7 | 10,8 |
| düz bağ sözcüğü (`ile`, `olarak`, `olan`, `ancak`, `yani`, `bu`) (1.000 sözcükte) | 32,3 | 11,0 | 0,14 / 0,11 | 7/7 | 20,1 |
| sıradan sözcük (`konu`, `şekil`, `ilgili`, `bazı`, `sebep`) (1.000 sözcükte) | 47,3 | 24,3 | 0,17 / 0,17 | 7/7 | 46,1 |
| işaret eden `o` (`o eski kasa`, `o an`) (1.000 sözcükte) | 2,6 | 13,4 | 0,84 / 0,91 | 7/7 | 2,4 |
| özel ad (1.000 sözcükte) | 58,1 | 8,7 | 0,14 / 0,10 | 7/7 | 38,0 |
| rakam (1.000 sözcükte) | 21,1 | 1,0 | 0,13 / 0,09 | 7/7 | 1,7 |
| `-DIğIndA`, `-IncA`, `-ken` ulacı (1.000 sözcükte) | 8,2 | 21,1 | 0,85 / 0,83 | 7/7 | 3,9 |
| tekleme ve üstünlük (`ilk`, `tek`, `tam`, `en`, `sadece`) (1.000 sözcükte) | 9,6 | 21,5 | 0,83 / 0,82 | 7/7 | 7,2 |
| bedene yazılmış duygu (`kalbim`, `içim`, `nefes`) (1.000 sözcükte) | 1,2 | 10,9 | 0,83 / 0,81 | 7/7 | 3,4 |
| cümle uzunluğu sapması (sözcük) | 6,7 | 4,2 | 0,18 / 0,22 | 7/7 | 7,1 |
| en uzun cümle (sözcük) | 27,3 | 19,4 | 0,22 / 0,23 | 7/7 | 28,1 |
| `ama` bağlacı (1.000 sözcükte) | 4,0 | 9,2 | 0,76 / 0,77 | 7/7 | 1,1 |
| anlatıcı nesne (`beni`, `bana`) (1.000 sözcükte) | 2,3 | 6,6 | 0,72 / 0,76 | 7/7 | 3,6 |
| `ve` bağlacı (1.000 sözcükte) | 17,5 | 10,5 | 0,32 / 0,29 | 6/7 | 12,8 |
| adı konmuş duygu (`mutlu`, `korktum`, `hissettim`) (1.000 sözcükte) | 6,3 | 14,6 | 0,76 / 0,87 | 7/7 | 5,3 |
| aydınlanma sözü (`fark ettim`, `anladım`, `meğer`) (1.000 sözcükte) | 1,4 | 6,2 | 0,74 / 0,78 | 7/7 | 0,7 |
| `Ama`, `Ve`, `Sonra`, `Şimdi` ile açılan cümle (%) | 5,7 | 14,0 | 0,79 / 0,73 | 7/7 | 7,0 |
| noktalı virgül (1.000 sözcükte) | 2,3 | 6,9 | 0,73 / 0,72 | 7/7 | 7,4 |
| zaman ya da sıra sözüyle açılan paragraf (%) | 4,2 | 27,4 | 0,72 / 0,71 | 7/7 | 3,1 |
| ayraç (1.000 sözcükte) | 4,8 | 0,0 | 0,28 / 0,30 | 7/7 | 0,2 |
| yazıyla küçük sayı (1.000 sözcükte) | 2,5 | 8,6 | 0,70 / 0,69 | 7/7 | 12,3 |
| kapanışta ders ya da genelleme (% metin) | 28,1 | 66,9 | 0,70 / 0,67 | 7/7 | 19,0 |
| ad yüklemli ya da yüklemsiz cümle (%) | 38,7 | 25,4 | 0,27 / 0,35 | 7/7 | 39,8 |
| `X değil, Y` karşıtlığı (1.000 sözcükte) | 0,6 | 2,5 | 0,63 / 0,62 | 7/7 | 0,8 |

İki okuma notu. **Öykü sütunu** bir savunma sınırıdır: sahne sözcüğü ve yazıyla sayı edebî anlatıda da yüksektir, orada tek başına iz sayılmaz. Paragraf eşitliği, nostaljik `o`, `ilk`–`tek`–`en`, aydınlanma sözü, ulaçla açılış ve kapanış dersi edebî anlatıda da düşüktür, düz bağ sözcüğü orada da yüksektir. **Birinci kişi yüklemi** tabloya girmedi, çünkü istem onu istiyordu.

Ayrılmış bölmede en az üç özelliği insan aralığının dışında kalan metin oranı insanda %6, yapay yazıda %99 çıktı. Bu, tek metin için yazar hükmü vermeye yetmez.

## Model farkları

Aynı istemde modeller aynı izi eşit bırakmaz (kişisel yazı, model başına 50 metin).

| | Claude Opus 5.5 | GPT-6.2 Sol | Gemini 3.8 Flash | DeepSeek V4 Pro | Qwen4 Max | Mistral Large 4 | Grok 4.7 | insan |
|---|---|---|---|---|---|---|---|---|
| kapanış dersi (% metin) | 68 | 34 | 80 | 82 | 58 | 86 | 60 | 28 |
| sahne sözcüğü (1.000'de) | 31 | 40 | 29 | 21 | 38 | 32 | 39 | 5 |
| bedene yazılmış duygu (1.000'de) | 10 | 4 | 14 | 11 | 10 | 17 | 11 | 1 |
| adı konmuş duygu (1.000'de) | 15 | 7 | 18 | 19 | 12 | 18 | 13 | 6 |
| işaret eden `o` (1.000'de) | 10 | 9 | 22 | 12 | 12 | 19 | 10 | 3 |
| `ilk`, `tek`, `en` (1.000'de) | 20 | 20 | 24 | 21 | 22 | 23 | 21 | 10 |
| çay ya da kahve (% metin) | 64 | 70 | 56 | 24 | 56 | 40 | 46 | 3 |
| `itiraf` (% metin) | 42 | 2 | 14 | 20 | 10 | 12 | 0 | 0 |
| `sanki` (% metin) | 18 | 18 | 30 | 32 | 18 | 64 | 20 | 5 |
| `küçük` (% metin) | 56 | 32 | 32 | 22 | 38 | 32 | 72 | 8 |

GPT-6.2'de ders ve beden az, sahne çoktur. Claude itiraf eder ve kahve demler. Gemini `hissettiğim o` der ama `ancak`ı bırakmaz. Mistral `sanki`ye, Grok `küçük`e sarılır. Bir modelin izini temizleyen liste ötekinde yetmez, bu yüzden kural sözcüğe değil işleve bakar.

## Sınırlılıklar

- İnsan yazıları yazılımla ilgilenen kişilerin bloglarından gelir. Başka çevrelerin kişisel yazısı ölçülmedi.
- Yapay yazılar tek istemle, 120–280 sözcük sınırıyla üretildi. Paragraf eşitliğinin bir bölümü bu sınırdan gelebilir. Aynı yön, uzunluğu başka olan haber, blog ve hukuk metninde de var.
- Öykü tabanı 1910–1943 arasındandır, dili bugünkü blogdan uzaktır.
- Sözcük listeleri elle yazıldı. Eğretilemeyi, alayı ve özgünlüğü saymazlar. Devrik cümle sayılmadı, çünkü biçim örüntüsüyle güvenilir bulunamıyor (UD ağaç bankalarında duyarlılık 0,2–0,4).
- İzi az metin daha iyi metin demek değildir. İlk kör karşılaştırmada blog yazısının izi en az düzenlemesi en az beğenilendi. Türkçe okurlar yapay öyküyü güvenilir biçimde ayıramıyor (Tunç 2026). Amaç dedektörü geçmek değil, metni yazarına geri vermektir.

## Kaynaklar

- Kişisel yazı ve öykü kümesi: [`blog-kaynaklar.csv`](blog-kaynaklar.csv), `scripts/blog-derlemi.py`.
- `senrecep/yontu-derlem`, `tr/karsi-blog-kisisel` (CC BY 4.0). https://github.com/senrecep/yontu-derlem
- Ignat O., Xu X., Mihalcea R. (2025). MAiDE-up. *Findings of NAACL 2025*, 1636–1653. https://aclanthology.org/2025.findings-naacl.88/
- Russell J., Rajendhran R., Pham C. M., Iyyer M., Wieting J. (2026). StoryScope: Investigating idiosyncrasies in AI fiction. https://arxiv.org/abs/2604.03136, veri: https://github.com/jenna-russell/storyscope (MIT).
- Tian Y. ve ark. (2024). Are Large Language Models Capable of Generating Human-Level Narratives? EMNLP 2024. https://arxiv.org/abs/2407.13248
- Chakrabarty T., Laban P., Wu C.-S. (2025). Can AI writing be salvaged? CHI 2025. https://arxiv.org/abs/2409.14509. Yazarlar klişeyi, gereksiz açıklamayı ve süslü düzyazıyı profesyonel yazarların düzelttiği kusurlar arasında sayar.
- Dervişcemaloğlu B., Yılmaz E. Ö. (2025a). ChatGPT'nin Kurgusal Anlatı Üretme Yeterliliği Üzerine Bir İnceleme. *Söylem Filoloji Dergisi* 10(1), 10–31. https://doi.org/10.29110/soylemdergi.1611326
- Dervişcemaloğlu B., Yılmaz E. Ö. (2025b). ChatGPT'nin Ürettiği Kurgusal Anlatılarda Serbest Dolaylı Söylemin Kullanımı. *Hikmet* 11(23), 670–689. https://doi.org/10.28981/hikmet.1736920
- Kaygısız Ç. (2024). Anlatı Metinlerinde Zamansal Değişkenler ve Metinsel İşlevleri. *AÜSBD* 24(1), 247–264. https://dergipark.org.tr/tr/pub/ausbd/article/1340034
- Tunç G. (2026). Öykü Yazarı Olarak Yapay Zekâ. *Folklor/Edebiyat* 32(126), 459–482. https://doi.org/10.22559/folklor.5014
