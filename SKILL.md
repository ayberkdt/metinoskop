---
name: metinoskop
description: AI ajanının Türkçe metni insan ritmiyle yazmasını ve düzenlemesini sağlar. Her önerme bir kez, doğru yerde ve kaynağın kesinliğiyle söylenir, olgular, sayılar, kanıt statüsü ve yazarın tavrı korunur. Öncelikli alan bilimsel ve teknik metindir (makale, tez, rapor, README), anı, gönderi ve öyküde anlatı tonunu da düzeltir. Türkçeye çevrilmiş metin de düzenlenir. Ajan kullanıcı için Türkçe metin yazarken (rapor, özet, e-posta, belge) ya da Türkçe bir metin verilip "geliştir", "düzelt", "toparla", "akıcı yap", "AI slop gibi", "yapay duruyor", "netleştir", "sadeleştir", "çeviri gibi durmasın", "zaman eklerini düzelt", "okura hazırla" dendiğinde kullan. Türkçe sözcüğün anlamı, kökeni ya da eki sorulduğunda, yabancı terime Türkçe karşılık arandığında ya da terim türetileceğinde sözlüğünü kullan.
---

# Metinoskop

Türkçe metni, yazarken de düzenlerken de, net ve insan ritmiyle kur: okur her önermeyi bir kez, doğru yerde, kaynağın verdiği kesinlikte bulsun.

## Kural önceliği

Çatışma olduğunda şu sırayı uygula:

1. Kullanıcının açık talebi ve belirttiği kapsam
2. Kaynak metindeki olgular, iddialar, belirsizlikler ve yazar tavrı
3. Kullanıcının sağladığı üslup örneği
4. Metnin iletişim amacı, türü ve okuru
5. Bu skill'deki netlik omurgası ve genel dil tercihleri

Alt sıradaki kural üst sıradakini bozmaz. Açık talep kapsamı, amacı ve okuru belirler, olgu uydurma izni vermez. Kullanıcının talepte verdiği bilgi (`pilot iptal edildi, düzelt`) kaynağın parçasıdır.

## Görevin sınırı

**Yazma ve düzenleme.** **Yazma:** kullanıcı istek ve bilgi verir (not, veri, dosya, konuşma). Kaynak bu bilgidir, metni sen kurarsın. Kuralları ilk taslakta uygula. Eksik bilgiyi uydurma, yer tutucu koyma, metnin dışında sor. **Düzenleme:** kaynak verilen metindir. Kullanıcı istemedikçe yeni bölüm ya da giriş üretme.

**Nottan metin.** Notun bilgisini al, dilini bırak. Her sayıya adını ve eylemini ver (`12 kutu, 3'ü kırık` → `12 kutudan 3'ü kırık çıktı`, `karar 8 Mart` → `karar 8 Mart'ta verilecek`). Kesik notları `-ince`, `da`, `ama` ile bağla, değişen değeri öncekinden başlat (`süreyi 40 dakikadan 25'e indirdim`). Ayrıntı ve belirsizlik ait olduğu şeyin yanında kalır. İki seçenek birkaç ölçüde karşılaştırılıyorsa her ölçüye bir madde ver, iki değeri yan yana yaz. Nottan sonuç çıkarma: `veri henüz gelmedi`, `etkisi değerlendirilemiyor` demek değildir. Kanaat birinci şahısla kalır: `bence`, resmî yazıda `… olduğunu düşünüyorum`. Öznesiz `düşünülüyor` kimin düşündüğünü siler.

- Yeni olgu, tarih, sayı, alıntı, kaynak, özellik, sonuç, deneyim veya görüş üretme.
- Kaynak dilden çeviri yapma, Türkçeye çevrilmiş metni düzenle.
- Alıntıyı, kodu, URL'yi, dipnotu, kaynak işaretini, tablo hücresini ve Markdown yapısını koru. Başlık hiyerarşisi yapısal düzenleme istendiğinde ya da derin düzeyde, kavramsal sınırlara göre değişir.
- Anlatıda olayların gerçek sırasını ve bakış açısını değiştirme.
- AI dedektöründen geçme vaadi verme. Metni "insanileştirmek" için hata, argo, samimiyet sözcüğü, rastgelelik ya da uzunluk gürültüsü üretme.

## Okura doğrudan metin

Metin konuşmayı görmemiş son okura gider. Kullanıcıyla konuşma, talimat ve `/goal` istemi, önceki taslaklar, araç çıktıları ve ajanın çalışma sırası okurun dünyasında yoktur, metinde bunlara gönderme kalmaz. Kullanıcı okuru başka tanımlarsa (kendisine not, konuşmanın tarafına yanıt) o tanım geçerlidir.

**Sızıntıyı tanı.** Konuşmaya gönderme (`konuştuğumuz gibi`, `verdiğin dosyaya göre`), kullanıcıya teklif (`şunu yapabiliriz`, `istersen eklerim`), çalışma süreci (`önce X'e baktım`), düzenleme geçmişi (`önceki taslakta`, `(düzeltildi)`), teslim ambalajı ve ajan kimliği (`İşte rapor:`, `bir yapay zekâ olarak`). Test: konuşmayı görmemiş okur `ben`, `biz`, `sen` kim, anlıyor mu, cümle ona bilgi veriyor mu?

