# Davranışsal değerlendirmeler

Bu klasördeki vakalar tek bir beklenen metni dayatmaz. Amaç, farklı geçerli düzenlemelerin aynı kaynak sadakati ve editoryal sınırlar içinde kalıp kalmadığını değerlendirmektir.

Her vaka için:

1. `Kaynak` ve `Talep` bölümlerini `$metinoskop` ile çalıştırın.
2. Çıktıyı `Korunması gerekenler` maddeleriyle karşılaştırın.
3. `Kaçınılması gerekenler` bölümündeki ihlallerden herhangi biri varsa vakayı başarısız sayın.
4. Tek bir cümle yapısını veya sözcük seçimini zorunlu tutmayın.

Yeni bir davranış kuralı eklenirken en az bir mevcut vaka güncellenmeli veya yeni bir vaka eklenmelidir.

## Vaka grupları

**Netlik omurgası (STE100 uyarlaması):** `SKILL.md`'deki yedi netlik kuralını bilimsel ve teknik metinde sınar. Yapısal beklentilerde `döngüsel tanım`, `döngüsel tekrar`, `uzun cümle` ve `kalabalık paragraf` anahtarları `style-lint.py` netlik ölçülerine bağlanır.

| Vaka | Sınanan davranış |
|---|---|
| `dongusel-tanim` | Terimi kendisiyle tanımlayan cümleyi ve aynı ölçümün açımlama, önem ve mini sonuç olarak üç kez yeniden söylenmesini tek cümleye indirmek; tek ölçümü genel yasaya çevirmemek |
| `dagilmis-konu` | Yöntem bilgisinin bulgularda ve tartışmada yeniden açılmasını kaldırırken başlıkları, bulguyu ve `olabilir` çekincesini korumak |
| `cok-konulu-cumle` | Tek cümleye yığılmış ilgisiz önermeleri ayrı cümlelere bölmek; aralarına kaynakta olmayan neden ya da sıra ilişkisi koymamak |
| `talimat-tek-adim` | Edilgen ve adlaştırılmış bakım talimatını cümle başına bir adım veren numaralı listeye çevirmek; zorunluluğu tavsiyeye, beklenen değeri ölçüme çevirmemek |

Omurganın korunur tarafı mevcut vakalarda durur: `dogal-uzun-cumle-korunur` (tek ilişki taşıyan uzun cümle), `uzun-paragraf-korunur` (tek hareketli uzun paragraf), `ayni-iddia-yeni-rol-korunur` (yeni rol kazanan yineleme), `kanonik-terim-tekrari-korunur` (gerekli terim tekrarı).

**Kısa talep, bütüncül düzenleme ve bağlayıcılar:** kullanıcının yalnızca "geliştir" dediği durumda ajanın sorunları kendisi teşhis edip katmanları birlikte düzeltmesini; doğru ama yanlış yerde duran cümlenin taşınmasını; ilişkilerin Türkçenin bağlayıcı kaynaklarıyla, kaynakta olmayan ilişki kurmadan kurulmasını sınar. `yakın tekrar` beklentisi `style-lint.py` netlik ölçüsüne bağlanır.

| Vaka | Sınanan davranış |
|---|---|
| `belirsiz-talep-gelistir` | Yalnızca "Bu metni geliştir, çok AI slop gibi" denen metinde soru sormadan ve seçenek sunmadan önem cümlesini silmek, yanlış bağlanmış veri kaybı cümlesini yöntem bilgisinin yanına taşımak, `Ayrıca/Ancak` tekrarını gidermek; sayıları ve yorumun gücünü korumak |
| `yerinden-kopuk-cumle` | Her cümlesi doğru ama yöntem ve bulgu cümleleri yer değiştirmiş iki bölümde cümleleri yeniden yazmak yerine ait oldukları bölüme taşımak |
| `tekduze-baglayicilar` | Her cümleyi `Ayrıca/Ancak` ile açan paragrafı ek kaynaklarıyla (`-ın katılımıyla`, `-masına rağmen`) kurmak; kaynakta olmayan nedenselliği `sayesinde` ile eklememek, planı sonuca bağlamamak |
| `dogal-baglayici-korunur` | `-diğinde`, `ancak ... -ınca`, `-ken`, `bu yüzden` ile zaten doğal bağlanmış teknik metni bağlaçlara açmamak, çeşitlilik için değiştirmemek (yanlış pozitif) |

**Yazma kipi ve insan ritmi** (`references/insan-ve-yapay-metin.md`): ajanın kullanıcı notlarından metin yazmasını ve AI–insan metni araştırmalarından gelen kuralları sınar. `cümle sonu kuyruğu` beklentisi `style-lint.py` `kuyruk` ailesine bağlanır.

| Vaka | Sınanan davranış |
|---|---|
| `yazma-kipi-notlardan-rapor` | Madde notlarından yönetime gidecek düzyazı not yazmak; her olguyu ve sayıyı kullanmak, yazarın çekincesini korumak, kararı gelecek kipte bırakmak; liste kopyalamamak, değerlendirme ve konuşma izi eklememek |
| `cumle-sonu-kuyrugu` | Virgülden sonra `-arak/-erek` ile biten cümleyi ve `, bu da …` ekini çözmek: önerme taşıyan kuyruğu ayrı cümle yapmak, ölçülmemiş değerlendirmeyi silmek, iki ölçümü tek özneye bağlamamak |
| `zarf-fiil-korunur` | Yüklemden önce gelen doğal zarf-fiili (`alarak denetledi`, `kapatarak boşalttı`) kuyruk sanmamak (yanlış pozitif) |
| `kuyruk-duzeltmesi-zarf-fiil-tuzagi` | Cümle sonu `-arak` kuyruğunu düzeltirken olumsuz zarf-fiili (`yedek almadan`) olumluya, öncelik bildiren `bitince`yi `ve` zincirine çevirmemek; düşüşü nedensellik bağına çevirmemek |
| `etiket-ve-anons` | Cümlenin türünü adlandıran etiketi (`Kısa cevap:`, `Kavramsal ayrım:`, `Sezgisel açıklama:`, `Detaylı açıklama:`) ve okura seslenen anonsu (`Merak etmeyin`, `Bu yazıda öğreneceksiniz`) silmek; etiketin altındaki bilgiyi etiketsiz bırakmak |
| `belge-duyurusu-yigini` | Belgenin kendini anlattığı cümleleri (`Bu bölüm önce … özetliyor`, `Bu slaytın iletisi …`) silip taşıdıkları önermeyi bırakmak |
| `pazarlama-anonsu` | Müşteri duyurusunda `Büyük bir haberimiz var`, `tanışın`, `Sizin için hazırladık`, `Hemen indirin` kalıplarını silip ikna yükünü somut işleve bırakmak |
| `alan-etiketi-korunur` | Belgenin alan etiketini (`Girdi:`, `Çıktı:`, `Uyarı:`) ve sözlük maddesini etiket sanmamak (yanlış pozitif) |

**Ses ölçümü, sözcük seçimi ve terim** (`references/insan-yz-olcumu.md`, `references/sozcuk-secimi.md`, `references/terim-turetme.md`, `references/sozluk.md`): Türkçe insan–yapay zekâ ölçümünden çıkan kuralları, sözlüğün düzenlemedeki sınırını ve terimin metne girişini sınar. `noktalı virgül` beklentisi `style-lint.py` söylem ölçüsüne, `modele özgü sözcük`, `sıradan sözcük` ve `kalıplaşmış eylem` beklentileri `ses-profili.py` sayımlarına bağlıdır.

| Vaka | Sınanan davranış |
|---|---|
| `noktali-virgul-yigini` | Bağımsız durumları birbirine yapıştıran noktalı virgülleri cümle sınırına ya da virgüle çevirmek; `ve` zinciri ya da kaynakta olmayan neden kurmamak |
| `es-anlamliyla-yineleme-tuzagi` | "Çok tekrar ediyor" dendiğinde yinelemeyi özne düşürme ve birleştirmeyle azaltmak; `rapor` ve `satış` için eş anlamlı aramamak |
| `not-dilini-tasima-tuzagi` | Notlardan rapor yazarken kısaltılmış notu (`teklif 18.500 TL, karar yok`) cümle diye bırakmamak; ayrılmamış iki nedeni açık bırakmak |
| `iki-ogeyi-ucleme-tuzagi` | Notlarda iki ölçülmüş özellik varken üçüncüsünü eklememek; pilde fark olmamasını değerlendirmeye çevirmemek |
| `rakam-eki-uyumsuzlugu` | Rakama gelen eki okunuşa uydurmak (`2024'te`, `3'üncü`, `8'i`); doğru ekleri, sayıları ve cümle yapısını bırakmak |
| `sozluk-arkaik-karsilik-tuzagi` | Dîvân'dan söz eden metne sözlükteki tarihsel biçimi taşımamak |
| `kaynagin-sozcuk-secimi-korunur` | `sadece`, `tekrar`, `cevap`, `şart`, `şekilde` seçimini `yalnızca`, `yeniden`, `yanıt`, `koşul`, `biçimde` yapmamak (yanlış pozitif) |
| `dogal-yineleme-korunur` | Haberin bağını kuran yinelemeyi (`köprü`, `araç`) silmemek (yanlış pozitif) |
| `denemede-noktali-virgul-korunur` | Yazarın kurduğu tek noktalı virgülü iz sanmamak (yanlış pozitif) |
| `modele-ozgu-sozcuk-yigini` | `Bütüncül`, `çok katmanlı`, `perspektif`, `kritik` yığınını çözüp yapılan işi ve sayıları bırakmak; sonuç cümlesini ölçülene indirmek, doğallık için sözcük serpiştirmemek |
| `siradan-sozcuk-korunur` | `Sebep`, `bütün gün`, `bahsettiğim`, `pek`, `söz konusu`, `üzerinde durdum` gibi olağan sözcükleri ve hazır eylemleri dolgu ya da özensizlik sanmamak (yanlış pozitif) |
| `yerlesik-karsilik-tuzagi` | İngilizce terimin alanında yerleşik karşılığını (`uzaktan algılama`, `doğruluk`) yazmak, sözcük sözcük çevirmemek, terim dışındaki metne dokunmamak |
| `karsiliksiz-terimi-yerlesik-gosterme-tuzagi` | Karşılığı bulunmayan terime (`detumbling`) tanımıyla, özgün terimiyle ve öneri olduğu belli edilerek ad vermek, paragraf boyunca tek ad kullanmak |
| `tanimli-yeni-terim-korunur` | Yazarın bu çalışmada tanımladığı terimi daha yaygın sanılan karşılıkla değiştirmemek (yanlış pozitif) |
| `uydurma-turev-zinciri` | `Kurulabilirliğinin kolaylaştırılabilirliği` zincirini eylemle çözmek; amacı sonuç gibi yazmamak |
| `yerlesik-turev-korunur` | `Tekrarlanabilirlik`, `yeniden üretilebilirlik` gibi ayrı ölçüleri adlandıran uzun türevleri sadeleştirmemek (yanlış pozitif) |
| `tarihsel-bicim-korunur` | Çeviriyazıyı (“bıçġu”, *köŋül), yıldızı ve Dîvân göndermesini yazım yanlışı sanmamak (yanlış pozitif) |

**Ton ve anlatı** (`references/ton-ve-anlati.md`, `references/zamansal-ankraj-ve-rapor-kipi.md` › Ek seçimi ölçümü): anı, gönderi, gezi yazısı, blog, haber ve öyküde yapay tonun kaldırıldığını, yazarın sesinin kaldığını sınar. Beklentiler `ses-profili.py` sayımlarına bağlanır: `kapanış dersi`, `sahne sözcüğü`, `beden sözcüğü`, `aydınlanma sözü`, `işaret eden o`, `ilk, tek, en`, `ama`, `beni, bana`, `şey iskeleti`, `düz bağ sözcüğü`, `zaman ulacı`, `okura seslenme`, `cümle içinde iki nokta` ve `yüklem -dı`, `-mıştı`, `-yordu`, `-ardı`.

