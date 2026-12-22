# Sözlük

Metinoskop'un sözlüğü bir sözcüğün anlamını, kökenini, tarihsel biçimlerini, öteki Türk dillerindeki karşılığını ve ek davranışını tek komutla verir. Veri `sozluk/veri/` klasöründedir ve çevrimdışı çalışır. Kaynak ve lisans dökümü [`sozluk/README.md`](../sozluk/README.md) dosyasındadır.

Sözlük **kanıt** verir, **karar** vermez. Bir kaydın varlığı metindeki sözcüğü değiştirme gerekçesi değildir.

## İçindekiler

- [Komutlar](#komutlar)
- [Kaynaklar ve kapsam](#kaynaklar-ve-kapsam)
- [Sözlük sorusuna cevap verirken](#sözlük-sorusuna-cevap-verirken)
- [Düzenlerken](#düzenlerken)
- [Metin denetimi](#metin-denetimi)
- [Dîvânu Lugâti't-Türk seçkisi](#dîvânu-lugâtit-türk-seçkisi)
- [Kendi kaynağınızı eklemek](#kendi-kaynağınızı-eklemek)
- [Sınırlılıklar](#sınırlılıklar)

## Komutlar

| Soru | Komut |
|---|---|
| Bu sözcük ne demek, nereden geliyor? | `python scripts/sozluk.py bak gönlümüz` (ekli biçim maddeye indirilir) |
| Köken çizgisi | `python scripts/sozluk.py koken ağaç` |
| Dîvânu Lugâti't-Türk'te var mı? | `python scripts/sozluk.py dlt ütü`, alan dizini: `dlt --alan bitki` |
| Anlamı biliyorum, sözcüğü arıyorum | `python scripts/sozluk.py ara "bıçak"` |
| Yakın anlamlı adaylar ve köken katmanı | `python scripts/sozluk.py yakin mutluluk` |
| Ek nasıl gelir? | `python scripts/sozluk.py ek hat`, `ek 2024` |
| Bulmaca ya da kafiye için kalıp | `python scripts/sozluk.py desen "k?l?ç"` |
| Metindeki ek uyumu ve sözlükte olmayan biçim | `python scripts/sozluk.py denetle metin.md` |
| Türkçe tanım (88 bin madde, yalnız sizin bilgisayarınıza iner) | `python scripts/sozluk.py kur vikisozluk`, ikinci kaynak `kur kenet` |

`--json` makine çıktısı, `--tam` kısaltılmamış kayıt verir. Tarayıcıda çalışan tek dosyalık sürüm: `python scripts/sozluk.py web`. `web --yerel` kurduğunuz ve eklediğiniz kaynakları da sayfaya katar, bu sayfa kişisel kullanım içindir.

## Kaynaklar ve kapsam

| Katman | Kayıt | Kaynak | Dil |
|---|---|---|---|
| Çağdaş Türkçe: anlam, eş ve zıt anlamlı, çekim, köken, sıklık | 22.996 | İngilizce Vikisözlük, wordfreq | anlamlar İngilizce |
| Tarihsel biçimler: Ana Türkçe, Eski Türkçe, Eski Uygurca, Karahanlı, Kıpçakça, Çağatayca, Eski Anadolu Türkçesi, Osmanlı Türkçesi | 12.896 | Vikisözlük köken metinleri | — |
| Osmanlı Türkçesi maddeleri, Arap harfli | 2.501 | İngilizce Vikisözlük | anlamlar İngilizce |
| Ana Türkçe, yeniden kurulmuş biçim | 260 | İngilizce Vikisözlük | anlamlar İngilizce |
| Dîvânu Lugâti't-Türk seçkisi | 760 | sekiz dergi makalesi | anlamlar Türkçe |
| 32 Türk dilinde 254 temel kavram | 8.360 | Savelyev ve Robbeets 2020 | — |
| Macarcadaki Batı Eski Türkçesi alıntıları | 512 | Róna-Tas ve Berta 2011 | anlamlar İngilizce |
| Kök, tür ve köke bağlı ses davranışı | 29.180 | Zemberek | — |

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
- **`yakin` çıktısı eş anlamlı listesi değildir.** Aynı İngilizce karşılığı paylaşan maddeleri verir. Yineleneni değiştirmek için değil, yazarın aradığı sözcüğü bulmasına yardım için kullanılır. Yineleme insan yazısının özelliğidir ([ölçüm](insan-yz-olcumu.md#bulgular)).
- **Eskimiş işareti bilgi verir.** `külfet`, `isnat`, `mükerrer` hukukta terimdir. İşaret, genel okura yazılmış metinde anlaşılırlığı sormak içindir.
- **Alıntı, özel ad ve tarihsel metin korunur.** Dîvân'dan ya da Osmanlıcadan yapılan alıntı günümüz yazımına çevrilmez.

**Önce** (talep: standart düzenleme)

> Kitabın önsözünde yazarın amacı açıklanmaktadır.

**Yanlış sonra**

> Bitigin önsözünde yazarın amacı açıklanmaktadır.

**Doğru sonra**

> Kitabın önsözü yazarın amacını açıklıyor.

## Metin denetimi

`denetle` üç bulgu verir ve kodu, bağlantıyı, tırnak içini atlar.

- **Ek uyumu.** Rakama gelen ek (`2024'de` → dört okunur, `3'ncü` → üç okunur) ve köke bağlı istisna (`kontrolu` → `kontrolü`, `hatı` → `hattı`, `ömüre` → `ömre`). BOUN, IMST ve 2022 öncesi web metninden oluşan yaklaşık 360 bin sözcükte 42 bulgu çıktı. Bunlar tek tek okundu: ikisi Türkçe harf kullanılmadan yazılmış metinden (`ceviri`, `kontrolu`) geliyordu, ikisi ünlüsü düşmemiş ikincil biçimdi (`gönüle`, `gönülü`), kalanı gerçek uyumsuzluktu.
- **Eskimiş ya da yöresel.** Kaynağın bütün anlamlarını eskimiş, tarihsel ya da yöresel diye işaretlediği seyrek sözcük.
- **Sözlükte yok.** Yazım yanlışı, yeni terim, yabancı sözcük ya da kapsam eksiği. Bulgunun kendisi hata sayılmaz.

Üçü de inceleme işaretidir, `style-lint.py`'nin sert ailelerine girmez.

## Dîvânu Lugâti't-Türk seçkisi

Yapıt 1070'lerde yazıldı ve kamu malıdır, ama Türkçeye çevirileri değildir. Besim Atalay 1965'te öldüğü için çevirisi 2035 sonuna kadar korunur, Ercilasun ve Akkoyunlu yayını (2014) da korunmaktadır. İnternette açık lisansla dağıtılan Atalay listeleri bu durumu değiştirmez. Bu yüzden depoya tam metin değil, dergi makalelerinin madde, kısa anlam ve yer göndermesi olarak verdiği **760 olgu** alındı. Anlamlar yeniden yazıldı.

Alanlar: hayvan 189, ev ve mutfak 99, beden 94, zaman 77, bitki 76, su 66, tarım 38, savaş 27, sayı 24, toplum 19, kalan on alanda 51. Seçki makalelerin konusuna göre büyür: `göz`, `yürek`, `su`, `gece`, `at` vardır, eylemlerin ve soyut adların çoğu yoktur. Bir sözcüğün burada bulunmaması Dîvân'da olmadığını göstermez.

Makaleler ayrı yayınlara ve ayrı biçimlerde gönderir (`I:68`, `30/16`, `dizin 743`, `107-4`). Hangisinin ne anlama geldiği [`sozluk/README.md`](../sozluk/README.md#dltcsv-alanları) dosyasındadır. 28 kayıtta yer yoktur ve çıktı bunu yazar.

`dogrulama` alanı iki düzey kullanır. `aktarım denetlendi` (244 kayıt): madde ve yeri ikinci bir listeyle karşılaştırıldı. `yalnız makale` (516 kayıt): tek kaynaktan alındı. Çelişen üç kayıt alınmadı. Bitkilerin bilimsel adı makale yazarının tür belirlemesidir.

Tam kapsam için iki yol vardır: elinizdeki yayını kendi bilgisayarınıza ekleyin ya da Brockelmann'ın *Mitteltürkischer Wortschatz*'ını (1928) işleyin. Brockelmann 1956'da öldüğü için yapıtı 2027 başında kamu malı olur.

## Kendi kaynağınızı eklemek

```bash
python scripts/sozluk.py ekle --ad benim-dlt --dosya words.json
python scripts/sozluk.py ekle --ad tr-vikisozluk --dosya tr-extract.jsonl.gz --dil tr   # Kaikki.org dökümü
```

JSON (`{"word": …, "meaning": …}` listesi ya da `{madde: anlam}`), wiktextract JSONL, CSV ve TSV okunur. Eklenen kaynak `~/.local/share/metinoskop` klasöründe kalır, `bak` ve `ara` çıktısına girer, depoya ve web sürümüne girmez. Telif korumasındaki bir kaynağı eklemek onu dağıtma hakkı vermez.

## Sınırlılıklar

- Depodaki çağdaş anlamlar İngilizcedir. Türkçe tanım iki kaynaktan kurulabilir: Türkçe Vikisözlük (CC BY-SA 4.0) ve KeNet (GPL-3.0, tanımları TDK kökenlidir). Vikisözlük'ten örneklenen tanımların bir bölümü telifli sözlüklerin tanımlarıyla örtüşüyor göründüğü için bu veri depoda dağıtılmaz. TDK'nin kendisi için `bak` çıktısındaki bağlantı açılır.
- Ekli biçimden maddeye indirme ağaç bankalarının sınama bölümünde sözcüklerin %86'sında ilk sırada, %97'sinde aday listesinde doğru maddeyi bulur. Eş yazımlı biçimde (`yüzün`, `gelin`) bağlama bakmaz.
- Çekim tablosu yalnız ad çekimini üretir. Kök dizininde olmayan sözcükte biçim kuralla tahmin edilir ve bu çıktıda yazar.
- Vikisözlük topluluk ürünüdür: köken bilgisi eksik ya da tartışmalı olabilir. Akademik metinde atıf için Clauson, Nişanyan, Eren, Tietze ya da TDK gibi asıl kaynağa gidilir.