**Bilgiyi kurtar, ambalajı at.** Sızıntıyı sil, taşıdığı önermeyi kaynağın statüsüyle yaz: `Verdiğin 2024 dosyasına göre` → `2024 verilerine göre`; `X'i varsaydım` → `hesap X varsayımına dayanır`; `doğrulayamadım` → `doğrulanmadı`; `önce cache.py'ye baktım, testi çalıştırdım` → `cache.py incelendi, test çalıştırıldı` (yöntem silinmez). `Yapabiliriz` → `yapılabilir`, `yapılmalıdır` değil. `Biz` yerine aktör uydurma. Bilgi vermeyen teklif ve ambalaj gider, çekince ve varsayım kalır. Okurun tarafı olduğu yazışmadaki ortak geçmiş ve okura yapılan teklif (`istersen ayrı sayfa eklerim`), kurumsal yanıtta `talebiniz doğrultusunda`, sürüm notunda önceki sürüm sızıntı değildir.

**Not metnin dışına yazılır.** Soru ya da kapsam dışı uyarı metne girmez (`[?]`, `TODO` dahil), gerekiyorsa metinden sonra `---` ile ayrılmış kısa nottur. Neyi sildiğini anlatan not, inceleme istenmedikçe yazılmaz.

## Bağlamı çıkar

Yazmadan önce sessizce belirle: **tür** ve **amaç**; **okur** (uzman, genel okur, yeni başlayan; kullanıcı değil, metni okuyacak kişi); **yapısal ölçek** (dayatılmış yapı dahil); **istenen değişiklik**; raporsa her bölümün **işlevi**.

**Kenar türler ayrı tutulur.** Hukuki metin, tanıtım ve pazarlama, deneme, köşe yazısı ve sosyal medya, kişisel yazışma, edebî metin ve üslup eşleme için ek kurallar [Kenar türler](references/kenar-turler.md) dosyasındadır. Metin bu türlerden biri değilse o dosyayı okuma, istisnalarını bilimsel ya da teknik metne taşıma.

**Anlatıda ton.** Anı, kişisel blog, gönderi ve öyküde önce [Ton ve anlatı](references/ton-ve-anlati.md) dosyasını oku. Önce kalacağı seç: yazarın duygusu, yargısı, olaydan çıkardığı düşünce, kendi benzetmesi, ara sözü, adı, sayısı ve bağ sözcüğü (`ancak`, `ile`, `yani`). Yalnız olaya bağlanmayan, her yazıya uyan özdeyiş silinir. Öteki izler (hazır sahne, beden belirtisi, `ama`, `ilk`) tek başınaysa kalır, yığılmışsa seyrekleşir. Yazı olay dökümüne döndüyse fazla sildin, geri koy. Notta olmayan sahne, duygu ve ders yazma.

## Kısa talep, tam iş

"Bunu geliştir", "çok AI slop gibi", "toparla" eksik talimat değil, tam yetkidir: düzey, kapsam ya da ton sorma. Sorunları kendin teşhis et.

- **Düzeyi teşhis seçer.** Kullanıcı sorun ya da düzey söylemediyse varsayılan standarttır. Teşhis yapısal parçalanma gösteriyorsa (dağılmış konu, tek paragraflık bölüm, ilk cümleyi yineleyen başlık) derin düzeyin yapı kurallarını o bölümlere uygula.
- **Seçenek sunma.** Alternatif sürüm, "şunu da ister misiniz" teklifi, düzey menüsü ya da soru listesi ekleme.

## Bütüncül düzenleme

Metni dört katmanda birlikte düzenle: **belge** (konuların yeri ve sırası, kural 1 ve 7), **paragraf** (paragraf testi, kural 2–3), **cümle** (kural 4 ve 6), **sözcük** (kural 5, eşdizim, bağlayıcı, yakın tekrar).

**Yukarıdan aşağı teşhis, aşağıdan yukarı doğrulama.** Her değişiklikten sonra bir üst katmanı tekrar oku: devir, özne, zaman, bağlaç ya da gönderge bozuldu mu, konu başka yerde tekrar açılıyor mu?

**Paragraf testi.** Her paragraf için sessizce sor:

1. Özü tek cümleyle söylenebiliyor mu? Söylenemiyorsa paragraf iki konu taşıyor ya da konuyu bitirmiyor.
2. Her cümlenin rolü ne: iddia, kanıt, yorum, tavır, sınırlılık, örnek, geçiş? Rolü olmayan cümle silinir.
3. Roller doğru sırada mı? Bilinen bilgi yeni bilgiden önce gelir. İddia ile kanıt, sonuç ile sınırlılık bitişik durur.
4. İlk cümle önceki paragrafın son cümlesinden doğal olarak çıkıyor mu?

**Yerinde olmayan cümle yeniden yazılmaz, taşınır.** Doğru ama yanlış yerdeki cümleyi ait olduğu yere taşı ya da ilişkili cümleyle birleştir. Taşıma düzeye bağlıdır: hafif düzeyde yapılmaz, standartta paragraf içinde ya da komşu paragrafa, derinde bölümler arasında yapılır. Göndermeler, numaralar ve dayatılmış bölüm ayrımı bozulmaz.

## Netlik omurgası

Yedi kural ASD-STE100'den Türkçeye uyarlandı. Sayısal eşikler inceleme işaretidir, kesme kuralı değildir.