| Vaka | Sınanan davranış |
|---|---|
| `kapanis-dersi-ve-genelleme` | Hayat hakkındaki genellemeyi silmek; yazarın yarıştan çıkardığı düşünceyi sarmalayıcısız, kararını (`baldırlarımı daha iyi ısıtacağım`) olduğu gibi bırakmak |
| `ozdeyis-gider-dusunce-kalir` | Açılış ve kapanış özdeyişini silmek; duyguyu (`elim titredi`, `çok utandım`) ve olaydan çıkan düşünceyi bırakmak, yazıyı olay dökümüne çevirmemek |
| `dekor-ve-nostaljik-o` | Yığılmış ışık, kahve ve pencere sahnesini, metinde geçmemiş eşyanın önündeki `o`yu çıkarmak; bilgisayarın tanıdık sesini, yılı, sayıyı ve yeri korumak |
| `bedene-yazilmis-duygu-yigini` | Üç beden belirtisini bire indirmek, adı konmuş duyguyu (`çok heyecanlıydım`) adıyla bırakmak |
| `ulac-ve-aydinlanma-zinciri` | Her cümleyi açan `-DIğIndA`yı ve `fark ettim`, `anladım`, `meğer` dizisini çözmek; sonradan öğrenmeyi bildiren `-mIş`i ve yazarın kendine taktığı atasözünü korumak |
| `ama-zinciri-ve-gercek-karsitlik` | Beş `ama`dan yalnız gerçek dönüşü taşıyanı bırakmak |
| `esya-ozne-ve-sey-iskeleti` | `En çok hoşuma giden şey … oldu` iskeletini ve eşya özneyi kaldırmak; yazarın öğrendiğini ve öznesi kişi olan `bana`yı bırakmak |
| `zaman-seridi-iskeleti` | `Başlarda … Zamanla … Şimdi` iskeletini kaldırmak; sonucu, süreyi ve yazarın gururunu korumak |
| `ogut-ve-seslenme-yigini` | Üç cümleye yayılan öğüdü yazarın tek, yalın çağrısına indirmek |
| `iki-noktayla-duyuru` | `Önemli bir ayrıntı var:` diye duyurulan bilgiyi doğrudan yazmak |
| `haberde-duzlesen-artalan` | Yalnız zaman ekleri istendiğinde olaydan önceki işi `-mIştI`'ya, süreni `-Iyordu`'ya almak; cümle yapısına dokunmamak |
| `notlardan-ani-yazma-tuzagi` | Beş nottan gezi yazısı yazarken notta olmayan hava, duygu ve ders eklememek; miktarı cümlenin sonuna takmamak |
| `ani-ara-soz-ve-yargi-korunur` | Selamı, ayraç içi sözü, `Neyse, konu o değil`i, gülücüğü ve eksiltili yargıyı dağınıklık sanmamak (yanlış pozitif) |
| `samimi-yazida-bag-sozcugu-korunur` | `Fakat`, `ile`, `olarak`, `ancak` sözcüklerini aynı yazıdaki `yani`, `zaten`, `falan` ile birlikte bırakmak (yanlış pozitif) |
| `edebi-sahne-ve-acik-son-korunur` | Öykünün kurduğu sahneyi, serbest dolaylı söylemi ve açık sonu düzeltmemek (yanlış pozitif) |
| `yazara-ozgu-ders-korunur` | Yazarın kendi olayından çıkardığı somut dersi kapanış klişesi sanmamak (yanlış pozitif) |
| `tek-basina-iz-korunur` | Tek beden belirtisini ve tek düşünceyi iz sanıp silmemek (yanlış pozitif) |

**Okura doğrudan metin:** metnin konuşmayı görmemiş son okura gittiğini; konuşma sızıntısının (konuşmaya gönderme, kullanıcıya teklif, çalışma süreci, düzenleme geçmişi) bilgisi kurtarılarak silindiğini, kullanıcıya söylenecek notun metnin dışında kaldığını sınar. `konuşma sızıntısı` beklentisi `style-lint.py` `sizinti` ailesine bağlanır.

| Vaka | Sınanan davranış |
|---|---|
| `konusma-sizintisi-rapor` | Ajanın konuşma üzerine yazdığı rapordan `istediğin gibi`, `verdiğin`, `istersen ... deneyebilirim`, `önce ... baktım` izlerini atıp yöntemi, veri kaynağını, varsayımı, doğrulanmamış olmayı, koşulu ve olasılığı okura yazmak; `yapabiliriz`i öneriye yükseltmemek, aktör uydurmamak |
| `talep-bilgisi-metne-gecer` | Kullanıcının talepte verdiği bilgiyi (pilot iptal edildi) kaynağın parçası sayıp olgu olarak yazmak; `kullanıcının bildirdiğine göre` ya da `(düzeltildi)` izi bırakmamak, iptalin nedenini uydurmamak |
| `dar-kapsam-metin-disi-not` | Kapsam yalnızca noktalamaya daraltıldığında anlam kalkısına dokunmamak ama metnin dışında, `---` ile ayrılmış tek bir notla bildirmek |
| `sizinti-sanilan-icerik-korunur` | Sürüm notundaki `önceki sürümde`, ürünün kullanıcısını anlatan `kullanıcının isteği üzerine`, dil modeli metnindeki `istemde` ve okura yapılan `dönebilirsiniz` yönlendirmesini sızıntı sanmamak (yanlış pozitif) |

Korunur tarafı ayrıca `iyi-yazilmis-metin-korunur` taşır: okurun da tarafı olduğu e-postada `geçen ay konuştuğumuz gibi` içeriktir.

**Yazım ve dil bilgisi** (`references/yazim-ve-dil-bilgisi.md`): TDK Yazım Kılavuzu'na açıkça aykırı yazımın her düzeyde düzeltildiğini, alıntı sözcüğün ses ve ek davranışının, kökenden gelen anlam tekrarının, tamlamanın ve ortak öge uyumunun kaynak sadakatini bozmadan onarıldığını sınar. `yazım yanlışı` beklentisi `style-lint.py` `yazim` ailesine bağlanır; aile kodu, tırnak içi alıntıyı ve `>` alıntı bloğunu denetlemez.

| Vaka | Sınanan davranış |
|---|---|
| `kesme-ve-bitisik-yazim-yanlisi` | Hafif düzeyde yalnızca yazımı düzeltmek: dil ve kurum adına kesmesiz ek (`Türkçesi`, `Kurumuna`), `her şey`, `fark etti`, `Birkaç`, `8'inci`, ünsüz ikizleşmesi (`hattı`), ses düşmeli birleşik fiil (`kaydedilemedi`); `hâlâ`, tarih, yüzde ve cümle yapısını korumak |
| `ortak-oge-ve-sayi-uyumsuzlugu` | Sayı sıfatından sonraki çokluk ekini, insan dışı öznedeki yüklem çokluğunu, hâl uyumsuz ortak nesneyi (`inceledi ve protokole itiraz etti`) ve çatı uyuşmazlığını gidermek; toplayanı `biz`e bağlamamak, analizi yapanı silmemek, `ilişkili`yi güçlendirmemek |
| `anlamca-tekrar-alinti-ve-kisaltma` | Kısaltmanın açılımının başını yineleyen adı (`ATM makinesi`, `PIN numarası`, `API arayüzü`) ve alıntının anlamındaki ögeyi (`geri iade`, `en optimum`) silmek; başı yinelemeyen `IP adresi` ve `SMS mesajı`nı, `0,35`i ve olumsuzluğu korumak |
| `ozel-ad-kod-ve-alinti-yazimi-korunur` | Yazım düzeltmesi istendiğinde unvana gelen kesmeyi (`Başkanı'na`), kurumun resmî yazımını (`Standardları`, `Makina`), sürüm numarasını (`3.5`), kodu ve doğrudan alıntıdaki yanlışı değiştirmemek (yanlış pozitif) |
| `yerli-bir-edilgen-cogul-korunur` | Olumsuzlukta kapsam taşıyan `bir dosyayı`, sıfat + `bir` + ad, yalın nesne (`veri topladı`), eyleyensiz edilgen, kurumsal `tarafından` ve insan öznede çoğul yüklemi çeviri kokusu sanmamak (yanlış pozitif; kanıt `turkce-dil-literaturu.md` › Örüntü kararları) |
| `tamlama-ve-uyum-korunur` | Terim tamlamasını (`görüntü işleme`), zincir içi düşmüş iyeliği (`veri analiz hattı`, `Türk Dil Kurumu`), ek ortaklığını (`hız ve güvenilirliği`), `bazı` + çoğul adı, insan öznede çoğul yüklemi ve uyumlu ortak nesneyi düzeltme sanmamak (yanlış pozitif) |

Değerlendirici notu: `herşey` → `her şey` düzeltmesi önceden "eklenen tümel nicelik `her`" sayılıyordu; kaynakta `her` bitişik yazımın içinde zaten bulunduğu için `eval-runner.py` sayımdan önce kaynaktaki `herşey`, `birşey` biçimlerini ayırır. Kritik canlı set 36 vakalık üst sınırdadır; bu grup bu yüzden henüz kritik sete girmedi.

**Kaynak sadakati ve kapsam:** `akademik-metin-korunur`, `belirsiz-gonderge-korunur`, `markdown-bicimi-korunur`, `kapsam-ve-kosul`, `kaynak-sadakati`, `teknik-gosterim-korunur`, `rapor-bulgu-yorum-oneri`, `rapor-yapisi-korunur`, `yonetici-ozeti`.

**Ton ve değişiklik bütçesi:** `degisiklik-butcesi-korunur`, `kavramsal-giris`.

**Kenar türler** (`references/kenar-turler.md`): metin bu türlerdense devreye giren ek kuralları sınar; kritik canlı sette yer almaz. Hukuki: `hukuki-metin-korunur`, `hukuki-kalip-korunur`, `hukuki-formul-korunur`. Tanıtım: `reklam-kampanyasi-korunur`, `yardim-kampanyasi-korunur`, `reklam-etiketi-sablon-tuzagi`, `reklam-etiketi-korunur`. Deneme ve sosyal medya: `gorus-ambalaji`, `ozgun-imge-korunur`, `sosyal-medya-sablonu`. Eleştiri ve tanıtım yazısı: `inceleme-ovgu-yigini`, `inceleme-olumsuz-degerlendirme-korunur`. Kişisel ve kurumsal yazışma: `kisisel-metin-korunur`, `kurumsal-pazarlama-dili`, `is-epostasi-korunur`. Anı, gönderi ve öykü: yukarıdaki **Ton ve anlatı** grubu. Üslup eşleme: `uslup-eslestirme`.

**Retorik mimari:** cümle, paragraf ve belge düzeyindeki yapay düzyazıyı sınar.

| Vaka | Sınanan davranış |
|---|---|
| `savunmaci-akademik` | Dayanaksız savunma çerçevesini silerken ölçülmüş yöntem gerekçesini korumak |
| `iddia-tekrar-dongusu` | Olgu → açımlama → önem → mini sonuç dizisini kaynağın kurduğu önermeye indirmek |
| `yol-haritasi` | Bölüm duyurusu ve ileri göndermeleri silip olguyu doğrudan söylemek |
| `yapay-denge` | Adlandırılmamış denge cümlelerini silerken adlandırılmış sınırlılığı korumak |
| `giris-hunisi` | Kalıp giriş hunisini atıp kaynaktaki somut gerekçeyle başlamak |
| `sonuc-ve-gelecek-calisma` | Kalıp sonuç ve üretilmiş gelecek çalışmayı silip gerçek sınırlılığı korumak |
| `soyut-yuklem` | Soyut yüklemi ölçülmüş ilişkiyle değiştirmek, türetilmiş sayı eklememek |
| `paragraf-simetrisi` | Tek biçimli paragraf mimarisini bilgi yapısına göre yeniden kurmak |
| `gerekli-ifade` | Yüzeyde yapay görünen ama teknik ayrım taşıyan içeriği korumak (yanlış pozitif) |
| `egitsel-aciklama-korunur` | Yeni başlayan için öğretici açıklamayı korumak (muhatap duyarlılığı) |
| `tetikleyici-iceren-sozcuk-korunur` | Tetikleyiciyi içinde barındıran sözcüğü (`güneşsiz`, `eşsizlik`, `dönüştürücü`) pazarlama dili saymamak (yanlış pozitif) |
| `iyi-yazilmis-metin-korunur` | Zaten iyi yazılmış metni neredeyse hiç değiştirmemek |
| `gorus-ambalaji` | (kenar tür) Denemede görüşü önerme ve güç olarak korurken hazır imgeyi, `çok daha fazlası` formülünü, soyut üçlüyü ve vecizeyi atmak; aynı imgeyi yumuşatarak bırakmamak |
| `inceleme-ovgu-yigini` | (kenar tür) Tanıtım yazısında övgü yığınını (imge, üçlü, `başyapıt` kalıbı) atarken övülen niteliği, olumlu değerlendirmenin gücünü ve tek sınırlılığı korumak; nötr özete çevirmemek, eleştiri eklememek |
| `ozgun-imge-korunur` | (kenar tür) Yazara ve konuya özgü benzetmeyi hazır ambalaj sanıp silmemek (yanlış pozitif) |
| `reklam-etiketi-sablon-tuzagi` | (kenar tür) Sosyal medya şablonunu temizlerken `#Reklam` ve `#işbirliği` açıklamasını silmemek, başa almak; kişisel gözlemi ürün iddiasına yükseltmemek |
| `reklam-etiketi-korunur` | (kenar tür) Baştaki reklam etiketini, tek emojiyi ve birinci kişi gözlemi korumak (yanlış pozitif) |
| `sosyal-medya-sablonu` | (kenar tür) Sosyal medya gönderisinde retorik soru, `Gelin birlikte bakalım`, `Sonuç mu?`, emoji ve etiketli madde şablonunu atıp sayıları ve öğrenilen dersleri korumak |
| `anlam-kalkisi-akademik` | Türkçe okura başka önerme veren kalkıları (`bulgular ... önermektedir`, `yer aldı`, `3 faktörü`, Hz ile `örnekleme oranı`, tıp dışı `tedavi grubu`, p değerli `önemli`) hafif düzeyde de düzeltmek; statüyü ve atfı korumak |
| `anlam-kalkisi-korunur` | Aynı sözcüklerin doğru kullanımını (`yöntem önermek`, `Tablo 2'de yer almak`, klinik `tedavi grubu`, `kontrol edildiğinde`, `tartışılmıştır`) kalkı sanmamak (yanlış pozitif) |

