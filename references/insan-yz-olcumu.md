# İnsan Türkçesi ile yapay zekâ Türkçesi: deponun ölçümü

Türkçe bir metin ne zaman insan gibi, ne zaman yapay zekâ gibi okunur? Bu dosya soruyu sezgiyle değil, karşılaştırılabilir metinlerle yanıtlar: aynı beş türde insan metinleri ve yedi model ailesinin metinleri yan yana ölçüldü, bulgular ayrılmış bölmede ve ikinci bir derlemde sınandı. Yayımlanmış araştırmalar ve kararlar [İnsan ve yapay metin](insan-ve-yapay-metin.md) dosyasındadır.

Araç: `python scripts/ses-profili.py metin.md --tur haber`. Veri: [`insan-yz-olcumu.csv`](insan-yz-olcumu.csv), [`insan-yz-sozcukleri.csv`](insan-yz-sozcukleri.csv).

## İçindekiler

- [Özet](#özet)
- [Veri ve yöntem](#veri-ve-yöntem)
- [Bulgular](#bulgular)
- [Aşırı kullanılan ifadeler](#aşırı-kullanılan-ifadeler)
- [Aynı işlevde iki sözcük](#aynı-işlevde-iki-sözcük)
- [Yaygın inançlar ve ölçüm](#yaygın-inançlar-ve-ölçüm)
- [Metinoskop'un kendi denetimi](#metinoskopun-kendi-denetimi)
- [Nasıl kullanılır](#nasıl-kullanılır)
- [Sınırlılıklar](#sınırlılıklar)
- [Kaynaklar](#kaynaklar)

## Özet

**İnsan gibi okunan Türkçe** ana sözcüğünü yineler, cümle boyunu geniş bir aralıkta oynatır, sayı ve özel ad verir, `de/da`, `olan`, `için`, `ile`, `çok`, `daha` gibi küçük sözcükleri bırakır. **Yapay zekâ gibi okunan Türkçe** yinelenen sözcüğü değiştirir, cümleleri orta boyda toplar, ögeleri üçe tamamlar, ilişkiyi noktalı virgül ve `-(s)IylA` ile kurar, `yalnızca`, `biçimde`, `yeniden` gibi özleşmiş seçenekte ısrar eder ve türün kalıp fiilini (`göstermektedir`, `belirtti`, `vurguladı`) insandan kat kat sık kullanır.

Dört sonuç kuralları değiştirir:

1. **Yineleme insan özelliğidir.** Sözcük listesine dayanmayan ölçüler içinde en güçlüsü budur: beş türün beşinde, yedi modelin yedisinde ve bağımsız derlemde aynı yönde çıktı. Yinelenen sözcüğü eş anlamlısıyla değiştiren düzenleme metni yapay zekâ yönüne taşır.
2. **Noktalı virgülün anlamı türe bağlıdır.** Akademik, teknik ve blog metninde yapay zekâ izidir, haberde ve hukukta değildir.
3. **Uzun çizgi, düzeltme işareti ve virgül Türkçede iz değildir.** İngilizceden taşınan bu inançları ölçüm desteklemez.
4. **`Sadece` → `yalnızca`, `şekilde` → `biçimde` düzeltme değildir.** Yazarın sözcüğünü modelin tercihine çevirir.

Hiçbir özellik yazarı kanıtlamaz. Her biri insan metninde de bulunur; fark sıklıktadır.

## Veri ve yöntem

**Ana derlem.** [`senrecep/yontu-derlem`](https://github.com/senrecep/yontu-derlem) (sürüm `4968874`, Aralık 2026). İnsan metinleri 30 Kasım 2022'den eskidir. Yapay metinleri her türde 50 istemle yedi model üretti: Claude Opus 5.5, GPT-6.2 Sol, Gemini 3.8 Flash, DeepSeek V4 Pro, Qwen4 Max, Mistral Large 4, Grok 4.7. Metinler lisansları gereği depoya kopyalanmadı; tablo `--olc` ile yeniden üretilir.

| | akademik | haber | blog | teknik | hukuk |
|---|---|---|---|---|---|
| insan metni | 105 | 183 | 100 | 60 | 105 |
| yapay metin | 350 | 350 | 350 | 350 | 350 |
| kesim uzunluğu (sözcük) | 174 | 139 | 270 | 110 | 260 |

**Uzunluk eşleme.** Oranlar metin boyuna duyarlıdır. Her metin, o türdeki yapay metinlerin ortanca uzunluğunda cümle sınırından kesildi.

**Ölçü.** AUC, rastgele seçilen bir yapay metnin değerinin rastgele bir insan metnininkinden büyük olma olasılığıdır: 0,5 fark yok, 1 hep büyük, 0 hep küçük. Metinlerin yaklaşık %30'u istem ya da belge kimliğinin özetine göre ayrıldı. Bir özellik ancak iki bölmede aynı yönde, 0,5'ten en az 0,1 uzakta ve yedi model ailesinin en az beşinde görülüyorsa ölçüt sayılır.

**Bağımsız sınama.** MAiDE-up'ın Türkçe bölümü (Ignat ve ark. 2025): 1.000 gerçek otel yorumu, 1.000 GPT-4 yorumu. En az 40 sözcüklü 199 gerçek ve 270 yapay yorum kullanıldı.

**İkinci insan tabanı.** UD BOUN ve IMST ağaç bankaları (gazete, deneme, dergi, kurgu). Web'den gelen insan metninin özensizliği ile yapay metnin izini ayırmaya yarar.

## Bulgular

Hücreler insan → yapay ortalamayı, ayraç içi ayrılmış bölme AUC'sini verir. Kalın hücre o türde ölçüttür: fark iki bölmede de beklenen yönde ve yeterince büyüktür.

| Özellik | akademik | haber | blog | teknik | hukuk |
|---|---|---|---|---|---|
| içerik kökü yinelemesi (%) | **26,8 → 20,1 (0,21)** | **22,8 → 11,9 (0,11)** | **26,6 → 13,6 (0,08)** | **28,3 → 17,7 (0,18)** | **30,6 → 24,1 (0,25)** |
| cümle uzunluğu sapması (sözcük) | **9,4 → 5,8 (0,19)** | **7,0 → 4,8 (0,33)** | 6,2 → 5,3 (0,52) | **6,2 → 4,9 (0,24)** | **16,0 → 8,0 (0,12)** |
| yüklem türü çeşitliliği (bit) | **1,32 → 1,19 (0,34)** | 1,04 → 0,76 (0,30) | 1,75 → 1,62 (0,42) | **1,26 → 0,59 (0,12)** | 0,90 → 1,27 (0,84) |
| işlev sözcüğü payı (%) | **15,6 → 12,8 (0,30)** | **12,0 → 9,8 (0,29)** | 19,1 → 20,3 (0,62) | **18,7 → 13,5 (0,23)** | 13,0 → 12,2 (0,58) |
| `de/da` bağlacı (1.000 sözcükte) | **8,4 → 2,6 (0,33)** | 9,8 → 7,0 (0,44) | 11,9 → 15,6 (0,61) | 8,9 → 3,0 (0,42) | 5,7 → 4,7 (0,59) |
| rakam (1.000 sözcükte) | **26,6 → 11,8 (0,23)** | **43,7 → 24,8 (0,29)** | **19,6 → 5,6 (0,30)** | 14,6 → 10,5 (0,43) | 45,2 → 43,4 (0,45) |
| özel ad (1.000 sözcükte) | **65,8 → 25,9 (0,19)** | **178,9 → 102,5 (0,22)** | **89,0 → 28,6 (0,14)** | 46,3 → 28,0 (0,47) | **85,9 → 51,6 (0,18)** |
| üçlü sıralama (X, Y ve Z) (1.000 sözcükte) | **12,5 → 25,3 (0,81)** | **6,0 → 11,8 (0,70)** | **3,1 → 4,2 (0,60)** | **5,0 → 13,0 (0,68)** | **10,7 → 14,9 (0,60)** |
| noktalı virgül (1.000 sözcükte) | **5,0 → 8,0 (0,71)** | 1,8 → 0,7 (0,46) | **1,1 → 8,0 (0,80)** | **2,5 → 11,9 (0,79)** | 5,2 → 5,9 (0,45) |
| `-(s)IylA` zarfı ve edatı (1.000 sözcükte) | **6,4 → 12,7 (0,67)** | 8,1 → 9,8 (0,64) | **2,7 → 4,3 (0,69)** | **3,6 → 13,5 (0,77)** | 9,3 → 8,6 (0,54) |
| söylem belirleyicisiyle açılan cümle (%) | **8,4 → 21,3 (0,82)** | 4,2 → 1,9 (0,44) | 9,1 → 8,8 (0,45) | 5,3 → 5,1 (0,52) | 5,1 → 5,4 (0,61) |
| `X değil, Y` karşıtlığı (1.000 sözcükte) | 0,1 → 1,0 (0,58) | 0,2 → 0,6 (0,50) | **0,2 → 2,7 (0,79)** | 0,1 → 0,1 (0,50) | 0,1 → 0,5 (0,60) |
| modelin aşırı kullandığı ifadeler (1.000 sözcükte) | **7,1 → 47,6 (0,99)** | **3,3 → 23,8 (0,88)** | **5,8 → 36,5 (0,97)** | **2,3 → 21,5 (0,91)** | **2,0 → 11,0 (0,91)** |

**Yineleme.** Bir içerik sözcüğünün kökü önceki 50 sözcükte geçtiyse yineleme sayılır. İnsan metninde içerik sözcüklerinin %23–31'i yinelemedir, yapay metinde %12–24'ü. Bulgu ölçme biçimine dayanıklıdır: ilk beş harf yerine sözlük maddesi ya da tam biçim kullanıldığında, büyük harfli sözcükler atıldığında ve pencere 15 ya da 100 sözcük yapıldığında yön beş türde de aynı kaldı (AUC 0,08–0,31). MAiDE-up'ta 0,30 çıktı. Nedeni ölçülmedi: model eş anlamlı döndürüyor olabilir, aynı boyda daha çok konuya da giriyor olabilir.

**Cümle boyu.** Yapay metin cümleleri birbirine yakın uzunlukta tutar. Fark hukukta (standart sapma 16,0 → 8,0) ve akademik metinde (9,4 → 5,8) en büyüktür, blogda ayrılmış bölmede kaybolur. MAiDE-up'ta 8,1 → 2,9.

**Üçlü sıralama.** `X, Y ve Z` akademik metinde ve teknik belgede insanın iki katından fazladır, beş türde de aynı yöndedir ve MAiDE-up'ta dört kattır (3,8 → 16,3).

**Somutluk.** İnsan metni daha çok özel ad, akademik, haber ve blog türünde de daha çok rakam verir. Bu ölçü istemden etkilenir: model gerçek kişi ve kurumu bilmediği için genel konuşur ya da uydurur. Yapay haberlerin %21'inde `Selim`, %17'sinde `Selin` ve `Kaya` geçer; insan haberlerinde bu oran %0–1'dir. Düzenlemedeki karşılığı "kaynakta olan ayrıntıyı koru"dur, "ayrıntı ekle" değildir.

**Yüklem.** Akademik yapay metin `-mAktAdIr`'ı (yüklemlerin %19'undan %30'una) ve edilgeni (%40 → %50) artırır. Haber, blog ve teknik metinde ise yapay zekâ `-mAktAdIr`'ı insandan **az** kullanır. `-mAktAdIr` tek başına yapaylık işareti değildir.

**Söylem belirleyicisi.** Cümle başında `ayrıca`, `bu nedenle`, `sonuç olarak` yalnız akademik metinde ayırır (cümlelerin %8'i → %21'i). Yapay akademik özetlerin %74'ünde, insan özetlerinin %3'ünde `sonuç olarak` geçer.

**Olumsuz karşıtlık.** `X değil, Y` blogda on kattan fazla sıktır (1.000 sözcükte 0,2 → 2,7), akademik metinde 0,1 → 1,0.

**Ek doğruluğu.** Rakama ya da istisna köke gelen yanlış ek (`2024'de`, `hatı`) insan metninde 10.000 sözcükte yaklaşık 1 kez (web 1,2, UD 1,1), yapay metinde 0,06 kez geçer (`sozluk.py denetle`). Model bu konuda insandan dikkatlidir. Metne hata eklemek onu insanlaştırmaz, yalnızca bozar.

**Birlikte okuma.** Aralıklar geliştirme bölmesinden kurulup ayrılmış bölmede sayıldığında, en az iki özelliği insan aralığının dışında kalan metin oranı insanda %0–18, yapay metinde %51–93 çıktı. Bu oran profilin işe yaradığını gösterir, tek metin için hüküm vermeye yetmez.

## Aşırı kullanılan ifadeler

Kobak ve ark. (2025) yöntemi Türkçeye uygulandı: ifadenin geçtiği belge oranı iki tarafta karşılaştırıldı, konu sözcükleri (`belediye`, `sunucu`, `madde`) elle ayıklandı, kalanlar ayrılmış bölmede doğrulandı. Tablodaki AUC, o bölmeyi görmemiş listeyle hesaplandı. Liste başka türde ve eski modelde zayıflar: otel yorumunda AUC 0,64'tür. Tam liste CSV'dedir.

| Tür | Yapay zekâda sık (yapay %/insan %) | İnsanda sık (yapay %/insan %) |
|---|---|---|
| akademik | `bulgular` 85/5, `sonuç olarak` 74/3, `göstermektedir` 52/9, `yalnızca` 22/1, `koymaktadır` 18/1, `benimsenmiş` 18/0, `biçimde` 34/4, `çözümlenmiştir` 28/3, `aracılığıyla` 33/5, `yoluyla` 22/3, `karşın` 12/0, `düzeyde` 33/9 | `içerisinde` 0/16, `ile ilgili` 0/13, `olan` 12/58, `de` 18/58, `alanında` 1/14, `bu çalışmada` 1/21, `itibaren` 0/11, `pek` 0/9, `her` 3/23, `ilk` 3/24 |
| haber | `belirterek` 21/1, `saatlerinde` 22/0, `boyunca` 22/2, `özellikle` 23/3, `vurguladı` 13/1, `duyurdu` 18/1, `modern` 9/0, `belirtti` 44/12, `yoğun` 23/3, `törenle` 12/1, `ifade etti` 16/1, `diye konuştu` 9/1 | `sonra` 7/28, `tarihinde` 0/9, `tarafından` 10/32, `olduğu` 8/22, `hakkında` 1/10, `yılında` 1/13, `şu` 1/11, `yaptı` 5/16, `ilgili` 4/16, `ayrıca` 8/21 |
| blog | `yalnızca` 34/0, `ya da` 43/3, `kez` 26/0, `hâlâ` 17/0, `küçük` 39/4, `unutma` 17/0, `yeniden` 28/2, `asıl` 25/2, `çoğu zaman` 17/1, `yüzden` 24/2, `öneririm` 19/2, `gerçekten` 27/4 | `içerisinde` 0/33, `tabi` 0/23, `beraber` 0/16, `bir çok` 0/12, `bulunan` 0/15, `imkanı` 0/11, `çok güzel` 0/12, `güzel bir` 0/16, `ile birlikte` 0/15, `konuda` 1/16 |
| teknik | `ardından` 27/0, `yeniden` 33/3, `biçimde` 16/0, `böylece` 19/2, `kritik` 15/2, `ise` 29/10, `amacıyla` 13/2, `benzersiz` 10/0, `tamamlandıktan` 7/0, `gerçekleştirilir` 6/0, `sırasında` 12/2, `öncelikle` 13/5 | `aşağıdaki` 0/30, `olan` 5/43, `çok` 5/38, `bulunmaktadır` 0/13, `bunu` 0/13, `daha fazla` 0/17, `hakkında` 1/17, `iyi` 0/15, `gerekmektedir` 1/17, `herhangi bir` 5/33 |
| hukuk | `altına alınan` 38/10, `varılmıştır` 21/4, `gerektirir` 11/0, `güvence altına` 43/14, `tek başına` 11/1, `hâlinde` 29/10, `fiilen` 12/2, `açıklanan nedenlerle` 10/1, `yalnızca` 25/6, `biçimde` 23/3, `anlaşılmaktadır` 17/2, `amaçla` 8/1 | `ile ilgili` 1/23, `halinde` 5/26, `tarafından yapılan` 1/20, `belirterek` 4/28, `anılan` 8/22, `sadece` 2/10, `dışında` 10/27, `bir şekilde` 4/13, `adına` 2/11, `yer alan` 9/21 |

Üç karar bundan çıkar. Liste **yasak listesi değildir**: `yalnızca` kapsam bildirir ve kaynaktaysa korunur. Birikim okunur: aynı paragrafta `belirgin biçimde ortaya koymaktadır` gibi üç dört ifade üst üste biniyorsa bulgu kendi fiiliyle söylenir. İnsan sütunundaki sözcük de hedef değildir, metne serpiştirilmez.

Blog sütunu ihtiyatla okunmalıdır: insan blog metinlerinin tamamı dört yazardandır.

## Aynı işlevde iki sözcük

Modeller Türkçede özleşmiş seçeneğe ağır basar. İlk sözcüğün payı (%):

| Çift | insan → yapay | BOUN | IMST |
|---|---|---|---|
| `biçimde` / `şekilde` | 7 → 57 | 25 | 32 |
| `yalnızca` / `sadece` | 32 → 70 | 47 | 54 |
| `karşın` / `rağmen` | 18 → 54 | 33 | 38 |
| `kez` / `kere`, `defa` | 57 → 90 | 71 | 67 |
| `yeniden` / `tekrar` | 47 → 84 | 52 | 80 |
| `yanıt` / `cevap` | 35 → 68 | 49 | 50 |
| `koşul` / `şart` | 41 → 70 | 53 | 31 |

Yayımlanmış, düzeltilmiş insan Türkçesi (BOUN, IMST) web metni ile yapay metnin arasındadır. Yani farkın bir bölümü editör emeğidir, kalanı modelin tercihidir. `Biçimde`, `yalnızca`, `kez`, `karşın`, `yanıt`, `koşul` iki insan tabanından da yüksektir. `Yeniden` IMST'ye yakındır, `koşul` IMST'de web metninden de düşüktür. Eğilim modele göre değişir: `yalnızca` payı GPT'de %96, Claude'da %94, Gemini'de %50, Mistral'de %32.

**Karar.** Kaynak `sadece`, `tekrar`, `şekilde`, `cevap` diyorsa kalır. Bu seçim yazım yanlışı, kalkı ya da özensizlik değildir. Yazma kipinde iki biçim de serbesttir; metin boyunca tek biçimde ısrar etmek için neden yoktur.

## Yaygın inançlar ve ölçüm

Türkçe için yazılmış başka düzenleme kılavuzlarında ve İngilizce kaynaklarda sık geçen öneriler:

| İnanç | Ölçüm | Karar |
|---|---|---|
| Uzun çizgi (`—`) yapay zekâ izidir | Dört türde fark yok (AUC 0,47–0,51). Hukuktaki artış `Madde 1 –` biçiminden gelir | İşaret sayılmaz |
| Noktalı virgül hep yapaydır, hiç kullanma | Akademik 5,0 → 8,0, blog 1,1 → 8,0, teknik 2,5 → 11,9; haberde 1,8 → 0,7, hukukta 5,2 → 5,9 | Türe göre okunur, yasaklanmaz |
| Düzeltme işaretini (`â`, `î`) sil | AUC 0,49–0,65; hiçbir türde ölçüt değil | Yazım sorunudur, ses sorunu değil |
| Çok virgül yapaydır | Web metnine göre yüksek (AUC 0,48–0,82), ama BOUN ve IMST'nin 60–95'ine karşı yapay metin 47–72 | İşaret sayılmaz |
| `-mAktAdIr` yapay zekâ ekidir | Akademik ve hukukta artar, haber, blog ve teknikte azalır | Türe göre okunur |
| Edilgen yapaydır | Akademikte artar (%40 → %50), blog ve teknikte azalır | Aktörün bilgi değerine bakılır |
| Kısa cümle insandır | Beş sözcük ve altı cümle blogda ve hukukta yapay metinde daha sık (AUC 0,61 ve 0,72) | Kısa cümle dizisi çare değildir |
| Sözcük tekrarı kötü Türkçedir | İnsan metni her türde daha çok yineler | Terim ve ana sözcük yinelenir |

## Metinoskop'un kendi denetimi

Ölçüm Metinoskop'a da çevrildi.

**Gold çıktılar** (`ses-profili.py --gold`, 130 dönüşüm vakası). Sürüm 0.4.1'in gold'ları kaynaklarına göre noktalı virgülü 1.000 sözcükte 8,7'den 26,9'a çıkarıyordu. İnsan metninde bu sayı 1,1–5,2, yapay metinde en çok 11,9'dur. 59 gold kaynakta olmayan noktalı virgül ekliyordu. Nedeni üç yerdeydi: `SKILL.md`'nin iki örneği ve referans dosyalarının 27 "Sonra" örneği cümleleri noktalı virgülle birleştiriyordu, `cümle: <= N` beklentisi de noktalı virgülü bedelsiz bırakıyordu. v2'de gold'lar ve örnekler düzeltildi, sonuç [v2 sonrası](#v2-sonrası) bölümündedir.

**Lint aileleri** (1.000 sözcükte insan → yapay). Sert ailelerin toplamı insanı yapaydan ayırmaz: akademik 1,39 → 0,54, haber 0,21 → 0,71, blog 0,82 → 2,12. Bu aileler kötü yazıyı bulur, yazarı değil. Yapay zekâ yönünde ayıranlar `sonuc` (akademik 0,21 → 4,40), `soyut_yuklem` (akademik 2,47 → 5,56), `denge` (0,15 → 0,89), `karsitlik`, `anons`, `etiket`, `reklam` aileleridir. `Yakın tekrar` ve `döngüsel tekrar` ters yöndedir: birincisi insan metninde 1,4–8 kat, ikincisi en az on kat sıktır. Bu iki ölçü akıcılık için inceleme noktasıdır, yapay zekâ izi değildir. `tarafindan` beş türde de, `varlik`, `sahip` ve `giris` çoğu türde insan metninde daha sıktır.

### v2 sonrası

| Ölçü | kaynak | v0.4.1 gold | v2 gold |
|---|---|---|---|
| noktalı virgül (1.000 sözcükte) | 8,7 | 26,9 | 8,3 |
| kaynakta olmayan noktalı virgül ekleyen gold | — | 59 | 0 |
| cümle uzunluğu ortalaması (sözcük) | 8,9 | 10,3 | 9,2 |
| cümle uzunluğu sapması (sözcük) | 5,5 | 4,8 | 4,4 |
| içerik kökü yinelemesi (%) | 22,4 | 19,7 | 19,8 |

Noktalı virgül kaynağın düzeyine indi. **Bedeli var:** noktayla ayrılan önermeler cümle boyunu biraz daha eşitledi (4,8 → 4,4), bu da yapay zekâ yönüdür. Yineleme oranındaki düşüş ise beklenir, çünkü vaka kaynakları gereksiz yineleme taşısın diye yazılmıştır. `SKILL.md` değişikliğinin gerçek model çıktısına etkisi kör A/B ile ölçülmedi.

## Nasıl kullanılır

**Düzenlemeden sonra.** `--kaynak` ile iki sürümü karşılaştırın. Araç, düzenlemenin yapay zekâ yönüne taşıdığı özelliği söyler. En sık görülen kayma yinelemeyi eş anlamlıyla silmek ve iki cümleyi noktalı virgülle bağlamaktır.

**Aralık dışı özellikte.** İşaretli bölümü yeniden okuyun ve aracın verdiği karşılığı uygulayın. Oranı tutturmak için sözcük yinelemeyin, cümle bölmeyin, ad eklemeyin. Değer düzelmese de kaynak öyle istiyorsa metin öyle kalır.

**Kullanılmayacağı yer.** Öğrenci ödevi, başvuru ya da makalenin yazarını saptamak. Aralık tanımı gereği her özellikte insan metinlerinin yaklaşık %5'i dışarıda kalır. Ayrılmış bölmede insan metni başına ortalama 0,2–0,8 işaret çıktı.

## Sınırlılıklar

- İnsan blog tabanı dört yazardan, teknik taban 60 belgeden oluşur ve teknik belgelerin bir bölümü çeviridir.
- İnsan ve yapay metinler aynı konuları işlemez. Somutluk ölçüleri ve ifade listesi bundan etkilenir, konu sözcükleri bu yüzden elle ayıklandı.
- Yapay metinler kısa ve tek istemlidir. Kullanıcının örnek vererek yazdırdığı ya da elle düzelttiği metin ölçülmedi. Kocagül (2026) elle düzeltilmiş metinlerin 61 özelliğin 41'inde yapay tarafta kaldığını bildirir.
- Tek sözcük ve biçim örüntüsü sayılır; anlatının özgünlüğü, bilgi değeri ve doğruluk ölçülmez.
- Modeller değişir. Tablo Aralık 2026 modellerini anlatır, GPT-4 yorumlarında noktalı virgül ve `-(s)IylA` farkı yoktu.
- Bu ölçümün okur algısına etkisi sınanmadı: "insan aralığında" olan metnin okura insan gibi geldiği gösterilmedi.

## Kaynaklar

- `senrecep/yontu-derlem`, model metinleri CC BY 4.0, insan metinleri kendi lisanslarında. https://github.com/senrecep/yontu-derlem
- Ignat O., Xu X., Mihalcea R. (2025). MAiDE-up: Multilingual Deception Detection of AI-generated Hotel Reviews. *Findings of NAACL 2025*, 1636–1653. https://aclanthology.org/2025.findings-naacl.88/ Veri: https://github.com/MichiganNLP/multilingual_reviews_deception
- Kocagül H. (2026). Detecting the Human in the Machine. *Çankaya University Journal of Humanities and Social Sciences* 20(2), 579–594. https://doi.org/10.47777/cankujhss.1957142
- Kobak D. ve ark. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances* 11(27). https://arxiv.org/abs/2406.07016
- UD Turkish BOUN ve IMST: [Depo ölçümü](turkce-dil-literaturu.md#depo-ölçümü-özgün-ve-çevrilmiş-ağaç-bankaları)