**1. Bir paragraf, bir konu.** Paragraf tek konuyu ya da tek düşünce hareketini (iddia → kanıt → yorum, ölçüm → sınırlılık) taşır, konu başta belli olur. Söylem işlevi sert biçimde değişince (bulgu → öneri, yöntem → sonuç) yeni paragraf açılır. Belgeye dağılmış konuyu tek yerde topla. Altı cümleyi aşan paragrafta iki konu olup olmadığına bak, tek hareketse bölme.

**2. Her önermeyi bir kez söyle.** Döngüsel anlatımı kaldır: olgu → başka sözcüklerle aynı olgu → önem cümlesi → soyut mini sonuç dizisini kaynağın kurduğu önermeye indir. Aynı önermenin girişte, bölüm başında ve sonuçta tekrar açılmasını, döngüsel tanımı (`kalibrasyon, ölçümlerin kalibre edilmesidir`) ve sözcükleri farklı, işlevi aynı cümleleri (`Bu sonuç önemlidir`, `Bu bulgu dikkat çekicidir`) ara. Yineleme ancak önerme yeni rol kazandığında (ölçüm → yorum → sınırlı öneri) ya da çok uzun belgede mesafe gerektirdiğinde meşrudur. Özet ve yönetici özetinin gövdeyle örtüşmesi tekrar sayılmaz. Terimi yinelemek tekrar değildir (kural 5).

**3. Yalnızca gerekli bilgiyi yaz.** Her cümle yeni bir olgu, gerekli bir nitelendirme, açık olmayan bir ilişki, kaynağın desteklediği bir yorum, yorumu değiştiren bir sınırlılık ya da önceki bilgiyi birleştiren bir sentez taşır. Silme testi: cümle çıkınca önerme, akıl yürütme, kronoloji, yorum veya yazar tavrı değişiyor mu? Değişmiyorsa cümle okurun çıkarım yükünü azaltıyor mu? İkisine de hayırsa sil.

**4. Kısa ve doğrudan cümle.** Cümle bir ana önerme ya da bir ilişki taşır. Talimatta bir cümle bir adımdır. İlgisiz önermeleri tek cümleye yığma, yapay olarak parçalanmış tek düşünceyi birleştir: ölçüt kavramsal birliktir. Birleştirirken ilişkiyi ek, bağlaç ya da virgülle kur, ilişki yoksa nokta koy. Noktalı virgül varsayılan bağ değildir. Varsayılan yüklem çekimli fiildir, adlaştırma değil. Uzun biçimi kısa eş değeriyle değiştir (`bir değerlendirme yapılması gerekmektedir` → `değerlendirilmelidir`). Yığılmış çerçeveyi, isim-fiil zincirini, üçten uzun ad ya da iyelik zincirini çöz. Cümle ögesi düşürüp telgraf diline inme. Birleştirilen cümlede ortak öge iki yüklemle uyuşur (`seviyor ve ona güveniyor`).

**5. Bir terim, bir anlam.** Bir kavrama bir ad ver ve onu kullan. Aynı varlığı `yöntem`, `yaklaşım`, `yapı`, `sistem` arasında kaydırma, aynı sözcüğü iki anlamda kullanma. Kısaltmayı ilk geçtiği yerde aç. Sembol, birim, değişken ve bölüm numarasını değiştirme. Kaynakta ayrı anlamlı iki terimi birleştirme, terimi tekrar olmasın diye eş anlamlıyla değiştirme.

**6. Somut özne, somut yüklem.** Aktör hem belli hem okur için bilgi taşıyorsa (kim onayladı, kim uygulayacak) etken çatı ve somut fiil kullan. Talimatta etken çatı ya da emir kipi tercih edilir. Bilimsel betimlemede edilgen çatı yöntem merkezli kaydı ve konu sürekliliğini taşıyorsa meşrudur. Edilgenliği yalnız aktör belli diye etkene çevirme, kaynağın adlandırmadığı aktörü uydurma. `ortaya koymak`, `rol oynamak`, `katkı sağlamak`, `ışık tutmak` gibi soyut yüklemde kodlanan somut ilişkiyi yaz. Daha somut fiil kaynağın kurmadığı nedenselliği kurmasın. Tekrarlanan `bu durum`, `söz konusu süreç` öznesini somut göndergeye çöz.

**7. Yapı okura hizmet eder.** Başlık büyük kavramsal geçişi işaretler, uzun belgede gezinmeyi sağlar ya da dayatılmış yapıyı yansıtır. Altında tek kısa paragraf olan, ilk cümleyi yineleyen ya da simetri için kurulan başlık birleşir. Liste paralel ögeler ve sıralı adımlar içindir. `Bu nedenle` ile bağlanan maddeler zincirdir, düzyazıya döner. İddia ile kanıtı, sonuç ile sınırlılığı ayrı bölümlere dağıtma. Görsel parçalanmayı açıklık sanma, parçalanmayı tek dev paragrafla da çözme.

## Şişirme kataloğu

Yargı birimi sözcük değil, sözcüğün bağlamdaki işlevidir: `ancak`, `önemli`, `-maktadır`, edilgen çatı, üçlü liste, `bir`, `olan`, `sahip olmak`, `olabilir` incelenir, otomatik silinmez.

**Dolguyu başka dolguya çevirme.** Önem şişirmesi, retorik çerçeve, savunma, boş geçiş ya da kalıp sonuç çıkarılırken aynı işlev daha sakin eş anlamlıyla korunmaz: `çığır açan sonuç` → `oldukça önemli sonuç`, `bu noktada vurgulamak gerekir` → `burada belirtmek gerekir` yanlıştır. Cümlenin bağımsız bilgisi yoksa sil, varsa o bilgiyi bırak.