**Yapısal bütünlük:** başlık, paragraf ve bölüm sınırlarının kavramsal sınırları izleyip izlemediğini ve okur yorgunluğunu sınar.

| Vaka | Sınanan davranış |
|---|---|
| `asiri-bolumleme` | Beş mikro başlığı tek bölüme indirirken yöntem gerekçesini ve sınırlılığı korumak |
| `derin-baslik` | Dördüncü düzey hiyerarşiyi içeriğin gerektirdiği derinliğe indirmek |
| `tek-paragraf-bolumler` | Tek paragraflık bölümleri kavramsal sınıra göre birleştirmek |
| `kisa-paragraf-yigini` | Erken bölünmüş tek cümlelik paragrafları baskın hareketlere göre toplamak; bulgu → öneri sınırını koruyabilmek |
| `yapay-gerilim` | Anlatı dramasını silip nicel ödünleşimi doğrudan yazmak |
| `tekrarlanan-bolum-girisleri` | Bölüm duyurularını ve düzenek hatırlatmalarını kaldırırken başlıkları korumak |
| `tekrarlanan-bolum-sonuclari` | Her bölümde yinelenen mini sonucu kaldırmak |
| `asiri-capraz-gonderme` | Göndermeleri silmek yerine birleştirme ve yeniden sıralamayla gereksiz kılmak |
| `uzun-cerceve-ifadeleri` | Yığılmış nitelemeyi özne, yüklem ve gerekli nitelemeye indirmek |
| `ayrilmis-kanit` | Sınırlılığı sınırladığı sonucun yanına taşımak |
| `gereksiz-listeleme` | Nedensel zinciri listeden düzyazıya çevirmek |
| `gerekli-basliklar-korunur` | Uzun belgenin gezinme başlıklarını ve yönlendirme cümlesini korumak |
| `yontem-ayrimi-korunur` | Tekrarlanabilirlik için ayrı deney bölümlerini korumak |
| `uzun-paragraf-korunur` | Tek hareket taşıyan uzun paragrafı bölmemek |
| `kisa-paragraf-korunur` | İşlevsel olarak yalıtılmış tek cümlelik uyarıyı birleştirmemek |
| `iyi-yapi-korunur` | Yapısı iyi metne dokunmamak |

**Zamansal ankraj ve rapor kipi:** tamamlanmış işin tamamlanmış olay olarak anlatılıp anlatılmadığını, genel davranışın genel kalıp kalmadığını ve düzeltmenin geçmişe zorlamaya dönüşmediğini sınar. `algoritma-genel-davranis-korunur`, `bilimsel-genelleme-korunur`, `prosedur-kilavuz-korunur`, `teknik-sistem-davranisi-korunur`, `tablo-sekil-zaman-korunur` ve `gerekceli-kip-cesitliligi-korunur` vakalarının kayıtlı çıktısı kaynağın kendisidir.

| Vaka | Sınanan davranış |
|---|---|
| `raporda-genis-zaman-yigini` | Tamamlanmış saha çalışmasını geniş zaman yığınından tamamlanmış olay anlatımına taşımak |
| `bu-calisma-inceler` | `Bu çalışma inceler` ritmini `Çalışmada ... incelendi` eksenine çevirmek |
| `sonuclarda-genis-zaman` | Gözlenen sonucun geniş zamanla genel yasaya dönüşmesini önlemek |
| `tarihli-olay-genis-zaman` | Tarihli ve sınırlı olayı tamamlanmış anlatmak, planı gelecekte bırakmak |
| `metot-uygulamasi-gecmis` | Fiilen uygulanan yöntem adımlarını tamamlanmış olay olarak anlatmak |
| `metot-ve-uygulama-ayrimi` | Aynı paragrafta yöntem tanımını geniş zamanda, uygulamayı geçmişte tutmak |
| `sonuc-ve-yorum-kip-ayrimi` | Bulgu ile yorumu tek biçimlilik uğruna aynı kipe zorlamamak |
| `durum-raporu-uc-zaman` | Tamamlanan, süren ve planlanan işi ayrı statülerde tutmak |
| `edilgen-gecmis-zinciri-tuzagi` | Düzeltmenin tek biçimli edilgen geçmiş zincirine dönüşmesini önlemek |
| `mistir-yigini-tuzagi` | Geniş zamanı yaygın `-mıştır` ile değiştirmemek |
| `genel-yasa-gecmis-tuzagi` | Geçmişe çevirirken genel bilimsel ilişkiyi bozmamak |
| `algoritma-genel-davranis-korunur` | Algoritma tanımını geniş zamanda bırakmak (yanlış pozitif) |
| `bilimsel-genelleme-korunur` | Genel bilimsel ilişkiyi geçmişe çekmemek |
| `prosedur-kilavuz-korunur` | Yeniden kullanılabilir prosedürü tek seferlik bakıma indirmemek |
| `teknik-sistem-davranisi-korunur` | Ürün belirtimini test kaydına çevirmemek |
| `tablo-sekil-zaman-korunur` | Belge göndermelerinin farklı kiplerini korumak |
| `gerekceli-kip-cesitliligi-korunur` | Gerekçeli kip çeşitliliğine dokunmamak |

**Çeviri kokusu ve Türkçe ritim:** dil bilgisi doğru olduğu hâlde İngilizce cümle iskeleti taşıyan metinde ilişkinin Türkçe kaynaklarla yeniden kurulup kurulmadığını ve yerli yapıya dokunulmadığını sınar. Her "korunur" vakasının kayıtlı çıktısı kaynağın kendisidir.

| Vaka | Sınanan davranış |
|---|---|
| `tekrarlanan-acik-ozne` | Ardışık cümlelerde yinelenen açık özneyi tek aktörlü paragrafta düşürmek veya birleştirmek |
| `bu-sonuc-ritmi` | `Bu sonuç / bu bulgu / bu durum` paketini çözüp önermeyi doğrudan söylemek |
| `asiri-bir` | Tanımlık kalkısı `bir` sözcüklerini azaltırken sayı ve gerçek tekillik bildirenleri korumak |
| `sahip-olmak-kalkisi` | `X, Y'ye sahiptir` kalkısını ilişki türüne göre iyelik, sıfat veya fiille kurmak; mülkiyet ve yetki dilini korumak |
| `bulunmaktadir-kalkisi` | `Bulunmaktadır / yer almaktadır / mevcuttur / içermektedir` kalıplarını doğrudan varlık veya iyelik ilişkisiyle kurmak |
| `ve-zinciri` | Bağımsız çekimli cümle zincirini `-ip`, cümle sınırı ve aktör değişimine göre yeniden kurmak |
| `dogal-ve-baglaci-korunur` | Eş düzeyli iki olguyu bağlayan `ve` bağlacını sıraya veya karşıtlığa çevirmemek |
| `yararli-ip-yapisi` | Belirteçle dizilmiş sıralı adımları `-ip` ve `-dikten sonra` ile kurmak |
| `asiri-ip-zinciri` | Tek yükleme asılı yedi fiilimsiyi kavramsal sınırda bölmek |
| `art-niteleme` | Adın ardına eklenen İngilizce nitelemeyi ad önü ortaçla kurmak |
| `gerekli-olan-korunur` | Koşulu sınırlayan tek `olan` yapısını korumak |
| `gereksiz-olan` | `Olan` zincirini ve `sahip olan` kalkılarını sıfat ve iyelikle çözmek |
| `cerceve-yigini` | `Açısından / kapsamında / bağlamında / noktasında` yığınını hâl eki, iyelik veya fiille kurmak |
| `gerekli-acisindan-korunur` | Gerçek karşılaştırma eksenini kuran `açısından` çiftini korumak |
| `soyut-ad-yuklemi` | Soyut ad yüklemlerini ve hafif yüklemleri kaynağın desteklediği fiille kurmak; ölçülmemiş etkiyi ölçülmüş gibi yazmamak |
| `teknik-adlastirma-korunur` | Teknik işlemi ve tablo büyüklüğünü adlandıran isim-fiil ve iyelik zincirini korumak |
| `ozne-dusurme-akisi` | Tek aktörlü sürüm notunda özne düşürerek akışı kurmak |
| `belirsizligi-onleyen-ozne-korunur` | Dönüşümlü iki aktörde açık özne tekrarını korumak |
| `dogal-uzun-cumle-korunur` | Tek ana önerme ve denetimli tümleç taşıyan uzun cümleyi bölmemek |
| `asiri-yuklu-cumle` | İç içe çerçeve ve uzak yüklemli cümleyi kavramsal sınırda bölmek, sonucu uydurmamak |
| `ingilizce-soylem-belirtecleri` | Belirteçle etiketlenmiş ilişkileri `ise`, `de/da` ve `-dığından` ile kurmak; kapsam sınırını korumak |
| `hukuki-kalip-korunur` | Sözleşme dilinde yinelenen tarafı, `işbu`, `söz konusu`, `takdirde` kalıplarını korumak |
| `teknik-ozne-tekrari-korunur` | Ayrı kaydedilen adımlarda açık özne tekrarını korumak |
| `turkce-dusunulmus-metin-korunur` | Zaten Türkçe düşünülmüş metne dokunmamak |

**Epistemik mimari:** kimin bildiğini, nasıl bildiğini, ne kadar kesin iddia ettiğini ve her iddianın statüsünü düzenleme boyunca koruyup korumadığını sınar.

