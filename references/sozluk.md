# Sözlük

Metinoskop'un sözlüğü dört işi bir arada yapar: sözcüğün ne demek olduğunu ve nereden geldiğini söyler, insanların onu hangi sözcüklerle kullandığını gösterir, yabancı terimin yerleşik karşılığını bulur, karşılık yoksa Türkçenin ekleriyle aday kurar. Veri `sozluk/veri/` klasöründedir ve çevrim dışı çalışır. Kaynak ve lisans dökümü [`sozluk/README.md`](../sozluk/README.md) dosyasındadır.

Sözlük **kanıt** verir, **karar** vermez. Bir kaydın varlığı ya da bir sözcüğün daha sık olması metindeki sözcüğü değiştirme gerekçesi değildir.

## İçindekiler

- [Komutlar](#komutlar)
- [Çıktıyı okumak](#çıktıyı-okumak)
- [Kaynaklar ve kapsam](#kaynaklar-ve-kapsam)
- [Sözlük sorusuna cevap verirken](#sözlük-sorusuna-cevap-verirken)
- [Düzenlerken](#düzenlerken)
- [Metin denetimi](#metin-denetimi)
- [Dîvânu Lugâti't-Türk seçkisi](#dîvânu-lugâtit-türk-seçkisi)
- [Kendi kaynağını eklemek](#kendi-kaynağını-eklemek)
- [Sınırlılıklar](#sınırlılıklar)

## Komutlar

**Anlam, köken ve biçim**

| Soru | Komut |
|---|---|
| Bu sözcük ne demek, nereden geliyor? | `python scripts/sozluk.py bak gönlümüz` (ekli biçim maddeye indirilir) |
| Köken çizgisi | `python scripts/sozluk.py koken ağaç` |
| Dîvânu Lugâti't-Türk'te var mı? | `python scripts/sozluk.py dlt ütü`, alan dizini: `dlt --alan bitki` |
| Anlamı biliyorum, sözcüğü arıyorum | `python scripts/sozluk.py ara "bıçak"` |
| Sözcük nasıl çekilir? | `python scripts/sozluk.py ek hat`, `ek gitmek`, `ek bu`, `ek 2024` (ad, eylem, adıl, sayı) |
| Özel ada, kısaltmaya, yabancı ada hangi ek gelir? | `python scripts/sozluk.py ek TÜBİTAK`, `ek Google`, `ek "Türk Dil Kurumu"` |
| Bulmaca ya da kafiye için kalıp | `python scripts/sozluk.py desen "k?l?ç"` |
| Türkçe tanım (88 bin madde, yalnız senin bilgisayarına iner) | `python scripts/sozluk.py kur vikisozluk`, ikinci kaynak `kur kenet` |

**Kullanım** ([Sözcük seçimi](sozcuk-secimi.md))

| Soru | Komut |
|---|---|
| Hangi türde ne sıklıkta yazılıyor, model bunu şişiriyor mu? | `python scripts/sozluk.py kullanim yalnızca` |
| Bu ad hangi eylemle, bu sıfat hangi adla? | `python scripts/sozluk.py esdizim karar`, tek türde `--tur haber` |
| Bu iki sözcük birlikte kullanılıyor mu, yerine ne deniyor? | `python scripts/sozluk.py esdizim artış sergilemek` |
| Eylem ya da sıfat hangi hâli istiyor? | `python scripts/sozluk.py istem değinmek`, `istem bağımsız` |
| Yakın iki sözcük nerede ayrılıyor? | `python scripts/sozluk.py fark neden sebep` |
| Yakın anlamlı adaylar | `python scripts/sozluk.py yakin sorun` |
| Metindeki ek uyumu, TDK'ye aykırı yazım, sözlükte olmayan biçim ve sözcük paleti | `python scripts/sozluk.py denetle metin.md` |

**Terim ve türetme** ([Terim türetme](terim-turetme.md))

| Soru | Komut |
|---|---|
| Türkiye'deki araştırmacılar bu terime ne yazmış? | `python scripts/sozluk.py terim "remote sensing"`, tersi `terim kararlılık` |
| Bütünü kayıtlı değil, parçalarından ne kurulur? | aynı komut: `terim "attitude control system"` |
| Aynı kökten neler türemiş? | `python scripts/sozluk.py aile ölçmek` |
| Bu sözcük hangi eklerle kurulmuş? | `python scripts/sozluk.py yapi sürdürülebilirlik` |
| Hangi ek hangi kavramı kurar, bugün işliyor mu? | `python scripts/sozluk.py ekler`, `ekler --kavram araç`, `ekler -sAl` |
| Yabancı ön ek ya da son ek Türkçede nasıl karşılanmış? | `python scripts/sozluk.py oge -ization`, `oge interoperability` |
| `X-based`, `X-free`, `X-resistant` nasıl kurulur? | `python scripts/sozluk.py oge based` |
| Karşılığı yok, aday kurmak istiyorum | `python scripts/sozluk.py turet ölçek --kavram araç`, tabanı bilmiyorsan İngilizcesiyle `turet "surrogate model"` |
| Alanımın terim listesi öncelikli olsun | `python scripts/sozluk.py ekle --ad uzay --dosya terimler.csv` (`en,tr` sütunlu) |

`--json` makine çıktısı, `--tam` kısaltılmamış kayıt verir. Tarayıcıda çalışan tek dosyalık sürüm: `python scripts/sozluk.py web`. `web --yerel` kurduğun ve eklediğin kaynakları da sayfaya katar, bu sayfa kişisel kullanım içindir.

## Çıktıyı okumak

**Sayının türüne bak.** Derlemin üçte ikisi tez özetidir. `kullanim` ve `esdizim` her türü ayrı verir: bir birleşim yalnız tezlerde geçiyorsa gündelik metin için kanıt değildir.

**Yokluk hata demek değildir.** "Tabloda yok" birleşimin dört kereden az geçtiğini ya da iki sözcüğün belli başlı birliktelikleri arasında olmadığını söyler. Birleşim yeni, seyrek ya da alana özgü olabilir. Karar vermeden önce komutun yanında gösterdiği yaygın seçeneklere bak.

**Terimde alana bak.** `Stability` kimyada `kararlılık`, iktisatta `istikrar`. En üstteki satır en çok yazılandır, senin alanının terimi olmayabilir.

**Kanıtın ağırlığını oku.** `180 tez cümlesi` sağlamdır, `1 makale` bir kişinin seçimidir. `Vikisözlük` ve `terim listeleri` kullanım değil sözlük kaydıdır.

**Yazım notunu oku.** `TDK yazımı: ham madde (metinlerin %91 kadarı hammadde yazıyor)` satırı, sayının iki yazımdan toplandığını söyler. Yeni metinde TDK yazımını kullan, tutarlı yazılmış kaynağınkine dokunma. `denetle` çıktısındaki `yazım` bulguları için de ölçü budur.

**`yeni` aday demektir.** `turet` yaşayan sözcüğü `yerleşik` ya da `tanıklı` diye işaretler. `yeni` yazanı kimse kullanmıyor, metne tanımsız giremez. `Kullanılmaz` satırındaki biçim kurala uyar ama başka bir sözcüktür: `ağ`dan `ağlamak` kurulamaz.

**Parçalardan kurulan aday yerleşik terim değildir.** Yanındaki sayı son iki sözcüğün derlemde yan yana geçişidir. Parçanın ayraçtaki alanı seninkiyle uyuşmuyorsa aday yanlış yere gider.

**Özel adda ek okunuşa uyar.** `Google'ın`, `Shakespeare'in`, `NATO'nun`, `Boğaziçi'nde`. Çıktı, insan metninde bu ada kesmeden sonra gelen eklerin kaçının aynı okunuşa uyduğunu yazar. `Tabloda yok` diyorsa okunuş yazılıştan kestirilmiştir, yabancı adda kendin denetle. Harf harf okunan kısaltmada iki okunuş da yaşar (`PKK'nin`, `PKK'nın`), belgede biri seçilir.

**Köken satırı.** `<` gelişmeyi, `←` alıntıyı ve türetildiği biçimi gösterir: `mastar ← eylem عَظَّمَ`. `Soydaş` başka Türk dillerindeki karşılıktır, `krş.` karşılaştırma, `türeten` sözcüğü öneren kişi ya da kurumdur. Tırnaktaki anlam ve kaynağın düz yazı notu İngilizce kalır.

**`-A`, `-I` ne demek?** Eklerdeki büyük harf ünlü uyumuyla değişir: `-lIk` → `-lık, -lik, -luk, -lük`, `-sAl` → `-sal, -sel`. Ayraçtaki ses gerektiğinde gelir: `-(y)IcI`.

## Kaynaklar ve kapsam

| Katman | Kayıt | Kaynak | Dil |
|---|---|---|---|
| Çağdaş Türkçe: anlam, eş ve zıt anlamlı, çekim, köken, sıklık | 22.996 | İngilizce Vikisözlük, wordfreq | anlamlar İngilizce |
| Tarihsel biçimler: Ana Türkçe, Eski Türkçe, Eski Uygurca, Karahanlı, Kıpçakça, Çağatayca, Eski Anadolu Türkçesi, Osmanlı Türkçesi | 12.885 | Vikisözlük köken metinleri | — |
| Osmanlı Türkçesi maddeleri, Arap harfli | 2.501 | İngilizce Vikisözlük | anlamlar İngilizce |
| Ana Türkçe, yeniden kurulmuş biçim | 260 | İngilizce Vikisözlük | anlamlar İngilizce |
| Dîvânu Lugâti't-Türk seçkisi | 760 | sekiz dergi makalesi | anlamlar Türkçe |
| 32 Türk dilinde 254 temel kavram | 8.360 | Savelyev ve Robbeets 2020 | — |
| Macarcadaki Batı Eski Türkçesi alıntıları | 512 | Róna-Tas ve Berta 2011 | anlamlar İngilizce |
| Kök, tür ve köke bağlı ses davranışı | 29.180 | Zemberek | — |
| Kullanım sıklığı, yedi türde | 26.420 | 40,1 milyon sözcük insan metni, 30 Kasım 2022 öncesi | — |
| Birlikte geçen sözcük çiftleri, geçtiği biçimle | 133.108 | aynı derlem | — |
| Eylemlerin aldığı hâller | 1.739 | aynı derlem | — |
| Tümleç alan sıfat, ad ve ilgeçlerin istediği hâl | 178 | aynı derlem, elle seçildi | — |
| Özel ad ve kısaltmaların ek sınıfı | 4.778 | aynı derlemde kesmeden sonra gelen 467 bin ek, 36 yeni adın okunuşu elle | — |
| Yakın anlamlı çiftler | 15.845 | tez özetlerinin Türkçe–İngilizce hizalaması ve bağlam benzerliği | — |
| İngilizce–Türkçe terim karşılığı | 131.809 | 1980–2010 tez özetleri, DergiPark anahtar sözcükleri, üç açık liste (Vikisözlük, D2L-TR, PhET), elle yazılıp derlemde sınanan uzay ve havacılık terimleri | İngilizce → Türkçe |
| Çekim düzeltmeleri ve ikili biçimler | 179 | derlem, Vikisözlük çekim notları, kural | — |
| İkinci yazım, sık yanlış ve TDK yazımı | 977 | Metinoskop, TDK Yazım Kılavuzu ile karşılaştırıldı, sayılar derlemden | — |
| Türemiş ve birleşik sözcük, tabanı ve eki | 17.206 | köken kaydı, kural ve derlem | — |
| Terim kuran ek zincirleri ve tamlamada iyelik sayımı | 323 ve 308 | terim tablosu ve sözcük ağı | — |
| Yapım ekleri dizini | 74 | Metinoskop, işleklik sayısı derlemden | — |
| Yabancı ögelerin karşılanışı | 57 | Metinoskop, oranlar terim tablosundan | — |
| Ardıl niteleyicilerin (`X-based`) Türkçe kuruluşu | 94 | Metinoskop, sayılar terim tablosundan ve derlemden | — |
| Sözcük paleti | 154 | insan–yapay zekâ ölçümü ([ölçüm](insan-yz-olcumu.md)) | — |

## Sözlük sorusuna cevap verirken

1. **Önce çalıştır, sonra yaz.** Köken, tarihsel biçim ve Dîvân göndermesi bellekten yazılmaz. Kayıt yoksa "sözlükte bulunmadı" denir.
2. **Kaynağı adıyla ver.** Çağdaş anlam için Vikisözlük, Dîvân maddesi için çıktının verdiği yer (`DLT I:68`, Atalay yayını; `DLT dizin 743`, Ercilasun–Akkoyunlu yayını), Türk dilleri için Savelyev ve Robbeets.
3. **Statüyü koru.** Yıldızlı biçim (`*köŋül`) tanıklı değil, yeniden kurulmuştur. `yalnız makale` işaretli Dîvân kaydı ikinci bir listeyle karşılaştırılmamıştır. Vikisözlük kökeni tartışmalı olabilir; kaynaklar ayrışıyorsa ikisi de söylenir.
4. **İngilizce anlamı çevirirken anlamı daraltma ya da genişletme.** Birden çok anlam varsa hangisinin sorulduğunu bağlamdan seç, seçilemiyorsa hepsini say.
5. **Benzerlik köken değildir.** Ses benzerliğinden ya da halk etimolojisinden köken kurma.

**Soru:** `Ütü sözcüğü eski mi?`

**Cevap:** Evet. *Dîvânu Lugâti't-Türk*'te (11. yüzyıl) `ütük` biçimiyle ve aynı anlamla geçer (DLT I:68, Atalay yayını; Yıldırım ve Çifci 2012'den aktarım, ikinci bir listeyle karşılaştırılmadı).

## Düzenlerken

- **Tarihsel karşılık metne girmez.** Dîvân'da `kitap` için `bitig` bulunması metindeki `kitap`ı değiştirmez. Arkaik sözcük aşırı Türkçeleştirmedir (`SKILL.md` › Aşırı Türkçeleştirme).
- **Köken sözcük değiştirtmez.** Sözcüğün Arapça, Fransızca ya da Türkçe kökenli olması düzeltme nedeni değildir. Köken, ek davranışını (`hakkı`, `rolü`, `saati`) ve anlam tekrarını (`nüans farkı`) açıklamak için kullanılır.
- **Sıklık sözcük değiştirtmez.** Yazarın birleşimi seyrekse ama anlaşılıyorsa kalır. `esdizim` ve `istem` hatadan kuşkulanıldığında ve yazarken kullanılır.
- **Yazarın terimi kalır.** Tabloda başka bir karşılık daha yaygın diye metindeki terim değişmez. Belgede iki karşılık dönüşümlü geçiyorsa bu söylenir ve hangisinin kalacağı yazara bırakılır, tür ve kullanıcı izin veriyorsa ilk geçen seçilir.
- **`yakin` çıktısı eş anlamlı listesi değildir.** Aynı İngilizce sözcüğü karşılayan ve benzer çevrede geçen maddeleri verir. Yineleneni değiştirmek için değil, yazarın aradığı sözcüğü bulmasına yardım için kullanılır. Yineleme insan yazısının özelliğidir ([ölçüm](insan-yz-olcumu.md#bulgular)).
- **Eskimiş işareti bilgi verir.** `külfet`, `isnat`, `mükerrer` hukukta terimdir. İşaret, genel okura yazılmış metinde anlaşılırlığı sormak içindir.
- **Alıntı, özel ad ve tarihsel metin korunur.** Dîvân'dan ya da Osmanlıcadan yapılan alıntı günümüz yazımına çevrilmez.

**Önce** (talep: standart düzenleme)

> Kitabın ön sözünde yazarın amacı açıklanmaktadır.

**Yanlış sonra**

> Bitigin ön sözünde yazarın amacı açıklanmaktadır.

**Doğru sonra**

> Kitabın ön sözü yazarın amacını açıklıyor.

## Metin denetimi

`denetle` beş bulgu verir ve kodu, bağlantıyı, tırnak içini atlar.

- **Ek uyumu.** Rakama gelen ek (`2024'de` → dört okunur, `3'ncü` → üç okunur), özel ada ve kısaltmaya gelen ek (`TDK'nun` → `TDK'nin`, `Facebook'da` → `Facebook'ta`, `AB'ne` → `AB'ye`) ve köke bağlı istisna (`kontrolu` → `kontrolü`, `hatı` → `hattı`, `ömüre` → `ömre`). Ad denetimi 37,7 milyon sözcüklük insan metninde 2.088 yer buldu, rastgele okunan 110'unun 108'i doğruydu. Köke bağlı istisna ve rakam için BOUN, IMST ve 2022 öncesi web metninden oluşan yaklaşık 360 bin sözcükte 42 bulgu çıktı. Bunlar tek tek okundu: ikisi Türkçe harf kullanılmadan yazılmış metinden (`ceviri`, `kontrolu`) geliyordu, ikisi ünlüsü düşmemiş ikincil biçimdi (`gönüle`, `gönülü`), kalanı gerçek uyumsuzluktu.
- **Yazım.** TDK'ye aykırı biçimi bulur ve metinde duracak doğrusunu ekiyle verir: `metodlarını` → `metotlarını`, `yeralan` → `yer alan`, `bir çoğu` → `birçoğu`, `olurmu` → `olur mu`. Unutulmuş kesmeyi de gösterir (`Türkiyenin` → `Türkiye'nin`). İnsan metninde okunan örneklerin %98'i gerçek yanlıştı ([nasıl sınandı](../sozluk/README.md#yazım-katmanı)). Resmî ad, alıntı ve kaynağın tutarlı terim tercihi (`veritabanı`) kalır.
- **Eskimiş ya da yöresel.** Kaynağın bütün anlamlarını eskimiş, tarihsel ya da yöresel diye işaretlediği seyrek sözcük.
- **Sözlükte yok.** Yazım yanlışı, yeni terim, yabancı sözcük ya da kapsam eksiği. Bulgunun kendisi hata sayılmaz.
- **Sözcük paleti.** 60 sözcükten uzun metinde sıradan sözcüğün, kalıplaşmış eylemin ve modele özgü sözcüğün payını altı türün insan ortalamalarıyla yan yana verir, geçen sözcükleri sayar. Oran tutturmak için sözcük serpiştirilmez ([Sıradan sözcük önce gelir](sozcuk-secimi.md#sıradan-sözcük-önce-gelir)).

Beşi de inceleme işaretidir, `style-lint.py`'nin sert ailelerine girmez.

## Dîvânu Lugâti't-Türk seçkisi

Yapıt 1070'lerde yazıldı ve kamu malıdır, ama Türkçeye çevirileri değildir. Besim Atalay 1965'te öldüğü için çevirisi 2035 sonuna kadar korunur, Ercilasun ve Akkoyunlu yayını (2014) da korunmaktadır. İnternette açık lisansla dağıtılan Atalay listeleri bu durumu değiştirmez. Bu yüzden depoya tam metin değil, dergi makalelerinin madde, kısa anlam ve yer göndermesi olarak verdiği **760 olgu** alındı. Anlamlar yeniden yazıldı.

Alanlar: hayvan 189, ev ve mutfak 99, beden 94, zaman 77, bitki 76, su 66, tarım 38, savaş 27, sayı 24, toplum 19, kalan on alanda 51. Seçki makalelerin konusuna göre büyür: `göz`, `yürek`, `su`, `gece`, `at` vardır, eylemlerin ve soyut adların çoğu yoktur. Bir sözcüğün burada bulunmaması Dîvân'da olmadığını göstermez.

Makaleler ayrı yayınlara ve ayrı biçimlerde gönderir (`I:68`, `30/16`, `dizin 743`, `107-4`). Hangisinin ne anlama geldiği [`sozluk/README.md`](../sozluk/README.md#dltcsv-alanları) dosyasındadır. 28 kayıtta yer yoktur ve çıktı bunu yazar.

`dogrulama` alanı iki düzey kullanır. `aktarım denetlendi` (244 kayıt): madde ve yeri ikinci bir listeyle karşılaştırıldı. `yalnız makale` (516 kayıt): tek kaynaktan alındı. Çelişen üç kayıt alınmadı. Bitkilerin bilimsel adı makale yazarının tür belirlemesidir.

Tam kapsam için iki yol vardır: elindeki yayını kendi bilgisayarına ekle ya da Brockelmann'ın *Mitteltürkischer Wortschatz*'ını (1928) işle. Brockelmann 1956'da öldüğü için yapıtı 2027 başında kamu malı olur.

## Kendi kaynağını eklemek

```bash
python scripts/sozluk.py ekle --ad benim-dlt --dosya words.json
python scripts/sozluk.py ekle --ad tr-vikisozluk --dosya tr-extract.jsonl.gz --dil tr   # Kaikki.org dökümü
```

```bash
python scripts/sozluk.py ekle --ad uzay --dosya terimler.csv                          # en,tr sütunlu terim listesi
```

`en` ve `tr` sütunu olan dosya terim listesi sayılır. `terim` onu en başa yazar (`kendi listen: uzay`), tamlamalar önce onun karşılıklarıyla kurulur.

JSON (`{"word": …, "meaning": …}` listesi ya da `{madde: anlam}`), wiktextract JSONL, CSV ve TSV okunur. Eklenen kaynak `~/.local/share/metinoskop` klasöründe kalır, `bak` ve `ara` çıktısına girer, depoya ve web sürümüne girmez. Telif korumasındaki bir kaynağı eklemek onu dağıtma hakkı vermez.

## Sınırlılıklar

- Depodaki çağdaş anlamlar İngilizcedir. Türkçe tanım iki kaynaktan kurulabilir: Türkçe Vikisözlük (CC BY-SA 4.0) ve KeNet (GPL-3.0, tanımları TDK kökenlidir). Vikisözlük'ten örneklenen tanımların bir bölümü telifli sözlüklerin tanımlarıyla örtüşüyor göründüğü için bu veri depoda dağıtılmaz. TDK'nin kendisi için `bak` çıktısındaki bağlantı açılır.
- Kullanım sayıları otomatik biçim çözümlemesinden gelir. Eş yazımlı biçim yanlış maddeye sayılmış olabilir. Tez özetleri 2010'da, haberler 2018'de biter, yeni sözcükler eksiktir.
- Terim tablosunun ve `turet`'in sınırları [Terim türetme](terim-turetme.md#sınırlılıklar) dosyasındadır.
- Ekli biçimden maddeye indirme ağaç bankalarının sınama bölümünde sözcüklerin %86'sında ilk sırada, %97'sinde aday listesinde doğru maddeyi bulur. Eş yazımlı biçimde (`yüzün`, `gelin`) bağlama bakmaz.
- Kök dizininde olmayan sözcükte ve tabloda olmayan özel adda biçim kuralla tahmin edilir, çıktı bunu yazar. Yazıldığı gibi okunmayan yabancı ad (`Marseille`) bu tahminle yanlış ek alabilir.
- Vikisözlük topluluk ürünüdür: köken bilgisi eksik ya da tartışmalı olabilir. Akademik metinde atıf için Clauson, Nişanyan, Eren, Tietze ya da TDK gibi asıl kaynağa gidilir.