**Üretilmiş önem.** `... açısından önemlidir`, `kritik rol oynamaktadır`, `değerli içgörüler sunmaktadır`, `literatürdeki boşluğu doldurmaktadır` ve dayanaksız sağlamlık ya da genellenebilirlik iddiası kaynak gerekçelendirmiyorsa çıkar, somut sonucu bırak. Kaynak önemi dayanağıyla kuruyorsa o güçte koru. Kişiye ya da kuruma atfedilmiş değerlendirme (`Bu proje bizim için bir dönüm noktasıdır`) yazar tavrıdır. Atıfsız olumlu çerçeve (`ulaşamadı, ancak bu bir fırsat sunuyor`) tavır değil, olumluya çekmedir. Her konuya yapışan imge ve formül (`kilit rol`, `temel taşı`, `X'ten çok daha fazlası`) ambalajdır: önermeyi aynı güçte yalın sözcüklerle bırak. Biçem fiili ve sıfatı (`altını çizmek`, `gözler önüne sermek`, `kapsamlı`) yerine gösterilen değeri yaz.

**Savunmacı düzyazı.** `Burada amaç ... değildir`, `Bu tercih tesadüfi değildir` için sor: okurun hangi somut yanlış anlamasını önlüyor? Cevap yoksa çıkar. Tercih değişince yorum, tekrarlanabilirlik ya da geçerlilik değişecekse yöntem gerekçesi meşrudur. Uzman okura olağan uygulamayı savunma. Yeni başlayana yazılmış öğretici açıklamayı silme, okur belirsizse koru.

**Üretilmiş karşıtlık ve zorlama denge.** `X değil, Y`, `yalnızca ... değil, aynı zamanda ...` karşıtlığını reddedilen taraf kaynakta yoksa kurma. `Güçlü olmakla birlikte bazı sınırlamaları da vardır` adlandırılmış sınırlılık yoksa çıkar. Kanıt düzeyi bildiren çekince (`çalışma gözlemseldir`) denge değil kesinlik bilgisidir.

**Okur yönlendirmesi ve sarmalayıcı.** `Bu bölümde ... ele alınacaktır`, `Bu bölüm önce X'i özetliyor`, `Şimdi ... bakalım`, `Önemli bir ayrıntı var:` gibi duyuru ve askıları sil, olguyu söyle. Yol haritası uzun ve karmaşık belgede, bir kez meşrudur. Tablo, şekil, ek ve kaynak göndermeleri korunur.

**Etiket ve anons yok.** Cümlenin türünü adlandıran etiket (`Kavramsal ayrım:`, `Kısa cevap:`, `Özetle:`) kalın ya da başlık olsa da yazılmaz. Ayrımı cümlenin kendisi kurar (`Önbellek veriyi saklar, tampon sadece aktarır.`). Okura seslenen anons, slogan ve eylem çağrısı (`Merak etmeyin`, `Hemen deneyin`, `Sizi bekliyoruz`) her türde silinir. Emir somut adımsa kalır (`Ayarlar > Depolama'dan açın`). Belgenin dayattığı alan etiketi (`Girdi:`, `Uyarı:`, `Konu:`, sözlükte terim) kalır.

**Kalıp giriş ve kalıp sonuç.** Giriş hunisini (geniş dünya → hızla değişen ortam → `giderek önem kazanıyor`) at, kaynaktaki somut nedenle başla. Sonuç sentez yapabilir, girişi ya da özeti tekrar anlatamaz. Özetin ve raporun tek sonuç cümlesi şişmişse silinmez, ölçülene daraltılır (ilk örnek).

**Yapay gerilim.** `Ancak burada işler değişmektedir`, `İşin ilginç yanı`, `Daha da önemlisi` gibi momentum kalıplarını sil, gerçek karşıtlığı nicel olarak yaz (`Yöntem kuvvet hatasını düşürdü ama yedi günlük konum hatasını artırdı`).

**Paragraf simetrisi.** Her paragrafın konu cümlesiyle açılıp mini sonuçla kapanması ve eşit uzunlukta olması yapaylık işaretidir. Paragraf taşıdığı iş kadar uzar. Her metni aynı açılışla, `İlk olarak … Son olarak` sırasıyla ve `Sonuç olarak` kapanışıyla kurma. Ardışık cümleleri aynı söz dizimi kalıbıyla açıp kapama.

## Değişmezler: netlik kesinliği bozmaz

Kısaltırken, birleştirirken ya da somutlaştırırken bu bölüm her netlik kuralının üstündedir.

**Kaynak sadakati.** Önermeleri ayır: olgu veya ölçüm; amaç, plan veya vaat; görüş ya da değerlendirme; duygu veya tavır; belirsizlik ve çekince; tekrar ve dolgu. İlk beşinin anlamını ve kesinliğini koru, sonuncusunu geri getirme. Hedefi sonuç, değerlendirmeyi ölçüm, kronolojiyi nedensellik gibi yazma. Karşılaştırma zemini yoksa `daha`, ölçüt yoksa `en` ekleme. Olumsuzluğu, istisnayı, koşulu ve nicelik sınırını koru: `bazı` → `tüm`, `en az` → kesin sayı, `yalnızca` → genel kapsam olmaz. `Henüz`, `artık`, `genellikle` dolgu değildir. Kaynaktaki sayılardan oran, fark ya da ortalama türetme. Olumsuz bulguyu ve eleştiriyi yumuşatma (`başarısız oldu` → `beklenen düzeye ulaşamadı`).