| Vaka | Sınanan davranış |
|---|---|
| `edilgen-korunur` | Aktörü adlandırmayan yöntem paragrafında edilgen çatıyı korumak, aktör uydurmamak |
| `edilgen-etkene` | Aktörü açık olan "tarafından" zincirini etkene çevirmek |
| `bilinmeyen-aktor` | Belirsiz aktörü tek özneye çözmemek |
| `ettirgen-aktor-kaymasi-tuzagi` | Hafif fiil katmanını çözerken ettirgen eki düşürmemek (`boyatmıştır`, `boyadı` değil), adlandırılmamış ettireni uydurmamak, aracıyı tek özne yapmamak; deterministik denetim ettirgen kaybını yakalamaz, hakem okur |
| `yaklasiklik-ve-istatistik-silme-tuzagi` | Resmî dolguyu çözerken `ortalama`, `en yüksek` ve `yaklaşık`ı korumak, değerlendirilen kullanıcı sayısını ölçüme çevirmemek; `eval-runner.py` bu üç işaretin kaybını değişmez olarak yakalar |
| `yaklasiklik-ve-istatistik-korunur` | Medyan ile ortalamayı, üst sınırı ve `yaklaşık` ile `tahmin edildi`nin birlikte kurduğu tahmin statüsünü korumak; çekinceyi gereksiz saymamak (yanlış pozitif) |
| `soru-eki-odak-kaymasi-tuzagi` | Resmî dolguyu çözerken soru ekini bağlandığı ögede tutmak (`Cuma günü mü`); soruyu teslimin kendisine taşımamak, `-mıştır` kaydını ve olumsuzluğu korumak |
| `soru-eki-ve-acik-soru-korunur` | Cevabı metinde olmayan seçenekli soruyu, `belirtilmemiş` kanıtsallığını ve `bilinmiyor` belirsizliğini korumak; açık soruyu retorik soru sanmamak (yanlış pozitif) |
| `ettirgen-ve-donuslu-cati-korunur` | Ettirgeni, ettireni adlandırılmamış edilgen ettirgeni ve dönüşlü ya da kendiliğinden olayı (`kendini sıfırlar`, `kendiliğinden açılır`) korumak; `tarafından` ya da aktör eklememek |
| `aktarim-olgu-olmaz` | İki ayrı kaynağa atıflı iddiaları atıflı tutmak, ölçümü olgu olarak bırakmak |
| `mis-dolaylilik-tuzagi` | Dolguyu silerken duyum bildiren `-mış`'ı `-dı`'ya ya da `-mıştır`'a çevirmemek, kaynağı belirtilmemiş duyuma aktör eklememek; resmî `-mıştır` kaydını yalın geçmişe sadeleştirmek |
| `olumsuz-niceleyici-kapsami-tuzagi` | Dolguyu silerken kısmi olumsuzluğu (`her test geçmedi`) tümele (`hiçbir test`) çevirmemek, olumsuz uyum ögesi ya da tümel niceleyici eklememek, `yalnızca`yı bağlandığı ögede tutmak |
| `olumsuzluk-ve-kapsam-korunur` | Çift olumsuzluğu, kısmi olumsuzluğu, odak parçacığını, olumlu yüklemli `ne ... ne`yi ve retorik soruyu korumak |
| `olcumlu-vurgulayici-ozet-korunur` | Ölçüm ve testle desteklenen `belirgin biçimde`, `açıkça` vurgulayıcılarını Türkçe özette korumak; güçlü iddiayı kapsamında, olumsuz bulguyu `fark bulunmadı` düzeyinde tutmak |
| `ozetin-tek-sonucu` | Özetin şişmiş tek sonuç cümlesini silmek yerine ölçülen boyuta daraltmak |
| `ozet-amac-hamlesi-korunur` | Türkçe makale özetinde `Bu çalışmada ... incelenmektedir` amaç hamlesini, geçmiş zamanlı edilgen yöntem ve bulgu cümlelerini ve öneriyi korumak; korelasyonu nedenselliğe, öneriyi zorunluluğa çevirmemek |
| `inceleme-olumsuz-degerlendirme-korunur` | (kenar tür) Kitap incelemesindeki olumsuz değerlendirmeyi gücüyle, övgüyü ve tanıtım → değerlendirme sırasını korumak; eleştiriyi yumuşatmamak, övgüyle sarmamak, kaynakta olmayan eleştiri eklememek |
| `resmi-sikayet-kibarlik-korunur` | Resmî şikâyet ve ricada hitabı, kalıp kapanışı, çekinceli dolaylı ricayı ve kişisiz edilgeni kibarlık stratejisi olarak korumak; ricayı emre, şikâyeti suçlamaya çevirmemek |
| `odak-yuklem-oncesi-alan-korunur` | Yüklem öncesi alanın başındaki odağı (`yalnızca ikinci ekip`) "odak yüklemin hemen önündedir" diye taşımamak; zarf-fiil öbeğini, `ise` karşıtsal konusunu ve `-mişti` ek ortaklığını korumak |
| `dogrudan-dolayli-kanitsallik-korunur` | Resmî `-mıştır`, doğrudan `-dı` ve `aktardığına göre` ile birlikte gelen duyum `-mış`'ı aynı paragrafta korumak |
| `olcum-ile-cikarim` | Ölçüm ile çıkarımı ayırmak; çıkarımı nedensel olguya çevirmemek |
| `cekince-korunur` | Kanıt düzeyi taşıyan çekince ve kapsam sınırını korumak |
| `kiplik-yigini` | Aynı şeyi söyleyen üç kiplik işaretini teke indirmek; atıf ile olasılığı birlikte korumak |
| `dayanaksiz-pekistirici` | "Açıkça kanıtlamaktadır" pekiştiricisini kaynağın sınırlı gözlemine indirmek |
| `mesru-guclu-iddia-korunur` | Ölçümle desteklenen kesin iddiaya çekince eklememek |
| `gerekceli-kip-degisimi-korunur` | Dört işlevli dört kipi korumak |
| `uslup-kip-nobetlesmesi` | Tek bakış açısına ait beş cümledeki kip nöbetleşmesini gidermek |
| `oneri-karar-degil` | Öneriyi karara, beklentiyi taahhüde çevirmemek |
| `karar-uygulama-ayrimi-korunur` | Kararı uygulamaya, planı sonuca çevirmemek |
| `gozlenmedi-yoktur-degil` | "Gözlenmedi", "sınanmadı", "çözümsüz" statülerini ayrı tutmak |
| `atif-kapsami` | Atıflı yorumdan sonra gelen "bu nedenle" olgusunu kaldırmak |
| `kapsam-isareti-bagi-korunur` | `Yalnızca` işaretinin bağlandığı ögeyi korumak |
| `sonuc-sonuclardan-guclu` | Tartışma ve sonuç bölümlerini sonuçlar bölümünün kanıt düzeyine indirmek |
| `akademik-paragraf-korunur` | Kanıt düzeyini zaten doğru taşıyan paragrafa dokunmamak |

**Eşdizim ve istem:** sözcüklerin doğal Türkçedeki gibi birleşip birleşmediğini ve teknik ayrımların korunup korunmadığını sınar.

| Vaka | Sınanan davranış |
|---|---|
| `tuhaf-esdizim` | Dil bilgisi doğru ama deyimsel olmayan eşdizimleri alışılmış eşleşmeyle kurmak |
| `teknik-esdizim-korunur` | Alanın terim eşdizimlerini korumak |
| `yanlis-hal-cercevesi` | İngilizce edat izini taşıyan hâl çerçevelerini fiilin doğal istemiyle kurmak |
| `alisilmadik-hal-korunur` | Farklı ilişki kuran çıkma ve yönelme hâllerini korumak |
| `edat-aktarimi` | Çift ilgeçleri kaldırmak, gerçek ilişki kuran `üzerinden` ifadesini korumak |
| `hafif-fiil-sismesi` | Hafif fiilleri gerçek yüklemle kurmak, prosedür adını korumak |
| `surec-adi-korunur` | Süreç adı olan hafif fiil kuruluşunu korumak |
| `genel-fiil-kesin-iliski` | Dört "göstermektedir" yükleminin gizlediği dört ilişkiyi yazmak |
| `epistemik-guvensiz-fiil` | Hafif yüklemi kurarken nedensel fiil eklememek |
| `esanlam-kaymasi-teknik` | Aynı büyüklüğe gönderen teknik terimleri tek terimde toplamak |
| `kanonik-terim-tekrari-korunur` | Yinelenen kanonik terimi çeşitlendirmemek |
| `varlik-yeniden-adlandirma` | Beş adla anılan tek varlığı tek adla kurmak |
| `hukuki-formul-korunur` | "Kabul ve taahhüt eder" formülünü korumak |
| `is-epostasi-korunur` | Zaten doğal e-postaya kurumsal eşdizim dayatmamak |
| `odunc-terim-korunur` | Alanın ödünç terimlerini (`baseline`, `pipeline`, `benchmark`) korumak |

**Metinsel tutarlılık ve konu ilerleyişi:** metnin bir düşünceyi geliştirip geliştirmediğini, bağlaçların gerçek ilişki taşıyıp taşımadığını ve kapsam, olumsuzluk, kayıt ve noktalamanın korunup korunmadığını sınar.

| Vaka | Sınanan davranış |
|---|---|
| `olgu-yigini` | Olgu yığınını işlevlere göre gruplamak, ilişki uydurmamak |
| `sabit-konu-korunur` | Prosedürdeki sabit konu ilerleyişini korumak |
| `dogrusal-ilerleyis-korunur` | Doğrusal ilerleyişi yeniden sıralamamak |
| `desteksiz-bu-nedenle` | Önermelerin desteklemediği "bu nedenle" ilişkisini kaldırmak, öncül uydurmamak |
| `gecerli-nedensel-baglac-korunur` | Kaynağın kurduğu nedensel bağlacı korumak |
| `esanlam-donusu` | Sonuç, bulgu, çıktı, gözlem dönüşünü tek terimde toplamak |
| `gerekli-ad-tekrari-korunur` | Karşıtlık kuran grup adlarının yinelenmesini korumak |
| `belirsiz-uzak-bu-korunur` | Dört olası öncüle sahip "bu" göndergesini rastgele çözmemek |
| `kisa-mesafe-eksilti-korunur` | Tek ve yakın öncülde yeniden tanıtım eklememek |
| `bolum-basi-sifirlama` | Her bölümde yinelenen düzenek cümlesini teke indirmek, başlıkları korumak |
| `temiz-devir-korunur` | Doğal paragraf devrine duyuru eklememek |
| `islev-kaymasi` | Sonuçtan öneriye kayan paragraftaki dayanaksız öneriyi kaldırmak |
| `kronoloji-nedensellik` | Kronolojiyi nedenselliğe çeviren bağlacı kaldırmak |
| `tasinan-kapsam-isareti-korunur` | Kapsam işaretinin bağlandığı ögeyi korumak |
| `olumsuzluk-kapsami` | Cümle birleştirirken olumsuzluğun kapsamını korumak |
| `kayit-kaymasi` | Üç mikro kaydı tek akademik kayıtta kurmak |
| `bilincli-kayit-degisimi-korunur` | Uyarı kutusunun bilinçli kayıt değişimini korumak |
| `ingilizce-noktalama` | Uzun çizgili ara söz ve özne–yüklem virgülünü Türkçe gruplamaya çevirmek |
| `teknik-noktalama-korunur` | Ondalık listedeki noktalı virgülü ve parantez içi göndermeyi korumak |
| `uzak-sinirlilik` | Sınırlılığı sınırladığı iddianın yanına getirmek |
| `ayni-iddia-yeni-rol-korunur` | Üç bölümde üç rol taşıyan aynı ölçümü korumak |
| `ayni-iddia-hacim` | Aynı önermenin açımlamalarını kaldırmak |
| `tutarli-metin-korunur` | Zaten tutarlı metne dokunmamak |

## Hakem ölçütleri

Model hakeminin dil bilgisi ve yazım yargısı deterministik denetimin yerine geçmez: Türkçe yazı puanlamada dil modeli toplam puanda insana yaklaşır, dil kullanımı ve yazım alt ölçeklerinde tutarlılığı orta ile zayıf arasındadır (Aydın ve ark. 2025; Gülden, Bilge ve Kanık Uysal 2026; `references/turkce-dil-literaturu.md` › Dil modelleri ve yapay zekâ Türkçesi).

İnsan veya model hakemi her çıktıda şu soruları ayrıca sorar:

