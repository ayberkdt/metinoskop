# Sözcük birleşimleri

## İçindekiler

1. [Sözcük uyumu](#sözcük-uyumu)
2. [Eşdizim denetimi](#eşdizim-denetimi)
3. [Eşdizim ile klişeyi ayır](#eşdizim-ile-klişeyi-ayır)
4. [Fiil istemi](#fiil-istemi)
5. [Hâl seçimi ve fiil–hâl çerçevesi](#hâl-seçimi-ve-fiilhâl-çerçevesi)
6. [İlgeç seçimi ve edat izi](#ilgeç-seçimi-ve-edat-izi)
7. [Hafif fiiller](#hafif-fiiller)
8. [Yüklem kesinliği](#yüklem-kesinliği)
9. [Genel fiil aşırı kullanımı](#genel-fiil-aşırı-kullanımı)
10. [Sıfat–ad uyumu](#sıfatad-uyumu)
11. [Zarf–fiil uyumu](#zarffiil-uyumu)
12. [Sözcük zincirleri](#sözcük-zincirleri)
13. [Eş anlamlı kayması](#eş-anlamlı-kayması)
14. [Teknik terim](#teknik-terim)
15. [Sözcüksel kalkı](#sözcüksel-kalkı)
16. [İngilizce kaynaklı sözcüksel çekirdekler](#ingilizce-kaynaklı-sözcüksel-çekirdekler)
17. [Anlamı değiştiren kalkı](#anlamı-değiştiren-kalkı)
18. [Alan jargonu ve terminoloji kapısı](#alan-jargonu-ve-terminoloji-kapısı)
19. [Türe göre eşdizim](#türe-göre-eşdizim)
20. [Karşı örnekler](#karşı-örnekler)
21. [Aşırı düzeltme belirtileri](#aşırı-düzeltme-belirtileri)

## Kullanım ilkesi

Bu dosya, dil bilgisi doğru, anlamı çözülebilir, biçimi profesyonel ve yapısı Türkçe olduğu hâlde yerli okunmayan cümleler içindir. Sorun sözcüklerin tek tek doğruluğu değil, güçlü Türkçe düzyazının bu sözcükleri birleştirme biçimidir: eşdizim, fiil istemi, hâl seçimi, ilgeç seçimi, hafif fiil kuruluşu, sözcük yinelemesi ile zorlama eş anlamlılık, gönderge tutarlılığı ve teknik terim kararlılığı.

Hedef "olası Türkçe" ile "doğal Türkçe" arasındaki farkı görmektir. Bu dosya bir "tuhaf ifade değiştir" listesi değildir; yargı, sözcüğün bağlamındaki ilişkiye, kayda ve alana göre verilir. Doğallık, kesinliğin önüne asla geçmez; daha doğal fiil kaynağın kurmadığı bir ilişki kuruyorsa yanlıştır.

[Türkçe ritim ve çeviri kokusu](turkce-ritim-ve-ceviri-kokusu.md) cümle mimarisini, bu dosya sözcük birleşimlerini ele alır. [Retorik yapılar › Soyut yüklem sisi](retorik-yapilar.md#soyut-yüklem-sisi) yüklemin boşluğunu sorar; bu dosya yüklemin uyumunu sorar. Örneklerdeki "sonra" sürümleri "önce" sürümünde bulunmayan olgu eklemez.

## Sözcük uyumu

Bir sözcük tek başına doğru, birleşimde yanlış olabilir. Her şüpheli öbek için beş soru:

1. **Eşdizim uyumu:** Bu ad bu fiille, bu sıfat bu adla normalde birlikte kullanılır mı?
2. **Yüklem uyumu:** Yüklem, cümlenin kurduğu ilişkiyi mi taşıyor, yoksa genel bir yer tutucu mu?
3. **Tümleç yapısı:** Fiil aldığı tümleci doğru hâlde mi alıyor?
4. **Kayıt uyumu:** Birleşim bu türde mi kullanılır?
5. **Terim tutarlılığı:** Birleşim alanın terimi mi, yoksa terim sanılan bir çeviri mi?

Cevaplar "hayır" birikiyorsa öbek olası Türkçedir, doğal Türkçe değildir.

## Eşdizim denetimi

Anlaşılır ama deyimsel olmayan birleşimler yüksek risklidir: `karar gerçekleştirmek`, `cevap sağlamak`, `yüksek risk sergilemek`, `güçlü iyileşme yapmak`, `fayda üretmek`, `soruna cevap sağlamak`, `etki gerçekleştirmek`. Bu örnekler liste değil, ailenin tanıtımıdır.

Her birinde sor: bu ad normalde bu fiille kullanılır mı; daha alışılmış bir Türkçe eşdizim var mı; mevcut biçim İngilizce sözcük aktarımından mı geliyor; tuhaf birleşim aslında teknik terim mi? Anlam değişmiyorsa alışılmış eşleşmeyi seç.

**Kuşkuluysan derleme sor.** `python scripts/sozluk.py esdizim cevap sağlamak` iki sözcüğün insan metninde kaç kez yan yana geldiğini söyler, gelmiyorsa adın alışılmış eylemlerini sıralar. `Karar gerçekleştirmek` 40 milyon sözcükte yok, `cevap sağlamak` rastgele dizilse 71 kez beklenirken 3 kez geçiyor. Kulağa tuhaf gelen her çift hata değildir: `başarı gerçekleştirmek` 99, `iyileştirme sağlamak` 91 kez yazılmış, `sonuç meydana getirmek` tezlerde seyrek ama var. Böyle bir çift kaynaktaysa kalır.

Bu hata türü yapay metni insandan ayırmaz. Ad + eylem çiftlerinin derlemde hiç görülmeyen payı yapay akademik metinde %4,7, insan metninde %3,9–4,3'tür. Yapay duyulan metinde önce hangi sözcüğün seçildiğine bak ([Sözcük seçimi](sozcuk-secimi.md)).

Sözlük kaydı tek başına ölçüt değildir: Türkçe Sözlük'te ad + eylem eşdizimleri tutarsız kaydedilmiştir, kimi hiç yer almaz, kimi serbest birleşim gibi işlenir (Doğan 2015). Birleşimin sözlükte bulunmaması onu kalkı yapmaz; belirteç–eylem birleşimleri için derlem tabanlı ayrı bir sözlük vardır (Özkan 2011). Genel derlem sıklığı da türden bağımsız değildir; kurmaca ve haber alt derlemlerinin sıklık profilleri ayrıdır (Aksan ve Yaldır 2012).

| Olası | Doğal |
|---|---|
| karar gerçekleştirmek | karar vermek, karar almak |
| soruna cevap sağlamak | soruna cevap vermek, sorunu çözmek |
| yüksek risk sergilemek | yüksek risk taşımak |
| fayda üretmek | fayda sağlamak, yarar sağlamak |
| etki gerçekleştirmek | etkilemek, etki etmek |

**Önce**

> Yeni protokol, hata bildirimlerine daha hızlı cevap sağlamakta ve bakım ekibi üzerinde güçlü bir iyileşme yapmaktadır.

**Sonra**

> Yeni protokol hata bildirimlerine daha hızlı cevap veriyor, bakım ekibinde de belirgin bir iyileşme sağlıyor.

`Cevap verilir`, `iyileşme sağlanır`. İddianın gücü aynı kaldı. Neyin iyileştiği kaynakta yazmadığı için metne eklenmedi, kullanıcıya sorulur. Kaynak ölçüm veriyorsa ("bakım süresi %20 kısaldı") `belirgin bir iyileşme` yerine ölçüm yazılır.

## Eşdizim ile klişeyi ayır

`Katkı sağlamak` bir paragrafta klişe, başka bir paragrafta bütünüyle doğal bir eşdizimdir. Eşdizim sıklığını yapaylık kanıtı sayma. İki ayrı soru vardır ve karıştırılmaz:

- Eşdizim geçişi sorar: bu birleşim yerli ve anlamca kesin mi?
- Retorik geçişi sorar: bu birleşim boş ya da aşırı kullanılmış mı?

"Proje bütçeye 40 bin lira katkı sağladı" eşdizim olarak doğal, retorik olarak dolu bir cümledir. "Çalışma literatüre önemli katkı sağlamaktadır" eşdizim olarak doğal, retorik olarak boştur; onu bu dosya değil [Retorik yapılar › Üretilmiş önem](retorik-yapilar.md#üretilmiş-önem) ele alır.

## Fiil istemi

Türkçe fiiller belirli tümleçleri belirli hâllerle ister. Her önemli yüklemde fiilin doğal olarak neyi seçtiğine bak: belirtme, yönelme, çıkma, bulunma, araç, ilgeçli tümleç, yalın ad ya da yan cümle.

Aktarım kaynaklı sık sorunlar:

| Olası | Çoğu zaman |
|---|---|
| X hakkında odaklanmak | X'e odaklanmak |
| X üzerine etki etmek | X'i etkilemek |
| X hakkında cevap vermek | X'e cevap vermek |
| X üzerinde tartışmak | X'i tartışmak |
| X'e bağımlı olmak (İngilizce "dependent on") | bağlama göre X'e bağlı olmak |
| X ile ilgilenmek ("deal with" anlamında) | X'i ele almak, X'le uğraşmak |
| X'i sağlamak ("ensure that" anlamında) | X'in ... olmasını sağlamak |

`python scripts/sozluk.py istem odaklanmak` fiilin aldığı hâlleri oranıyla verir: `odaklanmak` yönelme, `yararlanmak` çıkma, `ilgilenmek` vasıta ister.

Körü körüne yeniden yazma; anlam ayrımlarını koru. "X ile ilişkili olmak" doğru olabilir, "X'e bağlı olmak" başka bir ilişki (bağımlılık) anlatır; ikisi eş anlamlı değildir. Sık fiillerin hâl çerçevesi listesi ve iki yüklemin paylaştığı ögenin uyumu için [Yazım ve dil bilgisi › Fiil–hâl çerçevesi listesi](yazim-ve-dil-bilgisi.md#fiilhâl-çerçevesi-listesi) bölümüne bak.

## Hâl seçimi ve fiil–hâl çerçevesi

Her önemli yüklem için sor:

- Bu fiil normalde hangi hâli yönetir?
- Tümleç doğrudan nesne mi, hedef mi, kaynak mı, yer mi, araç mı, konu mu?
- Bir İngilizce edat fazla harfiyen mi eşleniyor?
- Bir ilgeç gereksiz yere hâl ekinin yerini mi alıyor?
- Hâli değiştirmek anlamı değiştirir mi?

**Önce**

> Model, sıcaklık değişimleri hakkında hassas olup gürültü üzerine odaklanan bir filtreleme ile birleştirilmiştir.

**Sonra**

> Model sıcaklık değişimlerine duyarlıdır ve gürültüye odaklanan bir filtrelemeyle birleştirilmiştir.

"Hakkında hassas" ve "üzerine odaklanan" İngilizce "sensitive about", "focused on" edatlarının izidir; Türkçede iki fiil de yönelme hâli ister. "Hassas" burada "duyarlı" ile değiştirildi çünkü teknik anlam (sensitivity) budur; "hassas" ölçüm hassasiyeti anlatıyorsa kalır.

**Hâl değişimi anlamı değiştirir**

> Filtre gürültüden etkilenmez.
> Filtre gürültüyü etkilemez.

Çıkma hâli ile belirtme hâli iki farklı ilişki kurar; "daha doğal" diye biri diğerine çevrilmez.

## İlgeç seçimi ve edat izi

`Hakkında`, `üzerine`, `üzerinde`, `üzerinden`, `için`, `ile`, `göre`, `karşı`, `yönelik`, `ilişkin`, `dair`, `bağlamında`, `çerçevesinde` ilgeçlerinin fazlalığı ya da yanlış seçimi tek başına sıklık sorunu değildir. Anlamsal ilişkiyi adlandır: konu, hedef, neden, araç, referans, karşılaştırma, kaynak, vasıta. Sonra o ilişkiye uyan Türkçe biçimi seç.

| İlişki | Doğal biçim | Edat izi |
|---|---|---|
| konu | X'i inceler, X üzerine çalışma | X hakkında inceler |
| hedef | X'e yönelik önlem, X için | X'e karşı önlem (yalnızca karşıtlık varsa) |
| neden | X'ten dolayı, X nedeniyle, -dığı için | X'e bağlı olarak (her durumda değil) |
| araç | X'le, X kullanılarak | X üzerinden (yalnızca kanal anlamında) |
| referans | X'e göre | X'e dayanarak (yalnızca dayanak varsa) |
| ilgi | X'e ilişkin, X'le ilgili | X hakkında (yalnızca konu anlamında) |

**Önce**

> Rapor, gecikmeler hakkında ilişkin bulguları tedarikçilere yönelik olarak sunmakta ve maliyet üzerinde dair bir tahmin içermektedir.

**Sonra**

> Rapor, gecikmelere ilişkin bulguları tedarikçilere sunuyor ve maliyet tahmini içeriyor.

Çift ilgeçler ("hakkında ilişkin", "üzerinde dair") gitti; "yönelik olarak" yönelme hâline döndü; "tahmin içermektedir" doğal eşdizimdir ve kaldı. Yığın ölçüsü için [Türkçe ritim › Çerçeve yığını](turkce-ritim-ve-ceviri-kokusu.md#çerçeve-yığını) bölümüne bak.

Tablo çıkarımdır: `hakkında`, `ilişkin`, `üzerine`, `konusunda`, `ile ilgili`, `yönelik`, `dair` ilgeçlerinin anlam ve kayıt farkını karşılaştıran ya da baş adla eşdizimini ölçen hakemli çalışma bulunamadı ([literatür › İlgeçler ve kabuk adlar](turkce-dil-literaturu.md#ilgeçler-ve-kabuk-adlar)). Kesin olan dil bilgisi düzeyidir: çift ilgeç ve fiilin istediği hâlle çatışan ilgeç düzeltilir; tek başına ilgeç tercihi (`X'e ilişkin` ↔ `X'le ilgili`) kaynakta kalır. Ad + ilgeç birlikteliği eşdizimden ayrı bir dilbilgisel birliktelik düzeyidir (Gündoğdu 2019). İlgeç değişince tümlecin hâli de değişir (`X'e yönelik`, `X'le ilgili`, `X hakkında`, `X üzerine`); düzeltme ikisini birlikte denetler.

## Hafif fiiller

`Gerçekleştirmek`, `yapmak`, `sağlamak`, `sunmak`, `yürütmek`, `bulunmak`, `göstermek`, `meydana gelmek`, `oluşturmak`, `ortaya koymak` gerekli olabilir; ama neredeyse hiç anlam yükü taşımadıklarında incele.

| Hafif | Çoğu zaman |
|---|---|
| değerlendirme gerçekleştirmek | değerlendirmek |
| analiz gerçekleştirmek | analiz etmek |
| karar verme sürecini gerçekleştirmek | karar vermek |
| bir karar alma sürecine girmek | karar aşamasına gelmek ("karar vermek" değil: süreç başlamıştır, karar verilmemiştir) |
| iyileştirme sağlamak | iyileştirmek |
| ölçüm işlemi yapmak | ölçmek |
| bir açıklama sunmak | açıklamak |
| deney yürütmek | deney yapmak (ikisi de doğal) |

Ad gerçek bir teknik nesne ya da süreçse sadeleştirme: "yük testi gerçekleştirmek" bir prosedürü adlandırır; "risk değerlendirmesi yapmak" resmî bir süreçtir; "denetim yürütmek" kurumsal terimdir. Hafif fiil adın etrafında bir süreç kurmuyor, yalnızca fiilin yerini tutuyorsa sadeleştir.

Olay yapısını ve konusal rolü hafif fiil ile ad birlikte belirler (Özge, Ünal ve Bayırlı 2022); hafif fiili değiştirmek bu yüzden eşdizim kararıdır. `yap-` ile `et-` serbestçe değişmez: miras konuşurları ve yeni dönenler `yap-` eşdiziminden kaçınıp `et-`'te aşırı düzeltilmiş biçim kurar (Treffers-Daller vd. 2016). Görünür adlaştırıcısı olmayan yabancı kökenli olay adı (`davet`, `analiz`, `kontrol`) + `et-` gerçek eylemdir, dolgu değildir (Tat 2022); `değerlendirme gerçekleştirmek` → `değerlendirme yapmak` → `değerlendirmek` zincirinin her adımı ayrı karardır. Basın dilinde ad + eylem birleşimi olağandır (Düşünceli ve Uslu 2017) ve biçim ve söz dizimi bilgisi hafif fiil yapısını tek başına ayırt etmez (Karakaş ve Şimşek 2026): denetim lemma listesiyle değil birleşim listesiyle yapılır.

## Yüklem kesinliği

Gerçek ilişkiyi kodlayan yüklemi seç.

> Yöntem hata üzerinde olumlu bir etkiye sahiptir.

Kaynak azalmayı ölçmüşse:

> Yöntem hatayı azaltır.

Kaynak yalnızca ilişki bildiriyorsa:

> Yöntem daha düşük hatayla ilişkilidir.

Doğallık kesinliği geçmez. "Daha doğrudan" fiil, kaynağın kurmadığı nedenselliği kuruyorsa yanlış fiildir; bkz. [Kanıt ve kesinlik › Gözlem, çıkarım, yorum](kanit-ve-kesinlik.md#gözlem-çıkarım-yorum).

## Genel fiil aşırı kullanımı

Dil modelleri `sağlamak`, `sunmak`, `göstermek`, `yapmak`, `almak`, `vermek`, `oluşturmak`, `geliştirmek` fiillerini birbiriyle ilgisiz pek çok ilişkide yeniden kullanır. Eş anlamlı çeşitliliği zorlama; bunun yerine sor: genel fiil, kaynakta zaten bulunan daha kesin bir ilişkiyi gizliyor mu?

- `gösteriyor`: ölçüyor, belirtiyor, görüntülüyor, kanıtlıyor, ilişkili, listeliyor?
- `sağlıyor`: neden oluyor, mümkün kılıyor, sunuyor, koruyor, izin veriyor?
- `oluşturuyor`: kuruyor, üretiyor, meydana getiriyor, -dan ibaret?
- `geliştiriyor`: iyileştiriyor, artırıyor, tasarlıyor, genişletiyor?

**Önce**

> Tablo 2 üç modelin hatasını göstermektedir. Şekil 4 hata dağılımını göstermektedir. Sonuçlar ikinci modelin daha iyi olduğunu göstermektedir. Ek B veri kaynaklarını göstermektedir.

**Sonra**

> Tablo 2 üç modelin hatasını listeler, Şekil 4 hata dağılımını çizer. Sonuçlara göre ikinci modelin hatası daha düşüktür. Veri kaynakları Ek B'de verilmiştir.

Dört `göstermektedir` dört farklı ilişkiydi: listeleme, çizim, sonuçtan çıkarım, konum. "Daha iyi" yalnızca kaynak hata karşılaştırmasını veriyorsa "hatası daha düşük" olur; kaynak hangi ölçütte iyi olduğunu söylemiyorsa "daha iyi" kalır. Kesin ilişkiyi yalnızca kaynak destekliyorsa kullan.

## Sıfat–ad uyumu

`Güçlü maliyet`, `yüksek verimlilik artışı`, `yoğun fayda`, `kritik başarı`, `derin etki` gibi birleşimler bağlama göre geçerli olabilir. Sıfat–ad uyumunu, alana özgü kullanımı ve İngilizce sıfat anlamının harfiyen kopyalanıp kopyalanmadığını incele. Genel bir sıfat kara listesi kurma.

| Olası | Doğal |
|---|---|
| güçlü maliyet | yüksek maliyet |
| derin etki | büyük etki, kalıcı etki (kaynağa göre) |
| yoğun fayda | büyük fayda |
| kritik başarı | önemli başarı, belirleyici başarı (`kritik başarı faktörü` terimdir) |
| ciddi iyileşme | belirgin iyileşme, ölçülmüş oranın kendisi |

"Yüksek verimlilik artışı" iki okuma taşır (yüksek verimlilikte artış / verimlilikte yüksek artış); belirsizse kaynağın kurduğu okumayı seç, kuramıyorsan belirsizlik kuralı geçerlidir.

## Zarf–fiil uyumu

`Güçlü biçimde azaltmak`, `ciddi şekilde geliştirmek`, `yüksek ölçüde göstermek`, `önemli ölçüde ortaya koymak` bazen geçerli, çoğu zaman belirsizdir. Niteleyicinin fiille ölçülebilir ya da alışılmış bir ilişkisi var mı? Tercih sırası: sayısal niteleyici, alana özgü niteleyici, hiç niteleyici.

**Önce**

> Yeni algoritma bellek kullanımını güçlü biçimde azaltmış ve yanıt süresini ciddi şekilde geliştirmiştir.

**Kaynak ölçümü veriyorsa**

> Yeni algoritma bellek kullanımını %35 azaltmış, yanıt süresini 800 milisaniyeden 240 milisaniyeye indirmiştir.

**Kaynak ölçüm vermiyorsa**

> Yeni algoritma bellek kullanımını azaltmış ve yanıt süresini kısaltmıştır.

"Güçlü biçimde", "ciddi şekilde" ne ölçü ne alan niteleyicisidir; sayı yoksa niteleyicisiz fiil daha dürüsttür. "Geliştirmek" yanıt süresi için yanlış fiildir; süre kısalır.

## Sözcük zincirleri

Ana varlıkları ve kavramları izle. Her önemli kavram için kanonik terimi, kabul edilmiş kısa biçimi, kısaltmayı, zamir ya da eksilti seçeneklerini ve anlamı değiştirdiği için yasak yakın eş anlamlıları belirle.

`Ayırıcı` (allocator) terimi, kaynak bu ayrımları bilinçli kurmadıkça `yöntem`, `strateji`, `politika`, `kural`, `yaklaşım` üzerinden kaymamalıdır. Yinelenen teknik terimi sırf yineleme olmasın diye değiştirme.

Gönderge zinciri denetimi: okur `yöntem`, `yaklaşım`, `yapı`, `model`, `sistem`, `çözüm` sözcüklerinin aynı nesneye gönderip göndermediğini merak etmemelidir. Aynı varlık yeniden adlandırılıyorsa gerekçe gerekir: resmî ad → kısaltma, tam terim → yerleşik kısa terim, sınıf → örnek, bileşen → sistem. Gerekçe yoksa sözcük kimliğini koru.

**Önce**

> Önerilen yöntem üç sensörü birleştirir. Bu yaklaşım kalibrasyon gerektirmez. Yapı 20 ms gecikmeyle çalışır. Sistem düşük güç tüketir. Çözüm gömülü platformlara uygundur.

Beş cümle beş ad: okur beş nesne mi, bir nesne mi bilemez.

**Sonra**

> Önerilen yöntem üç sensörü birleştirir, kalibrasyon gerektirmez, 20 ms gecikmeyle çalışır, düşük güç tüketir ve gömülü platformlara uygundur.

Tek gönderge, tek ad, dört özellik. Kaynak "sistem" ile yöntemin gömüldüğü daha büyük bir bütünü kastediyorsa o ayrım korunur; kastetmiyorsa çeşitlilik kokudur.

## Eş anlamlı kayması

Dil modelleri `sonuç`, `bulgu`, `çıktı`, `gözlem` sözcüklerini birbirinin yerine döndürür; bunlar her zaman değiştirilebilir değildir. Aynı biçimde `risk / tehlike`, `yöntem / yaklaşım`, `doğruluk / başarı`, `hata / sapma`, `neden / etken`, `amaç / hedef` çiftleri ayrı kavram kategorileridir.

Kural: yeni sözcük tam olarak aynı kavram kategorisini korumuyorsa terimi değiştirme.

**Önce**

> Ölçümlerde 0,4 mm sapma görüldü. Bu hata kabul sınırının altındadır. Sonuç, kalibrasyonun yeterli olduğunu düşündürüyor; bulgu üç cihazda tekrarlandı.

"Sapma" ile "hata" kaynakta aynı şeyse tek terim kalır; farklı büyüklüklerse (sapma ölçülen fark, hata kabul edilen tolerans) ikisi de kalır ve ilişkileri açıklanır. "Sonuç" ile "bulgu" burada aynı nesneye gönderiyor; biri seçilir.

Yineleme ile kötü yineleme farklıdır. Teknik kimlik önemliyse, karşıtlık belirsizleşecekse, gönderge zinciri uzunsa, hukuki metin aynı sözcüğü gerektiriyorsa, bilimsel ayrım darsa yinele. Yalnızca bilgi eklemeyen, retorik, aynı önermeyi yeniden söyleyen ya da cümle şablonu kopyasından gelen yinelemeyi kaldır.

## Teknik terim

Teknik bir öbeği düzenlemeden önce belirle: yerleşik Türkçe teknik terim mi, kabul görmüş İngilizce ödünç sözcük mü, projeye özgü terim mi, belgede tanımlanmış terim mi? Alanda doğru olan terimi "Türkçeyi iyileştirmek" için değiştirme. Emin değilsen koru. `python scripts/sozluk.py terim <terim>` Türkiye'deki araştırmacıların ne yazdığını alanıyla gösterir. Kullanıcı karşılık isterse ya da yeni terim gerekiyorsa [Terim türetme](terim-turetme.md) dosyasındaki sıra izlenir.

Kabul görmüş ödünç sözcükler (`pipeline`, `baseline`, `benchmark`, `framework`, `parametre`, `runtime`, `surrogate`) alanın diliyse kalır; "iş hattı", "temel çizgi", "kıyas ölçütü" kullanıcı istemedikçe dayatılmaz. Belgede tanımlanmış terim ("bundan sonra 'ayırıcı' olarak anılacaktır") belgenin sözleşmesidir. Kurumsal karşılık önerisi de tek başına gerekçe değildir: TDK'nin 1995–1998'de resmîleştirdiği iktisat terimleri yerine gazete yazarları ödünçleme terimleri kullanmayı sürdürmüştür (Karabacak 2009), tutunmamış karşılıklar okuru zorlar (Kurtulmuş 2025). TDK önerilerinin bir bölümü benimsenmiş, bir bölümü benimsenmemiştir (Turunç 2007); öğretmen adayları bilişim terimlerinin Türkçe karşılıklarını yeterince bilmez ve önerileri izlemez (Akçay ve Özcan 2012; Delican 2021), gençler teknolojik alıntıyı yeğler (Çakır 2016). Yerleşik alıntıyı kurumsal karşılıkla değiştirmek son okurun anlamasını da zorlayabilir. Mühendislikte terim kararı genel sözlükten değil alan sözlüğünden (TÜBA Türkçe Bilim Terimleri Sözlüğü) gelir; terimdeki eş anlamlılık standartlaştırma sorunudur, üslup tercihi değildir (Yurdakul 2017).

**Anlamsal bulaşma.** Bazı birimler örtük değerlendirme taşır: `karşı karşıya`, `-dan ibaret`, `aksettirmek` olumsuz bulaşmalıdır (Çalışkan 2014), `-IntI`li adların bir bölümü olumsuz yan anlam taşır (Selvi 2022), yakın eş anlamlılar kayıt ve bulaşma bakımından ayrışır (`gıybet` ↔ `dedikodu`; Demirçivi 2022). Nötr bir bulguyu bu birimlerle yeniden yazmak kaynakta olmayan değerlendirme ekler; **Yerine yazdığın ifade yeni bir iddiadır** kuralının güç sorusu burada da sorulur. Eşdizim ilişki ölçüleri de dile özgüdür ve İngilizce eşikler Türkçeye aktarılamaz (Mersinli 2015).

Eşdizim yanlış pozitif ilkesi: bir öbeği yalnızca seyrek diye reddetme. Seyrek birleşimler teknik olarak kesin, yeni ama meşru, terminoloji, alıntılanmış kaynak dili ya da alana özgü olabilir. Yalnızca ilişki genelse, alışılmış bir seçenek varsa ve mevcut birleşim yapısal olarak ithal ya da anlamca uyumsuz görünüyorsa işaretle.

## Sözcüksel kalkı

Bir sözcüğün Türkçe karşılığı doğru olsa bile kaynak dildeki **birleşme tercihi** Türkçeye taşınabilir. Buna *sözcüksel kalkı* de. Cümledeki bütün sözcükler Türkçedir, dil bilgisi kusursuzdur, anlam da çıkarılabilir; yine de altta İngilizce sözcük seçimi durur.

> an improvement was achieved → iyileşme elde edildi

Sözcük sözcük doğru. Ama Türkçe aynı ilişkiyi çoğu bağlamda doğrudan kurar: `hata azaldı`, `performans arttı`, `yöntem iyileşti`. Sorun çeviri doğruluğu değil, ilişkinin hangi sözcüksel yolla kurulduğudur.

**Ana tanılama sorusu.** Anadili Türkçe olan uzman bir yazar, İngilizce özgün cümleyi hiç görmemiş olsaydı bu ilişkiyi gerçekten bu sözcüklerle mi kurardı? Soru kanıt değil, tanılama aracıdır. Ardından beş denetim: birleşim genel Türkçede yerleşik mi; alan jargonunda yerleşik mi; fiil adla doğal birleşiyor mu; Türkçe aynı ilişkiyi daha doğrudan bir fiille mi kuruyor; İngilizce sözcük seçimi hâlâ görünüyor mu?

**Dört ayrı şey.** Bir ifade *dil bilgisel* (kurallara uygun), *anlaşılır* (okur çözer), *yerleşik* (birleşim kullanımda gerçekten var) ve *deyimsel* (uzmanların olağan tercihi) olabilir. Metinoskop ilk ikisiyle yetinmez.

**Kanıt sırası.** Kararı tek ölçüt vermez: (1) alanın kendi Türkçe kullanımı — ders kitapları, standartlar, yönetmelikler, alan dergileri; (2) Türkçe derlemler (`sozluk.py esdizim`, tür tür okunur); (3) ana dili sezgisi, özellikle iki yakın aday arasında; (4) olası İngilizce kaynağın geri kurulabilirliği. Sonuncusu yalnızca ihtimali yükseltir. Bir birleşimin derlemde seyrek olması onu yanlış yapmaz: yeni terminoloji seyrek olur.

**Üç sınıf.** Her şüpheli birleşim bir sınıfa girer.

*Sınıf A — birleşim düzeyinde sert aday.* Türkçede doğal birleşim değeri çok düşük olanlar: `karar gerçekleştirmek`, `etki gerçekleştirmek`, `cevap sağlamak`, `risk sergilemek`, `artış deneyimlemek`, `X hakkında odaklanmak`. Yapısal olarak düzelt; ama alıntı, kod, resmî ad ya da tanımlı teknik terim içindeyse dokunma.

*Sınıf B — yüksek riskli sözcüksel çekirdek.* `çerçeve`, `kampanya`, `gerçekleştirmek`, `sağlamak`, `yürütmek`, `sunmak`, `ortaya koymak`, `göstermek`, `işaret etmek`, `sergilemek`, `üretmek`, `yakalamak`, `adreslemek`, `deneyimlemek`, `mümkün kılmak`, `olanak sağlamak` ve çerçeve adları (`bağlamında`, `çerçevesinde`, `kapsamında`, `açısından`, `noktasında`, `üzerinden`, `temelinde`, `doğrultusunda`, `perspektifinden`). `Fayda üretmek` de buraya girer: teknik bir sonuç cümlesinde kalkı olabilir ama iktisat, kamu politikası ve kurumsal metinlerde `toplumsal fayda üretmek`, `kamusal fayda üretmek` doğaldır. Bunlar yasak değil, **inceleme tetikleyicisidir**: "bu sözcük burada Türkçenin seçimi mi, yoksa İngilizce kaynağın varsayılan karşılığı mı?"

*Sınıf C — alan terimi.* Yerleşik terminoloji daha doğal görünsün diye değiştirilmez: `referans çerçevesi`, `durum vektörü`, `kovaryans matrisi`, `risk değerlendirmesi`, `deney yürütmek`, `baseline`, `pipeline`. Şüpheli görünmesi değiştirmek için yeterli değildir.

**Karar ağacı.** Sırayla: bu resmî ya da teknik bir terim mi (evet → güçlü koruma); gerçek bir Türkçe eşdizim mi (evet → koru); İngilizce kaynak kolayca geri kuruluyor mu (evet → kalkı ihtimali yükselir); Türkçe aynı ilişkiyi doğrudan fiille kurabiliyor mu (evet → doğrudan biçimi değerlendir); değişiklik anlamsal ilişkiyi ya da epistemik gücü değiştiriyor mu (evet → yapma); daha doğal aday alan jargonuna aykırı mı (evet → yapma)?

**Tek sözcük yasaklanmaz.** `Çerçeve` yanlış değildir, `kampanya` yanlış değildir, `sağlamak` yanlış değildir. Karar birimi sözcük değil: sözcük + tümleç + bağlam + tür + alan. Sert bastırma uygulanacaksa `karar gerçekleştirmek` gibi birleşime bağlanır; bir regex'in gördüğü her `sağla` hata sayılamaz.

**İngilizce kök → tek Türkçe karşılık tablosu kurma.** Bu turun en önemli yasağı budur. Doğru yapı şudur: İngilizce çekirdek → anlam ayrımları → olası Türkçe ilişkiler → korunması gereken terimler. Metinoskop'un sözlüğü (`scripts/sozluk.py`, [Sözlük](sozluk.md)) anlam, köken ve ek için kanıt verir; karşılığı seçmez. Seçim yine tümleç, bağlam ve alanla yapılır.

## İngilizce kaynaklı sözcüksel çekirdekler

Aşağıdaki çekirdekler İngilizceden çevrilmiş ya da İngilizce düşünülerek üretilmiş metinlerde tek bir Türkçe karşılığa çökme eğilimindedir. Tablo bir çeviri sözlüğü değil, karar rehberidir: "riskli varsayılan" sütunu yanlış demek değil, *otomatik kabul edilmemeli* demektir.

| Çekirdek | Riskli varsayılan | Anlam ayrımı ve doğal yapılar | Korunur |
|---|---|---|---|
| provide | `sağlamak` | Somut nesne alıyorsa doğal: güvenlik, erişim, finansman, bağlantı sağlamak. Soyut nesnede adı fiile çevir: `iyileştirme sağladı` → `iyileştirdi`; `cevap sağladı` → `cevap verdi`. Ama adı fiile çevirirken yönü denetle: `operatöre görünürlük sağladı` cümlesinde operatör *görendir*; `operatörün görünürlüğünü artırdı` onu *görülen* yapar ve anlamı ters çevirir. Böyle durumlarda doğal karşılık yine `sağlamak` ile kurulur (`daha iyi görmesini sağlıyor`). Ölçüm varsa ölçümü yaz. | Güvenliği, erişimi, koşulları, finansmanı sağlamak |
| perform | `gerçekleştirmek` | `Analiz / değerlendirme / ölçüm / karşılaştırma gerçekleştirmek` yerine `analiz etmek`, `değerlendirmek`, `ölçmek`, `karşılaştırmak`. | `Hayalini gerçekleştirmek`; bağlama göre `proje gerçekleştirildi` |
| conduct | `yürütmek` | `Araştırma / soruşturma / denetim / müzakere yürütmek` doğaldır. `Hesaplama / karşılaştırma / optimizasyon yürütmek` incelenir; gerçek fiile dön. | Araştırma, soruşturma, denetim, deney yürütmek |
| address | `adreslemek` | `Problemi / riski / soruyu adreslemek` yerine `ele almak`, `çözmek`, `azaltmak`, `önlem almak`, `yanıtlamak`, `gidermek`. | Bilgisayar biliminde `belleği adreslemek` gerçek teknik anlamdır |
| capture | `yakalamak` | `Model davranışı yakalıyor` yerine kanıt düzeyine göre `temsil ediyor`, `yansıtıyor`, `yeniden üretiyor`, `açıklıyor`, `hesaba katıyor`, `betimliyor`, `kestiriyor`. `Temsil ediyor` ile `açıklıyor` aynı şey değildir. | Alan topluluğu gerçekten kullanıyorsa |
| drive | `yönlendirmek` | `Bu etki sonucu yönlendiriyor` yerine gerçek ilişki: `belirliyor`, `etkiliyor`, `artırıyor`, `baskın geliyor`, `tetikliyor`. Kaynak nedensellik kurmuyorsa `neden oluyor` yazma. | Gerçek yönlendirme ilişkisi |
| enable | `mümkün kılmak`, `olanak sağlamak` | Türkçe çoğu zaman doğrudan kurar: `X ile analiz daha hızlı yapılabiliyor`, `yöntem daha yüksek derecelerin kullanılmasına izin veriyor`. | Yasak değil; `enable` için varsayılan olmasın |
| deliver | `sunmak`, `teslim etmek` | Somut teslim doğaldır (`cihaz teslim edildi`). Sonuç bildiren kullanımda ölçümü öne çıkar: `yöntem %97 doğruluğa ulaştı`, `yöntemin doğruluğu %97`. | Fiziksel teslim, hizmet sunumu |
| achieve | `elde etmek` | `Başarı elde etmek` yerleşiktir. Ölçüm cümlesinde `%20 iyileşme elde edildi` yerine `hata %20 azaldı` daha doğrudan. | Başarı, sonuç, derece elde etmek |
| exhibit | `sergilemek` | `Risk / hassasiyet / performans sergilemek` yerine `risk taşımak`, `duyarlı olmak`, `performans göstermek`, `eğilim göstermek`. | Alan jargonunda `malzeme histeretik davranış sergiliyor` mümkün |
| experience | `deneyimlemek` | `Artış / düşüş / hata deneyimlemek` yerine `arttı`, `düştü`, `hata oluştu`. | İnsan öznesi: `kullanıcı gecikme yaşadı`, `katılımcılar baş dönmesi yaşadı` |
| reveal, demonstrate | `ortaya koymak` | Akademik Türkçede meşrudur ama genel kanıt fiiline dönüşmemeli. Gerçek ilişki: `gösteriyor`, `ölçüyor`, `belirliyor`, `doğruluyor`, `destekliyor`. Epistemik gücü koru. | Gerçekten ortaya çıkarma ilişkisi |
| indicate | `işaret etmek` | Doğal Türkçedir; her `indicate` için varsayılan olmasın. Bağlama göre `gösteriyor`, `düşündürüyor`, `uyumlu`, `ilişkili`, `belirtiyor`. Güç düzeyini değiştirme. | Gerçek işaret etme ilişkisi |
| support | `desteklemek` | `Bulgular hipotezi destekliyor` tamamen doğal akademik Türkçedir. Aşırı düzeltmeden kaçın. | Neredeyse her akademik kullanımda |
| leverage | `kaldıraçlamak`, `leverage etmek` | Genel metinde düzelt: `kullanmak`, `yararlanmak`, `değerlendirmek`. | Kullanıcı şirket jargonunu korumak istiyorsa |
| account for | tek karşılık | Çok anlamlıdır: `X'i açıklamak` (varyansın %30'unu açıklıyor), `X'i hesaba katmak` (model sürüklemeyi hesaba katıyor), `X'in ... kadarını oluşturmak`. | Anlamı çözmeden çevirme |
| framework | `çerçeve` | Aşağıya bak. | Aşağıya bak |
| campaign | `kampanya` | Aşağıya bak. | Aşağıya bak |

**`framework` ailesi.** Sözcük çok anlamlıdır; her durumda `çerçeve` yazma. Fizik ve geometride `reference frame` → `referans çerçevesi`, `gözlem çerçevesi`; bu alan terimidir, **korunur**. Kuramsal ve kavramsal çalışmada `kuramsal çerçeve`, `kavramsal çerçeve` Türkçe akademik dilde yerleşiktir, **korunabilir**. Yazılımda bağlama göre `framework`, `yazılım çatısı`, `altyapı`; terimi kafadan Türkçeleştirme. Genel kullanımda ise `a framework for evaluating errors` otomatik olarak `hataları değerlendirmek için bir çerçeve` olmasın; kavramı çöz ve bağlama göre `değerlendirme yöntemi`, `değerlendirme ölçütleri`, `yaklaşım` yaz.

`Çerçeve` için iki ayrı risk vardır ve aynı kategoriye konmaz. Terim olarak çerçeve (`referans çerçevesi`, `kuramsal çerçeve`) alanın yerleştirdiği addır. Soyut çerçeve yığını (`bu çerçevede`, `bu çerçeve kapsamında`, `değerlendirme çerçevesinde`) ilişkiyi gizler; bu ikincisi çeviri ve bürokrasi kokusudur.

**`campaign` ailesi.** `Reklam kampanyası`, `seçim kampanyası`, `yardım kampanyası`, `bağış kampanyası`, `aşı kampanyası` doğaldır; `kampanya + başlatmak` eşdizimi sorunlu değildir. Teknik ve deneysel kullanımda (`test campaign`, `measurement campaign`) alan kullanımını denetle: bazı mühendislik alanlarında `test kampanyası` gerçekten kullanılır ve korunur. Ama genel bilim İngilizcesinin etkisiyle üretilmiş `doğrulama kampanyası başlatıldı` bağlama göre `doğrulama çalışmasına başlandı`, `doğrulama testleri başlatıldı`, `test serisi başladı` olabilir. Sorun `kampanya` sözcüğü değil, kavramın yanlış alana taşınmasıdır.

**Sıfat ve zarf eşdizimleri.** Yalnızca fiil–ad birleşimine bakma. `Güçlü iyileşme`, `güçlü artış`, `yüksek başarı`, `derin analiz`, `sağlam sonuç` bazen doğal, bazen pazarlama ya da İngilizce kalkısıdır; ölçüm varsa sıfatı ölçüme çevir (`güçlü iyileşme` → `hata %18 azaldı`). Zarflarda eşdizim ile epistemik güç birlikte denetlenir: `anlamlı biçimde iyileşmiştir` istatistiksel anlamlılık mı bildiriyor; `önemli ölçüde` ölçülmüş mü; `güçlü biçimde göstermektedir` hangi kanıta dayanıyor?

**Adlaştırma ve hafif fiil katmanları.** `Değerlendirme gerçekleştirilmesi sağlandı`, `analiz yürütülmesi sağlandı` gibi yapılarda birden çok kurumsal katman üst üste gelir. Sessizce gerçek çekirdek eylemi bul; ama statüyü değiştirme.

**İngilizce geri kurma testi.** `Güçlü içgörüler sağlamaktadır` → *provides strong insights*; `davranışı yakalamaktadır` → *captures the behavior*; `problemi adreslemektedir` → *addresses the problem*. Kolay geri kurulabilirlik incelemeyi başlatır, kararı vermez. "İngilizceye geri çevrilebiliyor" diye doğal Türkçeyi bozma.

**Kalkıyı kaldırırken yeni kalkı üretme.** Yerine konan yapı da doğal eşdizim olmalı. `Hata oranında iyileşme elde edildi` kalkısı `hata oranı iyileşti` ile değil, `hata oranı azaldı` ile çözülür: hata oranı azalır ya da düşer, iyileşmez. Düzeltmeden sonra yeni birleşimi aynı denetimden geçir.

**Kaynak sadakati sözcük doğallığının üstündedir.** Daha doğal fiil daha güçlü iddia olmamalı: kaynak desteklemiyorsa `ilişkili` → `etkiliyor`, `düşündürüyor` → `gösteriyor`, `destekliyor` → `kanıtlıyor`, `birlikte değişiyor` → `belirliyor` dönüşümleri yasaktır. `Bu değişken sonucu yönlendiriyor` cümlesini `belirliyor` yapmak daha doğal ama daha güçlüdür; kaynak yalnızca ilişki bildiriyorsa `sonuç bu değişkenle ilişkili` yaz.

**Eşdizim düzeltmesini retorik temizlikle karıştırma.** `Proje bütçeye 40 bin TL katkı sağladı` doğal bir eşdizimdir; eşdizim denetimi bunu bozmaz. `Çalışma literatüre önemli katkı sağlamaktadır` cümlesinin sorunu eşdizim değil dayanaksız önemdir; onu retorik sistem değerlendirir.

## Anlamı değiştiren kalkı

Sözcüksel kalkının çoğu yalnızca doğal değildir: `iyileşme elde edildi` tuhaftır ama okur doğru anlamı çıkarır. Bir grup kalkı ise Türkçe okura **başka bir önerme** verir. İngilizce sözcük, Türkçede başka anlamı olan bir sözcüğe ya da çok anlamlı bir sözcüğün yanlış anlamına çevrilmiştir; okur cümleyi dil bilgisi bakımından kusursuz bulur ve yanlış anlar. Akademik çeviride en sık görülen tür budur, çünkü kaynak metnin kanıt dili (`suggest`, `argue`, `significant`) Türkçede başka statü kodlayan sözcüklere düşer.

**Bu bir üslup tercihi değil, anlam hatasıdır.** Bu yüzden müdahale düzeyinden bağımsız düzeltilir: hafif düzenlemede de, yalnızca "dolguyu çıkar" denmişse de. Karar birimi yine birleşimdir, sözcük değil; aşağıdaki sözcüklerin hepsinin doğru Türkçe kullanımı vardır ve korunur.

| Kalkı | Türkçe okurun anladığı | Kastedilen | Düzeltme | Doğru kullanım, korunur |
|---|---|---|---|---|
| `Bulgular, X'in Y olduğunu önermektedir` (suggest) | Bulgular bir şey tavsiye ediyor | Bulgular bir çıkarımı düşündürüyor | `düşündürüyor`, `X'in Y olabileceğine işaret ediyor` | `Yazarlar yeni bir yöntem önermektedir`; `Rapor sürenin uzatılmasını önermektedir` |
| `Yazarlar X'in Y olduğunu tartışmaktadır` (argue) | Yazarlar konuyu tartışıyor, fikir ayrılığı var | Yazarlar bir iddiayı savunuyor | `savunuyor`, `öne sürüyor`, `ileri sürüyor` | `Sonuçlar beşinci bölümde tartışılmıştır`; `X'in Y olup olmadığı tartışılmaktadır` |
| `Deney Mart'ta laboratuvarda yer aldı` (take place) | Deney bir şeyin içinde bulunuyor, bir şeye katıldı | Deney yapıldı | `yapıldı`, `gerçekleşti`, `düzenlendi` | `Tabloda üç değişken yer alıyor`; `Çalışmada 40 gönüllü yer aldı` |
| `aktüel değerler`, `aktüel maliyet` (actual) | Güncel değerler | Gerçek, gerçekleşen değerler | `gerçek değerler`, `gerçekleşen maliyet` | `aktüel konular` (güncel konular) |
| p değeri verilmiş karşılaştırmada `önemli fark` (significant) | Büyük ya da önemli bir fark | İstatistiksel olarak anlamlı fark | `istatistiksel olarak anlamlı fark` | Test yoksa `önemli` bir değerlendirmedir; `anlamlı` yapılmaz |
| Tıp dışı deneyde `tedavi grubu` (treatment group) | Hasta grubu, tedavi uygulanan grup | Müdahale uygulanan grup | `deney grubu`, `uygulama grubu`, `müdahale grubu` | Klinik çalışmada `tedavi grubu` terimdir |
| `500 Hz örnekleme oranı` (sampling rate) | Örneklenen kesrin büyüklüğü | Saniyedeki örnek sayısı | `örnekleme frekansı`, `örnekleme hızı` | `Nüfusun %5'i seçildi; örnekleme oranı %5` |
| `Gürültüyü 3 faktörü ile azalttı` (by a factor of 3) | Anlaşılmaz ya da "üç etken" | Üçte birine indirdi | `üçte birine indirdi` | `risk faktörü`, `güvenlik faktörü` |
| `tepkime oranı` (reaction rate) | Tepkimeye giren kesrin oranı | Birim zamandaki tepkime hızı | `tepkime hızı` | Ankette `yanıt oranı` (%) |

**Birim ya da bağlam okuru doğru anlama götürse de düzelt.** `1 kHz örnekleme oranı` cümlesinde okur birimden frekansı çıkarabilir; ama `örnekleme oranı` Türkçede başka bir kavramın (örneklenen kesrin) adıdır ve aynı metinde iki anlamda kullanılamaz. Terim başka bir kavramın yerleşik adıysa kalkı hafif düzeyde de düzeltilir; bu bir terminoloji tercihi değil, iki kavramı karıştırmamaktır.

**Belirsizse seçme.** Kalkının hangi anlamı kastettiği kaynaktan çıkmıyorsa kendin seçme; belirsizlik kuralı geçerlidir. `Kuraklığın göçü artırdığı tartışılmaktadır` iki şey olabilir: literatürde öne sürülmüş bir iddia ya da gündemde olan bir tartışma. Öznesiz edilgen biçimde bağlam karar vermiyorsa koru ya da sor. `Bulgular ... önermektedir` ise belirsiz değildir: bulgular tavsiye edemez.

**Anlamı düzeltirken statüyü koru.** `Suggest` bir çıkarımdır; `düşündürüyor` olur, `gösteriyor` olmaz. `Argue` bir iddiadır; `savunuyor` atıflı kalır, olguya dönüşmez. p değeri olmayan bir `önemli` farkı `istatistiksel olarak anlamlı` yapmak kaynakta olmayan bir test uydurmaktır. `3 faktörü ile azalttı` → `üçte birine indirdi` aynı niceliği söyler; `%67 azalttı` yazmak yeni sayı türetmektir, yapma.

**Yerleşik akademik Türkçeyi kalkı sanma.** Türkçe akademik yazım bazı İngilizce kaynaklı kullanımları benimsemiştir: `Tartışma` bölümü ve `sonuçlar tartışılmıştır`, `yaş ve gelir kontrol edildiğinde` (istatistiksel kontrol), `hipotezi desteklemek`, `rol oynamak`. Bunlar okura doğru önermeyi iletir; değiştirilmez. Ölçüt köken değil, okurun cümleden hangi önermeyi çıkardığıdır.

**Önce**

> Deney 12 Mart'ta Ankara'daki laboratuvarda yer aldı. Tedavi grubundaki öğrencilerin (n = 42) sınav puanları kontrol grubundakilerden önemli ölçüde yüksekti (p = 0,003). Bu bulgular, geri bildirimin öğrenmeyi desteklediğini önermektedir.

**Sonra**

> Deney 12 Mart'ta Ankara'daki laboratuvarda yapıldı. Deney grubundaki öğrencilerin (n = 42) sınav puanları kontrol grubundakilerden istatistiksel olarak anlamlı düzeyde yüksekti (p = 0,003). Bu bulgular geri bildirimin öğrenmeyi desteklediğini düşündürüyor.

Üç düzeltme de anlamı düzeltir, üslubu değil: deney bir yere "katılmadı", yapıldı; öğrenciler tedavi görmedi; bulgular bir şey tavsiye etmiyor, bir çıkarımı destekliyor. Çıkarımın gücü aynı kaldı: `düşündürüyor`, `gösteriyor` değil.

## Alan jargonu ve terminoloji kapısı

Bir ifadeyi "doğal değil" diye değiştirmeden önce beş soruyu geç: terim alanın yerleşik Türkçe terminolojisi mi; standart, yönetmelik ya da ders kitabında böyle mi geçiyor; metin terimi daha önce tanımlamış mı; aynı belgede tutarlı kullanılmış mı; değiştirirsem teknik kategori değişiyor mu? Herhangi birine güçlü bir "evet" varsa koruma eğilimi yükselir.

Kapı sorusu her zaman tek yanıt vermez: Türkçe ders kitapları ve terim sözlükleri kendi aralarında tutarsız olabilir; fizikte `öz kütle`, `yoğunluk` ve `bağıl yoğunluk` 1944–2011 kaynaklarında birbirine karışmış (Kızılcık ve Damlı 2019), kimya terim sözlükleri birbirinden farklı terim seçmiştir (Cin ve Turgut Cin 2017). Sözlükler çeliştiğinde karar belge içi tutarlılığa ve kaynağın kendi terimine düşer; aynı kökten görünen terimler ayrı kavramsa birleştirilmez (`netlik-omurgasi.md` › Bir terim, bir anlam).

**Genel derlem ile alan derlemini ayır.** Genel Türkçede seyrek görülen bir birleşim teknik alanda doğru olabilir. Karar iki aşamalıdır: önce genel Türkçe doğallığı, sonra alan içi terminolojik yerleşiklik. Havacılık, uzay, fizik, makine, yazılım, hukuk, tıp ve finans metinlerinde bu ayrım zorunludur.

Teknik belgede sessizce alan profilini çıkar: disiplin, alt disiplin, terim yoğunluğu, tanımlı terimler, olası standart dili. Astrodinamik metinde `reference frame` kararı fizik terminolojisiyle, pazarlama metninde `campaign` kararı pazarlama terminolojisiyle verilir. Genel Türkçe sezgisini uzmanlık terminolojisinin üstüne koyma.

## Türe göre eşdizim

- **Akademik:** ölçülü teknik eşdizimler, denetimli adlaştırma, yerleşik disiplin terimleri. "Deney yürütmek", "hipotez sınamak", "ölçüm almak" alanın dilidir.
- **Teknik belge:** doğrudan fiiller, kararlı adlar, komut fiilleri. "Dosyayı düzenleyin", "sunucuyu yeniden başlatın"; "düzenleme işlemi gerçekleştirin" değil.
- **Hukuki:** kalıp eşleşmeler bilinçli olarak yinelemeli olabilir: "hüküm ve şartlar", "kabul ve taahhüt eder", "fesih ve tazminat".
- **Kurumsal:** boş danışman dili ("sinerji yaratmak", "değer önerisi sunmak") eşdizim olarak bile doğal değildir; somut eylemi yaz.
- **Kişisel:** deyimsel esneklik serbesttir; "kafayı yemek", "işi bitirmek" düzeltilmez.

Resmî türe konuşma eşdizimi dayatma; kişisel türe kurumsal eşdizim dayatma.

## Karşı örnekler

**Kalması gereken teknik eşdizim**

> Filtre, ölçüm güncellemesinde kazanç matrisini yeniden hesaplar ve durum kovaryansını günceller.

"Kazanç matrisi", "durum kovaryansı", "ölçüm güncellemesi" alanın terimleridir; "kazanç matrisini yeniler" gibi bir "doğallaştırma" terimi bozar.

**Kalması gereken alışılmadık hâl çerçevesi**

> Sistem bu hatadan etkilenmez; yalnızca gecikmeye duyarlıdır.

Çıkma ve yönelme hâlleri iki ayrı ilişki kurar.

**Kalması gereken yinelenen kanonik terim**

> Ayırıcı her istekte serbest listeyi tarar. Ayırıcı uygun blok bulamazsa yeni sayfa ister. Ayırıcı sayfayı 64 baytlık bloklara böler.

Üç "ayırıcı" aynı nesnedir ve teknik belgede her adım bağımsız okunabilmelidir; "yöntem", "yapı", "mekanizma" ile çeşitlendirmek gönderge zincirini bozar.

**Kalması gereken hukuki formül**

> Kiracı, kiralananı sözleşme süresince özenle kullanmayı ve süre sonunda teslim aldığı hâlde iade etmeyi kabul ve taahhüt eder.

"Kabul ve taahhüt eder" formülü tek fiile indirilmez.

**Kalması gereken ödünç terim**

> Model, baseline ile aynı pipeline üzerinde üç benchmark'ta değerlendirildi.

Alan bu terimleri kullanıyorsa Türkçe karşılık dayatılmaz; kullanıcı Türkçeleştirme isterse belge boyunca tutarlı tek karşılık seçilir.

**Kalması gereken seyrek ama kesin birleşim**

> Örneklem, hedef kitleyi coğrafi olarak değil, gelir dilimine göre temsil etmektedir.

"Coğrafi olarak temsil etmek" alışılmadık ama kesin bir ayrımdır; "temsil ediyor" diye düzleştirilirse karşıtlık kaybolur.

**Alan terimi olarak çerçeve**

> Hesaplamalar Dünya merkezli eylemsiz referans çerçevesinde yapıldı.

Fizik terimidir; `frame` çevirisi olduğu için kaldırılmaz.

**Yerleşik kampanya**

> Bağış kampanyası ekimde başlatıldı.

`Kampanya + başlatmak` doğal bir eşdizimdir.

**Akademik destekleme**

> Bulgular hipotezi destekliyor.

`Support` karşılığı olduğu için değiştirilmez.

**Gerçek teknik adresleme**

> Denetleyici belleği 16 bitlik sayfalar hâlinde adresler.

Bilgisayar biliminde `address` gerçek teknik anlamdır.

## Aşırı düzeltme belirtileri

- Alanın terimi ("kazanç matrisi", "baseline") sırf daha Türkçe dursun diye değiştirilmiş.
- Hâl değişimi ilişkiyi değiştirmiş ("gürültüden etkilenmez" → "gürültüyü etkilemez").
- Daha doğrudan fiil nedensellik ya da kesinlik eklemiş ("ilişkilidir" → "azaltır").
- Zorlama eş anlamlılık teknik ayrımı bulanıklaştırmış ("sapma" → "hata").
- Seyrek ama kesin bir birleşim genel eşdizime indirilmiş.
- Hukuki formül tek fiile sıkıştırılmış.
- Teknik süreç adı ("risk değerlendirmesi yapmak") yalın fiile indirilmiş.
- Kişisel yazıdaki deyim "düzeltilmiş".
- Yerinde bir yineleme gönderge zincirini bozacak biçimde çeşitlendirilmiş.
- Bir sözcük İngilizce kökenli göründüğü için değiştirilmiş; birleşimin kendisi incelenmemiş.
- Alanın yerleşik terimi (`referans çerçevesi`, `test kampanyası`, `risk değerlendirmesi`) "daha Türkçe" bir karşılıkla bozulmuş.
- Her `sağlamak`, her `çerçeve` ya da her `kampanya` mekanik olarak değiştirilmiş.
- Daha doğal fiil seçilirken epistemik güç yükseltilmiş (`ilişkili` → `etkiliyor`).
- Doğal bir eşdizim yalnızca daha kısa olduğu için değiştirilmiş.
- Ölçüm varken soyut niteleme korunmuş ya da ölçüm yokken sayı uydurulmuş.
- Aynı varlığa belge içinde ikinci bir teknik ad verilmiş.

Bu durumda ilişkiye, alana ve kayda geri dön: hangi sözcük hangi sözcükle, hangi hâlde, hangi türde birlikte durur?