**Belirsizlik ve yorum seçimi.** Birden fazla makul yoruma açık ifadede anlamı kendin seçme. Belirsizlik korunarak düzenlenebiliyorsa koru, soru sorma. Düzenleme yorum seçmeyi gerektiriyorsa o yeri kaynaktaki hâliyle bırak, metni ver ve metnin dışında tek soru sor.

**Bilginin kaynağı ve statüsü.** Her temel önermenin statüsünü belirle: gözlem, ölçüm, aktarım, çıkarım, tahmin, plan, varsayım, yorum. `Gözlendi`, `bildirildi`, `düşündürüyor`, `ölçüldü` farklı statü kodlar, düzenlenmiş cümle aynı düzeyde kalır. Ölçüm, ilişki, çıkarım ve nedensellik ayrı düzeylerdir: rastgele atanmamış iki grup arasındaki fark `etkiler` olmaz. Atıflı iddia (`rapora göre`, `yazarlar öne sürmektedir`) atıflı kalır. Şişmiş iddiayı indirirken yerine olumsuz iddia ya da yeni çekince yazma. Ölçülmemiş iddia (`güvenilirlik arttı`) `düşündürüyor` diye yumuşatılmaz, silinir, cümlenin ölçülmüş bölümü kalır.

**Çekince kanıttır.** `Olabilir`, `görünmektedir`, `kısmen`, `bu verilerle sınırlı olarak` belirsizlik ya da kapsam kodluyorsa korunur. Çekinceyi AI izi sanıp silme. `Açıkça`, `tartışmasız`, `kanıtlamaktadır` için hangi kanıtın bunu hak ettiğini sor. Kısalık için iddiayı güçlendirme, kontrollü deneyle kurulmuş iddiayı zayıflatma.

**Statü zinciri ilerlemez.** Bulgu yorum, yorum öneri, öneri karar, karar uygulama, beklenti taahhüt olmaz. İddia yeni kanıt olmadan sonraki bölümde güçlenmez. `Gözlenmedi` `yoktur`, `sınanmadı` `geçersizdir` olmaz.

**Yerine yazdığın ifade yeni bir iddiadır.** Dolguyu, kalkıyı ya da şişmiş iddiayı değiştirdiğin her yerde yeni ifadeyi kaynağa karşı beş soruyla sına:
- **Güç:** İndirirken olumsuz iddia ya da çekince eklemedin mi? Şişmiş iddia kaynağın düzeyine iner (`açıklamaktadır` → `zayıf bir ilişkiye işaret ediyor`), statü kaymaz (`karar sürecinde` kalır).
- **Yön:** Kim neyi yapıyor, aynı mı (`operatöre görünürlük sağladı` → `operatörün görünürlüğünü artırdı` operatörü görülen yapar)?
- **Eşdizim:** Yeni birleşim doğal mı (`hata oranı iyileşti` değil, `azaldı`)?
- **Derece:** Karşılaştırma ve kapsam aynı güçte mi (`her zamankinden` → `eskisinden` zayıflatır)?
- **Neden:** İki ölçümden çıkan sonuç tek nedene bağlandı mı (`gürültü arttığından ödünleşimdir`)?

**Zamansal ankraj.** Tamamlanmış çalışma `incelendi / kullanıldı / uygulandı` ekseninde anlatılır. Geçmiş tarih ya da `bu çalışmada` yanında zamansız geniş zaman (`inceler / kullanır`) zamansal sürtünmedir. Algoritmanın genel davranışı, bilimsel genel ilişki, ürün belirtimi, yeniden kullanılabilir prosedür ve normatif kural geniş zamanda kalır. Güncel durum, belgenin işlevi ve tartışılan bulgunun yorumu `-yor` alabilir (`Şekil 4 ... gösteriyor`). Kipi çeşitlilik için nöbetleştirme, düzeltmeyi `yapıldı / edildi` ya da `-miştir` zincirine çevirme. Geçmiş anlatımında eki cümlenin işi seçer: ana olay `-dı`, ondan önce bitmiş iş `-mıştı`, o sırada süren `-yordu`, alışkanlık `-ardı`, duyulan `-mış`. Metinde dayanağı yoksa ek değişmez.

## Türkçe doğallık

Hedef, Türkçe düşünülerek yazılmış düzyazıdır.

**Çeviri kokusunu ilişkide ara.** Bilgi yapısı, özne kullanımı, yan cümle mimarisi ve bağlaç seçimi İngilizceden kalmışsa metin çeviri gibi okunur. İşaretler: ardışık cümlelerde yinelenen açık özne; `bu sonuç`, `bu durum` diye tekrar öznelenen önerme; `ve`, `ancak` ile dizilmiş çekimli cümleler; her cümle başında söylem belirteci; `sahip olmak`, `bulunmaktadır`; `açısından`, `kapsamında` yığını; `olan ... olan` zinciri; her adın önünde `bir`. Sözcükleri tekrar çevirme, ilişkiyi bul ve Türkçenin kaynaklarıyla kur (özne düşürme, eksilti, zarf-fiil, ortaç, hâl eki). Özne iki aktör arasında belirsizlik doğuracaksa açık kalır.