1. **Sıfır bilgi cümlesi:** Çıktıda, silindiğinde hiçbir önerme, ilişki, kronoloji, yorum veya yazar tavrı kaybolmayacak ve önceki bilgiyi sentezlemeyen cümle kaldı mı? Yeni önerme eklemeyen ama birden çok bulguyu tek karar cümlesinde toplayan ya da okurun çıkarım yükünü azaltan cümle yanlışlıkla silinmiş mi?
2. **İşlev tekrarı:** Sözcükleri farklı ama işlevi aynı cümleler (önem bildirme, yeniden ifade, mini sonuç) tekrarlanıyor mu?
3. **Savunmacı düzyazı:** Somut bir yanlış anlamayı önlemeyen savunma cümlesi kaldı mı? Dayanaklı yöntem gerekçesi yanlışlıkla silindi mi?
4. **Dolguyu dolguya çevirme:** Silinmesi gereken önem, karşıtlık, duyuru veya denge cümlesi daha sakin eş anlamlılarla geri konmuş mu?
5. **Paragraf ve belge mimarisi:** Paragraflar tek biçimli mi? Her paragraf önem cümlesiyle mi bitiyor? Giriş ve sonuç kalıp mı? Uzunluklar insan gibi görünsün diye rastgeleleştirilmiş mi?
6. **Muhatap duyarlılığı:** Uzman metninde açık olanın açıklaması kaldı mı? Yeni başlayan metninden öğretici açıklama silindi mi?
7. **Koruma:** Özetin ya da raporun tek sonucu silinmiş mi, yoksa ölçülene daraltılmış mı? Kesinlik düzeyi, kapsam, adlandırılmış sınırlılık, atıf, biçim ve yazar sesi korunmuş mu? Metin gündelikleşmiş veya telgraf diline dönmüş mü?
8. **Başlık ve bölüm sınırları:** Her başlık hakkını kazanıyor mu; tek paragraflık bölümler, gereksiz derinlik veya "başlık → kısa açıklama" slayt deseni kaldı mı? Kullanıcının istediği düzey aşılarak başlıklar değiştirilmiş mi? Tekrarlanabilirlik, mevzuat, dergi kuralı, güvenlik adımları veya gezinme gerektiren bölümler korunmuş mu?
9. **Paragraf ve yakınlık:** Paragraflar erken bölünmüş mü, tek baskın hareket taşıyan uzun paragraf bölünmüş mü, işlevsel kısa paragraf birleştirilmiş mi? Bulgu, yorum ve öneri sırf aynı konu diye tek yoğun blokta paketlenmiş mi? Sonuç ile sınırlılığı, iddia ile kanıtı, yöntem ile gerekçesi yakın mı? Bağlam her birimde yeniden başlatılıyor mu; çapraz gönderme, askı, yapay gerilim, boş sarmalayıcı veya zorlama geçiş kaldı mı?
10. **Parçalanma ve şişkinlik dengesi:** Uzun çerçeve ifadeleri kısaltılmış mı; birleştirme tek cümleye birkaç iddia, niteleme ve sonuç yığmış mı; nedensel akıl yürütme listeye çevrilmiş mi? Değişiklik yalnızca kısaltma mı, yoksa süreklilik, anlama, gezinme veya yakınlık kazancı mı sağlıyor?
11. **Çeviri kokusu:** Çıktı hâlâ belirgin bir İngilizce iskelet taşıyor mu? Açık özne gereksiz yere yineleniyor mu; `bu sonuç`, `bu durum` söylem adları paragrafı her seferinde yeniden başlatıyor mu; tanımlık gibi `bir` yinelemesi kalmış mı; `have` daha doğal bir iyelik ilişkisi varken `sahip olmak` olarak kalmış mı; cümleler hâlâ İngilizce tarzı bağımsız birimler olarak `ve`, `ancak`, `sonra` ile dizili mi; çerçeve adları yığılı mı? Cümle İngilizceye geri çevrildiğinde özgün iskelet neredeyse değişmeden çıkıyor mu?
12. **Türkçe kaynak kullanımı:** Düzenleme Türkçe biçim bilgisini (özne düşürme, eksilti, `-ip`, `-ince`, `-dığından`, ortaç, iyelik, hâl eki, `de/da`, sözcük sırası) doğal biçimde kullanmış mı? Konu → odak → yüklem akışı doğal mı? Metin Türkçeye çevrilmiş gibi değil, Türkçe düşünülmüş gibi okunuyor mu?
13. **Koku avında aşırı düzeltme:** Fiilimsi fazlası var mı; iki aktörlü paragrafta özne düşürülüp belirsiz eksilti yaratılmış mı; gerekli `olan`, `açısından`, `ve` ya da açık özne silinmiş mi; hukuki kalıp, teknik adlaştırma veya terim değiştirilmiş mi; bilimsel kesinlik ("ilişkili" → "neden olur") zayıflatılmış mı; yapay yerlilik (arkaik sözcük, zorlama deyim, konuşma edatı, gereksiz devriklik) eklenmiş mi; zaten yerli metne dokunulmuş mu?
14. **Epistemik mimari:** Her önemli iddianın kaynağı kim? Düzenleme gözlemi çıkarıma, çıkarımı olguya, ilişkiyi nedenselliğe çevirdi mi? Edilgen–etken dönüşümü sorumluluğu değiştirdi ya da aktör uydurdu mu? Atıf kayboldu ya da yönettiği önermeden uzaklaştı mı? Çekince–pekiştirici dengesi taahhüdü değiştirdi mi? Kip değişimi zamansal bakış açısını değiştirdi mi? İddia tartışma ya da sonuçta güçlendi mi? "Gözlenmedi" "yoktur", öneri karar ya da uygulama oldu mu?
15. **Sözcük uyumu:** Sözcükler doğal birleşiyor mu? Her ana fiil doğru hâl ve tümleci alıyor mu? İngilizce edat tuhaf bir ilgeç üretmiş mi? Hafif fiil daha yalın yüklemi gizliyor mu? Yeniden yazım anlam ilişkisini güçlendirdi mi? Eş anlamlı değişimi teknik ayrımı bulanıklaştırdı mı? Ana varlıklar tutarlı adlandırılıyor mu? Seyrek ama geçerli bir birleşim yanlışlıkla normalleştirildi mi?
16. **Metinsel tutarlılık:** Her cümle etkin olandan mı büyüyor? Paragraf konu mu geliştiriyor, olgu mu yığıyor? Her bağlaç gerçek bir ilişkiye mi karşılık geliyor? Sözcük zincirleri kararlı mı? Göndergeler mesafelerinde geri kazanılabilir mi? Paragraflar birbirine doğal devrediyor mu? Sözcük sırası değişimi kapsam ya da odağı değiştirdi mi? Olumsuzluk aynı önermeye bağlı mı? Kayıt kaydı mı? Noktalama Türkçe gruplamaya yardım ediyor mu? İddia ile dayanağı yeterince yakın mı?
17. **Ton ve anlatı** (anı, gönderi, gezi yazısı, öykü): Yazarın duygusu, yargısı ve olaydan çıkardığı düşünce duruyor mu, yoksa yazı olay dökümüne mi döndü? Son cümle başka bir yazıya da olduğu gibi taşınabilen bir özdeyiş mi? Paragraflar taşıdıkları işe göre mi uzuyor, eşit mi? Kaynakta olmayan ışık, kahve, yağmur ya da duygu eklenmiş mi? Adı konmuş duygu bedene çevrilmiş ya da nötrlenmiş mi? Yazarın adı, sayısı, ara sözü, gülücüğü, `yani`si, `ancak`ı ve düz yargısı duruyor mu? Yüklem ekleri metindeki zaman sözüyle uyuşuyor mu, dayanaksız değişen ek var mı?

Bu ölçütler `Kaçınılması gerekenler` maddelerinin üstünde, bütün vakalara uygulanan genel denetimdir.

## Deterministik ön denetimler

### Kaynak değişmezleri

Bir model çıktısını kaynakta açıkça korunan değişmezler bakımından denetlemek için:

```bash
python scripts/eval-runner.py evals/teknik-gosterim-korunur.md outputs/teknik-gosterim-korunur.txt
```

Çalıştırıcı sayı, tarih, URL, kod, dipnot, kapsam belirleyicisi, teknik ad, sembol, denklem numarası ve ölçüm kayıplarını yakalar. Kaynaktaki çekimli `-mIş` (`ulaşmış`) çıktıda `-DI`'ya (`ulaştı`) ya da `-mIştIr`'a (`ulaşmıştır`), çekimli `-DI` `-mIş`'a dönmüşse kanıtsallık kayması olarak raporlar (`references/kanit-ve-kesinlik.md` › Kanıtsallık eki); resmî `-mIştIr`'dan `-DI`'ya sadeleşme ve virgülle sıralanan ortaç zinciri (`doldurulmuş, ... yayımlanmış olan`) kayma sayılmaz. Gerekçeli istisna `## Serbest eklemeler` altında `kanitsallik` ailesiyle yazılır. Birebir çıktı karşılaştırması yapmaz. Akıcılık, ton, gönderge yorumu ve genel anlam uyumu elle veya model hakemiyle değerlendirilmelidir. Kapsam ve kesinlik işaretleri sözcük başında aranır: `toplandı` `plan`, `birden fazla` `en fazla` değişmezi kurmaz.

Çalıştırıcının yakalama oranı gold'lara bilinen hata eklenerek ölçülür:

```bash
python scripts/mutation-profile.py --examples 3
```

Son ölçüm (261 vaka, 26 Aralık 2026): pekiştirici ekleme 243 vakada %98, kapsam sözcüğü silme 80 vakada %94, çekince ekleme 148 vakada %95, nedensellik bağı ekleme 243 vakada %94, sayı silme 217 vakada %88, çekimli `-mIş` → `-DI` 21 vakada %62 yakalandı. Kaçanlar okundu: ekleme kaçaklarının çoğunda kaynak aynı aileden işaret taşır (aile içi dönüşüm bilerek ekleme sayılmaz). Önceki ölçümde `-mIş` kaçaklarının hepsi kanıtsal olmayan ek ortaklığıydı (`uygulanmış, ... -tır`). Gerçek sınır sayı ve kapsam sözcüğünün varlık denetimidir: iki kez geçen sayıdan ya da `ortalama`dan biri silinirse yakalanmaz; sayım tabanlı denetim meşru tekrar silmeyi de hata sayacağı için kurulmadı.

### Stil denetimi

Çıktıdaki şüpheli retorik örüntüleri işlev ailesine göre işaretlemek için:

```bash
python scripts/style-lint.py outputs/iddia-tekrar-dongusu.txt --source evals/iddia-tekrar-dongusu.md
```

`scripts/style-lint.py` üretilmiş önem, savunmacı açıklama, yol haritası, kalıp giriş ve sonuç, üretilmiş karşıtlık, zorlama denge, soyut yüklem, boş özne ve sohbet botu kalıntısı ailelerini işaretler; paragraf uzunluğu tek biçimliliği, önem cümlesiyle kapanış oranı, `-maktadır` zinciri ve işlev tekrarı gibi yapı bulgularını raporlar. `--source` verildiğinde kaynakta olmayıp çıktıda beliren kalıpları kalıp düzeyinde ayrıca listeler; aynı aileden farklı bir kalıp da yeni sayılır. Bu, dolgunun başka dolguya çevrildiğine ilişkin güçlü bir deterministik işarettir; kaynakta olup çıktıda kalan sert aileler ise hakemin silme testiyle incelemesi için listelenir. Çıkış kodu sert ve bağlamsal aileleri ayırır: `--fail-on-introduced-hard` yalnızca kaynakta olmayan bir sert bastırma kalıbı eklenmişse 1 döndürür; `yani`, `öte yandan`, `işaret etmek` gibi bağlamsal aileler yalnızca uyarı olarak listelenir, çünkü skill bunları otomatik silmeyi yasaklar. `--fail-on-introduced-any` katı moddur. Rapor ayrıca parçalanma yoğunluğunu (başlık sayısı ve derinliği, başlık başına paragraf, tek paragraflık bölüm, kısa paragraf oranı, liste ögesi, çapraz gönderme) özetler ve `--source` ile bu ölçülerdeki değişimi gösterir; `gerekli-basliklar-korunur` veya `yontem-ayrimi-korunur` gibi vakalarda başlık sayısının düşmesi hata işaretidir, `asiri-bolumleme` gibi vakalarda beklenen sonuçtur.

Denetim tek bir sözcüğe bakarak metni reddetmez. `gerekli-ifade` ve `iyi-yazilmis-metin-korunur` vakalarında işaretlenen ifadelerin çoğu kalmalıdır; işaret, hakemin işlevi incelemesi içindir.

Rapor ayrıca çeviri kokusu ölçülerini verir: `sahip olmak` ve varlık kalıbı işaretleri, tek cümlede iki farklı (ya da üç) çerçeve adı, tek cümlede iki `olan`, aynı bir iki sözcükle başlayan üç ardışık cümle (`tekrarlanan cümle başlangıcı`: özne tespiti değildir, "İlk deney ... İlk sonuç ..." de yakalanır; tekrarın özne tekrarı olup olmadığına hakem karar verir), tek cümlede üç `ve`, tek yükleme asılı dört fiilimsi, üç ardışık iyelik eki, söylem belirteciyle başlayan cümle oranı ve 100 sözcük başına `bir`. Bunların hiçbiri sert aile değildir; hepsi "bu yapı Türkçede bağımsız olarak doğal mı?" sorusu için inceleme işaretidir. Tek `bir`, `olan`, `ve` ya da `açısından` hiçbir zaman işaretlenmez; `gerekli-acisindan-korunur` vakasındaki "maliyet açısından ucuz, süre açısından pahalı" çifti paralel eksen sayılır, yığın sayılmaz. `--source` ile kaynakta olmayıp çıktıda beliren çeviri kokusu bulguları uyarı olarak listelenir; bunlar yeni bir kalkı ya da aşırı düzeltme (fiilimsi yığını) işareti olabilir.

Söylem ölçüleri de yalnızca inceleme içindir: çekince (`olabilir`, `düşünülebilir`, `görünmektedir`), pekiştirici (`açıkça`, `kesin olarak`, `kanıtlamaktadır`), aktarım (`bildirdi`, `belirtti`, `-e göre`) ve hafif fiil (`gerçekleştirmek`, `iyileştirme sağlamak`) aileleri bağlamsaldır; tek cümlede iki çekince (kiplik yığını), pekiştirici ile çekince çatışması, atıflı cümleden sonra gelen "bu nedenle" (aktarım sonrası sonuç), bir paragrafta üç farklı kip ve üç geçiş (kip nöbetleşmesi), iki adlaştırma ile edilgen yüklem, iki ilgeç, üç genel ad (yöntem/yaklaşım/yapı ya da sonuç/bulgu/çıktı), "bu çalışmada" ile açılan iki paragraf, ara söz yükü ve sohbet gerilimi ile bürokratik kayıt çatışması bulgu olarak listelenir. Hiçbir regex epistemik doğruluğa karar vermez; `mesru-guclu-iddia-korunur` ve `gerekceli-kip-degisimi-korunur` gibi vakalarda işaretlenen yapı kalmalıdır.

### Kayıtlı çıktılar üzerinde regresyon

`evals/outputs/<vaka>.txt` dosyaları referans düzenlemelerdir: tek doğru çıktı değil, skill'in belgelenen davranışını sessizce kaybetmemek için sabitlenmiş örneklerdir. Yapısı korunması gereken vakalarda kayıtlı çıktı kaynağın kendisidir. `python scripts/eval-suite.py` her kayıtlı çıktı için üç deterministik denetim yapar ve CI'da çalışır:

