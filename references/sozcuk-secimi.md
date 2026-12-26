# Sözcük seçimi

Dil bilgisi doğru, bilgisi yerinde bir metin sözcüklerinden de yapay duyulabilir. Bu dosya üç soruya cevap verir: aynı işi gören iki sözcükten hangisi yazılır, bir ad hangi eylemle, bir sıfat hangi adla kullanılır. Terim arıyorsan [Terim türetme](terim-turetme.md), birleşimin doğruluğundan kuşkulanıyorsan [Sözcük birleşimleri](sozcuk-birlesimleri.md) dosyasına bak.

Tablolar bir seçki. Tamamı `python scripts/sozluk.py` komutlarındadır ([Komutlar](#komutlar)). Sayılar 30 Kasım 2022'den önce yazılmış 40,1 milyon sözcüklük insan metninden sayıldı ([Derlem](../sozluk/README.md#kullanım-derlemi)).

## İçindekiler

- [Özet](#özet)
- [Sıradan sözcük önce gelir](#sıradan-sözcük-önce-gelir)
- [Bir metin üzerinde](#bir-metin-üzerinde)
- [İki dağarcık](#iki-dağarcık)
- [Modele özgü sözcük](#modele-özgü-sözcük)
- [Kalıplaşmış eylem](#kalıplaşmış-eylem)
- [Adın eylemi](#adın-eylemi)
- [Sıfatın adı](#sıfatın-adı)
- [Sıfatın tümleci](#sıfatın-tümleci)
- [Yakın anlamlılar](#yakın-anlamlılar)
- [İngilizceden düşünürken](#ingilizceden-düşünürken)
- [Bağlaç](#bağlaç)
- [Palet ölçümü](#palet-ölçümü)
- [Komutlar](#komutlar)
- [Sınırlılıklar](#sınırlılıklar)

## Özet

**Model yanlış sözcük seçmez, hep aynı rafa uzanır.** Ad ile eylemi birleştirirken insandan pek ayrılmaz. Fark dağarcıktadır. Herkesin kullandığı `konu`, `şekil`, `sebep`, `bazı`, `ilgili`, `belli`, `bahsetmek` seyrekleşir, `biçim`, `yalnızca`, `kritik`, `bütüncül`, `güçlendirmek`, `mekanizma` çoğalır.

**İnsan iki sözcüğü karıştırır, model birini seçip onda kalır.** `Tekrar` ile `yeniden`, `beraber` ile `birlikte`, `sebep` ile `neden` insan metninde yan yana yaşar.

**İnsan hazır eylemi kullanır.** `Söz konusu olmak`, `üzerinde durmak`, `göz önüne almak`, `kabul etmek` Türkçenin olağan eylemleridir. Model bunları seyrek yazar.

## Sıradan sözcük önce gelir

1. **Kaynağın sözcüğü kalır.** Yazar `sebep` dediyse `neden` yapılmaz, `sıkıntı` dediyse `sorun` yapılmaz. Bu bir üslup kararıdır ve yazarındır.
2. **Yazarken herkesin kullandığını seç.** İki sözcük aynı işi görüyorsa gazete okurunun da, öğrencinin de söyleyeceği olanı yaz: `bahsetmek`, `gerekli`, `bütün`, `belli`, `bazı`, `sebep`, `şekilde`.
3. **Soyut sözcüğün altına bak.** `Güçlendirmek`, `dönüşüm`, `mekanizma` neyin değiştiğini saklıyorsa değişen şeyi yaz. Kaynak söylemiyorsa sözcüğü çıkar, ayrıntı uydurma.
4. **Ana sözcüğü yinele.** Seçtiğin sözcük ikinci cümlede de aynı kalır. Eş anlamlıyla döndürmek yapay metnin izidir ([ölçüm](insan-yz-olcumu.md#bulgular)).
5. **Serpiştirme.** Kural sıradan sözcükten kaçmamaktır, onu çoğaltmak değildir. Metne `mesela` ile `pek` eklemek ses vermez.

## Bir metin üzerinde

**Önce**

> Belediye, atık yönetiminde bütüncül bir dönüşüm sürecini hayata geçirmiştir. Mahalle temelli yeni toplama mekanizması, geri kazanım oranını altı ayda %18'den %27'ye artırmıştır. Kapsayıcı bir bilgilendirme kampanyası da vatandaş katılımını desteklemiştir.

**Sonra**

> Belediye atık toplama düzenini değiştirdi. Atıklar artık mahalle mahalle toplanıyor. Yeni düzen geri kazanım oranını altı ayda %18'den %27'ye çıkardı. Bir bilgilendirme kampanyası da vatandaşın katılımını destekledi.

| Metinde | Ne oldu |
|---|---|
| `bütüncül bir dönüşüm sürecini hayata geçirmiştir` | yapılan iş söylendi: `düzenini değiştirdi` |
| `Mahalle temelli yeni toplama mekanizması` | `mahalle mahalle toplanıyor` |
| `oranını … artırmıştır` | `çıkardı`: artışı toplama düzenine bağlayan kaynaktır, bağ kaldı |
| `Kapsayıcı` | gitti, kaynak kimleri kapsadığını söylemiyor |
| `katılımını desteklemiştir` | kaldı: kaynağın iddiası, aynı güçte |

## İki dağarcık

Aynı işi gören ikililerde insan iki sözcüğü de kullanır. Son sütunlar geniş derlemdeki paydır ve hangi türde hangisinin olağan olduğunu gösterir.

| Modelin seçtiği | Yanındaki | İkincinin payı, insan → yapay (%) | geniş derlemde tez | haber | blog |
|---|---|---|---|---|---|
| `yeniden` | `tekrar` | 62 → 18 | 36 | 36 | 70 |
| `birlikte` | `beraber` | 28 → 3 | 18 | 20 | 41 |
| `neden` | `sebep` | 34 → 11 | 20 | 18 | 29 |
| `ad` | `isim` | 46 → 13 | 23 | 54 | 35 |
| `yıl` | `sene` | 19 → 1 | 1 | 7 | 22 |
| `koşul` | `şart` | 58 → 30 | 36 | 65 | 57 |
| `yanıt` | `cevap` | 73 → 41 | 53 | 46 | 82 |
| `karşın` | `rağmen` | 91 → 48 | 70 | 85 | 92 |
| `yalnızca` | `sadece` | 77 → 44 | 83 | 89 | 91 |
| `kez` | `defa`, `kere` | 41 → 12 | 31 | 24 | 55 |
| `deneyim` | `tecrübe` | 33 → 7 | 29 | 56 | 30 |
| `örneğin` | `mesela` | 36 → 12 | 7 | 46 | 26 |
| `yarar` | `fayda` | 78 → 25 | 56 | 56 | 52 |

İkisi de doğrudur ve seçim serbesttir. Metin boyunca tek biçimde ısrar etmek için neden yoktur, birini ötekine çevirmek de düzeltme sayılmaz. İki istisna var: `artırmak` ölçünlü biçimdir (`arttırmak` yaygındır, metin yayına gidiyorsa `artırmak` yazılır), `ihtiyaç` ile `gereksinim` arasında da model zaten `ihtiyaç` der.

Yakın iki sözcüğün nerede ayrıldığını `python scripts/sozluk.py fark neden sebep` gösterir.

## Modele özgü sözcük

37 sözcük insan metnine göre belirgin biçimde sık yazılıyor. Hiçbiri yasak değildir ve terim olduğunda kalır. Üç dördü aynı paragrafta toplandıysa her birine neyi sakladığını sor. Kat sütunu akademik, haber ve blog metninde yapay metnin insana oranıdır, birkaç sözcüklü satırda ilk sözcüğündür.

| Sözcük | Kat | Ne sorulur | Ne yazılır |
|---|---|---|---|
| `yalnızca` | 8,6 / 3,9 / 14,0 | Kapsam mı bildiriyor, vurgu mu? | kapsamsa `sadece`, `yalnız`, `tek`; vurguysa hiçbiri |
| `yeniden` | 2,4 / 2,4 / 4,3 | | `tekrar`, `bir daha`, `baştan` |
| `doğrudan` | 1,8 / 2,1 / 4,9 | Dolaylı bir yol var mıydı? | yoksa çıkar |
| `biçim`, `biçimde` | 5,5 / 2,7 / 1,5 | | `şekilde` ya da belirtecin kendisi: `hızlı biçimde` → `hızla` |
| `artırmak`, `azaltmak` | 4,7 / 4,9 / 2,7 | Artan ne? | değişen şeyi özne yap: `arttı`, `düştü`, `kısaldı` |
| `güçlendirmek`, `iyileştirmek`, `kolaylaştırmak` | 10,7 / 4,1 / — | Eskiden nasıldı, şimdi nasıl? | kaynak söylüyorsa o fark |
| `dönüşüm`, `dönüştürmek` | 4,2 / 2,7 / 1,6 | Neyden neye? | `değiştirmek`, `geçmek`, `çevirmek` |
| `sunmak`, `sergilemek` | 1,8 / 1,8 / 1,0 | Sunan kim? | `vermek`, `göstermek`, `var` |
| `vurgulamak` | 2,2 / 2,6 / — | Ne dedi? | dediği şey, `söylemek`, `belirtmek`, `üzerinde durmak` |
| `kritik`, `belirleyici` | 4,8 / 2,3 / 6,1 | Neden önemli? | nedeni ya da `önemli` |
| `bütüncül`, `kapsayıcı`, `sistematik`, `katmanlı`, `esnek`, `derinlemesine` | 9,9 / — / — | Neler birlikte ele alındı? | sayılan şeyler, yoksa çıkar |
| `temelli`, `odaklı` | 10,3 / — / — | | `X'e dayanan`, `X'e göre`, `X için` |
| `mekanizma`, `katman`, `süreklilik`, `potansiyel` | 4,1 / — / 2,6 | Çıkınca anlam değişiyor mu? | `denetim mekanizması` → `denetim` |
| `deneyim`, `etkileşim` | 5,9 / — / 3,5 | | `tecrübe`, `yaşananlar`, `ilişki` |
| `modern`, `kalıcı`, `düzenli`, `sınırlı` | 1,8 / 16,6 / 4,8 | Ölçüsü var mı? | ölçü: `haftada bir`, `on yıl` |

Bir bölümü zaman içinde de yayıldı. Aynı dergilerin özetlerinde 2024 ve sonrası, 2019 – Kasım 2022 ile karşılaştırıldığında `katmanlı` 8,1 kat, `yalnızca` 3,3 kat, `vurgulamak` 3,2 kat, `kritik` 3,1 kat, `sistematik` 2,8 kat sıklaştı. `Biz` 0,4 katına, `bahsetmek` ile `bütün` 0,6 katına, `sebep` 0,7 katına indi. Yön, 12.366 başka TR Dizin makalesinde de aynıydı. Bu bir birlikteliktir, tek tek yazarların model kullandığını göstermez.

## Kalıplaşmış eylem

Ad ile eylemden kurulan hazır eylemler dolgu değildir. Şu 38 eylem insan metninde yapay metinden sıktır: `arz etmek`, `belli olmak`, `bilgi vermek`, `bir araya gelmek`, `dâhil olmak`, `devam etmek`, `devam ettirmek`, `dikkate almak`, `ele almak`, `ele geçirmek`, `göz önüne almak`, `gündeme gelmek`, `iddia etmek`, `ilgili olmak`, `kabul etmek`, `kaleme almak`, `maruz kalmak`, `mümkün değil`, `mümkün olmak`, `neden olmak`, `ortaya çıkmak`, `öne sürmek`, `önem vermek`, `örnek olmak`, `sahip olmak`, `satın almak`, `sebep olmak`, `söz etmek`, `söz konusu olmak`, `talep etmek`, `temin etmek`, `terk etmek`, `teşkil etmek`, `üzerinde durmak`, `var olmak`, `yardım etmek`, `yerine getirmek`, `zarar vermek`.

`Bu konu üzerinde durulmadı`, `iki ihtimal söz konusu`, `yaş da göz önüne alındı`, `üç öneri kabul edildi` olağan Türkçedir, sadeleştirilecek bir şey yoktur. Kalıbın yerine tek fiil yetiyorsa (`etki etmek` → `etkilemek`) yazar hangisini yazdıysa o kalır.

Ters yönde üç kalıp yapay metinde sıktır: `ortaya koymak` (akademik özetlerde 4 kat), `katkı sağlamak` (haberde 10 kat), `hayata geçirmek`. Bunlar için [Soyut yüklem sisi](retorik-yapilar.md#soyut-yüklem-sisi) geçerlidir.

## Adın eylemi

Eylemler sıklık sırasındadır. Tek başına duran eylem yalın adla kurulur (`karar vermek`), hâl ekli olan yazılmıştır.

| Ad | Eylemleri |
|---|---|
| karar | vermek, almak, karara varmak, karara bağlamak, karara uymak |
| görüş, fikir | bildirmek, belirtmek, almak, savunmak, fikir vermek, fikir yürütmek |
| öneri | öneride bulunmak, sunmak, getirmek, geliştirmek |
| soru | sormak, yöneltmek, soruyu yanıtlamak |
| cevap, yanıt | vermek, aramak, almak, bulmak |
| açıklama | yapmak, açıklamada bulunmak, getirmek |
| eleştiri | eleştiride bulunmak, getirmek, yöneltmek, eleştiriye uğramak |
| tepki | göstermek, vermek, çekmek, toplamak |
| önlem, tedbir | almak |
| sonuç | sonuca varmak, vermek, sonuca ulaşmak, almak, doğurmak |
| ilişki | kurmak, bulmak, saptamak |
| fark | etmek, görmek, farkına varmak, bulmak, yaratmak |
| etki | etmek, göstermek, yapmak, yaratmak, etkide bulunmak |
| katkı | sağlamak, katkıda bulunmak, yapmak, vermek |
| önem | taşımak, kazanmak, vermek, önemini korumak |
| rol | oynamak, almak, üstlenmek |
| görev | yapmak, almak, üstlenmek, göreve başlamak |
| sorumluluk | almak, yüklemek, üstlenmek, taşımak |
| yetki | vermek, tanımak, yetkiyi kullanmak, yetkiyi aşmak |
| izin | vermek, almak, istemek |
| destek | vermek, olmak, almak, sağlamak, görmek |
| bilgi | vermek, edinmek, bilgiye ulaşmak, almak, toplamak |
| ilgi | ilgisini çekmek, görmek, duymak, göstermek, uyandırmak |
| dikkat | dikkate almak, etmek, çekmek |
| ihtiyaç | duymak, olmak, karşılamak, doğmak |
| amaç, hedef | amacına ulaşmak, edinmek, gütmek, hedef almak, hedefe varmak |
| çaba | göstermek, harcamak, sarf etmek |
| deney, ölçüm | yapmak, tekrarlamak |
| yöntem | kullanmak, uygulamak, geliştirmek, yöntemden yararlanmak |
| model | kurmak, geliştirmek, oluşturmak, kullanmak |
| hipotez | kurmak, sınamak, doğrulamak, reddetmek |
| veri | toplamak, kullanmak, veriden yararlanmak |
| bulgu | bulguya ulaşmak, bulguya rastlamak, yorumlamak |
| sorun, sıkıntı | yaşamak, çözmek, sorunla karşılaşmak, çıkarmak, yaratmak |
| hata | yapmak, düzeltmek, gidermek, hataya düşmek |
| risk | almak, taşımak, azaltmak, riske atmak |
| zarar | vermek, görmek, zarara uğramak, karşılamak |
| zorluk, güçlük | çekmek, yaşamak, çıkarmak, aşmak |
| anlaşma, sözleşme | yapmak, imzalamak, anlaşmaya varmak, feshetmek |
| toplantı | düzenlemek, yapmak, toplantıya katılmak |
| fırsat | bulmak, vermek, kaçırmak, yakalamak |
| imkân, olanak | sağlamak, vermek, tanımak, bulmak |
| değişiklik | yapmak, göstermek, değişikliğe uğramak, değişikliğe gitmek |
| adım | atmak |
| ceza | almak, vermek, kesmek, cezaya çarptırmak |
| dava, suç | dava açmak, davaya bakmak, suç işlemek |
| tedavi | etmek, görmek, almak, uygulamak |

**`Yapmak` mı, `gerçekleştirmek` mi?** İkisini de alan 88 adın akademik, haber ve blog metnindeki 68 bin örneğinde pay %89'a %11'dir, `yapmak` önde. Ada göre değişir: `açıklama`, `yatırım`, `ölçüm`, `araştırma` neredeyse hep `yapılır`. `Gerçekleştirmek` payı `görüşme` için %18, `işlem` için %29, `ziyaret` için %54, `saldırı` için %71'dir. `Gerçekleştirmek` yanlış değildir, her adın yanına konunca yapay durur.

## Sıfatın adı

Derece bildiren sıfat adını seçer. `Büyük artış` derlemde 211 kez geçiyor, `strong growth` kalkısı `güçlü artış` neredeyse hiç.

| Sıfat | Yerleşik adları |
|---|---|
| büyük | önem, ölçü, çoğunluk, kısım, oran, sorun, katkı, etki, rol, ilgi, başarı |
| ciddi | sorun, artış, zarar, tehdit, sıkıntı, hasar, tehlike, düşüş |
| ağır | ceza, hasar, yük, darbe, eleştiri, bedel, yenilgi, koku |
| güçlü | ilişki, bağ, destek, kanıt, etkileşim, aday, ekonomi |
| kuvvetli | rüzgâr, yağış, bağ, şüphe |
| yoğun | ilgi, rekabet, kullanım, çaba, talep, çalışma, eleştiri |
| derin | üzüntü, iz, acı, endişe, uyku, nefes, sessizlik |
| keskin | sınır, düşüş, artış, geçiş, ayrım, koku |
| şiddetli | yağış, rüzgâr, deprem, çatışma, ağrı, rekabet |
| sert | tepki, eleştiri, söz, açıklama, düşüş, müdahale |
| yüksek | oran, sıcaklık, düzey, verim, doz, fiyat, hız |
| geniş | alan, kitle, yelpaze, kullanım, anlam, yetki |
| kesin | tanı, sonuç, çözüm, yargı, kanıt, tarih |
| belirgin | fark, artış, azalma, değişiklik, iyileşme |
| sıkı | ilişki, denetim, bağ, takip, disiplin, pazarlık |
| yakın | çevre, gelecek, ilişki, takip, tarih |

## Sıfatın tümleci

Tümleç alan sıfat adını belli bir hâlde ister. `X resistant`, `X independent` kalıbından gelen `ısı dirençli`, `platform bağımsız` bu eki düşürür.

| Hâl | Sıfatlar | Örnek |
|---|---|---|
| yönelme `-A` | aykırı, bağımlı, bağlı, dayalı, dayanıklı, dirençli, dönük, duyarlı, elverişli, eşit, özgü, paralel, uygun, yatkın | `ışığa duyarlı`, `amaca uygun`, `kişiye özgü` |
| çıkma `-DAn` | bağımsız, farklı, habersiz, haberdar, mahrum, memnun, muaf, sorumlu, uzak, üstün, yoksun | `zamandan bağımsız`, `vergiden muaf`, `işten sorumlu` |
| vasıta `-lA`, `ile` | bağlantılı, çevrili, dolu, ilgili, ilişkili, kaplı, orantılı, sınırlı, tutarlı, uyumlu, yükümlü | `veriyle tutarlı`, `karla kaplı`, `görevle yükümlü` |
| bulunma `-DA` | başarılı, etkili, görevli, hemfikir, ısrarcı, uzman, yerleşik | `alanda uzman`, `konuda hemfikir` |

`Entegre` iki hâlle de yazılıyor: `sisteme entegre` türü 446, `sistemle entegre` türü 226 kez. Sayılan 178 sıfat, ad ve ilgeç `istem` komutundadır.

## Yakın anlamlılar

Ayrım kullanım derleminden çıkarıldı. Kaynakta duran sözcüğü bu tabloya uydurmak için değiştirme, yazarken seçim yapmak için kullan.

| Sözcükler | Nerede ayrılıyorlar |
|---|---|
| artmak, yükselmek, çoğalmak, büyümek | Miktar, önem, ilgi, talep `artar`. Düzey, ses, fiyat, sıra `yükselir`. Hücre ve bakteri `çoğalır`. Bitki, çatlak, tümör, ekonomi `büyür`. |
| artırmak, yükseltmek, geliştirmek, iyileştirmek | Risk, miktar, hız, ilgi `artırılır`. Ses, fiyat, standart, puan `yükseltilir`. Yöntem, model, yazılım, ürün `geliştirilir`. Durum, süreç, zemin `iyileştirilir`. |
| neden, sebep, gerekçe, etken | `Neden olmak` ile `sebep olmak` ikisi de yazılır. `Tercih sebebi`, `mücbir sebep`, `varlık sebebi` yerleşiktir. Karar ve yasak `gerekçe` ister. `Etken` nedenlerden biridir, tıpta mikroptur. |
| sonuç, bulgu, çıktı, netice | Deney ve analiz `sonuç` verir. Muayenede `bulguya` rastlanır. Program `çıktı` üretir. `Netice` en çok `çalışma neticesinde` gibi kalıplarda yaşar. |
| yöntem, metot, teknik, usul | `Yöntem` ile `metot` tezlerde aynı şeydir, yazılımda `metot` ayrı bir terimdir. `Teknik` uygulama biçimidir (`baskı tekniği`). `Usul` hukukta terimdir (`yargılama usulü`). |
| sorun, problem, mesele, sıkıntı | `Problem çözme`, `optimizasyon problemi` terimdir. `Tercih meselesi`, `an meselesi` kalıptır. `Sıkıntı` çekilir (`su sıkıntısı`). `Sorun` her yerde durur. |
| incelemek, araştırmak, irdelemek, değerlendirmek | Metin, yapı, belge `incelenir`. Varlığı ya da nedeni bilinmeyen şey `araştırılır`. Kavram ve sorun `irdelenir`. Performans, risk, kalite `değerlendirilir`. |
| saptamak, belirlemek, bulmak | Var olan ilişki, fark, değişiklik `saptanır`. Koşul, sınır, düzey, strateji `belirlenir`. Çözüm, cevap, iş, yol `bulunur`. |
| gözlemek, izlemek | Artış, davranış, oluşum `gözlenir`. Film, yol, politika, gelişme `izlenir`. |
| söylemek, belirtmek, bildirmek, savunmak, öne sürmek | `Söylemek` her türde olağandır. Amaç, sınır, kaynak `belirtilir`. Görüş ve resmî bilgi `bildirilir`. Hak ve tez `savunulur`. Kanıtlanmamış iddia `öne sürülür`. |
| göstermek, kanıtlamak, sergilemek | Etki, değişim, gelişme, özen `gösterilir`. Teorem, iddia, doğruluk `kanıtlanır`. Tutum, tavır, performans `sergilenir`. Artış `gösterir` (2.130 kez), `sergilemesi` seyrektir (20). |
| kullanmak, yararlanmak, başvurmak | Araç, veri, yöntem `kullanılır`. Kaynaktan, bilgiden, haktan `yararlanılır`. Hastaneye, mahkemeye, görüşe `başvurulur`. |
| oluşturmak, kurmak, yaratmak, hazırlamak | Örneklem, grup, temel `oluşturulur`. İlişki, iletişim, bağlantı, model `kurulur`. Değer, tartışma, sıkıntı `yaratılır`. Rapor, program, zemin `hazırlanır`. |
| sağlamak, vermek, sunmak | Uyum, tasarruf, güvenlik, yarar `sağlanır`. Karar, izin, cevap, önem `verilir`. Öneri `sunulur`, ürün `satışa`, `hizmete sunulur`. |
| ulaşmak, varmak, erişmek, kavuşmak | Amaca, hedefe, düzeye `ulaşılır`. Sonuca, kanıya, anlaşmaya `varılır`. Siteye, servise, dosyaya `erişilir`. Özlenen şeye `kavuşulur`. |
| değişim, değişiklik, dönüşüm | Süreç `değişim`, tek ve belirli olanı `değişikliktir` (`anayasa değişikliği`). Bir biçimden ötekine geçiş `dönüşümdür` (`geri dönüşüm`). |
| imkân, olanak, fırsat | `İmkân` ile `olanak` aynıdır. `Fırsat` geçicidir: kaçar, yakalanır, değerlendirilir. |
| zor, güç, karmaşık | `Zor` gündeliktir (`zor dönem`). `Güç` sıfat olarak resmî durur, çoğu yerde addır (`iş gücü`). `Karmaşık` çok parçalıdır, zor demek değildir. |
| kolay, basit, sade | Az emek isteyen `kolay`, az parçalı olan `basit`, süssüz olan `sade` (`sade dil`). |
| özellik, nitelik | Ölçülen, sayılan `özelliktir` (`mekanik özellik`). `Nitelik` çoğunlukla `taşımak`, `kazanmak` ile ve hukukta geçer (`hukuki nitelik`). |
| korumak, saklamak, sürdürmek | Hak, çevre, özellik `korunur`. Veri, sır, bilgi `saklanır`. Çalışma, faaliyet, yaşam `sürdürülür`. |

## İngilizceden düşünürken

Taslak kafada İngilizce kurulduysa ilk gelen karşılık çoğu zaman tek karşılık değildir. Tabloda 1980–2010 arası 1,35 milyon tez özeti cümlesinde Türkiye'deki yazarların aynı sözcüğe ne yazdığı var. Yüzdeler hizalanan tek sözcüklü karşılıklar içindeki paydır.

| İngilizce | Yazılanlar | Not |
|---|---|---|
| significant | `anlamlı` %56, `önemli` %28, `belirgin` %4 | istatistikte `anlamlı`, öbür yerde `önemli` |
| crucial | `önemli` %67, `çok önemli` %8, `kritik` %7, `hayati` %3 | `kritik` ilk seçenek değildir |
| main | `ana` %45, `temel` %29, `başlıca` %6, `esas` %4 | |
| comprehensive | `kapsamlı` %79, `geniş` %8, `ayrıntılı` %4 | |
| effective, efficient | `etkili` %54, `etkin` %32; `etkin` %35, `verimli` %32 | sonuç verense `etkili`, az kaynak harcayansa `verimli` |
| several, various | `çeşitli` %64–68, `farklı` %12–18, `değişik` %6–14 | `birkaç`, `bazı` da olur |
| specific | `spesifik` %28, `özgül` %18, `özel` %17, `belirli` %14 | |
| likely | `muhtemel` %26, `olası` %19, `ihtimal` %8 | çoğu yerde yan cümle: `artması bekleniyor` |
| provide | `sağlamak` %57, `sunmak` %5 | `vermek` ve `var` unutulur |
| enable, allow | `sağlamak` %27–40, `olanak` ya da `imkân sağlamak`, `izin vermek` %21 | `mümkün kılmak` %5'te kalır |
| addressed | `ele almak` %68, `değinmek` %19 | `adreslemek` 40 milyon sözcükte 114 kez |
| emphasized | `vurgulamak` %63, `üzerinde durmak` %22 | |
| enhance, improve | `artırmak`, `geliştirmek`, `iyileştirmek` | düzelen şeye göre seçilir |
| demonstrate | `göstermek` %61, `ortaya koymak` %15 | |
| suggest | bulguysa `düşündürmek`, `işaret etmek`; kişiyse `önermek`, `ileri sürmek` | [Anlamı değiştiren kalkı](sozcuk-birlesimleri.md#anlamı-değiştiren-kalkı) |
| argued | `öne` ya da `ileri sürmek` %17, `savunmak` %12, `iddia etmek` %7 | `tartışmak` %39: tezlerin de düştüğü tuzak |
| focus on | `üzerinde durmak`, `odaklanmak`, `yoğunlaşmak` | |
| include | `içermek` %37, `kapsamak` %10, `yer almak` | çoğu yerde `var` |
| occur | `oluşmak` %30, `meydana gelmek` %21, `gerçekleşmek` %13, `ortaya çıkmak` %7 | |
| achieve | `ulaşmak` %24, `sağlamak` %18, `elde etmek`, `gerçekleştirmek` %13, `başarmak` %6 | |
| experience | `deneyim` %54, `tecrübe` %21, `yaşantı` %5 | eylemse `yaşamak` |
| insight | `anlayış` %23, `içgörü` %16, `bakış açısı` %10, `fikir` %7 | `içgörü` ruh sağlığında terimdir, orada kalır |
| perspective | `perspektif` %42, `bakış açısı` %35, `açı` %21 | `X açısından` çoğu yerde yeter |
| context | `bağlam` %39, `kapsam` %27, `çerçeve` %16 | |
| issue | `konu` %58, `sorun` %18, `mesele` %7, `husus` %3 | |
| challenge | `zorluk` %36, `sorun` %21, `problem` %8, `güçlük` %6 | `meydan okuma` %4 |
| opportunity | `fırsat` %39, `olanak` %29, `imkân` %27 | |
| gap | `boşluk` %32, `aralık` %14, `açık` %10, `fark` %6 | |
| pattern | `desen` %21, `örüntü` %18, `patern` %12, `kalıp` %10 | alana göre değişir, `terim pattern` çalıştır |
| evidence | `delil` %35, `kanıt` %31, `bulgu` %18 | hukukta `delil`, araştırmada `bulgu` |
| benefit | `fayda` %34, `yarar` %24 | |
| concern | `kaygı` %26, `endişe` %15, `ilgi` %13 | |
| currently | `günümüzde` %48, `hâlen` %15 | `bugün`, `şu an` |
| recently | `son zamanlarda`, `son yıllarda` | tarih varsa tarih |
| rather than | `yerine` %46, `ziyade` %5 | |

Yazarların çoğunun yazdığı sözcük doğru sözcük demek değildir. `Argued` için `tartışıldı` yazmak çeviri hatasıdır ve tezlerde de sıktır.

## Bağlaç

İnsan ilişkiyi çoğu yerde sözcükle bildirmez. 1,4 milyon tez cümlesinin yalnız %9,2'si bağlaçla ya da söylem sözcüğüyle açılıyor. İngilizcesi bağlaçla başlayan cümlede bile Türkçesi çoğu kez bağlaçsızdır.

| İngilizce cümle başı | Türkçe cümlenin başında |
|---|---|
| however | `ancak` %47, bağlaçsız %20, `bununla birlikte` %11, `fakat` %9 |
| therefore, thus | `bu nedenle` %40, bağlaçsız %30, `böylece` %9, `sonuç olarak` %7, `dolayısıyla` %6 |
| moreover, in addition | `ayrıca` %51, bağlaçsız %29, `bunun yanı sıra` ve benzerleri %11 |
| on the other hand | bağlaçsız %40, `öte yandan`, `diğer yandan` %32 |

Hizalama otomatik olduğu için "bağlaçsız" payı üst sınırdır. İlişkiyi ekle ve ilgeçle kurmak için [Türkçe bağlayıcılar](turkce-baglayicilar.md).

## Palet ölçümü

Liste akademik, haber ve blog metninde kuruldu: sözcük en az iki türde ve yedi model ailesinin en az beşinde aynı yönde ayrışıyorsa girdi. Yalnız akademik metinde ayrışan modele özgü sözcük, aynı dergilerde 2024'ten sonra da sıklaştıysa alındı. Konu sözcükleri elle ayıklandı. Hukuk, teknik ve kişisel yazı seçimde kullanılmadı, sınama için ayrıldı.

| 1.000 sözcükte, insan → yapay (AUC) | akademik | haber | blog | teknik | hukuk | kişisel |
|---|---|---|---|---|---|---|
| sıradan sözcük | 35,8 → 10,2 (0,13) | 19,8 → 6,8 (0,25) | 46,1 → 18,6 (0,07) | 42,2 → 18,4 (0,22) | 33,6 → 28,0 (0,34) | 47,3 → 24,3 (0,17) |
| kalıplaşmış eylem | 8,9 → 2,8 (0,21) | 5,1 → 2,1 (0,33) | 4,0 → 1,5 (0,29) | 7,7 → 2,1 (0,27) | 11,1 → 7,4 (0,39) | 2,9 → 1,1 (0,39) |
| modele özgü sözcük | 9,1 → 30,6 (0,91) | 1,9 → 8,8 (0,74) | 3,9 → 12,7 (0,92) | 8,0 → 24,0 (0,93) | 4,1 → 8,8 (0,79) | 3,1 → 3,2 (0,61) |

Sıradan sözcük altı türün altısında yapay metinde azalıyor. Kalıplaşmış eylem de öyle, ama tek metinde seyrek olduğu için ayırma gücü zayıftır. Modele özgü sözcük beş türde artıyor, kişisel yazıda artmıyor. Orada iz başka sözcüklerdedir ([Ton ve anlatı](ton-ve-anlati.md)).

**Bağımsız sınama.** MAiDE-up'ın GPT-4 otel yorumlarında yalnız modele özgü sözcük ayrıştı (1,8 → 12,4, AUC 0,70). Sıradan sözcükte ve kalıplaşmış eylemde fark çıkmadı.

**Birleşim farkı küçük.** Yapay metindeki ad + eylem çiftlerinin %4,7'si derlemde hiç görülmeyen çiftti, sayıma girmeyen insan metninde bu oran %3,9–4,3'tür. Yani model `karar yapmak` türünden hatayı insandan sık yapmaz. Sıfat + ad çiftleri biraz daha kalıptır: güçlü birliktelik oranı %56'ya karşı %48.

**Sıradan sözcükler (79):** `adet`, `ait`, `anmak`, `bahsetmek`, `barındırmak`, `başarmak`, `başka`, `bazı`, `belli`, `beraber`, `bilmek`, `birçok`, `birtakım`, `biz`, `böyle`, `bütün`, `çeşit`, `çeşitli`, `dahi`, `dair`, `defa`, `değinmek`, `değişik`, `diğer`, `dolayı`, `dolayısıyla`, `dünya`, `düşünce`, `esna`, `fakat`, `faydalanmak`, `faydalı`, `fazla`, `gelişme`, `gelişmek`, `gerekli`, `hâlen`, `herhangi`, `husus`, `içeri`, `içermek`, `ihtimal`, `ilgili`, `inanmak`, `insan`, `isim`, `isimli`, `kelime`, `kısaca`, `ki`, `konmak`, `konu`, `maalesef`, `mesela`, `mümkün`, `netice`, `nitekim`, `nitelendirmek`, `örnek`, `öyle`, `pek`, `rağmen`, `rastlamak`, `sebep`, `sene`, `sıkıntı`, `söz`, `şekil`, `tane`, `taraf`, `tarz`, `türlü`, `vakit`, `varmak`, `yarar`, `yine`, `yok`, `zannetmek`, `zira`.

## Komutlar

| Soru | Komut |
|---|---|
| Hangi türde ne kadar kullanılıyor? | `python scripts/sozluk.py kullanim yalnızca` |
| Bu ad hangi eylemle, bu sıfat hangi adla? | `python scripts/sozluk.py esdizim karar`, bir türde: `--tur haber` |
| Bu iki sözcük yan yana geliyor mu? | `python scripts/sozluk.py esdizim karar yapmak` |
| Eylem ya da sıfat hangi hâli istiyor? | `python scripts/sozluk.py istem değinmek`, `istem bağımsız` |
| İki yakın sözcük nerede ayrılıyor? | `python scripts/sozluk.py fark neden sebep` |
| Yakın anlamlı adaylar | `python scripts/sozluk.py yakin sorun` |
| Metnin paleti | `python scripts/sozluk.py denetle metin.md` |

`denetle` paleti türün insan ortalamasıyla yan yana verir. Düzenlemenin paleti hangi yöne taşıdığını `ses-profili.py --kaynak` söyler.

## Sınırlılıklar

- Sıklık kural değildir. Derlemde bulunmayan birleşim yanlış sayılmaz, seyrek bir alan terimi de olabilir.
- Derlemin üçte ikisi tez özetidir. Komut çıktısı tür tür verildiği için türü oku, toplam sayıyı değil.
- Haber metinleri 2016–2018'dendir ve tek yayının derlemesidir. Ürün yorumları yazım yanlışı taşır.
- Sözcük türü ve ilişki otomatik çözümlendi. Eş yazımlı biçimlerde hata vardır, örneklenen satırlarda gözle ayıklandı.
- Bu listeyle yazılmış metnin okura daha doğal geldiği gösterilmedi. Palet bir inceleme işaretidir, hedef değildir.