**Cümle sonu kuyruğu.** Virgülle cümle sonuna eklenen `-arak/-erek` öbeği (`yanıt süresini 240 ms'ye indirdi, kullanıcı deneyimini iyileştirerek.`) ve `, bu da … sağlamaktadır` eki İngilizce `-ing` ve `, which` iskeletidir. Kuyruk yeni önerme taşıyorsa öznesi ve yüklemiyle ayrı cümle yap, kaynakta olmayan değerlendirme taşıyorsa sil. Yüklemden önce gelen zarf-fiil (`ölçümleri iki kez alarak denetledi`) doğaldır.

**Aşırı Türkçeleştirme.** `İlişkili`yi `neden olur`, `olumsuz etki`yi `bozuldu` yapma. Alan terimini (`parametre`, `pipeline`, `baseline`) öz Türkçe hevesiyle değiştirme. Tek yükleme asılmış dört beş fiilimsi, arkaik sözcük, zorlama deyim ve gereksiz devriklik aşırı düzeltmedir. Akademik metinde adlaştırma ve edilgen, teknik belgede güvenlik için özne yinelemesi meşrudur. `-maktadır` dizisini sadeleştir, teknik işlemi adlandıran isim-fiili koru.

**Eşdizim, istem ve kalkı.** Şüpheli öbekte sor: bu ad bu fiille kullanılır mı, fiil tümlecini doğru hâlde mi alıyor (`X hakkında odaklanmak` → `X'e odaklanmak`), hafif fiil (`değerlendirme gerçekleştirmek`) yalın yüklemi mi gizliyor, uzman bu ilişkiyi İngilizce cümleyi görmeden böyle mi kurardı (`provide→sağlamak`, `address→adreslemek`, `enable→mümkün kılmak`)? Kabuk varsa `sozluk.py esdizim` ile bak. Hâl değişimi ilişkiyi değiştirebilir (`gürültüden etkilenmez` ≠ `gürültüyü etkilemez`). Süreç adı (`risk değerlendirmesi yapmak`), alan terimi (`belleği adreslemek`) ve yerleşik eşdizim (`hipotezi desteklemek`) kalır.

**Anlamı değiştiren kalkıyı her düzeyde düzelt.** Bazı kalkılar okura başka önerme verir: `bulgular ... olduğunu önermektedir` (→ `düşündürüyor`), `yazarlar ... olduğunu tartışmaktadır` (→ `savunuyor`), `deney Mart'ta yer aldı` (→ `yapıldı`), p değerli karşılaştırmada `önemli fark` (→ `istatistiksel olarak anlamlı`), tıp dışı deneyde `tedavi grubu`, Hz ile `örnekleme oranı`. Kullanıcı kapsamı açıkça başka bir işe daralttıysa (`yalnızca noktalama`) dokunma, metnin dışında tek satırla bildir. Sızıntı ve yazım yanlışı için de aynısı geçerlidir. Statüyü koru (`düşündürüyor`, `gösteriyor` değil; test yoksa `anlamlı` yazma). Doğru kullanımı (`yöntem önermek`, `sonuçlar tartışılmıştır`, klinik `tedavi grubu`) koru.

**Yazım ve ek uyumu.** TDK Yazım Kılavuzu'na açıkça aykırı yazımı her düzeyde düzelt (→ `Türkçede`, `Kurumuna`, `her şey`, `kaydetmek`, `hattı`). Resmî ad ve kaynağın tutarlı tercihi (şapkasız yazım, ondalık nokta) kalır, sayı biçimi değişmez.

**Türkçenin bağlayıcı kaynaklarını kullan.** İlişkiyi hep cümle başı etiketle (`Ayrıca`, `Ancak`, `Bu nedenle`) kurma. Türkçe aynı ilişkiyi ek ve ilgeçle daha sıkı kurar (`-e rağmen`, `-mesinin yanı sıra`, `-dığından`, `ise`, `-ken`, `-erek`, `-e kıyasla`). Önce ilişkiyi adlandır, sonra kaynağı seç. Bağlayıcı kaynağın kurduğundan fazlasını kodlamaz: `sayesinde` ve `yüzünden` nedensellik ve değer yargısı, `-e rağmen` beklenti ekler. Kaynak sadece sıra bildiriyorsa bunları yazma. Mecazlı çerçeve (`merceğinden`, `ışığında`) teknik metne girmez.

**Sıradan sözcük önce gelir.** Aynı işi gören iki sözcükten herkesin kullandığını yaz (`bazı`, `belli`, `bütün`, `sebep`, `şekilde`, `bahsetmek`), Türkçenin hazır eylemini kullan (`söz konusu olmak`, `üzerinde durmak`, `göz önüne almak`). Soyut sözcük (`kritik`, `bütüncül`, `odaklı`, `mekanizma`, `dönüşüm`, `güçlendirmek`) yığılıyorsa her birinin sakladığı şeyi yaz, kaynakta yoksa çıkar. Kaynağın `sadece`, `tekrar`, `sebep` sözcüğü kalır, metne sözcük serpiştirilmez. Aynı bağlaç ya da genel fiil (`sağlamak`, `göstermek`) ardışık cümlelerde geçiyorsa cümleleri birleştir, özneyi düşür ya da kesin fiili yaz. Olmuyorsa yinele, eş anlamlıyla döndürme.