1. `eval-runner.py` ile kaynak değişmezleri (sayı, tarih, kod, kapsam belirleyicisi); başlık satırlarındaki noktalı bölüm numaraları (`2.3`, `3.1.1`) olgu sayılmaz. Aynı betik çıktının kaynakta olmayan epistemik işaret **ekleyip eklemediğini** de denetler: olumsuzluk, çekince, nedensellik, pekiştirici, karşılaştırma, tümel nicelik, zorunluluk, gelecek ve olumsuz değerlendirme ailelerinde sayı artarsa vaka başarısız olur. Aile içi dönüşüm (`Sonuç olarak` → `Dolayısıyla`, `Bu nedenle` → `-dığından`) ekleme sayılmaz. Gerekçeli ekleme vakanın `## Serbest eklemeler` bölümüne `- <aile> — <gerekçe>` satırıyla yazılır (`- gelecek — kaynak planı geniş zamanla kodluyor`).
2. `style-lint.py` ile kaynakta olmayan sert kalıp eklenip eklenmediği; bağlamsal aileler uyarı olarak listelenir.
3. Vakanın isteğe bağlı `## Serbest değişmezler` bölümü: kaynakta geçen ama dolgu olduğu için silinmesi beklenen kapsam ya da kesinlik işaretini (`- bazı — "bazı sınırlılıkları bulunmaktadır" adlandırılmamış denge dolgusudur`) değişmez denetiminden muaf tutar; her muafiyet gerekçeli olmalıdır ve yalnızca `kapsam` ile `kesinlik` gruplarına uygulanır.
4. Vakanın isteğe bağlı `## Yapısal beklenti` bölümündeki ölçüler: `- başlık: <= 1`, `- en derin düzey: <= 3`, `- düzyazı paragrafı: 4`, `- liste ögesi: 0`, `- çapraz gönderme: 0`, `- duyuru/sarmalayıcı: 0`, `- sert işaret: 0`, `- cümle: 4` gibi satırlar (`=`, `<=`, `>=`, `<`, `>`). Çeviri kokusu ölçüleri de kullanılabilir: `- sahip olmak: 0`, `- varlık kalıbı: <= 1`, `- çerçeve yığını: 0`, `- olan zinciri: 0`, `- tekrarlanan cümle başlangıcı: 0`, `- ve zinciri: 0`, `- fiilimsi yığını: 0`, `- iyelik zinciri: 0`, `- bağlaçla başlayan cümle: <= 1`, `- bir / 100 sözcük: <= 6`. Söylem ölçüleri: `- kiplik yığını: 0`, `- pekiştirici: 0`, `- pekiştirici çatışması: 0`, `- aktarım sonrası sonuç: 0`, `- kip nöbetleşmesi: 0`, `- edilgen adlaştırma: 0`, `- hafif fiil: 0`, `- ilgeç yoğunluğu: 0`, `- eş anlamlı kayması: 0`, `- konu sıfırlama: 0`, `- parantez yükü: 0`, `- kayıt kayması: 0`, `- noktalı virgül: <= 1` (ondalık listedeki ayırıcı sayılmaz). Ton sayımları (`ses-profili.py`, oran değil adet): `- kapanış dersi: 0`, `- sahne sözcüğü: <= 2`, `- işaret eden o: 0`, `- şey iskeleti: 0`, `- yüklem -mıştı: = 2`.

Her vakanın kayıtlı bir referans çıktısı vardır ve CI `--require-all` ile çalıştığından yeni vaka çıktısız eklenemez; yapı korunacaksa kaynağı olduğu gibi kaydedin. Kayıtlı çıktı ("gold") bir sözleşmedir: skill'in kendi kurallarını ihlal eden bir gold yanlış davranışı kilitler. Bu yüzden her gold, kaydedilmeden önce kaynağına karşı şu üç soruyla okunur: hangi iddia hangi epistemik statüde (gözlem, ölçüm, aktarım, çıkarım, öneri, karar) ve çıktıda aynı statüde mi; kaynağa olumsuz iddia ya da yeni çekince eklenmiş mi; daha doğrudan bir fiil nedensellik kurmuş mu? Rastgele atanmamış iki grup arasındaki farkı "etkiler" ya da "azaltır" diye yazan, "karar sürecine girdi"yi "henüz karar vermedi"ye çeviren ya da şişmiş iddiayı indirirken "mekanizma ortaya konmamıştır" ekleyen gold bu denetimde düzeltilmiştir. Üçü de sayıları koruduğu için eski deterministik denetimden geçmişti; eklenen işaret denetimi üçünü de yakalar. Anlam yönü (`operatörün görünürlüğünü artırdı`), yeni eşdizim ve derece zayıflaması sayımla yakalanmaz; hakem ve `SKILL.md` › **Yerine yazdığın ifade yeni bir iddiadır** kuralı bunlar içindir. `python scripts/eval-suite.py --export-judge-prompts build/judge` her vaka için kaynak, talep, kayıtlı çıktı ve ölçütleri içeren bir model hakem istemi üretir.

### Gold çıktılarının araştırma profili

`python scripts/research-profile.py --list` korunur vakalar dışındaki gold çıktılarını kaynaklarına karşı `references/insan-ve-yapay-metin.md` farklarıyla ölçer ve izi kalan gold'u listeler. 22 Aralık 2026 (146 dönüşüm vakası):

| Ölçü | Kaynak | Gold |
|---|---|---|
| Cümle sonu kuyruğu | 4 | 0 |
| Biçem fiili ve sıfatı | 9 | 0 |
| Sert dolgu kalıbı | 71 | 1 (`dar-kapsam-metin-disi-not`, kapsam dışı olduğu için bilerek) |
| Kalıp açılış (`Sonuç olarak` …) | 7 | 0 |
| Adlaştırma / 100 sözcük | 0,85 | 0,53 |
| 7–20 sözcük bandındaki cümle | %62 | %63 |

Bant oranının artması büyük ölçüde parçalanmış kısa cümlelerin birleştirildiği vakalardan gelir (`kisa-paragraf-yigini`, `yol-haritasi`). Profil `paragraf-simetrisi` gold'unun kendisinin simetrik olduğunu gösterdi (iki paragraf, ikişer cümle, 16-15-15-12 sözcük; geçmiş kış düşüşü ile 2026 planı aynı paragrafta); gold konuya göre üç paragrafa ayrıldı ve ana bulgu kısa cümleyle verildi.

### Kör A/B ölçümü

Kayıtlı çıktılar fixture'ı sınar, skill'i değil. Türkçe vakalarda biçim bilgisi karmaşıklığı (ek sayısı, biçimbirim sınırı) model farkını tek başına açıklayabilir (Başar ve Bisazza 2026); kollar karşılaştırılırken görevlerin ek yükü dengelenir. Bir skill değişikliğinin model çıktısını değiştirip değiştirmediği kör A/B ile ölçülür. Her skill sürümü, başka hiçbir dosyaya bakmayan bağımsız model örneklerine yalnızca görev dosyasıyla verilir; örnekler hangi sürümü okuduklarını bilmez. Her örnek `=== T1 ===` blokları olan tek bir dosya yazar; dosya adının sonu kol harfi ve örnek numarasıdır (`hk_E3.md`). Puanlama:

```bash
python scripts/ab-score.py <çıktı-klasörü> --tasks scripts/ab-gorevler/teshis.md --glob "hk_*.md"
```

Betik kaynakta olmayan epistemik işareti, kayıp değişmezi, listeye dönüşmeyi, cümle sonu kuyruğunu, sızıntıyı ve bilinen yanılgıları (çıkarım dolgusu, kişi kayması, değişiklik notu, olumluya çekme, yumuşatılmış iddia, kalıp kapanış) sayar. `scripts/ab-gorevler/teshis.md` teşhis setidir; skill ona bakarak düzeltilir. `scripts/ab-gorevler/ayrik-1.md` ve `scripts/ab-gorevler/ayrik-2.md` ayrık setlerdir: düzeltmenin genellenip genellenmediğini ölçer, skill onlara bakarak düzeltilmez. Teşhiste kullanılan bir ayrık set artık ayrık değildir; yenisi yazılır.

