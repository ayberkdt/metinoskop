# İnsan Türkçesi ile yapay zekâ Türkçesi: deponun ölçümü

Türkçe bir metin ne zaman insan gibi, ne zaman yapay zekâ gibi okunur? Bu dosya soruyu sezgiyle değil, karşılaştırılabilir metinlerle yanıtlar: altı türde insan metinleri ve yedi model ailesinin metinleri yan yana ölçüldü, bulgular ayrılmış bölmede ve ikinci bir derlemde sınandı. Yayımlanmış araştırmalar ve kararlar [İnsan ve yapay metin](insan-ve-yapay-metin.md), kişisel yazı ve öyküde ton [Ton ve anlatı](ton-ve-anlati.md), yüklem ekleri [Ek seçimi ölçümü](zamansal-ankraj-ve-rapor-kipi.md#ek-seçimi-ölçümü) dosyasındadır.

Araç: `python scripts/ses-profili.py metin.md --tur haber`. Veri: [`insan-yz-olcumu.csv`](insan-yz-olcumu.csv), [`insan-yz-sozcukleri.csv`](insan-yz-sozcukleri.csv), [`sayim-olcumu.csv`](sayim-olcumu.csv), [`blog-kaynaklar.csv`](blog-kaynaklar.csv).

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

**İnsan gibi okunan Türkçe** ana sözcüğünü yineler, cümle ve paragraf boyunu geniş bir aralıkta oynatır, sayı ve özel ad verir, `de/da`, `olan`, `için`, `ile`, `çok`, `daha` gibi küçük sözcükleri bırakır. **Yapay zekâ gibi okunan Türkçe** yinelenen sözcüğü değiştirir, cümleleri orta boyda, paragrafları eşit boyda toplar, ögeleri üçe tamamlar, ilişkiyi noktalı virgül ve `-(s)IylA` ile kurar, `yalnızca`, `biçimde`, `yeniden` gibi özleşmiş seçenekte ısrar eder ve türün kalıp fiilini (`göstermektedir`, `belirtti`, `vurguladı`) insandan kat kat sık kullanır.

Sekiz sonuç kuralları değiştirir:

1. **Yineleme insan özelliğidir.** Sözcük listesine dayanmayan ölçüler içinde en yaygını budur: altı türün altısında, yedi modelin yedisinde ve bağımsız derlemde aynı yönde çıktı. Yinelenen sözcüğü eş anlamlısıyla değiştiren düzenleme metni yapay zekâ yönüne taşır.
2. **Paragraf eşitliği en keskin izdir.** Haber, blog, hukuk ve kişisel yazıda yapay paragraflar birbirine yakın boydadır. Paragrafı eşitleyen düzenleme metni yapay zekâ yönüne taşır.
3. **Noktalı virgülün anlamı türe bağlıdır.** Akademik, teknik, blog ve kişisel metinde yapay zekâ izidir, haberde ve hukukta değildir.
4. **Uzun çizgi, düzeltme işareti ve virgül Türkçede iz değildir.** İngilizceden taşınan bu inançları ölçüm desteklemez.
5. **`Sadece` → `yalnızca`, `şekilde` → `biçimde` düzeltme değildir.** Yazarın sözcüğünü modelin tercihine çevirir.
6. **Düz bağ sözcüğü insandır.** `İle`, `olarak`, `olan`, `ancak`, `yani`, `bu` yapay haberde, blogda, teknik belgede ve kişisel yazıda azalır, kişisel yazıda üçte bire iner. Bunları topluca temizleyen düzenleme metni yapay zekâ yönüne taşır.
7. **Samimiyet serpmek metni insanlaştırmaz.** Çekince, ünlem ve soru iki tarafta birbirine yakındır. Konuşma sözcüğü insanda biraz daha çoktur, ama yazarınki değilse sesi de onun değildir.
8. **Sözcük seçimi güçlü bir izdir.** Yapay metin herkesin kullandığı sözcüğü (`konu`, `sebep`, `bazı`, `ilgili`) ve hazır eylemi (`söz konusu olmak`, `üzerinde durmak`) bırakır, 37 sözcüklük dar bir kümeyi ise insandan iki ila beş kat sık kullanır. Azalma altı türün altısında, artış kişisel yazı dışındaki beş türde görülür ([Sözcük seçimi](sozcuk-secimi.md)).

Hiçbir özellik yazarı kanıtlamaz. Her biri insan metninde de bulunur; fark sıklıktadır.

## Veri ve yöntem

**Ana derlem.** [`senrecep/yontu-derlem`](https://github.com/senrecep/yontu-derlem) (sürüm `4968874`, Aralık 2026). İnsan metinleri 30 Kasım 2022'den eskidir. Yapay metinleri her türde 50 istemle yedi model üretti: Claude Opus 5.5, GPT-6.2 Sol, Gemini 3.8 Flash, DeepSeek V4 Pro, Qwen4 Max, Mistral Large 4, Grok 4.7. Metinler lisansları gereği depoya kopyalanmadı; tablo `--olc` ile yeniden üretilir.

| | akademik | haber | blog | teknik | hukuk | kişisel |
|---|---|---|---|---|---|---|
| insan metni | 105 | 183 | 269 | 60 | 105 | 185 |
| yapay metin | 350 | 350 | 350 | 350 | 350 | 350 |
| kesim uzunluğu (sözcük) | 174 | 139 | 270 | 110 | 260 | 174 |

**Blog ve kişisel yazı.** yontu-derlem'in blog insan metinleri dört yazardandır. v2.1'de GitHub'daki kişisel bloglardan 30 Kasım 2022 öncesi 422 yazı eklendi, her yazardan blogda en çok 8, kişisel yazıda en çok 12 metin alındı. Blog insan tabanı böylece 42 yazara çıktı, kişisel yazı tabanı 31 yazardır. Adres, sürüm ve özetler [`blog-kaynaklar.csv`](blog-kaynaklar.csv) dosyasında, seçim kuralı `scripts/blog-derlemi.py` içindedir. Kişisel yazının yapay tarafı yontu-derlem'in `karsi-blog-kisisel` klasörüdür.

**Uzunluk eşleme.** Oranlar metin boyuna duyarlıdır. Her metin, o türdeki yapay metinlerin ortanca uzunluğunda cümle sınırından kesildi. Paragraf ve kapanış ölçüleri metnin bütününden alındı.

**Ölçü.** AUC, rastgele seçilen bir yapay metnin değerinin rastgele bir insan metnininkinden büyük olma olasılığıdır: 0,5 fark yok, 1 hep büyük, 0 hep küçük. Metinlerin yaklaşık %30'u istem ya da belge kimliğinin özetine göre ayrıldı, blog ve kişisel yazıda insan metinleri yazara göre bölündü. Bir özellik ancak iki bölmede aynı yönde, 0,5'ten en az 0,1 uzakta ve yedi model ailesinin en az beşinde görülüyorsa ölçüt sayılır.

**Sonradan eklenen ölçüler.** İşaret eden `o`, `ilk`–`tek`–`en` vurgusu, `ama`, düz bağ sözcüğü, `beni`–`bana`, cümle içinde iki nokta, `ve` ve `bir` v2.1'de, metinler okunduktan ve bütün sözcüklerin oranı iki bölmede tarandıktan sonra eklendi. Ayrılmış bölme bu sekizi için bağımsız sınama değildir. `Ve` MAiDE-up'ta doğrulandı, düz bağ sözcüğü ters yönde çıktı, ötekiler orada görülmedi.

Üç sözcük kümesi (sıradan sözcük, kalıplaşmış eylem, modele özgü sözcük) v3'te eklendi. Kümeler akademik, haber ve blog metinlerinin geliştirme bölmesinden ve 40 milyon sözcüklük insan derleminden seçildi. Hukuk, teknik ve kişisel yazı seçimde kullanılmadı, o üç tür asıl sınamadır. MAiDE-up'ta yalnız modele özgü sözcük doğrulandı.

**Bağımsız sınama.** MAiDE-up'ın Türkçe bölümü (Ignat ve ark. 2025): 1.000 gerçek otel yorumu, 1.000 GPT-4 yorumu. En az 40 sözcüklü 199 gerçek ve 270 yapay yorum kullanıldı.

**İkinci insan tabanı.** UD BOUN ve IMST ağaç bankaları (gazete, deneme, dergi, kurgu). Web'den gelen insan metninin özensizliği ile yapay metnin izini ayırmaya yarar.

## Bulgular

Hücreler insan → yapay ortalamayı, ayraç içi ayrılmış bölme AUC'sini verir. Çizgi, ölçülebilen metnin az olduğunu gösterir (yapay özet ve yönerge tek paragraftır). Kalın hücre o türde ölçüttür: fark iki bölmede de beklenen yönde ve yeterince büyüktür.

| Özellik | akademik | haber | blog | teknik | hukuk | kişisel |
|---|---|---|---|---|---|---|
| içerik kökü yinelemesi (%) | **26,8 → 20,1 (0,21)** | **22,8 → 11,9 (0,11)** | **21,9 → 13,6 (0,17)** | **28,3 → 17,7 (0,18)** | **30,6 → 24,1 (0,25)** | **16,0 → 7,2 (0,06)** |
| cümle uzunluğu sapması (sözcük) | **9,4 → 5,8 (0,19)** | **7,0 → 4,8 (0,33)** | **7,4 → 5,3 (0,30)** | **6,2 → 4,9 (0,24)** | **16,0 → 8,0 (0,12)** | **6,7 → 4,2 (0,22)** |
| yüklem türü çeşitliliği (bit) | **1,33 → 1,18 (0,32)** | 1,04 → 0,76 (0,30) | 1,59 → 1,62 (0,52) | **1,25 → 0,59 (0,12)** | 0,90 → 1,27 (0,84) | 1,57 → 1,56 (0,61) |
| işlev sözcüğü payı (%) | **15,6 → 12,8 (0,30)** | **12,0 → 9,8 (0,29)** | 19,1 → 20,3 (0,61) | **18,7 → 13,5 (0,23)** | 13,0 → 12,2 (0,58) | 20,2 → 20,4 (0,44) |
| `de/da` bağlacı (1.000 sözcükte) | **8,4 → 2,6 (0,33)** | 9,8 → 7,0 (0,44) | 13,7 → 15,6 (0,58) | 8,9 → 3,0 (0,42) | 5,7 → 4,7 (0,59) | 16,1 → 14,0 (0,46) |
| rakam (1.000 sözcükte) | **26,6 → 11,8 (0,23)** | **43,7 → 24,8 (0,29)** | **18,0 → 5,6 (0,27)** | 14,6 → 10,5 (0,43) | 45,2 → 43,4 (0,45) | **21,1 → 1,0 (0,09)** |
| özel ad (1.000 sözcükte) | **65,8 → 25,9 (0,19)** | **178,9 → 102,5 (0,22)** | **65,6 → 28,6 (0,32)** | 46,3 → 28,0 (0,47) | **85,9 → 51,6 (0,18)** | **58,1 → 8,7 (0,10)** |
| üçlü sıralama (X, Y ve Z) (1.000 sözcükte) | **12,5 → 25,3 (0,81)** | **6,0 → 11,8 (0,70)** | 4,1 → 4,2 (0,48) | **5,0 → 13,0 (0,68)** | **10,7 → 14,9 (0,60)** | 2,9 → 3,8 (0,56) |
| noktalı virgül (1.000 sözcükte) | **5,0 → 8,0 (0,71)** | 1,8 → 0,7 (0,46) | **3,6 → 8,0 (0,82)** | **2,5 → 11,9 (0,79)** | 5,2 → 5,9 (0,45) | **2,3 → 6,9 (0,72)** |
| `-(s)IylA` zarfı ve edatı (1.000 sözcükte) | **6,4 → 12,7 (0,67)** | 8,1 → 9,8 (0,64) | 3,5 → 4,3 (0,66) | **3,6 → 13,5 (0,77)** | 9,3 → 8,6 (0,54) | 3,3 → 2,9 (0,58) |
| söylem belirleyicisiyle açılan cümle (%) | **8,4 → 21,3 (0,82)** | 4,2 → 1,9 (0,44) | **6,1 → 8,8 (0,61)** | 5,3 → 5,1 (0,52) | 5,1 → 5,4 (0,61) | 4,5 → 4,3 (0,48) |
| `X değil, Y` karşıtlığı (1.000 sözcükte) | 0,1 → 1,0 (0,58) | 0,2 → 0,6 (0,50) | **0,3 → 2,7 (0,76)** | 0,1 → 0,1 (0,50) | 0,1 → 0,5 (0,60) | **0,6 → 2,5 (0,62)** |
| en uzun cümle (sözcük) | **39,2 → 30,1 (0,27)** | **29,6 → 23,1 (0,30)** | **30,9 → 25,2 (0,35)** | 26,6 → 26,6 (0,40) | **63,5 → 32,5 (0,11)** | **27,3 → 19,4 (0,23)** |
| ad yüklemli ya da yüklemsiz cümle (%) | **6,4 → 0,5 (0,30)** | 10,1 → 5,4 (0,45) | **36,6 → 26,5 (0,40)** | **16,1 → 8,8 (0,34)** | 14,4 → 20,0 (0,46) | **38,7 → 25,4 (0,35)** |
| `-DIğIndA`, `-IncA`, `-ken` ulacı (1.000 sözcükte) | 3,6 → 3,6 (0,60) | 4,5 → 6,0 (0,55) | **7,3 → 15,3 (0,81)** | **6,1 → 9,9 (0,60)** | 5,9 → 5,8 (0,52) | **8,2 → 21,1 (0,83)** |
| `Ama`, `Ve`, `Sonra`, `Şimdi` ile açılan cümle (%) | 0,5 → 0,0 (0,48) | 0,7 → 0,3 (0,50) | **4,6 → 9,3 (0,65)** | 2,4 → 0,0 (0,38) | 0,0 → 0,3 (0,53) | **5,7 → 14,0 (0,73)** |
| sahne ve duyu sözcüğü (1.000 sözcükte) | 2,4 → 1,1 (0,42) | **3,3 → 13,8 (0,79)** | 3,8 → 3,8 (0,60) | 0,5 → 1,0 (0,46) | 0,3 → 0,9 (0,48) | **4,8 → 32,8 (0,93)** |
| bedene yazılmış duygu (`kalbim`, `içim`, `nefes`) (1.000 sözcükte) | 0,1 → 0,0 (0,50) | 0,1 → 0,4 (0,51) | 0,7 → 0,6 (0,48) | 0,0 → 0,0 (0,50) | 0,0 → 0,0 (0,50) | **1,2 → 10,9 (0,81)** |
| adı konmuş duygu (`mutlu`, `korktum`, `hissettim`) (1.000 sözcükte) | 4,6 → 4,2 (0,49) | 1,8 → 3,2 (0,58) | 3,5 → 3,2 (0,56) | 0,8 → 0,1 (0,47) | 0,3 → 0,7 (0,55) | **6,3 → 14,6 (0,87)** |
| işaret eden `o` (`o eski kasa`, `o an`) (1.000 sözcükte) | 0,1 → 0,0 (0,50) | 0,0 → 0,1 (0,50) | **1,6 → 4,0 (0,62)** | 0,1 → 0,2 (0,47) | 0,2 → 0,2 (0,52) | **2,6 → 13,4 (0,91)** |
| tekleme ve üstünlük (`ilk`, `tek`, `tam`, `en`, `sadece`) (1.000 sözcükte) | 4,3 → 4,4 (0,50) | 6,3 → 8,0 (0,63) | **8,6 → 18,4 (0,77)** | 6,4 → 8,1 (0,50) | 2,7 → 3,4 (0,67) | **9,6 → 21,5 (0,82)** |
| `ama` bağlacı (1.000 sözcükte) | 0,0 → 0,0 (0,50) | 0,3 → 0,2 (0,49) | **2,4 → 4,3 (0,67)** | 0,0 → 0,0 (0,50) | 0,0 → 0,0 (0,50) | **4,0 → 9,2 (0,77)** |
| düz bağ sözcüğü (`ile`, `olarak`, `olan`, `ancak`, `yani`, `bu`) (1.000 sözcükte) | 41,7 → 34,8 (0,24) | **23,5 → 13,9 (0,27)** | **37,7 → 28,4 (0,29)** | **43,3 → 22,1 (0,24)** | 29,0 → 24,3 (0,46) | **32,3 → 11,0 (0,11)** |
| anlatıcı nesne (`beni`, `bana`) (1.000 sözcükte) | 0,1 → 0,0 (0,50) | 0,1 → 0,1 (0,50) | 0,7 → 1,7 (0,59) | 0,0 → 0,0 (0,50) | 0,0 → 0,0 (0,50) | **2,3 → 6,6 (0,76)** |
| cümle içinde iki nokta (1.000 sözcükte) | 0,6 → 0,1 (0,46) | 0,4 → 0,1 (0,47) | **3,5 → 8,0 (0,76)** | 3,4 → 0,5 (0,50) | 2,8 → 0,6 (0,29) | 2,1 → 3,9 (0,56) |
| `ve` bağlacı (1.000 sözcükte) | **43,0 → 48,2 (0,66)** | 24,3 → 25,1 (0,48) | 19,7 → 15,3 (0,49) | **23,1 → 36,8 (0,78)** | 39,7 → 38,1 (0,46) | 17,5 → 10,5 (0,29) |
| `bir` sözcüğü (1.000 sözcükte) | 17,5 → 14,5 (0,50) | 14,4 → 9,7 (0,41) | **27,7 → 38,2 (0,69)** | 28,2 → 19,5 (0,31) | 11,8 → 15,1 (0,78) | 30,2 → 39,7 (0,59) |
| okura seslenme (`sen`, `siz`) (1.000 sözcükte) | 0,0 → 0,0 (0,51) | 0,4 → 0,1 (0,50) | **7,7 → 15,9 (0,78)** | 9,5 → 0,6 (0,37) | 0,2 → 0,3 (0,50) | 5,8 → 1,9 (0,47) |
| aydınlanma sözü (`fark ettim`, `anladım`, `meğer`) (1.000 sözcükte) | 0,0 → 0,0 (0,50) | 0,0 → 0,3 (0,52) | 0,5 → 1,6 (0,64) | 0,0 → 0,0 (0,50) | 0,0 → 0,0 (0,50) | **1,4 → 6,2 (0,78)** |
| yazıyla küçük sayı (1.000 sözcükte) | 4,3 → 3,6 (0,52) | **6,4 → 13,9 (0,65)** | **2,5 → 5,7 (0,67)** | 1,2 → 3,3 (0,56) | 5,6 → 6,9 (0,57) | **2,5 → 8,6 (0,69)** |
| ayraç (1.000 sözcükte) | **10,6 → 1,9 (0,24)** | 2,9 → 0,6 (0,38) | **8,0 → 3,1 (0,31)** | **14,2 → 7,9 (0,28)** | 5,9 → 20,4 (0,40) | **4,8 → 0,0 (0,30)** |
| paragraf boyu oynaklığı (%) | — | **37,4 → 22,1 (0,22)** | **62,6 → 27,3 (0,08)** | — | **50,1 → 31,7 (0,19)** | **63,1 → 21,4 (0,02)** |
| tek cümlelik paragraf (%) | — | **25,8 → 6,3 (0,32)** | **27,4 → 3,4 (0,13)** | — | **48,4 → 22,3 (0,21)** | **21,5 → 0,4 (0,12)** |
| zaman ya da sıra sözüyle açılan paragraf (%) | — | 0,5 → 1,2 (0,51) | 2,3 → 10,4 (0,57) | — | 0,3 → 0,0 (0,47) | **4,2 → 27,4 (0,71)** |
| kapanışta ders ya da genelleme (% metin) | 60,0 → 72,3 (0,52) | 28,4 → 24,0 (0,43) | 34,6 → 32,3 (0,52) | 25,0 → 32,9 (0,55) | 28,6 → 28,9 (0,46) | **28,1 → 66,9 (0,67)** |
| sıradan sözcük (`konu`, `şekil`, `ilgili`, `bazı`, `sebep`) (1.000 sözcükte) | **35,8 → 10,2 (0,13)** | **19,8 → 6,8 (0,25)** | **46,1 → 18,6 (0,07)** | **42,2 → 18,4 (0,22)** | 33,6 → 28,0 (0,34) | **47,3 → 24,3 (0,17)** |
| kalıplaşmış eylem (`söz etmek`, `kabul etmek`, `üzerinde durmak`) (1.000 sözcükte) | **8,9 → 2,8 (0,21)** | 5,1 → 2,1 (0,33) | **4,0 → 1,5 (0,29)** | **7,7 → 2,1 (0,27)** | 11,1 → 7,4 (0,39) | 2,9 → 1,1 (0,39) |
| modele özgü sözcük (`artırmak`, `kritik`, `bütüncül`, `mekanizma`) (1.000 sözcükte) | **9,1 → 30,6 (0,91)** | **1,9 → 8,8 (0,74)** | **3,9 → 12,7 (0,92)** | **8,0 → 24,0 (0,93)** | **4,1 → 8,8 (0,79)** | 3,1 → 3,2 (0,61) |
| modelin aşırı kullandığı ifadeler (1.000 sözcükte) | **7,1 → 47,6 (0,99)** | **3,3 → 23,8 (0,88)** | **9,0 → 35,7 (0,96)** | **2,3 → 21,5 (0,91)** | **2,0 → 11,0 (0,91)** | **10,0 → 53,9 (0,99)** |

**Yineleme.** Bir içerik sözcüğünün kökü önceki 50 sözcükte geçtiyse yineleme sayılır. İnsan metninde içerik sözcüklerinin %16–31'i yinelemedir, yapay metinde %7–24'ü. Bulgu ölçme biçimine dayanıklıdır: v2 kümesinde ilk beş harf yerine sözlük maddesi ya da tam biçim kullanıldığında, büyük harfli sözcükler atıldığında ve pencere 15 ya da 100 sözcük yapıldığında yön beş türde de aynı kaldı (AUC 0,08–0,31). MAiDE-up'ta 0,30 çıktı. Nedeni ölçülmedi: model eş anlamlı döndürüyor olabilir, aynı boyda daha çok konuya da giriyor olabilir.

**Paragraf.** Paragraf boyunun oynaklığı (standart sapma / ortalama) haberde %37'den %22'ye, blogda %63'ten %27'ye, hukukta %50'den %32'ye, kişisel yazıda %63'ten %21'e iner. Tek cümlelik paragraf aynı dört türde azalır. Yapay metin her paragrafa aynı yeri ayırır.

**Cümle boyu.** Yapay metin cümleleri birbirine yakın uzunlukta tutar. Fark altı türde de aynı yöndedir, hukukta (standart sapma 16,0 → 8,0) ve akademik metinde (9,4 → 5,8) en büyüktür. MAiDE-up'ta 8,1 → 2,9. v2'de blogda kayboluyordu, dört yazarlık taban yerine 42 yazar kullanılınca orada da görüldü (7,4 → 5,3).

**Üçlü sıralama.** `X, Y ve Z` akademik metinde ve teknik belgede insanın iki katından fazladır, haberde de iki kata yakındır, MAiDE-up'ta dört kattır (3,8 → 16,3). Blogda ve kişisel yazıda ayırmaz.

**Somutluk.** İnsan metni daha çok özel ad, akademik, haber, blog ve kişisel türde de daha çok rakam verir. Bu ölçü istemden etkilenir: model gerçek kişi ve kurumu bilmediği için genel konuşur ya da uydurur. Yapay haberlerin %21'inde `Selim`, %17'sinde `Selin` ve `Kaya` geçer; insan haberlerinde bu oran %0–1'dir. Düzenlemedeki karşılığı "kaynakta olan ayrıntıyı koru"dur, "ayrıntı ekle" değildir.

**Yüklem.** Akademik yapay metin `-mAktAdIr`'ı (%20 → %30) ve `-mIştIr`'ı (%43 → %56) artırır. Haber, blog ve teknik metinde ise yapay zekâ `-mAktAdIr`'ı insandan **az** kullanır. `-mAktAdIr` tek başına yapaylık işareti değildir. Türlere göre bütün ekler: [Ek seçimi ölçümü](zamansal-ankraj-ve-rapor-kipi.md#ek-seçimi-ölçümü).

**Zaman ulacı.** `-DIğIndA`, `-IncA`, `-ken` blogda 7,3'ten 15,3'e, kişisel yazıda 8,2'den 21,1'e, teknik metinde 6,1'den 9,9'a çıkar. MAiDE-up'ta da artar (7,5 → 17,8).

**`Ve`.** Yapay metin teknik belgede (23,1 → 36,8) ve akademik özette (43,0 → 48,2) `ve`yi artırır, MAiDE-up'ta iki katına çıkarır (30,8 → 66,7, AUC 0,85). Kişisel yazıda yön terstir (17,5 → 10,5). Artan şey eş ekli ikizleme (`hızlı ve güvenli`) değildir, o teknikte ve akademikte insanda daha sıktır (3,9 → 2,1 ve 7,8 → 5,7). Artan, iki adımı ya da iki uzun öbeği yan yana koymaktır (`… işlenir ve … çalıştırılır`).

**Vurgu ve merak.** `İlk`, `tek`, `tam`, `en`, `sadece` blogda (8,6 → 18,4) ve kişisel yazıda (9,6 → 21,5) iki katına çıkar. Blogda cümle içinde iki nokta (3,5 → 8,0) bilgiyi duyurup sonra verir: `Sana önerim şu: …`. İkisi de haberde ve akademik metinde ayırmaz.

**Düz bağ sözcüğü.** `İle`, `olarak`, `olan`, `ancak`, `fakat`, `yani` ve `bu` sözcüklerinin toplamı altı türde de insanda daha yüksektir, dördünde ölçüttür: haber 23,5 → 13,9, blog 37,7 → 28,4, teknik 43,3 → 22,1, kişisel 32,3 → 11,0. En büyük fark kişisel yazıdadır: `ile` metinlerin %52 → %7,1'inde, `ancak` ya da `fakat` %39 → %7,1'inde geçer. GPT-4'ün yazdığı otel yorumlarında yön terstir (19,1 → 27,4), iz modele ya da türe bağlıdır. `Bu sonuç`, `bu durum` diye yeniden öznelenen önerme ayrı bir sorundur ve bu ölçüyle savunulmaz ([Çeviri kokusu](turkce-ritim-ve-ceviri-kokusu.md)).

**Seslenme.** Blogda yapay yazı okura iki kat seslenir (7,7 → 15,9). Teknik belgede yön terstir: insan `siz` der, yapay metin demez (9,5 → 0,6).

**`Bir`.** Yalnız blogda ölçüttür (27,7 → 38,2), kişisel yazıda aynı yönde ama eşiğin altındadır (30,2 → 39,7). Teknik belgede yapay metin `bir`i insandan az kullanır (28,2 → 19,5). `Bir` fazlası her türde çeviri kokusu sayılmaz.

**Söylem belirleyicisi.** Cümle başında `ayrıca`, `bu nedenle`, `sonuç olarak` akademik metinde ayırır (cümlelerin %8'i → %21'i), blogda zayıf bir fark vardır (%6 → %9). Yapay akademik özetlerin %74'ünde, insan özetlerinin %3'ünde `sonuç olarak` geçer.

**Sözcük dağarcığı.** Sıradan sözcük (35,8 → 10,2 akademik, 42,2 → 18,4 teknik, 47,3 → 24,3 kişisel) ve kalıplaşmış eylem (8,9 → 2,8, 7,7 → 2,1, 2,9 → 1,1) yapay metinde azalır, modele özgü sözcük akademikte 9,1 → 30,6, teknikte 8,0 → 24,0, hukukta 4,1 → 8,8 artar, kişisel yazıda ayırmaz (3,1 → 3,2). Seçimde kullanılmayan hukuk, teknik ve kişisel yazıda ilk iki kümenin yönü değişmez. Hangi sözcükler olduğu ve yazarken ne yapılacağı: [Sözcük seçimi](sozcuk-secimi.md).

**Olumsuz karşıtlık.** `X değil, Y` blogda dokuz kat (1.000 sözcükte 0,3 → 2,7), kişisel yazıda dört kat (0,6 → 2,5) sıktır, akademik metinde 0,1 → 1,0.

**Ton.** Sahne, bedene yazılmış duygu, işaret eden `o`, aydınlanma ve kapanış ölçüleri kişisel yazı içindir, öteki türlerin çoğunda ayırmaz: [Ton ve anlatı](ton-ve-anlati.md). Haber bir istisnadır: yapay haber sahne sözcüğünü 3,3'ten 13,8'e çıkarır (`sabah saatlerinde`, `gece boyunca`).

**Ek doğruluğu.** Rakama ya da istisna köke gelen yanlış ek (`2024'de`, `hatı`) insan metninde 10.000 sözcükte yaklaşık 1 kez (web 1,2, UD 1,1), yapay metinde 0,06 kez geçer (`sozluk.py denetle`). Model bu konuda insandan dikkatlidir. Metne hata eklemek onu insanlaştırmaz, yalnızca bozar.

**Birlikte okuma.** Aralıklar geliştirme bölmesinden kurulup ayrılmış bölmede sayıldığında, en az iki özelliği insan aralığının dışında kalan metin oranı insanda %9–24, yapay metinde %77–100 çıktı. Kişisel yazıda en az üç özellik için oran %6'ya karşı %99'dur. Bu oran profilin işe yaradığını gösterir, tek metin için hüküm vermeye yetmez.

## Aşırı kullanılan ifadeler

Kobak ve ark. (2025) yöntemi Türkçeye uygulandı: ifadenin geçtiği belge oranı iki tarafta karşılaştırıldı, konu sözcükleri (`belediye`, `sunucu`, `madde`) elle ayıklandı, kalanlar ayrılmış bölmede doğrulandı. Tablodaki AUC, o bölmeyi görmemiş listeyle hesaplandı. Liste başka türde ve eski modelde zayıflar: otel yorumunda AUC 0,64'tür. Tam liste CSV'dedir.

| Tür | Yapay zekâda sık (yapay %/insan %) | İnsanda sık (yapay %/insan %) |
|---|---|---|
| akademik | `bulgular` 85/5, `sonuç olarak` 74/3, `göstermektedir` 52/9, `yalnızca` 22/1, `koymaktadır` 18/1, `benimsenmiş` 18/0, `biçimde` 34/4, `çözümlenmiştir` 28/3, `aracılığıyla` 33/5, `yoluyla` 22/3, `karşın` 12/0, `düzeyde` 33/9 | `içerisinde` 0/16, `ile ilgili` 0/13, `olan` 12/58, `de` 18/58, `alanında` 1/14, `bu çalışmada` 1/21, `itibaren` 0/11, `pek` 0/9, `her` 3/23, `ilk` 3/24 |
| haber | `belirterek` 21/1, `saatlerinde` 22/0, `boyunca` 22/2, `özellikle` 23/3, `vurguladı` 13/1, `duyurdu` 18/1, `modern` 9/0, `belirtti` 44/12, `yoğun` 23/3, `törenle` 12/1, `ifade etti` 16/1, `diye konuştu` 9/1 | `sonra` 7/28, `tarihinde` 0/9, `tarafından` 10/32, `olduğu` 8/22, `hakkında` 1/10, `yılında` 1/13, `şu` 1/11, `yaptı` 5/16, `ilgili` 4/16, `ayrıca` 8/21 |
| blog | `hâlâ` 17/0, `öneririm` 19/1, `tek bir` 31/4, `yalnızca` 34/6, `unutma` 17/1, `kez` 26/4, `asıl` 25/4, `yerine` 38/12, `küçük` 39/11, `saatlerce` 8/0, `çok daha` 21/3, `doğrudan` 29/6 | `tabi` 0/12, `içerisinde` 0/13, `bir çok` 0/10, `güzel bir` 0/9, `vs` 1/9, `olursak` 0/6, `tarafından` 2/14, `pek` 2/15, `beraber` 0/7, `olan` 23/52 |
| teknik | `ardından` 27/0, `yeniden` 33/3, `biçimde` 16/0, `böylece` 19/2, `kritik` 15/2, `ise` 29/10, `amacıyla` 13/2, `benzersiz` 10/0, `tamamlandıktan` 7/0, `gerçekleştirilir` 6/0, `sırasında` 12/2, `öncelikle` 13/5 | `aşağıdaki` 0/30, `olan` 5/43, `çok` 5/38, `bulunmaktadır` 0/13, `bunu` 0/13, `daha fazla` 0/17, `hakkında` 1/17, `iyi` 0/15, `gerekmektedir` 1/17, `herhangi bir` 5/33 |
| hukuk | `altına alınan` 38/10, `varılmıştır` 21/4, `gerektirir` 11/0, `güvence altına` 43/14, `tek başına` 11/1, `hâlinde` 29/10, `fiilen` 12/2, `açıklanan nedenlerle` 10/1, `yalnızca` 25/6, `biçimde` 23/3, `anlaşılmaktadır` 17/2, `amaçla` 8/1 | `ile ilgili` 1/23, `halinde` 5/26, `tarafından yapılan` 1/20, `belirterek` 4/28, `anılan` 8/22, `sadece` 2/10, `dışında` 10/27, `bir şekilde` 4/13, `adına` 2/11, `yer alan` 9/21 |
| kisisel | `hâlâ` 32/1, `hissettim` 19/0, `küçük` 40/6, `küçük bir` 26/2, `meğer` 19/1, `bazen` 36/5, `fark ettim` 23/2, `saatlerce` 12/1, `geçen hafta` 18/1, `sanki` 29/5, `dönüp` 10/0, `kez` 30/6 | `ile` 7/52, `dolayı` 0/9, `ancak` 2/21, `yani` 2/20, `olarak` 18/48, `bir kaç` 0/7, `şöyle` 0/6, `fakat` 5/20, `hiç bir` 0/6, `olan` 11/30 |

Üç karar bundan çıkar. Liste **yasak listesi değildir**: `yalnızca` kapsam bildirir ve kaynaktaysa korunur. Birikim okunur: aynı paragrafta `belirgin biçimde ortaya koymaktadır` gibi üç dört ifade üst üste biniyorsa bulgu kendi fiiliyle söylenir. İnsan sütunundaki sözcük de hedef değildir, metne serpiştirilmez.

## Aynı işlevde iki sözcük

Modeller Türkçede özleşmiş ya da resmî seçeneğe ağır basar. İnsan iki sözcüğü birden kullanır, model birini seçip onda kalır. İlk sözcüğün payı (%):

| Çift | insan → yapay | BOUN | IMST |
|---|---|---|---|
| `biçimde` / `şekilde` | 7 → 54 | 25 | 32 |
| `yalnızca` / `sadece` | 23 → 56 | 47 | 54 |
| `kez` / `kere`, `defa` | 59 → 88 | 71 | 67 |
| `karşın` / `rağmen` | 9 → 52 | 33 | — |
| `yanıt` / `cevap` | 27 → 59 | 49 | 50 |
| `koşul` / `şart` | 42 → 70 | 53 | — |
| `yeniden` / `tekrar` | 38 → 82 | 52 | 80 |
| `birlikte` / `beraber` | 72 → 97 | 71 | 76 |
| `içinde` / `içerisinde` | 56 → 96 | 88 | 99 |
| `yıl` / `sene` | 81 → 99 | 95 | 87 |
| `ad`, `adlı` / `isim`, `isimli` | 54 → 87 | 82 | 47 |
| `nedeni`, `nedenle` / `sebebi`, `sebeple` | 66 → 89 | 71 | 97 |
| `deneyim` / `tecrübe` | 67 → 93 | — | — |
| `örneğin` / `mesela` | 64 → 88 | 51 | — |
| `yarar` / `fayda` | 22 → 75 | 42 | — |
| `belirli` / `belli` | 59 → 87 | 18 | 4 |
| `tüm` / `bütün` | 79 → 79 | 41 | 44 |
| `gereksinim` / `ihtiyaç` | 43 → 16 | 13 | 19 |

Yayımlanmış, düzeltilmiş insan Türkçesi (BOUN, IMST) çoğu çiftte web metni ile yapay metnin arasındadır. Yani farkın bir bölümü editör emeğidir, kalanı modelin tercihidir. `Biçimde`, `kez`, `yanıt`, `birlikte`, `yıl`, `ad` ve `belirli` iki düzeltilmiş tabanın da üstündedir, `yalnızca` ve `yeniden` az farkla. `İçinde` için bu söylenemez: düzeltilmiş metin de `içerisinde` yazmaz. `Gereksinim` tek ters örnektir, model `ihtiyaç` der. Bu tabloda `insan` sütunu altı türün insan metnidir. v2.1'in tablosu yanlışlıkla 1910–1943 öykülerini de sayıyordu, `yalnız` orada `tek başına` demek olduğu için `yalnızca`nın insan payı %44 görünüyordu, doğrusu %23'tür.

`Yalnızca` türe bağlıdır: yapay akademik, teknik ve hukuk metninde payı %93–98, kişisel yazıda %14'tür (insan %11). Modele de bağlıdır: beş bilgi türünde GPT'de %96, Claude'da %94, Gemini'de %50, Mistral'de %32.

**Karar.** Kaynak `sadece`, `tekrar`, `şekilde`, `cevap`, `beraber`, `sebep` diyorsa kalır. Bu seçim yazım yanlışı, kalkı ya da özensizlik değildir. Yazma kipinde iki biçim de serbesttir, metin boyunca tek biçimde ısrar etmek için neden yoktur. Sözcük sözcük karşılıklar ve geniş derlemdeki oranlar: [Sözcük seçimi](sozcuk-secimi.md).

## Yaygın inançlar ve ölçüm

Türkçe için yazılmış başka düzenleme kılavuzlarında ve İngilizce kaynaklarda sık geçen öneriler:

| İnanç | Ölçüm | Karar |
|---|---|---|
| Uzun çizgi (`—`) yapay zekâ izidir | Beş türde yapay zekâ yönünde fark yok (AUC 0,42–0,50). Hukuktaki artış `Madde 1 –` biçiminden gelir | İşaret sayılmaz |
| Noktalı virgül hep yapaydır, hiç kullanma | Akademik 5,0 → 8,0, blog 3,6 → 8,0, teknik 2,5 → 11,9, kişisel 2,3 → 6,9. Haberde 1,8 → 0,7, hukukta 5,2 → 5,9 | Türe göre okunur, yasaklanmaz |
| Düzeltme işaretini (`â`, `î`) sil | Beş türde AUC 0,49–0,61. Kişisel yazıdaki artış (0,71) modelin `hâlâ`yı çok kullanmasından gelir | Yazım sorunudur, ses sorunu değil |
| Çok virgül yapaydır | Web metnine göre yüksek (AUC 0,48–0,83), ama BOUN ve IMST'nin 60–95'ine karşı yapay metin 47–72 | İşaret sayılmaz |
| `-mAktAdIr` yapay zekâ ekidir | Akademik ve hukukta artar, haber, blog ve teknikte azalır | Türe göre okunur |
| Edilgen yapaydır | Akademikte artar (%40 → %50), blog ve teknikte azalır (%12 → %4,7) | Aktörün bilgi değerine bakılır |
| Kısa cümle insandır | Yarı doğru. Altı sözcük ve altı cümle hukuk dışında insanda daha sık (blog %23 → %14, kişisel %30 → %21), ama insan en uzun cümleyi de kurar. v2'nin "blogda yapay metinde daha sık" bulgusu dört yazarlık tabandan geliyordu, 42 yazarla tersine döndü | İki uç birlikte gelir, kısa cümle dizisi çare değildir |
| Sözcük tekrarı kötü Türkçedir | İnsan metni her türde daha çok yineler | Terim ve ana sözcük yinelenir |
| `Yani`, `işte`, `hani` metni insanlaştırır | Yarı doğru. Konuşma sözcüğü insanda daha sık (kişisel 5,9 → 3,2, blog 5,1 → 3,1), ama fark ölçütün altında. Kişisel yazıda `yani` %20 → %2,0, `işte` ve `tabii` ise modelde de boldur | Eklenmez, yazarınki silinmez |
| Resmî bağlaç samimi yazıya yakışmaz | Kişisel yazıda `ancak` ya da `fakat` insan metinlerinin %39'unda, `olarak` ya da `olan` %60'ında var, yapay metinde azalıyor | Yazarın `ancak`ı `ama`ya çevrilmez |
| Çekince (`sanırım`, `belki`) insandır | Kişisel yazıda 3,9 → 3,3, blogda 2,6 → 1,7, fark ölçütün altında | Kanıt statüsüne göre karar verilir |
| Ünlem ve soru samimiyettir | Kişisel yazıda ünlem %0,8 → %0,7, soru %2,7 → %1,0 | Eklenmez |
| Yapay zekâ olumsuz konuşmaz | Olumsuz yargı sözcüğü kişisel yazıda 3,3 → 4,2, blogda 2,2 → 2,9 | Sözcük sayısı değil, bulgunun yumuşatılması aranır |
| İkizleme (`hızlı ve güvenli`) yapaydır | Eş ekli ikizleme insanda daha sık ya da eşit (akademik 7,8 → 5,7, teknik 3,9 → 2,1) | İşaret sayılmaz |

## Metinoskop'un kendi denetimi

Ölçüm Metinoskop'a da çevrildi.

**Gold çıktılar** (`ses-profili.py --gold`, 130 dönüşüm vakası). Sürüm 0.4.1'in gold'ları kaynaklarına göre noktalı virgülü 1.000 sözcükte 8,7'den 26,9'a çıkarıyordu. İnsan metninde bu sayı 1,8–5,2, yapay metinde en çok 11,9'dur. 59 gold kaynakta olmayan noktalı virgül ekliyordu. Nedeni üç yerdeydi: `SKILL.md`'nin iki örneği ve referans dosyalarının 27 "Sonra" örneği cümleleri noktalı virgülle birleştiriyordu, `cümle: <= N` beklentisi de noktalı virgülü bedelsiz bırakıyordu. v2'de gold'lar ve örnekler düzeltildi, sonuç [v2 sonrası](#v2-sonrası) bölümündedir.

**Lint aileleri** (1.000 sözcükte insan → yapay). Sert ailelerin toplamı insanı yapaydan ayırmaz: akademik 1,39 → 0,54, haber 0,21 → 0,71, blog 0,82 → 2,12. Bu aileler kötü yazıyı bulur, yazarı değil. Yapay zekâ yönünde ayıranlar `sonuc` (akademik 0,21 → 4,40), `soyut_yuklem` (akademik 2,47 → 5,56), `denge` (0,15 → 0,89), `karsitlik`, `anons`, `etiket`, `reklam` aileleridir. `Yakın tekrar` ve `döngüsel tekrar` ters yöndedir: birincisi insan metninde 1,4–8 kat, ikincisi en az on kat sıktır. Bu iki ölçü akıcılık için inceleme noktasıdır, yapay zekâ izi değildir. `tarafindan` beş türde de, `varlik`, `sahip` ve `giris` çoğu türde insan metninde daha sıktır.

### v2 sonrası

| Ölçü | kaynak | v0.4.1 gold | v2 gold |
|---|---|---|---|
| noktalı virgül (1.000 sözcükte) | 8,7 | 26,9 | 8,3 |
| kaynakta olmayan noktalı virgül ekleyen gold | — | 59 | 0 |
| cümle uzunluğu ortalaması (sözcük) | 8,9 | 10,3 | 9,2 |
| cümle uzunluğu sapması (sözcük) | 5,5 | 4,8 | 4,4 |
| içerik kökü yinelemesi (%) | 22,4 | 19,7 | 19,8 |

Noktalı virgül kaynağın düzeyine indi. **Bedeli var:** noktayla ayrılan önermeler cümle boyunu biraz daha eşitledi (4,8 → 4,4). Bu, yapay zekâ yönüdür. Yineleme oranındaki düşüş ise beklenir, çünkü vaka kaynakları gereksiz yineleme taşısın diye yazılmıştır. `SKILL.md` değişikliği model çıktısında da göründü: aynı sekiz görevde Sonnet'in eklediği noktalı virgül v0.4.1'de 17, v2 öncesinde 14, v2.1'de 0'dı. Hakem tercihi ise iyileşmedi ([Kör A/B ölçümü](../evals/README.md#v041-v2-öncesi-ve-v21)).

### v2.1 sonrası

146 dönüşüm vakasında gold'lar bağlaçla açılan cümleyi, sahneyi, bedene yazılmış duyguyu, `ama`yı, `beni`–`bana`yı ve iki noktayı kaynağın altına indirir, ad yüklemini korur (%15,6 → %15,9). Dört ölçü yapay zekâ yönüne gider: cümle boyu sapması (5,0 → 4,4), işlev sözcüğü payı (%13,8 → %11,5), `de/da` bağlacı (6,3 → 5,3) ve düz bağ sözcüğü (35,8 → 23,1). `Ve`, `-(s)IylA`, üçlü sıralama, yazıyla sayı ve adı konmuş duygu sayıca artmaz, metin kısaldığı için oranları yükselir. Yineleme de biraz düşer (%20,8 → %18,7).

Bağ sözcüğündeki düşüşün çoğu `bu`dan gelir (135 → 63): vaka kaynaklarına bilerek yazılmış `bu durum`, `bu sonuç` paketleri silinir. `İle` (7 → 7) yerinde kalır, `olarak` (31 → 19) büyük ölçüde metnin kısalmasıyla azalır. Yine de yön uyarıdır: dolgu silinirken cümleler arasındaki bağ ve yinelenen ana sözcük de silinmemelidir ([İzleri silerken giden ses](ton-ve-anlati.md#izleri-silerken-giden-ses)).

### v3 sonrası: sözcükler

156 dönüşüm vakasında gold'lar modele özgü sözcüğü azaltır (1.000 sözcükte 17,9 → 15,0). Kaynakta olmayan modele özgü sözcük beş yerde eklenmiştir. Sıradan sözcük de azalır (18,1 → 12,2) ve bu yapay zekâ yönüdür. Giden 47 geçişin çoğu dolguyla birlikte silinen `husus`, `ki`, `konu` ve `söz`dür (`belirtmek gerekir ki`, `bu hususta`, `söz konusu`). Kaynağın `sebep` ve `bütün` seçimi yerinde kalır.

## Nasıl kullanılır

**Önce bulunana bak.** Her işaretin altında metinden sayılan sözler yazar (`bulunan: …`). Liste sözcüğe bakar, anlama bakmaz: `hayata tutunma` ders değildir, `yüzümü yıkadım` duygu değildir. Yanlış alarmı oradan ayıkla.

**Düzenlemeden sonra.** `--kaynak` ile iki sürümü karşılaştır. Araç, düzenlemenin yapay zekâ yönüne taşıdığı özelliği söyler. Sayı artmadığı hâlde metin kısaldığı için yükselen oranı ayrıca belirtir, o bir kayma değildir. En sık görülen kayma yinelemeyi eş anlamlıyla silmek ve iki cümleyi noktalı virgülle bağlamaktır.

**Aralık dışı özellikte.** İşaretli bölümü yeniden oku ve aracın verdiği karşılığı uygula. Oranı tutturmak için sözcük yineleme, cümle bölme, ad ekleme. Değer düzelmese de kaynak öyle istiyorsa metin öyle kalır.

**Kullanılmayacağı yer.** Öğrenci ödevi, başvuru ya da makalenin yazarını saptamak. Aralık tanımı gereği her özellikte insan metinlerinin yaklaşık %5'i dışarıda kalır. Ayrılmış bölmede insan metni başına ortalama 0,4–0,8 işaret çıktı.

## Sınırlılıklar

- Blog ve kişisel yazı tabanı yazılımla ilgilenen kişilerin bloglarıdır. Teknik taban 60 belgedir ve bir bölümü çeviridir.
- Taban genişleyince bulgu değişebilir. v2'nin iki blog bulgusu (kısa cümle ve üçlü sıralama) yazar sayısı dörtten 42'ye çıkınca düştü.
- İnsan ve yapay metinler aynı konuları işlemez. Somutluk ölçüleri ve ifade listesi bundan etkilenir, konu sözcükleri bu yüzden elle ayıklandı.
- Yapay metinler kısa ve tek istemlidir. Kullanıcının örnek vererek yazdırdığı ya da elle düzelttiği metin ölçülmedi. Kocagül (2026) elle düzeltilmiş metinlerin 61 özelliğin 41'inde yapay tarafta kaldığını bildirir.
- Yedi model aynı ayın modelleridir ve birbirinin çıktısıyla eğitilmiş olabilir. "Yedi ailede de görülüyor" bağımsız yedi kanıt demek değildir.
- Tek sözcük ve biçim örüntüsü sayılır; anlatının özgünlüğü, bilgi değeri ve doğruluk ölçülmez.
- Modeller değişir. Tablo Aralık 2026 modellerini anlatır, GPT-4 yorumlarında noktalı virgül ve `-(s)IylA` farkı yoktu.
- Bu ölçümün okur algısına etkisi sınanmadı: "insan aralığında" olan metnin okura insan gibi geldiği gösterilmedi.

## Kaynaklar

- `senrecep/yontu-derlem`, model metinleri CC BY 4.0, insan metinleri kendi lisanslarında. https://github.com/senrecep/yontu-derlem
- Ignat O., Xu X., Mihalcea R. (2025). MAiDE-up: Multilingual Deception Detection of AI-generated Hotel Reviews. *Findings of NAACL 2025*, 1636–1653. https://aclanthology.org/2025.findings-naacl.88/ Veri: https://github.com/MichiganNLP/multilingual_reviews_deception
- Kocagül H. (2026). Detecting the Human in the Machine. *Çankaya University Journal of Humanities and Social Sciences* 20(2), 579–594. https://doi.org/10.47777/cankujhss.1957142
- Kobak D. ve ark. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances* 11(27). https://arxiv.org/abs/2406.07016
- UD Turkish BOUN ve IMST: [Depo ölçümü](turkce-dil-literaturu.md#depo-ölçümü-özgün-ve-çevrilmiş-ağaç-bankaları)