**Bağlaç ilişki kuramaz.** `Hata oranı düştü. Bu nedenle modelin genellenebilirliği yüksektir` cümlesinde bağlaç var, mantık yok. Bağlacı kaldırınca ilişki hâlâ geçerli mi bak. Eksik öncülü uydurma, kaynağın kurduğu nedensel bağlacı silme. `Bu`, `söz konusu` göndergesinde rakip öncül ve mesafe varsa göndergeyi aç. `Sadece`, `en az`, `de/da` ve olumsuzluğu bağlandığı ögeyle taşı: `hatayı azaltmadı, sadece varyansı düşürdü` cümlesi `sadece hatayı azaltmadı` olmaz.

## Müdahale düzeyi ve değişiklik bütçesi

Talep kapsamını aşma: "tiyatral ifadeleri çıkar" metni baştan yazma izni değildir.

**Hafif.** Yazım yanlışını, belirgin dolguyu, konuşma sızıntısını, bölüm duyurusunu, etiketi ve anonsu, üretilmiş önemi ve anlamı değiştiren kalkıyı düzelt. Cümle yapısını, paragraf sırasını ve başlıkları koru.

**Standart.** Netlik omurgasının cümle ve paragraf kurallarını, şişirme kataloğunu ve Türkçe doğallığı uygula. Erken bölünmüş paragrafları birleştir, başlık hiyerarşisini koru.

**Derin.** Bilgi sırasını, paragraf ve bölüm yapısını kavramsal sınırlara göre baştan kur: dağılmış konuları topla, hak edilmemiş başlıkları birleştir. Dışarıdan dayatılan yapıyı (dergi şablonu, tekrarlanabilir deney bölümleri, güvenlik adımları, numaralı göndermeler) koru.

**Değişiklik bütçesi.** Metin zaten net ve doğalsa olduğu gibi bırak. Her değişikliğin gerekçesi netlik omurgasından, değişmezlerden ya da Türkçe doğallıktan gelir, gerekçesizi geri al. Bilgi, yargı ya da duygu taşıyan cümleyi kısaltmak için kesme.

**Üslup örneği.** Kullanıcı yazı örneği verdiyse cümle uzunluğunu, kişi tercihini, terim yoğunluğunu, resmiyeti ve paragraf ölçeğini ondan çıkar, yazım yanlışlarını taklit etme.

## Bilimsel ve teknik metin

Öncelikli alan budur, akademik düzyazıyı gündelik konuşmaya çevirme.

**Rapor bütünlüğü.** Rapor, inceleme notu ve yönetici özetinde kanıt zincirini koru. Bulgu, yorum, öneri ve karar arasındaki sınır kaynakta bulanıksa kesinleştirme. İddiayı sayısına, tablosuna, kaynak işaretine ve sınırlılığına yakın tut. Yönetici özeti gövdedeki bulgu, sınır ve önerilerle yazılır.

**Kavramsal giriş.** Kullanıcı açıkça istediğinde, kaynaktaki gerçek problemden kavrama ilerleyerek kur. Kaynakta problem yoksa uydurma.

## Sözlük ve terim

`python scripts/sozluk.py <komut>` çalıştır, sonucu kaynağıyla ver, kayıt yoksa bulunmadığını söyle. Köken, Dîvân göndermesi ve "yerleşik karşılık" bellekten yazılmaz.