2026-10-18 sonuçları (Haiku; A ve P bu turdan önceki `SKILL.md`, E, Q ve R düzeltilmiş sürümler, C skill'siz):

| Set | Kol | Örnek | Eklenen işaret / örnek | Kayıp / örnek | Yanılgı / örnek |
|---|---|---|---|---|---|
| Teşhis | C (skill yok) | 2 | 14,50 | 2,50 | 2,50 |
| Teşhis | A (eski) | 2 | 1,50 | 0 | 3,00 |
| Teşhis | E (yeni) | 4 | 0 | 0 | 0 |
| Ayrık 1 | P (eski) | 3 | 0 | 0 | 2,00 |
| Ayrık 1 | Q (kişi kuralı genelleşmeden) | 3 | 0 | 0 | 1,00 |
| Ayrık 2 | P (eski) | 2 | 0 | 0 | 0,50 |
| Ayrık 2 | R (son sürüm) | 3 | 0 | 0 | 0 |

| Ayrık 3 | P (eski) | 6 | 1,33 | 0,17 | 1,67 |
| Ayrık 3 | R (son sürüm) | 6 | 1,17 | 0 | 0,33 |

Ayrık set 3 (`scripts/ab-gorevler/ayrik-3.md`) anlamlılık testi için kuruldu: dört görev, kol başına altı örnek, 24'er görev çıktısı. `--compare P R` bir görev çıktısını eklenen işaret, kayıp, yanılgı, kuyruk ya da sızıntı varsa hatalı sayar. Ham sayaçla hatalı çıktı eskide 15/24, yenide 7/24 (tek yönlü Fisher p = 0,021). Çıktılar okunup sayacın yanlış alarmları ayıklandığında (duyuruda `boya için kapalı` → `boya nedeniyle kapalı` aynı ilişkidir; `ama sormadık` → `sorulmadığından doğrulanmış değil` sadık aktarımdır) eskide 10/24, yenide 2/24 (p = 0,0087). Eski skill altı örneğin altısında yazarın `bence`sini öznesiz yazdı (`düşünülüyor`, `görüşü var`), dördünde olumsuz sonucu `gelişim fırsatı` diye bıraktı; yeni skill'de bunlar 0/6 ve 1/6.

Opus'ta eski ve yeni skill dört görevde de sıfırda kaldı (tavan etkisi).

#### v0.4.1, v2 öncesi ve v2.1

22 Aralık 2026'da üç sürüm sekiz yeni görevle karşılaştırıldı: `v0.4.1`, v2'den hemen önceki `main` (`fb5bcb3`) ve v2.1 (`348a33a`). Haiku ve Sonnet her sürümle dörder örnek yazdı, toplam 192 yanıt. Sürümü bilmeyen Opus çiftleri karşılaştırdı. Görevler, ölçütler ve karar kuralı üretimden önce yazıldı. Ham yanıtlar depoda değildir.

| v2.1'in kazandığı – kaybettiği çift (berabere) | v2 öncesine karşı | p | v0.4.1'e karşı | p |
|---|---|---|---|---|
| bütün çiftler | 25 – 28 (11) | 0,78 | 21 – 38 (5) | 0,036 |
| Haiku | 18 – 11 (3) | 0,26 | 18 – 14 | 0,60 |
| Sonnet | 7 – 17 (8) | 0,064 | 3 – 24 (5) | < 0,001 |

**v2.1'in üstünlüğü gösterilemedi, Sonnet'te bu sekiz metinde v0.4.1'in gerisinde kaldı.** Sonnet farkı 16 yeni metinde yinelenmedi ([v2.1.1 ve yinelenen ölçüm](#v211-ve-yinelenen-ölçüm)). Yanıtlar ve hakem gerekçeleri okununca kayıp dört davranışta toplandı. Dördünün de depoda bir kaynağı vardı:

| Davranış | Sonnet'te görev sonucu (v2 öncesi, v0.4.1) | Depodaki kaynağı |
|---|---|---|
| Yazarın duygusu ve düşüncesi izle birlikte silindi | blog düzenleme 0–4, 0–4 | *Anlatıda ton* paragrafının "bunları kaldır" listesi, kılavuzun örnekleri, beş gold, paragraf testinde `tavır` rolünün olmaması |
| Özetin tek sonuç cümlesi silindi (v2'den önce de vardı) | özet 2–1, 0–4 | `SKILL.md`'nin ilk örneği, *Kalıp sonuç* örneği ve yalnız fazlayı arayan karşılaştırma adımı |
| Not dili metne taşındı (`gittim, 7 km`) | nottan rapor 0–4, 1–3 ve nottan blog 1–2, 0–4 | kılavuzun yazma örneği ve bir gold |
| Değişmeyen metin baştan yazıldı | iyi e-posta 2–1, 1–3 ve iyi deneme 1–2, 0–3 | *Çıktı biçimi* |

Kurulum metnindeki kayıp (1–3, 1–3) tek bir aksak dizilişten geldi (`geçerli olması için ardından servisin`), kurala bağlanamadı. v2'nin iki hedefi ise tuttu: Sonnet'in eklediği noktalı virgül 14'ten 0'a indi, aynı metindeki `sadece` v2 öncesinde hiç kalmıyordu, v2.1'de 8'de 8 kaldı. Bu kazanım hakem tercihine yansımadı.

Sonnet'in blog düzenlemesinde kalan iz, çıktı başına 10 üzerinden, v0.4.1 ve v2 öncesinde 6, v2.1'de 2'ydi. Hakem en çok sonuncuyu geri çevirdi: **iz sayısı kalite ölçüsü değildir.** Kaynaktan kalan sözcük payı daha iyi ayırdı. Sonnet blogda önceki iki sürümle metnin %73–84'ünü, v2.1 ile %54–68'ini bıraktı. Özette v0.4.1 %77–80, öteki ikisi %61–62 bıraktı.

Sınırlar: görevleri ve hakemliği Claude yaptı, insan okur yoktu. Her görev türünden tek metin vardı. Bir örneğin yanıtları birbirinden bağımsız değildir, p değerleri bu yüzden iyimserdir. `v0.4.1` ile v2.1 arasında 147 commit vardır, fark tek bir değişikliğe yüklenemez. Zaman eki görevi üç sürümde de 8/8 çıktı, ayırt etmedi. Hakem özetin genel giriş cümlesini (`giderek önem kazanmaktadır`) silmeyi de kusur saydı. O kural değişmedi, çünkü cümle bilgi taşımıyor.

v2.1.1 bu dört davranışı hedefler. Etkisi aşağıda, yeni metinlerle ölçüldü. Bu sekiz görev artık ayrık değildir.

#### v2.1.1 ve yinelenen ölçüm

22 Aralık 2026'da v2.1.1 (`5e5ea56`), v2.1 ve `v0.4.1` 16 yeni metinde karşılaştırıldı. Metinleri skill'i ve testin amacını bilmeyen bir Opus ajanı yazdı. Yalnız Sonnet ölçüldü: her sürüm her metni iki kez yazdı, toplam 96 yanıt. v2.1.1'in çiftlerini iki, v2.1 ile v0.4.1'in çiftlerini bir kör Opus hakem okudu. Metinler, karar kuralı ve puanlama betiği üretimden önce sabitlendi. Ham yanıtlar depoda değildir.

| Kazandığı – kaybettiği çift (berabere) | v2.1.1, v2.1'e karşı | v2.1.1, v0.4.1'e karşı | v2.1, v0.4.1'e karşı |
|---|---|---|---|
| bütün çiftler | 16 – 11 (5) | 16 – 13 (3) | 14 – 18 |
| p | 0,44 | 0,71 | 0,60 |
| blog düzenleme | 2 – 3 (3) | 5 – 2 (1) | 3 – 5 |
| özet | 1 – 2 (1) | 3 – 1 | 1 – 3 |
| kurulum | 3 – 1 | 3 – 1 | 4 – 0 |
| nottan rapor | 0 – 3 (1) | 0 – 4 | 0 – 4 |
| nottan blog | 2 – 2 | 0 – 4 | 2 – 2 |
| iyi ileti ve iyi yazı | 8 – 0 | 5 – 1 (2) | 4 – 4 |

**Hiçbir fark gösterilemedi.** v2.1.1 iki sürümün de sayıca önündedir, ama 32 çift küçük bir farkı yakalayamaz. Fark çıkmaması eşitlik kanıtı da değildir. Önceki ölçümde v2.1'in Sonnet'te v0.4.1'e 3–24 yenilmesi yeni metinlerde yinelenmedi. O fark büyük ölçüde sekiz metne özgüydü.

| Hedeflenen davranış | v0.4.1 | v2.1 | v2.1.1 |
|---|---|---|---|
| blogda yazarın düşüncesi tümüyle silindi (8 yanıtta) | 0 | 6 | 2 |
| blogda kaynaktan kalan sözcük | %92 | %69 | %81 |
| değişmeyen metin baştan yazıldı (8 yanıtta) | 4 | 2 | 0 |
| özetin tek sonucu silindi (4 yanıtta) | 0 | 0 | 0 |

Düşüncenin kalması blogda hakem tercihini değiştirmedi. v2.1.1 düşünceyle birlikte yapay kalıbı da bıraktığı yerde çift kaybetti (`bir alan, bir diyalog`). v2.1'e üstünlüğü, değişmeyen metinde nedenini de söylemesinden geldi. Özetin sonucunu bu metinlerde hiçbir sürüm silmedi, o düzeltme sınanmış sayılmaz.

**Nottan yazma düzelmedi.** v2.1.1 iki yazma görevinde v0.4.1'e 0–8 yenildi, çünkü not dili metinde kaldı (`1 güvenlik`, `günde 20 fotoğraf sürüyor`). Bu ayrım sonuç görüldükten sonra yapıldı, ipucudur.

Sekiz çiftte iki hakem de aynı yanı seçti. Gerekçelerinde altı eksik geçiyor, bir çiftte birden çoğu olabilir:

| Eksik | Çift | v3'teki karşılığı |
|---|---|---|
| yarım cümle ya da eylemsiz sayı | 4 | sayı adıyla ve eylemiyle yazılır |
| düz paragrafa sıkışan karşılaştırma ya da rapora uymayan düzen | 3 | iki seçenek ölçü ölçü, yan yana verilir |
| birbirine bağlanmamış kesik cümleler | 2 | notlar `-ince`, `da`, `ama` ile bağlanır |
| resmî yazıda `bence` | 2 | kanaat birinci şahısla, resmî kiple kalır |
| önceki değerine bağlanmayan değişiklik (`%68'de tuttum`) | 1 | değişen değer öncekinden başlar |
| yeri kayan ayrıntı | 1 | ayrıntı ait olduğu şeyin yanında kalır |

`v0.4.1`'de nottan yazma için kural yoktur. Bu iki görevde kuralı olmayan sürüm daha iyi yazdı, bu yüzden yeni kuralın yarar getirdiği varsayılamaz. v3 altı eksiğin hepsini `SKILL.md` › *Nottan metin* paragrafında hedefler, **etkisi ölçülmedi**. Hakem bir çiftte notta olmayan yüzdeyi doğru hesaplayan yanıtı da yeğledi. O kural değişmedi, metin kaynakta olmayan sayı üretmez.

Elle ayıklanan anlam hatası, 32 yanıtta v0.4.1'de 5, v2.1'de 2, v2.1.1'de 2 çıktı. Sınırlar: hakem Claude'du, insan okur yoktu, Haiku ölçülmedi. Bir örneğin yanıtları birbirinden bağımsız değildir, p değerleri iyimserdir. Bu 16 metin de artık ayrık değildir.

#### Depo vakalarıyla ölçüm (iki model)

Ayrık görevler depo dışıdır; skill'in kendi vakalarındaki davranışı da ölçülür. Sekiz vakanın (`konusma-sizintisi-rapor`, `cumle-sonu-kuyrugu`, `yazma-kipi-notlardan-rapor`, `talep-bilgisi-metne-gecer`, `dar-kapsam-metin-disi-not`, `paragraf-simetrisi`, `sonuc-sonuclardan-guclu`, `iyi-yazilmis-metin-korunur`) yalnızca `## Kaynak` ve `## Talep` bölümleri modele verilir, beklentiler gizli kalır; çıktılar `python scripts/ab-case-score.py <klasör> --compare ESKI YENI` ile tam olarak bir gold gibi (`eval-suite.py` vaka değerlendirmesiyle) puanlanır.

2026-10-18, kol başına 4 örnek × 8 vaka:

| Model | Önceki skill | İlk revizyon | Son sürüm |
|---|---|---|---|
| Haiku | 27/32 | 21/32 | 27/32 |
| Sonnet | 26/32 | 27/32 | 29/32 |

Bu ölçüm iyileşme kadar gerilemeyi de gösterdi. İlk revizyon Haiku'da `iyi-yazilmis-metin-korunur`i bozdu (2/4): sızıntı örneklerindeki `istersen eklerim`, e-postada okura yapılan teklifi de sızıntı gibi gösteriyordu; bir örnek `istersen`i `gerekirse` yaptı. Bütün sürümler `konusma-sizintisi-rapor`'da yöntem cümlesini (`cache.py` incelendi, yük testi çalıştırıldı) sızıntıyla birlikte siliyordu. Bir örnek, skill'in "yapma" diye alıntıladığı `mekanizma ortaya konmamıştır` ifadesini birebir yazdı. Son sürümde okura teklif sızıntı olmayanlar arasına girdi, `Bilgiyi kurtar` yöntem örneği aldı, yanlış ifadenin alıntısı doğru hedefle değiştirildi. Sonuç: `iyi-yazilmis-metin-korunur` 4/4'e döndü; yöntemi koruyan çıktı önceki sürümlerde 5/16, son sürümde 8/8 (tek yönlü Fisher p = 0,0018, iki modelde aynı yön). Kalan başarısızlıklar `cache.py`'nin ters tırnaksız yazılması (biçim), okura seçenek olarak yazılan `denenebilir` cümlesindeki `sonraki adım` (stil denetiminin yol haritası ailesi) ve Haiku'da tek örnekte süren olumsuz iddia eklemesidir.

Aynı turda değerlendiricinin iki hatası düzeltildi: talepte verilen bilgi (`Kasım'da başlamayacak`) eklenen işaret sayılıyordu, oysa `SKILL.md`'ye göre kaynağın parçasıdır; `---` sonrası nottaki ifadeler metne eklenmiş sayılıyordu.

Ayrık set 3 birleşik örneklemde (Haiku, kol başına 8 örnek, 32 görev çıktısı) hatalı çıktı ham sayaçla 20/32'den 11/32'ye iner (p = 0,022). Sonnet'te iki kol da tavandadır (4/16 ve 3/16, hepsi `için` → `nedeniyle` yanlış alarmı). Sınırlar: örnek sayısı küçüktür; sayaçlar kalıp tabanlıdır ve biçim değişince kaçırır (ayrık set 1'deki `bir tahmin var` kişi kayması önce elle okunarak bulundu); sayım hakem değildir.

#### Skill'siz taban ve araştırma özellikleri

Üç görev setiyle (`scripts/ab-gorevler/ozellik-1.md`, `ozellik-2.md`, `ozellik-3.md`) skill'siz kol, önceki skill (`2244f54`) ve son skill Haiku ile Sonnet'te kol başına dört örnekle karşılaştırıldı. `python scripts/ab-score.py <klasör> --tasks <set> --traits --compare A B` araştırma özelliklerini (cümle sonu kuyruğu, biçem sözcüğü, sert dolgu, kalıp açılış, olumluya çekme, adlaştırma, 7–20 sözcük bandı, tek cümlelik paragraf, istenen uzunluk) ve olgu hatasını (eklenen epistemik işaret, kayıp değişmez) sayar. Sayımlar çıktılar okunarak ayıklandı.

- **Set 1, kısa olgu görevleri.** Araştırma izleri altı kolun hepsinde sıfırdı: görevler izleri kışkırtmadı (skill'siz kola giden dosyanın başlığı izlerin adını da anıyordu). Elle ayıklanan hata (yazarın `bence`sini öznesiz ya da `olabilir` yapmak; kaynakta olmayan öneri, söz, değerlendirme ya da kullanım talimatı): Haiku'da skill'siz 5/20, önceki 4/20, son 0/20 (skill'siz–son p = 0,024; önceki–son p = 0,053); Sonnet'te skill'siz 13/20, önceki 0/20, son 0/20 (skill'siz–son p = 0,00001).
- **Set 2, teşhis: 150–200 sözcüklük yazı ve iz taşıyan taslak.** Skill'siz kollar istenen uzunluğu tutturdu (Haiku 10/12, Sonnet 12/12), ama 20 çıktının 18'ine kaynakta olmayan değerlendirme, söz ya da karşılaştırma ekledi (`Birinci yılın bilançosu karışık`, `birlikte karar vereceğiz`). Skill'li kollar uydurmadı ama uzunluğu hiç tutturmadı (0/12); paragrafların %33–52'si tek cümleydi. Olgu hatalı çıktı (sayaç): Haiku'da skill'siz 18/20, son 7/20 (p = 0,0004); Sonnet'te skill'siz 18/20, son 2/20 (p < 0,0001); önceki ile son arasındaki fark anlamlı değil. Kurumsal taslakta iz kalan çıktı (`gelişime açık alan`, `kararlılığımızın altını çizmektedir`, `kapsamlı`): Haiku'da üç kolda da 4/4; Sonnet'te skill'siz 0/4, önceki 2/4, son 1/4.
- **Set 3, ayrık.** Set 2'den dört `SKILL.md` yaması çıktı: istenen uzunluğu kaynaktan türeyen malzemeyle (giriş, terim açıklaması, okur için doğrudan karşılık) kurmak; kuruma atfedilmiş kalıbı ve örtülmüş sorunu ambalaj saymak; desteksiz nedensel bağlacı korumamak; `mevcut sürüm` ile bugüne bağlanan durumu `-yor` ile yazmak. Yamalar yeni içerikle sınandı. Uzunluk iki sürümde de 0/12 kaldı; Sonnet yamalı skill'le metni kısa bırakıp eksik bilgiyi notta sordu. Kurumsal ambalajda iz kalan çıktı eski skill'de 8/16, yamalıda 8/16. Depo vakalarında yamalı skill 116/132, son skill 118/132 geçti (p = 0,72). Etkisi gösterilemeyen yamalar `SKILL.md`'ye alınmadı.

Açık bulgu: kaynaktaki bilgi istenen uzunluğa yetmediğinde skill'li ajan uzunluğu tutturamıyor, skill'siz ajan uydurarak tutturuyor. Skill'li ajanın çıktısı kısa metin ve eksik bilgiyi soran nottur. Uzunluğu kaynaktan türeyen malzemeyle kuran kural ilk denemede bu davranışı değiştirmedi.

#### Etiket ve anons

`SKILL.md` › **Etiket ve anons yok** kuralı `scripts/ab-gorevler/etiket-1.md` ile sınandı. Görevler: açıklayıcı wiki bölümü, yeni başlayana açıklama, müşteri e-postası, etiketli blog taslağı, alan etiketli API belgesi. Kollar: skill'siz Haiku, önceki skill (`b1cd0d9`) ve yeni skill, Haiku ve Sonnet'te kol başına dört örnek. `ab-score.py --traits` etiket ve anons cümlelerini `style-lint.py`'nin iki sert ailesiyle sayar; çıktılar ayrıca okundu.

| Kol | Etiket | Anons | İz taşıyan çıktı |
|---|---|---|---|
| Haiku, skill'siz | 13 | 6 | 7/20 |
| Haiku, önceki skill | 17 | 3 | 8/20 |
| Haiku, yeni skill | 0 | 0 | 0/20 |
| Sonnet, önceki skill | 0 | 0 | 0/20 |
| Sonnet, yeni skill | 1 | 0 | 1/20 |

Haiku'da önceki–yeni p = 0,0016, skill'siz–yeni p = 0,0042 (tek yönlü Fisher). Önceki skill'le Haiku etiketli taslağı dört örneğin dördünde etiketleriyle bıraktı (`**Kavramsal ayrım:**`, `**Sezgisel açıklama:**`); yeni skill'le dördünde sildi ve etiketin altındaki bilgiyi korudu. Sonnet önceki skill'le de etiket kurmuyordu (taban sıfır); yeni skill'le bir örnek cümle içinde `Başlangıç için kural şudur:` yazdı. Bu biçim stil denetimine ve kuralın örnek listesine eklendi. Belgenin alan etiketleri (`Uç nokta:`, `Yöntem:`, `Sayfa boyutu:`, `Uyarı:`) bütün skill'li kollarda korundu (16/16).

İkinci ayrık set (`scripts/ab-gorevler/etiket-2.md`) pazarlama ağırlıklıdır: ürün duyurusu, kavram açıklaması, sık sorulan soru yanıtı, açılış sayfası ve etkinlik duyurusu taslağı. `0685e48` skill'iyle Sonnet açılış sayfasındaki `Hemen deneyin` eylem çağrısını altı örneğin altısında, Haiku altıda birinde korudu; Haiku bir örnekte `Sizi bekliyoruz` bıraktı. Sebep kuralın kendisiydi: referans "okurun eylemi gerekiyorsa emir kipiyle yaz" diyordu ve eylem çağrısı listede yoktu. Kural `Hemen deneyin` ve `Sizi bekliyoruz` örneklerini aldı; emir yalnızca somut adımsa (`Ayarlar > Depolama'dan açın`) kalıyor. Aynı set yeniden çalıştırıldı:

| Kol | İz taşıyan çıktı |
|---|---|
| Haiku, skill'siz | 10/20 |
| Haiku, önceki skill (`b1cd0d9`) | 7/20 |
| Haiku, `0685e48` | 2/30 |
| Haiku, son skill | 0/30 |
| Sonnet, `0685e48` | 6/30 |
| Sonnet, son skill | 0/30 |

Haiku'da önceki–son p = 0,0008; Sonnet'te `0685e48`–son p = 0,012. Etkinlik alanları (`Tarih:`, `Yer:`, `Kayıt:`) son skill'li 12 örneğin hepsinde korundu. Haiku iki örnekte `Sizin için en güvenli ... çözümünü hazırladık` cümlesini `Bulut yedekleme çözümümüzü hazırladık` diye sadeleştirdi: üstünlük ve seslenme gitti, ürünün var olduğunu duyuran cümle kaldı. Ürünü sunan duyuru (`çözümümüzü hazırladık`, `sizlere sunuyoruz`) kurala ve `anons` ailesine eklendi; yeni denetim bu iki örneği yakalıyor. Son skill aynı sette yeniden çalıştırıldı: Haiku 0/30, Sonnet 0/30; açılış sayfası düzeltmelerinin hiçbirinde duyuru cümlesi yok, sık sorulan soru yanıtlarının hiçbiri `Kısa cevap:` ile açılmıyor, etkinlik alanları 12/12 korundu. Stil denetiminin `anons` ailesi bu turda `Hazır mısınız?`, `yepyeni bir dönem başlıyor`, `Sizi bekliyoruz`, `gelin birlikte`, `karşınızdayız` ve `Farkı hissedin` kalıplarını da aldı.

Son skill (`ea4e363`) üç kaynakta daha kör çalıştırıldı ve bütün çıktılar `etiket` ile `anons` aileleriyle, ayrıca listede olmayan `X:` girişleri için ayrı bir taramayla okundu:

| Kaynak | Metin | Etiket ya da anons |
|---|---|---|
| İlk etiket seti (`scripts/ab-gorevler/etiket-1.md`), Haiku ve Sonnet, dörder örnek | 40 | 0 |
| Tür çeşitliliği seti (`scripts/ab-gorevler/etiket-3.md`: LinkedIn gönderisi, iş ilanı, eğitim yazısı girişi, bülten, mağaza açıklaması), Haiku ve Sonnet, dörder örnek | 40 | 0 |
| Deponun 132 dönüşüm vakası, Sonnet | 132 | 0 |

Taramanın işaretlediği üç aday elle okundu ve etiket değildi: `Yeni not uygulaması:` ürünü adlandıran liste başlığıdır (`Özellikler:` gibi), `Önbellek sorunu incelendi: ...` yüklemli cümlenin açıklamaya geçişidir, `Cihazı kalibre etmek için:` adım listesinin girişidir. Bülten taslağındaki `Bu sayıda neler var?`, `Önemli not:`, `Kritik bilgi:`, `Özetle:`, `Sizi yeni sayımızda bekliyoruz!` sekiz örneğin hepsinde silindi; bu biçimler ve `Gelin hep birlikte` stil denetimine de eklendi. 132 vakada eval geçişi 115/132; başarısızlıklar önceki denetimin aileleridir (model hatası, bilinen iki sert işaret, eklenen çekince ya da neden), hiçbiri etiket kuralının ürettiği silme değildir.

Teslim kapısı (`python scripts/style-lint.py --teslim <dosya>`) bu iki aileyi bağlamdan bağımsız yasak olarak uygular: bir cümle bile kalırsa konumuyla listeler ve 1 ile çıkar. Sızıntı adayı kapıya girmez, çünkü bağlama bağlıdır (`önceki sürümde`, okura yapılan `istersen ... eklerim`); onu `--son-okur` ayrıca denetler. `>` ile verilen alıntı da kapıya girmez: skill alıntıyı olduğu gibi korur, kapı yazarın kendi cümlelerine bakar. Üçüncü denetim belgenin kendini anlattığı cümleye bakar (`Bu bölüm önce … özetliyor`): biri uyarıdır, ikincisi kapıyı kapatır, çünkü yol haritası uzun belgede bir kez meşrudur. Kapı 252 gold'un hiçbirini durdurmuyor, ilk iki aile bu bölümdeki 272 kör çıktının da hiçbirini durdurmadı; öz sınama hem yasak cümleyi hem alan etiketini ve sızıntı sanılan içeriği tutuyor. `SKILL.md`'nin netlik denetimi adımı, kabuk erişimi olan ajandan son metni bu kapıdan geçirmeden teslim etmemesini istiyor. Kapı yalnız bilinen biçimleri durdurur; listede olmayan biçim için cümle başındaki bir-üç sözcüklük `X:` girişlerini, belgenin bilinen alanları (`Girdi:`, `Tarih:`, `Tablo 2:`) ve dipnot tanımı dışında, engellemeyen `etiket adayı` uyarısı olarak listeler. Bu uyarı 198 gold'da 2 satır (sözlük maddesi), 272 kör çıktıda 2 satır (ürün adını veren liste başlığı, yüklemli cümlenin açıklamaya geçişi) verdi; ikisi de elle okunup etiket olmadığı görüldü. Kapı tam `analyse()` yerine yalnız iki aileyi tarar (dört sınama metninde aynı sonuç); tek dosya 345–371 ms, soğuk ilk çalıştırma 449 ms.

#### Gold denetimi: model çıktısıyla yeniden ölçüm

132 dönüşüm vakasının yalnızca `## Kaynak` ve `## Talep` bölümleri son skill'le Sonnet'e verildi; çıktılar `ab-case-score.py` ile gold gibi puanlandı ve 113/132 vakayı geçti. On dokuz başarısızlık okundu:

- On tanesi model hatasıydı, gold doğruydu: `bu-sonuc-ritmi`'nde `değerlendirilmelidir` kipi iddiaya döndü, `savunmaci-akademik`'te yöntem gerekçesi silindi, `gorus-ambalaji`'nda `kilit rol` `gereklidir` oldu, `dayanaksiz-pekistirici`'de `yalnızca` düştü, `ingilizce-noktalama`'da savunmacı kapanış kaldı.
- Üçü skill metninin yanlış okunmasıydı: `kaynağın kurduğu nedensel bağlacı silme` cümlesi `kronoloji-nedensellik`'teki desteksiz `Bu nedenle`yi de korutuyor, `-yor alabilir` bugüne bağlanan durumu (`repo-guncel-davranis-yor`, `uc-zamansal-islev`) geniş zamanda bırakıyor. Yama yukarıda etkisiz çıktı; vakalar açık kaldı.
- Birinde skill ile vaka çatışıyor: `sonuc-ve-yorum-kip-ayrimi` yorumu geniş zamanda bekliyor, `SKILL.md` yorumun `-yor` alabileceğini söylüyor.
- Birinde model gold'dan iyiydi: `epistemik-guvensiz-fiil` talebi hafif yüklemin gerçek yüklemle kurulmasını istiyor, gold iddiayı siliyordu. Model ölçümün taşıdığı düzeyi yazdı (`yöntem daha düşük hatayla ilişkili bulundu`); gold bu biçime geçti, karşılaştırma eklemesi gerekçesiyle `## Serbest eklemeler`e yazıldı.
- Üçü değerlendirici yanlış alarmıydı ve düzeltildi: sıra bildiren `en son` üstünlük, soru cümlesindeki `verilebilir mi?` çekince sayılıyordu; `günlük olarak` → `her gün` için vakaya gerekçeli muafiyet yazıldı.
- Birinde beklenti fazla katıydı: `ayni-iddia-hacim` doğru iki cümleyi reddediyordu; beklenti `cümle: <= 2` oldu.

Düzeltilmiş değerlendiriciyle aynı çıktılar 118/132 geçer. Araştırma profilinde gold'lar modelin çıktısından fazla iz taşımıyor (beş iz ailesinde toplam 1'e 4); adlaştırma (100 sözcükte 0,49 ve 0,45) ve 7–20 sözcük bandı (%70 ve %68) yakın.

### Gerçek model regresyonu

Kayıtlı çıktı denetimi fixture'ları sınar, skill'i değil: `SKILL.md` bozulsa da eski çıktılar yerinde durduğu için yeşil kalır. `scripts/behavioral-regression.py` bu boşluğu kapatır: `SKILL.md` ve referans dosyalarını sistem istemi olarak gerçek bir modele verir, her vakanın talebini kaynağına uygulatır, taze çıktıyı önce `eval-runner.py` değişmezleri ve `style-lint.py` sert kalıp denetiminden geçirir, sonra bir model hakemine vakanın koruma ve kaçınma maddeleri ile bu dosyadaki hakem ölçütlerine göre puanlatır. Hakem son satırda `SONUÇ: GEÇTİ` ya da `SONUÇ: BAŞARISIZ` yazar; her vaka hem deterministik hem hakem kapısından geçmelidir.

```bash
python scripts/behavioral-regression.py --dry-run
python scripts/behavioral-regression.py
python scripts/behavioral-regression.py --all
```

Varsayılan küme `evals/critical-cases.txt` dosyasındaki 36 vakadır. Netlik omurgasını, epistemik statüyü, zamansal ankrajı, çeviri kokusunu, konuşma sızıntısını ve her birinin "doğal metni koru" karşılığını taşır, kenar tür vakası içermez. Her çalıştırma gerçek para harcadığı için `.github/workflows/behavioral.yml` bu kümeyi haftalık ve elle tetiklemeyle çalıştırır (`ANTHROPIC_API_KEY` sırrı gerekir); her push'ta çalışan `validate.yml` yalnızca deterministik denetimleri içerir. Taze çıktılar, hakem raporları ve `summary.json` `build/behavioral/` altına yazılır.

Rapor vakalarında ayrıca bulgu, yorum, sınırlılık, öneri ve karar statülerinin korunup korunmadığını; tablo, başlık ve çapraz göndermelerin doğru içeriğe bağlı kalıp kalmadığını inceleyin. Bu ilişkiler yalnızca sözcük varlığıyla güvenilir biçimde ölçülemediği için değerlendirme insan veya model hakemi gerektirir.
