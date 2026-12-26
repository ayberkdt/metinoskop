# Metinoskop sözlük verisi

Bu klasör `scripts/sozluk.py`'nin okuduğu veriyi tutar. Komutlar ve düzenlemedeki sınırlar [`references/sozluk.md`](../references/sozluk.md) dosyasındadır.

- [Dosyalar](#dosyalar)
- [Kullanım derlemi](#kullanım-derlemi)
- [Terim tablosu nasıl kuruldu](#terim-tablosu-nasıl-kuruldu)
- [Yazım katmanı](#yazım-katmanı)
- [Türetim ağı nasıl kuruldu](#türetim-ağı-nasıl-kuruldu)
- [Türetme motoru nasıl çalışır, nasıl sınandı](#türetme-motoru-nasıl-çalışır-nasıl-sınandı)
- [Yeniden üretmek](#yeniden-üretmek)
- [`dlt.csv` alanları](#dltcsv-alanları)

## Dosyalar

| Yol | İçerik |
|---|---|
| `kaynaklar.csv` | Her kaynağın adı, lisansı, adresi, okunma tarihi, ham dosyanın SHA-256 özeti (ilk 16 hane), atfı ve yapılan değişiklik |
| `LISANSLAR.md` | Kaynak lisanslarının gerektirdiği atıf ve bildirimler |
| `veri/turkce.tsv.gz` | 22.996 çağdaş Türkçe madde: tür, çekim, İngilizce anlam, eş ve zıt anlamlı, başka yazım, köken dili, köken, Zipf sıklığı |
| `veri/tarihsel.tsv.gz` | 12.885 tarihsel biçim: dil kodu, özgün yazı, çeviriyazı, anlam |
| `veri/osmanlica.tsv.gz`, `veri/ana-turkce.tsv` | Osmanlı Türkçesi (2.501) ve Ana Türkçe (260) maddeleri |
| `veri/dlt.csv` | Dîvânu Lugâti't-Türk seçkisi, 760 kayıt (sekiz makaleden) |
| `veri/turk-dilleri.tsv.gz` | 254 temel kavramın 32 Türk dilindeki karşılığı ve kökdeşlik sınıfı |
| `veri/macarca.tsv` | Macarcadaki 512 Batı Eski Türkçesi alıntısı |
| `veri/kokler.tsv.gz` | 29.180 kök: tür ve köke bağlı ses davranışı |
| `veri/kullanim.tsv.gz` | 26.420 sözcüğün yedi türdeki sıklığı (milyonda), yapay metindeki katı ve 2024 sonrası değişimi |
| `veri/esdizim.tsv.gz` | 133.108 sözcük çifti: ad + eylem, sıfat + ad, ad tamlaması, belirteç, derece; geçtiği biçim (`hoşuna gitmek`), birliktelik gücü ve türlere göre sayısı |
| `veri/istem.tsv.gz` | 1.739 eylemin aldığı hâl ekleri ve ilgeçler, oranlarıyla |
| `veri/sifat-istem.csv` | 178 sıfat, ad ve ilgeç: tümlecini hangi hâlde istediği (`bağımlı` -A, `bağımsız` -DAn, `ilgili` -lA), o hâldeki ve bütün kullanım sayısı, örnekleri |
| `veri/ozel-ad.tsv.gz` | 4.778 özel ad ve kısaltma: hangi eki aldığı (`Google'ın`, `NATO'nun`, `Boğaziçi'nin`), kesmeden sonraki kaç ekten bilindiği ve kaçının uyduğu |
| `veri/taniksiz.tsv.gz` | 13.003 ad + eylem çifti: iki sözcük de sık, birlikte beklenenden çok az görülüyor |
| `veri/yakin.tsv.gz` | 15.845 yakın anlamlı çift: ortak İngilizce karşılık ve bağlam benzerliği |
| `veri/terimler.tsv.gz` | 131.809 İngilizce–Türkçe terim çifti: makale ve tez cümlesi sayısı, payı, alanı, özel ad ve kısaltmanın metindeki yazılışı |
| `veri/yazim.csv` | 977 çift: ikinci yazım ya da sık yanlış (`metod`, `hammadde`, `yeralmak`, `bir çok`), TDK yazımı (`metot`, `ham madde`, `yer almak`, `birçok`) ve ikisinin derlemdeki sayısı |
| `veri/cekim.csv` | 179 madde: kök dizininin ya da genel kuralın yanlış çektiği sözcükler (`ritim` → `ritmi`, `binbaşı` → `binbaşıyı`) ve iki biçimi de yaşayanlar (`bloğu`, `bloku`), her satırda dayanağı |
| `veri/turetim.tsv.gz` | 17.206 türemiş ve birleşik sözcük: tabanı, eki, dayanağı |
| `veri/ekler.csv` | 74 yapım eki: tabanı, işlevi, kurduğu kavram, sınırı, işlekliği |
| `veri/ogeler.csv` | 57 yabancı öge (`-able`, `inter-`): Türkçe yolu, uyarısı, Türkçe kurulma payı |
| `veri/niteleyici.csv` | 94 kuruluş: `X-based`, `X-free`, `X-resistant` türünden ardıl niteleyicinin Türkçesi, sıfatın istediği ek, kaç terimde yazıldığı |
| `veri/kaliplar.csv` | 323 ek zinciri: hangi taban türünden, hangi kavram için, kaç terim kurmuş |
| `veri/tamlama.csv` | 308 satır: terimlerde baş sözcük kaç kez iyelik eki almış, kaç kez yalın kalmış; üç sözcüklüde içteki tamlamanın eki duruyor mu, düşüyor mu |
| `veri/palet.csv` | 154 sözcük ve kalıp: 79 sıradan, 38 kalıplaşmış eylem, 37 modele özgü |
| `web/sablon.html` | Tarayıcı sürümünün şablonu; veri `sozluk.py web` ile eklenir |

## Kullanım derlemi

`kullanim`, `esdizim`, `istem`, `fark`, `yakin` ve ek işlekliği bu metinlerden sayıldı. Hepsi 30 Kasım 2022'den, yani ChatGPT'nin yayımlanmasından önce yazılmıştır. Metinler depoya girmez, yalnız sayımlar girer.

| Tür | Sözcük | Kaynak |
|---|---|---|
| tez özeti (1980–2010) | 25.413.094 | YÖK Ulusal Tez Merkezi koşut derlemi |
| haber (2016–2018) | 5.539.866 | NAYN, yontu-derlem |
| ürün yorumu (2018) | 4.326.996 | turkish-text-data |
| blog | 2.240.504 | GitHub'daki kişisel bloglar, yontu-derlem |
| makale özeti | 1.642.559 | DergiPark, yontu-derlem |
| mizah haberi | 619.640 | satireTR |
| ansiklopedi | 187.257 | TQuad, Vikipedi tabanlı soru-cevap |
| öykü, hukuk, teknik | 135.586 | yontu-derlem ve açık öykü metinleri, yalnız toplam sayıya girer |

Toplam 40.105.502 sözcük. Yinelenen paragraf bir kez sayıldı, Türkçe olmayan paragraf atıldı. Sözcükler `zeyrek` ile maddeye indirildi, birden çok çözümde bağlama ve sıklığa göre biri seçildi. Çözümlenemeyen %5,75 (çoğu alan terimi: `iskemi`, `pertürbasyon`) için gövde ek kalıplarından tahmin edildi.

**Dengesizdir.** Üçte ikisi tez özetidir, haberler tek yayındandır, günlük konuşma yoktur. Bu yüzden komutlar türleri ayrı verir ve hiçbir karar toplam sayıya dayanmaz.

**Birliktelik gücü** logDice'tır (`guc` genel metinde, `guc_akademik` tez ve makale özetinde ayrı hesaplandı). Çift en az dört kez ve üç ayrı metinde geçiyorsa, iki sözcükten birinin en güçlü ya da en sık birliktelikleri arasındaysa alındı. Sekizden az geçen çift ancak çok sıkıysa girer. `Taniksiz.tsv.gz` ise rastgele dağılımda en az 12 kez görülmesi beklenen, ama hiç görülmeyen ya da beklenenin onda birinden az görülen çiftleri tutar.

**Geçtiği biçim.** `Iliski` sütunu adın hâlini harfle verir (`n` yalın, `a` belirtme, `d` yönelme, `l` bulunma, `b` ayrılma, `i` ile). Sondaki `3` adın iyelik ekiyle, baştaki `1` `bir` ile geçtiğini söyler: `hoş` + `gitmek` + `d3` → `hoşuna gitmek`, `ara` + `gelmek` + `1d` → `bir araya gelmek`. Eylem o adla hep edilgen geçiyorsa madde edilgendir (`mahkemede yargılanmak`). Adlaşmış eylem ve başlığın içinde kalan iyelik eki ayrı sayıldı, `mahkeme kararlamak` gibi çözümleme yanlışları bu yolla çıktı.

**Ne kadarı yanlış?** İlk sayım okununca düzeltildi. Düzeltmeden önceki ve sonraki tablodan, `bak` çıktısında görünen 208'er öbek karıştırılıp hangi tablodan geldiği gizlenerek okundu. Hatalı öbek payı %17,8'den %6,7'ye inmişti (Fisher p < 0,001). İşaretleyen dil modelidir (Claude), insan değil. Kalan hataların çoğu yarım öbek (`hızlı nüfus` artışı), kısaltma (`aş hissesi`) ve ek yanılmasıdır (`kesif yemin` ← `yem`).

## Terim tablosu nasıl kuruldu

1. Tez özetlerinin Türkçesi ile İngilizcesi cümle cümle eşlendi, 1,35 milyon cümle çiftinde sözcükler `fast_align` ile hizalandı ve ad öbekleri çıkarıldı. En az dört cümlede görülen ve terimin cümlelerinde payı yüksek olan çift alındı (`tez` sütunu).
2. DergiPark makalelerinin iki dilli anahtar sözcükleri sırayla eşlendi (`makale` sütunu).
3. İngilizce Vikisözlük'ün çeviri bölümü (`v`), D2L-TR terim listesi (`d`) ve PhET arayüzü (`p`) eklendi.
4. **Karşılığı dağınık terimler.** `Sliding mode control` 128 cümlede geçer ama `kayan kipli`, `kayma kipli`, `kayan rejimli` diye bölündüğü için hiçbiri paya ulaşmaz. Türkçe öbeğin her sözcüğü İngilizcedeki bir sözcüğün bilinen karşılığıysa ve açıkta sözcük kalmıyorsa üç cümle yeter. Tabloda hiç bulunmayan yaklaşık 25 bin terim böyle geldi. Rastgele okunan örnekte yaklaşık yüzde beşi hatalıydı.
5. **Alana özgü anlam.** Genel tezlerde ezilen anlam kendi alanında arandı: `yield` mühendislikte `akma`, `failure` `arıza`, `göçme`, `yenilme`, `attitude` uzayda `yönelim`. 724 anlam ve sık sözcüklerin 546 başka karşılığı (`cost` için `masraf`, `gider`, `bedel`) eklendi. Yanlışlar elle elendi.
6. **Uzay ve havacılık.** Bu alanda tez azdır. 240 aday elle yazıldı, tanığı derlemden sayıldı. `m43`, Türkçesinin derlemde 43 kez geçtiğini söyler. Tanığı bulunmayan ama ders kitaplarında yerleşik 20 terim (`halo yörüngesi`, `sağ açıklık`) `e` ile işaretlidir ve çıktıda "elle eklendi" yazar.
7. **Yazım.** Yanlış yazılmış İngilizce anahtar sözcük doğrusuyla birleştirildi (`assesment` → `assessment`), `wave length` ile `wavelength` tek maddede toplandı. Türkçe terim [yazım katmanından](#yazım-katmanı) geçti, şapkası düşen yazıma getirildi (`yapay zeka` → `yapay zekâ`).
8. **Yarım karşılıklar** çıkarıldı: hizalama `pipeline` için yalnız `boru` yakalamışsa `boru hattı` kalır. Türkçe özette ayraç içinde duran İngilizce (`real-time`) karşılık sayılmadı.
9. **Yazılış.** Özel ad ve kısaltma taşıyan 6.758 karşılığın metindeki yazılışı `yazilis` sütunundadır: `Avrupa Birliği`, `Monte Carlo simülasyonu`, `FTIR`. Cümle ortasında, küçük harfli komşular arasında en sık görülen biçim alındı.
10. **İyelik eki.** Hizalama tamlamayı uzun terimin içinden alınca baş sözcüğün eki düşüyordu (`arazi kullanım`). Eki derlemdeki hâl ekli biçimler belirledi: `kullanımında` iyelik eklidir, `kullanımda` yalındır. 513 öbek düzeldi (`arazi kullanımı`, `klasik yöntem`). Yalın biçimi de yaşayan (`kalite kontrol`, `kök hücre`) olduğu gibi kaldı.
11. **Düzenli yanlışlar.** `terim_denet` tabloyu dört yanlış türü için tarar, listeler elle okunup işlendi: biçim çözümleyicinin ek sanıp kestiği alıntı (`leptin` → `lep`), düşen olumsuzluk (`inappropriate` → `uygun`), düşen `-lIk` (`inequality` → `eşit`), eyleme inen ad (`employee` → `çalışmak`). Başından kopuk 300 kadar öbek (`kalitesi ölçeği`) çıkarıldı.
12. `alan` sütunu özetin otomatik sınıfından gelir: harf alanı, sayı yüzdeyi verir (`k36`: kimya ve malzeme %36).

Hizalama hatası sıklık arttıkça azalır. Beş cümlenin altındaki çifti bilgi değil ipucu sayın.

**Ne kadarı yanlış?** Taramadan sonra rastgele 360 satır okundu. Tezlerden gelen tek sözcüklü 150 terimin 4'ü (`floodplain` → `taşkın`), çok sözcüklü 150 terimin 8'i (`bolus injection` → `bolus`), makale anahtar sözcüklerinden gelen 60 terimin 1'i hatalı ya da eksikti. Okuyan Claude'dur, insan değil. Hata çoğunlukla yarım kalmış öbektir. Okunan hatalar da düzeltildi, oran geri kalan satırlar içindir.

**Kapsam.** Makalelerin İngilizce anahtar sözcüklerinden tezlerde en az dört cümlede geçen 10.338'i arandı. 4–9 cümlede geçenlerin %67'si, 10–19 cümlede geçenlerin %82'si, 20–49'un %91'i, 50 ve üstünün %95'i tabloda. 358 sık uzay ve havacılık teriminin 284'ü tanıklı, 27'si elle eklenmiş, 31'i yalnız parçalarından kuruluyor, 16'sı yok.

## Yazım katmanı

Tez ve makale yazarları `metod`, `laboratuar`, `hammadde`, `veritabanı` da yazar. Sayılar bölünmesin ve sözlük yanlış yazımı önermesin diye bu biçimler TDK yazımına getirildi. `yazim.csv` hangi biçimin hangisine gittiğini ve derlemdeki sayılarını tutar.

- **Alıntı sözcük** (`simulasyon` → `simülasyon`, `diabet` → `diyabet`): çiftler elle okundu, doğrusu TDK Yazım Kılavuzu'nun sözcük listesiyle karşılaştırıldı. Kılavuzda bulunmayan tıp ve kimya terimlerinde aynı ses kuralı uygulandı (`plazmid` → `plazmit`).
- **Ayrı yazılan birleşik** (`hammadde` → `ham madde`, `işbirliği` → `iş birliği`): kılavuzda ayrı duranlar ve kılavuzun ayrı yazdığı ilk sözcükle (alt, üst, ön, son, çok, öz) kurulanlar.
- **Sık yanlışlar** (`yanlız`, `herşey`, `farketmek`, `hemde`, `tabiki`): genel yazıdan. Adaylar elle yazıldı, doğrusu kılavuzda arandı, yanlışı derlemde sayıldı. İkisi de kılavuzda duran çift (`taktir` ile `takdir`) alınmadı.
- **Ayrı yazılmış bitişikler** (`bir çok`, `hiç bir`, `alt yapı`): `denetle` iki sözcüğe birlikte bakar. `Bir çok güzel ev` ile `hiç bir araya gelmedik` işaretlenmez. İki milyon sözcüklük insan metninde yaklaşık 800 bulgu çıktı. Rastgele 100'ü okundu, 99'u gerçek yanlıştı, kalan biri (`bir çoğunluk`) kuraldan çıkarıldı.
- **Bitişik yazılmış soru eki ve bağlaç** (`olurmu`, `yaparmısın`, `olsada`): liste değil kuraldır, sözcük çözümlenir. Ünsüzden sonra gelen `mı` iyelik eki olamaz, bu yüzden `evimi`, `filmi`, `selamı` işaretlenmez. 13,5 milyon sözcüklük genel metinde 1.350 bulgunun %98'i gerçek yanlıştı.
- **`karar` sütunu.** `tek` olan çiftlerde tabloda yalnız TDK yazımı durur. 18 çiftte ölçünlü biçim metinlerde seyrektir (`tiroit` 120, `tiroid` 1.654). Bunlarda yaygın biçim kalır, TDK yazımı not düşülür (`not`).
- **2023 değişikliği.** Türkçe Sözlük'ün 12. baskısı `unvan` yerine `ünvan`, `kayyum` yerine `kayyım` yazıyor. Tablo yeni yazımı verir.

Yazım seçimi kaynağın yazımını bozmaz: yazar `veritabanı` diye tutarlı yazmışsa metni öyle kalır ([kural](../references/yazim-ve-dil-bilgisi.md#bitişik-ve-ayrı-yazım)).

## Özel ad ve kısaltma katmanı

Özel ada gelen ek yazılışa değil okunuşa uyar, okunuş da yazıdan her zaman çıkmaz: `Google'ın`, `Shakespeare'in`, `Chrome'un`. `ozel-ad.tsv.gz` bunu insan metninden öğrenir. Büyük harfle yazılmış adlardan sonra gelen 467 bin kesmeli ek sayıldı, her ada eklerinin en çoğunu açıklayan sınıf verildi. Sınıf son ünlünün uyumunu ve son sesi tutar: ünlü, yumuşak ünsüz, sert ünsüz ya da üçüncü kişi iyeliği (`Boğaziçi'nde`).

- **Tabloya giriş.** En az on gözlemi olan ad girer, kuraldan ayrılıyorsa beş gözlem yeter. 1.668'i yazılışından beklenenden başka ek alıyor: 921'i iyelik ekiyle biten ad (`Üniversitesi'nde`), kalanı yabancı ad, kısaltma ve ince ek alan ad (`Kemal'e`). Derlemde bulunmayan ya da çok az geçen 36 adın (`Claude`, `OpenAI`, `React`) okunuşu elle yazıldı, sayısı 0'dır.
- **Tabloda olmayan ad** kuralla çekilir. Kısaltma sözcük gibi (`TÜBİTAK'ta`) ya da harf harf (`TBMM'de`) okunur. Kural, okunuşu derlemde açık olan ve iyelik ekiyle bitmeyen 2.605 adın %93'ünde, 461 kısaltmanın %85'inde derlemdeki sınıfı verdi.
- **Sert ünsüz yazıdan gelir.** İnsan metni `Kars'da`, `Facebook'da` da yazar. Doğrusu `Kars'ta`, `Facebook'ta` olduğu için `-DA` seçimi sayıma değil son harfe bakar.
- **Denetim.** `denetle` en az 20 gözlemi ve %90 uyumu olan adı, bir de ünlüsüz kısaltmayı denetler. Harf harf okunan kısaltmada iki okunuşu da kabul eder (`PKK'nin`, `PKK'nın`; `LDL'ye`, `LDL'e`). 37,7 milyon sözcükte 2.088 yanlış ek (`AB'ne`, `Gaziantep'deki`) ve 2.979 unutulmuş kesme (`Türkiyenin`) buldu. Rastgele 110 ek bulgusunun 108'i, 330 ayrı kesmesiz biçimin 326'sı doğruydu. Okuyan Claude'dur, insan değil.
- **Kesme.** Kurum adında ve türemiş adda kesme konmaz: `Türk Dil Kurumunun`, `Türkçenin`. Çıktı bunu söyler.

## Türetim ağı nasıl kuruldu

`dayanak` sütunu tabanın nereden geldiğini yazar. `köken`: Vikisözlük köken metni tabanı ve eki adıyla veriyor. `kural`: sözlükteki iki sözcük ekin ses kuralıyla bağlanıyor ve bağlamları yakın. `derlem`: türemiş sözcük hiçbir sözlükte yok, derlemde en az sekiz kez ve iki türde (yalnız tezlerdeyse en az 25 kez) geçiyor. Biçimi tutan ama kökeni tutmayan sözcükler (`üzüm` ← `üzmek` değildir) elle elendi. En sık 1.600 satır gözden geçirildi, geri kalanında hata olabilir.

Bir ekin **işlekliği** hiçbir sözlükte bulunmayan kaç ayrı sözcük kurduğuyla ölçüldü: 40 ve üstü açık, 10–39 yarı açık, altı kapalı.

## Türetme motoru nasıl çalışır, nasıl sınandı

`turet` tabanın türünü bulur (ad, sıfat, geçişli ya da geçişsiz eylem; geçişlilik `istem` tablosundaki belirtme hâli payından gelir) ve `kaliplar.csv`'deki zincirleri dener. Sıra üç sayıdan çıkar: zincirin o türden tabanla kurduğu terim sayısı, tabanın son ekinin zincirin ilk ekini ne kadar çektiği (`-lI`den sonra `-lIk` çok, `-lA` hiç gelmez) ve yeni eylemlerde hangi ekin seçildiği. Sözlükte duran ama başka kökten gelen biçim aday sayılmaz (`ağ` → `ağlamak`), Türkçenin kurmadığı ek sırası da (`damıt-ıl-t-`) denenmez.

`tamla` İngilizce terimi tanıklı parçalara böler, karşılıklarını birleştirir, alanı uyuşan parçaları öne alır. Ek kararı sayımdan gelir:

- Baş sözcük iyelik eki alıyor mu: `yörünge yayılımı` ama `vekil model`. Tamlayanın ad mı sıfat mı olduğuna ve baş sözcüğün tablodaki alışkanlığına bakılır.
- Üç sözcüklü terimde içteki tamlamanın eki duruyor mu: `tedarik zinciri yönetimi` ama `yönelim kontrol sistemi`. Tabloda ek 852 kez durmuş, 848 kez düşmüş, sözcük sözcük değişiyor.
- `Based`, `free`, `resistant` gibi ardıl niteleyiciler soldaki tamlamanın bütününe bağlanır ve kuruluşunu `niteleyici.csv`den alır: `sinir ağı tabanlı denetleyici`, `kurşunsuz lehim`. Sıfat tümlecini istediği hâlde alır (`ısıya dayanıklı çelik`, `karla kaplı alan`), ardındaki ad iyelik eki almaz.
- `A and B` sıralı ikili olarak kurulur: `sert ve yumuşak doku`.
- Ölçü ya da sayı bildiren sıfatla kurulan ikili `-lI` ile de denenir: `düşük frekans gürültüsü`, `düşük frekanslı gürültü`.

Geriye dönük sınamada tablodaki gerçek bir terim kendi sayımından çıkarılır ve motorun onu kaçıncı sırada önerdiğine bakılır:

| Küme | İlk aday | İlk üç | İlk beş | İlk on |
|---|---|---|---|---|
| Açık eklerle kurulmuş 4.783 terim ve taban çifti | %43 | %63 | %74 | %88 |
| Aynı küme, kavram türü verilince | %79 | %96 | — | — |
| Rastgele 6.000 iki sözcüklü terim | %56 | %72 | %75 | %76 |
| Rastgele 6.000 üç sözcüklü terim | %60 | %75 | %77 | %78 |
| Ardıl niteleyici taşıyan 298 iki sözcüklü terim | %46 | %61 | %65 | %67 |
| Ardıl niteleyici taşıyan 262 üç sözcüklü terim | %58 | %75 | %80 | %82 |

İki ve üç sözcüklü terimlerde eşdizim sayısı kapalıdır, çünkü o sayımın bir bölümü aynı tezlerden gelir. Açıkken ilk aday oranı %64 ve %62'dir. Üç sözcüklülerin 877'si `A ve B` türündendir, bunlar çıkarılınca ilk üçün oranı %73'tür. Niteleyicili terimde sınanan terim kendi kuruluşunun sayısından düşülür. Bu sınama motorun yaşayan terimleri yeniden kurup kuramadığını ölçer, yeni bir adayın beğenilip beğenilmeyeceğini ölçmez.

## Yeniden üretmek

Ham dosyalar depoda tutulmaz. `kaynaklar.csv`'deki adreslerden indirilir, sonra:

```bash
python scripts/sozluk-derle.py --help
python scripts/sozluk.py --self-test
```

Çıktı belirlenimlidir: aynı ham dosya aynı `.gz` baytlarını verir. `sozluk-derle.py` anlam, köken ve biçim katmanını üretir ve standart kitaplıkla çalışır. Kullanım, terim ve türetim katmanı daha ağır araç ister, betikleri ve sırası [`derleme/README.md`](derleme/README.md) dosyasındadır.

Dosya değişince yukarıdaki kayıt sayısı da değişir. `sozluk.py --self-test` sayıları veriyle karşılaştırır.

## `dlt.csv` alanları

`madde`, `anlam` (kısa ve yeniden yazılmış), `alan`, `dlt_yeri`, `yayin`, `guncel` (bugünkü biçim), `bilimsel_ad` (bitkilerde, makale yazarının belirlemesi), `kaynak` (`kaynaklar.csv` kimliği), `dogrulama` (`aktarım denetlendi` ya da `yalnız makale`).

`dlt_yeri` makalenin verdiği biçimde durur, çünkü makaleler ayrı yayınlara gönderir:

| Biçim | Anlamı | `yayin` |
|---|---|---|
| `I:68` | cilt ve sayfa | Atalay |
| `30/16` | makalenin yayına gönderirken verdiği iki sayı. Yazmanın sayfası ve satırı olarak okunur (çıkarım). | Ercilasun–Akkoyunlu |
| `dizin 743` | yayının dizin sayfası. Makaleler yalnız sayfa sayısı verir, sayfalar maddeyle birlikte alfabetik arttığı için dizin sayıldı (çıkarım). | Ercilasun–Akkoyunlu |
| `107-4` | makalede yazıldığı biçimiyle sayfa ve satır. Hangi yayının sayfası olduğu makalede açıkça söylenmiyor. | makaledeki sayfa-satır |
| `—` | okunan metinde yer yok (28 kayıt) | |

Kayıt eklerken: madde, anlam ve yer görülen bir yayından alınır, anlam kendi sözünüzle yazılır, sözlük maddesi olduğu gibi kopyalanmaz. Atalay çevirisinin cümleleri 2035 sonuna kadar korunmaktadır.