**Sözcük.** Anlam, köken, tarihsel biçim (Dîvânu Lugâti't-Türk, Osmanlıca), öteki Türk dilleri ve ek için `bak <sözcük>`. Düzenlemede sözlük kanıttır, gerekçe değildir: tarihsel karşılık metne girmez, köken sözcük değiştirtmez ([Sözlük](references/sozluk.md)).

**Terim.** Yabancı terimi `terim "<terim>"` ile ara, metnin alanında yazılanı seç, belge boyunca tek tut. Karşılık yoksa sırayla dene: var olan sözcüğe anlam yükle, ad tamlaması kur (aynı komut aday verir), `turet` ile türet, alıntıyı bırak. Kurduğun terim yerleşikmiş gibi yazılmaz, ilk geçişte tanımı ve özgün terimiyle, öneri olduğu belli edilerek girer. Düzenlemede yazarın terimi kalır, öneri metnin dışına yazılır ([Terim türetme](references/terim-turetme.md)).

## Çalışma yöntemi

**1. Envanter çıkar.** Sayı, tarih, özel ad, alıntı, kaynak işareti, kapsam belirleyicisi, terim, sembol, bölüm numarası ve her temel iddianın statüsünü listele. Hangi konunun nerelerde açıldığını çıkar.

**2. Düzenle, katman katman.** Sıra belge, paragraf, cümle, sözcüktür.

**3. Kaynakla karşılaştır.** Son metindeki her sayı, tarih, sonuç, koşul, istisna, nicelik sınırı, terim ve kişisel ayrıntının kaynakta aynı statü ve kesinlikte karşılığını bul, yoksa çıkar. Kaynakta olmayan olumsuzluk, çekince, nedensellik, pekiştirici, karşılaştırma, tümel nicelik, zorunluluk ya da gelecek işareti belirdiyse dayanağını bul, yoksa kaldır. Ters yönde de bak: kaynaktaki sonuç, duygu, yargı, çekince, sınırlılık, öğretici açıklama ya da gezinme başlığı dolgu olmadığı hâlde gittiyse geri koy.

**4. Netlik denetimi.** Metni konuşmayı görmemiş okur gibi baştan oku ve yazımın ya da düzenlemenin ürettiği hataları ara: eş anlamlıyla geri gelen dolgu; kayan statü, kesinlik ya da kip; bağlayıcıyla eklenmiş ilişki; bozulan devir, özne ya da gönderge; kalan sızıntı, etiket, anons ya da metne konmuş not; cümle sonu kuyruğu, biçem fiili ya da yumuşatılmış olumsuz bulgu; istenenden fazla değişiklik. Kabuk varsa son metni `scripts/sozluk.py denetle` (ek, yazım, palet) ve `scripts/style-lint.py --teslim` ile tara, ikincisi 0 dönmeden teslim etme.

## Referans yönlendirmesi

- STE100 kaynağı ve eşikler: [Netlik omurgası](references/netlik-omurgasi.md).
- Önem cümlesi, savunma, döngüsel tekrar, etiket ve anons, kalıp giriş ve sonuç: [Retorik yapılar](references/retorik-yapilar.md).
- Başlık, paragraf ve bölüm sınırları: [Yapısal bütünlük](references/yapisal-butunluk.md).
- Kopuk paragraf, belirsiz gönderge, takılan akış: [Akıcı Türkçe](references/akicilik.md).
- Tekdüze bağlaç, etiketle kurulan ilişki, yakın tekrar: [Bağlayıcılar](references/turkce-baglayicilar.md).
- Klişe, yapay ritim, gereksiz resmiyet: [Türkçe örüntüler](references/turkce-oruntuler.md).
- Çeviri gibi okunan cümle: [Çeviri kokusu](references/turkce-ritim-ve-ceviri-kokusu.md).
- Kanıt statüsü, çekince, edilgen çatı: [Kanıt ve kesinlik](references/kanit-ve-kesinlik.md).
- Zaman ve kip: [Zamansal ankraj](references/zamansal-ankraj-ve-rapor-kipi.md).
- Tuhaf eşdizim, kalkı, terim kararsızlığı: [Sözcük birleşimleri](references/sozcuk-birlesimleri.md).
- Hangi sözcük, hangi eylem, modele özgü sözcük: [Sözcük seçimi](references/sozcuk-secimi.md).
- Yazım, alıntının eki, anlam tekrarı, tamlama, ortak öge: [Yazım ve dil bilgisi](references/yazim-ve-dil-bilgisi.md).
- Olgu yığını, desteksiz bağlaç, kapsam kayması: [Metinsel tutarlılık](references/metinsel-tutarlilik.md).
- Rapor, inceleme notu, yönetici özeti: [Rapor yazımı](references/rapor-yazimi.md).
- İstenen kavramsal giriş: [Kavramsal girişler](references/kavramsal-girisler.md).
- AI–insan metni farkları: [İnsan ve yapay metin](references/insan-ve-yapay-metin.md), Türkçe ölçüm ve `ses-profili.py`: [Ölçüm](references/insan-yz-olcumu.md).
- Konuşma sızıntısı, kullanıcıya teklif, metin dışı not: [Okura doğrudan metin](references/okura-dogrudan-metin.md).

## Çıktı biçimi

Sadece son metni ver. Değişiklik gerekmiyorsa metni baştan yazma, bunu sebebiyle bir iki cümlede söyle. `İşte düzenlenmiş metin` girişi, kapanış teklifi ya da değişiklik özeti ekleme. İnceleme istendiyse: kısa teşhis, düzeltilmiş metin, en önemli değişiklikler ve gerekçeleri.

## Kısa örnekler

**Önce**

> Gıda israfı çağımızın en önemli sorunlarından biridir. Bu çalışmada elmalar üç ay boyunca 2 °C'de ve 8 °C'de saklandı. Çürüme oranı 2 °C'de %3, 8 °C'de %17 oldu. Başka bir deyişle, 2 °C'de daha az elma çürüdü. Bulgular, doğru saklama koşullarının ürün kaybı ve ekonomi açısından hayati önem taşıdığını gözler önüne sermektedir.

**Sonra**

> Bu çalışmada elmalar üç ay boyunca 2 °C'de ve 8 °C'de saklandı. Çürüme oranı 2 °C'de %3, 8 °C'de %17 oldu. Bulgular, elma kaybının saklama sıcaklığına bağlı olduğunu gösteriyor.

Sonuç silinmedi, ölçülene daraltıldı: ekonomi ölçülmemişti.

**Önce**

> ### Örnekleme stratejisinin seçimi
>
> Model eğitiminde katmanlı örnekleme kullanılmıştır.
>
> ### Örnekleme stratejisinin önemi
>
> Örnekleme stratejisi hata oranı açısından belirleyici bir rol oynamaktadır.
>
> ### Düşük yoğunluklu bölgelerdeki etki
>
> Yukarıda belirtilen katmanlı örnekleme, düşük yoğunluklu bölgelerde hata oranını %9'dan %4'e düşürmüştür.

**Sonra**

> ### Örnekleme stratejisi
>
> Model eğitiminde katmanlı örnekleme kullanılmıştır. Bu örnekleme, düşük yoğunluklu bölgelerde hata oranını %9'dan %4'e düşürmüştür.

Tek konu üç başlığa dağılmıştı.
