# Terim türetme

Bir kavramın Türkçe karşılığını bilmiyorsan ya da karşılığı yoksa bu sırayı izle. Kural kısadır: önce ara, bulduğunun alanına bak, yoksa kur, kurduğunu öneri olarak yaz.

Metindeki yerleşik terim bu dosyanın konusu değildir. Yazar `parametre`, `pipeline` ya da `stabilite` dediyse öyle kalır ([Sözcük birleşimleri › Teknik terim](sozcuk-birlesimleri.md#teknik-terim)).

## İçindekiler

- [Beş adım](#beş-adım)
- [Türkçe terim gerçekte nasıl kurulmuş](#türkçe-terim-gerçekte-nasıl-kurulmuş)
- [Yol 1: Var olan sözcük](#yol-1-var-olan-sözcük)
- [Yol 2: Birleştirme](#yol-2-birleştirme)
- [Yol 3: Türetme](#yol-3-türetme)
- [Yol 4: Alıntı](#yol-4-alıntı)
- [Yabancı ögeler](#yabancı-ögeler)
- [Sınama](#sınama)
- [Çözülmüş örnekler](#çözülmüş-örnekler)
- [Metne girişi](#metne-girişi)
- [Kaçınılacaklar](#kaçınılacaklar)
- [Sınırlılıklar](#sınırlılıklar)

## Beş adım

1. **Kavramı bir cümleyle tanımla.** Ne adlandırılıyor: işlem mi, işlemin sonucu mu, aygıt mı, ölçülebilir bir özellik mi? İngilizce sözcüğün parçaları değil bu cevap terimi kurar.
2. **Yerleşik karşılığı ara.** `python scripts/sozluk.py terim "remote sensing"`. 104.115 İngilizce terime Türkiye'deki tez ve makalelerin yazdığı 131.809 karşılık kayıtlıdır. Çıktı kaç tez cümlesinde ve makalede geçtiğini, hangi alanda ağır bastığını söyler. Türkçeden de aranır: `terim kararlılık`. Bütünü kayıtlı değilse aynı komut parçaların karşılığından tamlama adayı kurar.
3. **Kurumun belirlediği terime uy.** Mevzuat, standart, dergi kılavuzu, TÜBA'nın bilim terimleri sözlüğü ya da işin sahibi bir ad seçtiyse o geçer, tablodaki çoğunluk geçmez. Kamu kurumlarının terim sözlüklerini TDK'nin eş güdüm komisyonu [bülteninde](https://terim.tdk.gov.tr/bulletins/KaTEK_03_2026.01.pdf) sayıyor (Ocak 2026), havacılık için DHMİ'nin sözlüğü de listede.
4. **Karşılık yoksa kur.** Sıra [Yol 1](#yol-1-var-olan-sözcük)'den [Yol 4](#yol-4-alıntı)'e gider. `turet` aday üretir, terim ilan etmez.
5. **Sına ve tanımıyla yaz.** [Sınama](#sınama) sorularından geçen aday metne tanımı ve özgün terimiyle girer, belgenin sonuna kadar tek biçimde kalır.

## Türkçe terim gerçekte nasıl kurulmuş

Ölçüm, en az 15 tez cümlesinde geçen terimlerin en sık karşılığı üzerindedir.

- **İki sözcüklü İngilizce terimin %94'ü Türkçede de iki sözcüktür.** Bunların %49'u ad tamlamasıdır (`risk faktörü`, `ısı transferi`), %41'inde öndeki sözcük ek almaz (`ağır metal`, `bulanık mantık`, `veri toplama`). `-sAl` alan sıfatın payı %5'tir.
- **İki sözcüklü terimlerin %82'si parçalarının karşılığından kurulur.** Tamlayan adsa baş sözcük %90 oranında iyelik eki alır (`sensör füzyonu`), sıfatsa almaz (`ağır metal`). Baş `-mA` ile bitiyorsa ek %41 oranında düşer (`veri toplama`).
- **Tek sözcüklü terimde alana bakılır.** Alıntı payı sağlıkta %63, kimya ve malzemede %58, yer bilimlerinde %51, bilişimde %31, mühendislikte %23, eğitimde ve hukukta %14.
- **Türemiş terimlerin çoğunu altı ek kurar:** `-mA` (628), `-lIk` (549), `-lI` (350), `-(I)m` (274), `-(y)IcI` (174), `-CI` (122).
- **Bilişimde yeni sözcük çok az türetilmiş.** Şaş'ın (2020) incelediği 4.366 bilişim teriminin %78,6'sı yalnız anlam aktarmasıyla, %0,5'i yalnız türetmeyle kurulmuştur.

Resmî olarak önerilen terimin kullanıma geçeceği de kesin değildir. TDK'nin 1995–1998'de önerdiği iktisat terimlerinin yerine gazeteler çoğunlukla alıntı terimi yazmayı sürdürmüştür (Karabacak 2009). Bu yüzden yaşayan karşılık, güzel karşılıktan önce gelir.

## Yol 1: Var olan sözcük

Gündelik bir sözcük kavramı taşıyabiliyorsa yeni sözcük gerekmez. En çok kullanılan yol budur.

`network` → `ağ`, `cloud` → `bulut`, `kernel` → `çekirdek`, `noise` → `gürültü`, `threshold` → `eşik`, `bottleneck` → `darboğaz`, `drag` → `sürükleme`, `training` → `eğitim`.

Aynı sözcük alandan alana başka karşılık ister. Tabloda alan yazar:

| İngilizce | Karşılık ve alanı |
|---|---|
| stability | `kararlılık` (kimya, mühendislik, fizik), `stabilite` (kimya, tarım), `istikrar` (iktisat, siyaset) |
| fatigue | `yorulma` (malzeme, mühendislik), `yorgunluk` (sağlık) |
| robust | `dayanıklı`, `gürbüz` (bilişim, mühendislik), `sağlam` (istatistik) |
| thrust | `bindirme` (yer bilimleri), `itki` (mühendislik, fizik) |
| residual | `artık` (malzeme: `artık gerilme`), `kalıntı` (kimya, tarım) |
| survival | `sağkalım` (sağlık), `yaşama` (tarım) |
| yield | `verim` (tarım, kimya), `akma` (malzeme, mühendislik) |
| failure | `yetmezlik` (sağlık), `arıza`, `göçme` (mühendislik), `yenilme` (yer bilimleri) |
| strain | `suş` (biyoloji), `şekil değiştirme`, `birim deformasyon` (mühendislik) |
| case | `olgu`, `vaka` (tıp), `dava` (hukuk) |
| field | `alan`, `arazi` (yer bilimleri), `tarla` (tarım), `cisim` (matematik) |
| attitude | `tutum` (eğitim, psikoloji), `yönelim` (uzay; otomatik sınıf bunu `bilişim` diye gösterir) |
| kernel | `çekirdek` (matematik), `tane` (tarım) |
| transformer | `transformatör`, `trafo` (elektrik), `dönüştürücü` (derin öğrenme) |

## Yol 2: Birleştirme

**Ad tamlaması ilk seçenektir.** İngilizce sıfat gibi duran ad Türkçede çoğu kez tamlayandır: `control group` → `kontrol grubu`, `finite element method` → `sonlu elemanlar yöntemi`, `decision support system` → `karar destek sistemi`. Zincir sondan okunur: önce ne olduğu (`yöntem`), sonra neyin yöntemi olduğu.

**Sıfat, gerçekten nitelediğinde gelir.** `Bulanık mantık`, `ağır metal`, `yapay sinir ağı`. İlgi bildiren `-sAl` sıfatı tamlama yetmediğinde seçilir: `deneysel çalışma` evet, `yörünge parametresi` varken `yörüngesel parametre` gereksiz.

**Ardıl niteleyici soldaki ada bağlanır.** `X-based`, `X-free` türünden öbekte Türkçe sıfat tümlecini hâl ekiyle ister, ardındaki ad da iyelik eki almaz: `time dependent model` → `zamana bağlı model`, `heat resistant steel` → `ısıya dayanıklı çelik`, `snow covered area` → `karla kaplı alan`. Sayı, tabloda o kuruluşla yazılmış terim sayısıdır.

| İngilizce | Türkçe kuruluş | Örnek |
|---|---|---|
| X-based | `X tabanlı` 46, `X temelli` 33, `X'e dayalı` 18, `X esaslı` 9, `X bazlı` 3 | `project based learning` → `proje tabanlı öğrenme` |
| X-aided, X-assisted, X-supported | `X destekli` 46, `X yardımlı` | `computer aided` → `bilgisayar destekli` |
| X-controlled | `X kontrollü` 25, `X denetimli` 1 | `patient controlled analgesia` → `hasta kontrollü analjezi` |
| X-reinforced | `X takviyeli` 18, `X donatılı` 3 | `particle reinforced` → `partikül takviyeli` |
| X-dependent | `X bağımlı` 13, `X'e bağlı` 4, `X'e bağımlı` | `time dependent` → `zamana bağlı` |
| X-oriented | `X yönelimli` 10, `X odaklı` 7, `X'e yönelik` | `service oriented` → `servis yönelimli` |
| X-coated | `X kaplı` 14, `X kaplamalı` 2 | `gold coated` → `altın kaplı` |
| X-sensitive, X-responsive | `X'e duyarlı` 6, `X duyarlı` 6 | `temperature sensitive` → `sıcaklığa duyarlı` |
| X-free | `X'siz` 11 | `progression free survival` → `progresyonsuz sağkalım` |
| X-centered, X-centred | `X merkezli` 7, `X odaklı` 3 | `student centred` → `öğrenci merkezli` |
| X-efficient | `X etkin` 7, `X verimli` 3 | `energy efficient` → `enerji etkin` |
| X-resistant | `X'e dayanıklı` 4, `X dirençli` 4, `X'e dirençli` 1 | `earthquake resistant` → `depreme dayanıklı` |
| X-doped, X-added | `X katkılı` 9 | `erbium doped` → `erbiyum katkılı` |
| X-specific | `X'e özgü` 4, `X spesifik` 3, `X'e özel` 1 | `domain specific` → `alana özgü` |
| X-weighted | `X ağırlıklı` 8 | `diffusion weighted` → `difüzyon ağırlıklı` |
| X-friendly | `X dostu` 8 | `environmentally friendly` → `çevre dostu` |
| X-like | `X benzeri` 8 | `insulin like growth factor` → `insülin benzeri büyüme faktörü` |
| X-related, X-associated | `X ile ilgili` 3, `X'e bağlı` 2, `X ilişkili` 2, `X ile ilişkili` | `health related information` → `sağlıkla ilgili bilgi` |
| X-driven | `X güdümlü` 5, `X'e dayalı` 1 | `model driven` → `model güdümlü` |
| X-induced | `X kaynaklı` 3, `X'e bağlı` 2 | `technology induced unemployment concern` → `teknoloji kaynaklı işsizlik endişesi` |
| X-independent | `X'ten bağımsız` 3, `X bağımsız` 1 | `speaker independent` → `konuşmacıdan bağımsız` |
| X-focused | `X odaklı` 4 | `solution focused` → `çözüm odaklı` |
| X-mediated | `X aracılı` 2, `X'e bağlı` 1 | `flow mediated dilatation` → `akım aracılı dilatasyon` |
| X-derived, X-borne | `X kaynaklı` 2, `X türevi` 1 | `bovine derived` → `sığır kaynaklı` |
| X-dominated | `X egemen` 3 | `male dominated profession` → `erkek egemen meslek` |
| X-invariant | `X ile değişmeyen` 3, `X'ten bağımsız` | `time invariant` → `zamanla değişmeyen` |
| X-modified | `X modifiye` 3 | `polymer modified` → `polimer modifiye` |
| X-tolerant | `X toleranslı` 1, `X'e dayanıklı` | `fault tolerant control` → `hata toleranslı kontrol` |
| X-guided | `X eşliğinde` 1, `X güdümlü` | `trus guided` → `trus eşliğinde` |
| X-covered | `X ile kaplı` 1 | `snow covered area` → `karla kaplı alan` |
| X-proof | `X'e dayanıklı`, `X geçirmez` | `fire proof` → `yangına dayanıklı` |
| X-aware | `X'e duyarlı` | `context aware` → `bağlama duyarlı` |
| X-intensive | `X yoğun` | `labor intensive` → `emek yoğun` |
| X-wide | `X çapında` | `genome wide` → `genom çapında` |
| X-infected | `X ile enfekte` | `virus infected` → `virüsle enfekte` |
| X-powered | `X ile çalışan` | `battery powered` → `pille çalışan` |
| X-inspired | `X'ten esinlenen`, `X'ten esinli` | `nature inspired` → `doğadan esinlenen` |
| X-averse | `X'ten kaçınan` | `risk averse` → `riskten kaçınan` |

Tezler sıfatın tümlecini yalın da bırakıyor (`ilaç dirençli`, `sıcaklık bağımlı`). Metinde `ilaca dirençli`, `sıcaklığa bağımlı` yaz, `terim` çıktısı da bunu söyler. Tek niteleyici ve tabloda olmayanlar (`shaped`, `prone`, `averaged`, `neutral`): `python scripts/sozluk.py oge based`. Hangi sıfat hangi hâli ister: [Sıfatın tümleci](sozcuk-secimi.md#sıfatın-tümleci).

**Tamlama adayı.** `terim "attitude control system"` bütünü bulamaz, parçalardan `yönelim kontrol sistemi`, `davranış denetimi sistemi`, `tutum kontrol sistemi` adaylarını kurar. Geriye dönük sınamada tablodaki gerçek iki sözcüklü terim adayların ilkinde %56, ilk üçünde %72 oranında çıktı, üç sözcüklü terimde oran %60 ve %75'tir. Ardıl niteleyici taşıyan 560 terimde ilk üçün oranı iki sözcüklüde %61, üç sözcüklüde %75'tir. Şunlara bakmadan aday seçme:

- **Parçanın alanı.** `Thrust` yer bilimlerinde `bindirme`, roketçilikte `itki`dir. `Low thrust trajectory` için araç `düşük itki yörüngesi`nin yanında `düşük bindirme yörüngesi`ni de verir. Çıktı parçaların alanını ayraçta yazar, seninkiyle uyuşmayanı ele.
- **Baş sözcüğün eki.** Öndeki ad sıfat gibi niteliyorsa ek düşer: `vekil modeli` vekilin modelidir, `vekil model` vekil olan model.
- **İçteki ek.** Üç sözcüklü zincirde ortadaki sözcüğün iyelik eki bazen durur, bazen düşer: `tedarik zinciri yönetimi`, ama `yönelim kontrol sistemi`. Tablodaki terimlerde 852 kez durmuş, 848 kez düşmüş. Kural sözcüğe göre değişiyor: `zincir`, `politika`, `asit` eki tutuyor, `kontrol`, `üretim`, `korelasyon` düşürüyor. Araç bu alışkanlığı sayar, sen de benzer terimlere bak.
- **`-lI` mi, tamlama mı?** Ölçü ya da sayı bildiren sıfatla kurulan ikili baş sözcüğün bir özelliğini söylüyorsa `-lI` alır: `low density polyethylene` → `alçak yoğunluklu polietilen`, `two phase flow` → `iki fazlı akış`, `long term memory` → `uzun süreli bellek`. Baş sözcük o şeyle ilgileniyor ya da ona aitse tamlama kurulur: `high energy physics` → `yüksek enerji fiziği`, `small angle approximation` → `küçük açı yaklaşımı`.

- **Kendi listen.** Alanının sözlüğü varsa `en,tr` sütunlu bir dosyayla ekle: `python scripts/sozluk.py ekle --ad uzay --dosya terimler.csv`. `terim` ve `turet` bu listeye öncelik verir, tamlamaları onun parçalarıyla kurar.

## Yol 3: Türetme

Birleştirme uzun kalıyorsa ve kavramdan eylem, sıfat ve özellik adı da gerekecekse türet. Eki kavramın türü seçer.

| Kavram | Ek | Örnek | Ayrım |
|---|---|---|---|
| işlem | `-mA` | `örnekleme`, `sönümleme` | her eyleme gelir, en güvenli ek |
| sonuç, birim | `-(I)m`, `-GI`, `-(I)ntI` | `ölçüm`, `bulgu`, `kalıntı` | `ölçme` işin kendisi, `ölçüm` sonucu |
| gerçekleşme biçimi | `-(y)Iş` | `dönüş`, `akış` | `dönme` işlem, `dönüş` hareket |
| aygıt, yazılım, etken | `-(y)IcI`, `X-ölçer` | `algılayıcı`, `çözücü`, `ivmeölçer` | kişi `-CI` alır: `gözlemci` |
| özellik, derece | `-lIk` | `iletkenlik`, `kararlılık` | sıfattan kurulur: `iletken-lik` |
| yapılabilirlik | edilgen + `-(y)AbIlIr`, `-lIk` | `gözlenebilir`, `ölçeklenebilirlik` | geçişli eylem edilgen ister |
| kalıcı durum | `-(I)k`, `-(I)lI`, `-GIn`, `-mIş` | `dağıtık`, `gömülü`, `etkin`, `doymuş` | ilk üçü kapalı kümedir |
| yokluk | `-sIz`, `-mAz` | `boyutsuz`, `paslanmaz` | azlık değil yokluk |
| ilgi | `-sAl` | `kuramsal`, `çevresel` | tamlama yetiyorsa gereksiz |
| andırma | `-(I)msI`, `-sI` | `camsı`, `insansı` | ya da `X benzeri` |
| ortaklık | `-DAş` | `özdeş`, `türdeş` | |
| o duruma gelme | `-lAş`, `-lAn` | `sertleşme`, `iyonlanma` | kendiliğinden olur |
| o duruma getirme | `-lAştIr`, `-lA` | `sayısallaştırma`, `kodlama` | biri yapar |

İngilizcede ikisi de `-ization` ile biter, Türkçe ayırır: `kentleşme` kendiliğinden olur, `özelleştirmeyi` biri yapar.

**Açık eki seç.** Derlemde olup hiçbir sözlükte bulunmayan sözcükler hangi ekin bugün yeni sözcük kurduğunu gösterir: `-lI` 3.477, `-lIk` 2.629, `-mA` 1.545, `-sIz` 1.449, `-CI` 1.173, `-lAş` 871, `-lAn` 852, `-sAl` 751, `-lAştIr` 677, `-(y)IcI` 486. `-(I)m` için sayı 20, `-GI` için 1, `-GA`, `-(A)ç`, `-(I)v` için 0–1'dir. Kapalı ekle sözcük kurmak yasak değildir (`dizge`, `türev` böyle doğdu), ama okur sözcüğü çözemez ve açıklama ister.

**Bugün hangi ek seçiliyor?** Hiçbir sözlükte bulunmayan sözcüklere bakıldı. Addan kurulan 3.261 sözcükte pay: `-lI` %44, `-lIk` %17, `-sIz` %10, `-sAl` %9, `-CI` %9, `-lAş` %4, `-lAn` %3, `-lAştIr` %2. Sıfattan kurulan 1.090 sözcükte: `-lIk` %65, `-lAş` %14, `-lAştIr` %14. Yeni eylem sıfattan `-lAş` (157) ya da `-lAştIr` (148) ile kuruluyor, `-lA` ile kurulan 7 tane. Addan `-lAş` (118), `-lAn` (102), `-lAştIr` (66) ve `-lA` (28).

**Aday üretmek:** `python scripts/sozluk.py turet ölçeklemek`, işleve göre `turet ölçeklemek --kavram özellik`, ek dizini `ekler --kavram araç`. Adaylar, aynı türden tabandan aynı ek zinciriyle kurulmuş gerçek terimlerin sayısına göre dizilir. Gerçek terimler saklanıp sınandığında terim ilk üç adayda %63, ilk beşte %74 oranında çıktı, kavram türü verilince ilk sırada %79. Çıktı üç durumu ayırır:

- `yerleşik` ve `tanıklı`: sözcük yaşıyor, onu kullan.
- `yeni`: ses ve ek kuralına uyuyor, kimse kullanmıyor.
- `Kullanılmaz`: kurala uyan biçim başka bir sözcükte dolu. `Ağ`dan eylem kuracaksan `ağlamak` kapalıdır, `veri`den `verici` de.

## Yol 4: Alıntı

Tıpta, kimyada ve biyolojide uluslararası terim kalır. `Spektroskopi`, `metabolizma`, `iskemi` için öz Türkçe karşılık aramak okuru zorlar. Alıntı Türkçe okunuşuyla yazılıyorsa öyle yazılır (`optimizasyon`), özgün yazımla dolaşıyorsa (`framework`, `overfitting`) özgün yazımı korunur ve ilk geçişte açıklanır.

## Yabancı ögeler

Pay, ögeyi taşıyan İngilizce sözcüklerin ne kadarının Türkçe kurulduğudur. Yüksekse Türkçe kur, düşükse alıntıyı bırak.

| Öge | Türkçe kuruluş | Yol | Türkçe kurulan | Alıntı kalan |
|---|---|---|---|---|
| `in-, un-, non-` | %91 | `-sIz`, `-mAz`, `X olmayan`, `X dışı` | `independent` → `bağımsız`, `nonlinear` → `doğrusal olmayan` | — |
| `-less, -free` | %100 | `-sIz` | `wireless` → `kablosuz`, `dimensionless` → `boyutsuz` | — |
| `-able, -ible` | %97 | eylem + `-(y)Abilir`; geçişliyse edilgen taban: `oku-n-abilir`; yerleşmişse `-GAn`, `-lI` | `renewable` → `yenilenebilir`, `inevitable` → `kaçınılmaz` | — |
| `-ability, -ibility` | %95 | `-(y)Abilirlik`; `-GAnlIk`; `-lIlIk`; `X-(y)A elverişlilik` | `sustainability` → `sürdürülebilirlik`, `flexibility` → `esneklik` | `feasibility` → `fizibilite` |
| `inter-` | %75 | `X-lAr arası`; özellik adı `X-lAr arasılık` | `interaction` → `etkileşim`, `interface` → `arayüz` | `interferometer` → `interferometre` |
| `sub-, under-` | %84 | `alt X`, `X altı`, `az X`, `eksik X` | `subgroup` → `alt grup`, `underwater` → `su altı` | `subclinical` → `subklinik` |
| `multi-` | %88 | `çok X-lI`; özellik adı `çok X-lIlIk` | `multivariate` → `çok değişkenli`, `multimedia` → `çoklu ortam` | — |
| `-ization, -isation` | %60 | kendiliğinden oluyorsa `-lAşmA`, biri yapıyorsa `-lAştIrmA` | `globalization` → `küreselleşme`, `privatization` → `özelleştirme` | `optimization` → `optimizasyon` |
| `re-` | %65 | `yeniden X-mA`, `geri X-mA` | `recycling` → `geri dönüşüm`, `reuse` → `yeniden kullanım` | `rehabilitation` → `rehabilitasyon` |
| `auto-, self-` | %50 | `öz X`, `kendi kendine X-mA`, `özdevinimli` | `autonomous` → `özerk`, `self-efficacy` → `öz yeterlik` | `automation` → `otomasyon` |
| `endo-, intra-, in-` | %24 | `iç X`, `X içi` | `intracellular` → `hücre içi` | `intravenous` → `intravenöz` |
| `-ism` | %49 | `-CIlIk`: `gerçek-çilik`; yerleşmiş alıntı `-izm` | `realism` → `gerçekçilik` | `capitalism` → `kapitalizm` |
| `mono-, uni-` | %31 | `tek X-lI`, `tek X` | `univariate` → `tek değişkenli` | `monolithic` → `monolitik` |
| `equi-, iso-, homo-` | %12 | `eş X`, `eş X-lI`, `X-dAş` | `equivalent` → `eş değer`, `isomorphism` → `eşbiçimlilik` | `isotherm` → `izoterm` |
| `-logy, -logical` | %5 | `-bilim`, `bilimi`; sıfatı `-bilimsel` | `phenomenology` → `olgubilim` | `technology` → `teknoloji`, `biology` → `biyoloji` |
| `micro-, mini-, nano-` | %1 | `mikro X`, `mini X`, `nano X`; `küçük X`, `X-CIk` | `nanoparticle` → `nanoparçacık` | `microscope` → `mikroskop` |
| `eco-, bio-, geo-` | %1 | `eko-`, `biyo-`, `jeo-` alıntı kalır; `çevre`, `canlı`, `yer` ile tamlama kurulur | — | `biochemical` → `biyokimyasal` |
| `poly-` | %7 | alıntı kalır: `polimer`; geometride ve gündelik kavramda `çok X` | — | `polymer` → `polimer` |
| `hypo-` | %0 | tıpta alıntı kalır: `hipoksi`; gündelik kavramda `düşük X` | — | `hypoxia` → `hipoksi` |

57 ögenin tamamı: `python scripts/sozluk.py oge -ization`, bir sözcüğü çözmek için `oge interoperability`.

## Sınama

Ölçütler ISO 704'ün terim kurma ilkelerinden uyarlandı.

1. **Saydam mı?** Alanı bilen okur tanımı görmeden ne olduğunu sezebiliyor mu?
2. **Tutarlı mı?** Aynı baş sözcüğü taşıyan öteki terimlerle aynı kalıpta mı? `terim` çıktısındaki "Aynı baş sözcükle kurulanlar" satırına bak.
3. **Kavrama uygun mu?** İşlemi sonuçla, aygıtı kişiyle, kendiliğinden olanı yapılanla karıştırmıyor mu? Kötü bir çağrışımı var mı?
4. **Kısa mı?** Cümlede üç kez geçince okunuyor mu?
5. **Türetilebiliyor mu?** Eylemi, sıfatı ve özellik adı gerekecekse kuruluyor mu (`yakınsamak`, `yakınsak`, `yakınsaklık`)?
6. **Karışmıyor mu?** Başka bir sözcüğün çekimli biçimiyle ya da belgedeki başka bir terimle aynı okunmuyor mu? `turet` eş yazımlıyı işaretler.

## Çözülmüş örnekler

**`Validation` ve `verification`.** Tezler `validation` için `validasyon` (%48), `doğrulama` (%31) ve `geçerlilik` (%22), `verification` için `doğrulama` (%69) yazmış. İki kavram aynı belgede geçiyorsa ikisine birden `doğrulama` denmez. `Verification` → `doğrulama`, `validation` → `geçerlilik sınaması` ya da `geçerleme` (derlemde seyrek, 16 kez). İlk geçişte ikisi de tanımlanır.

**`Interoperability`.** Tabloda yok. `-ability` ögesi `-(y)Abilirlik` yolunu doğru gösterir, `inter-` için verilen `X-lAr arası` ise kavrama uymaz: anlatılan, sistemlerin birlikte çalışabilmesidir. Karşılık kurmadan önce kuruma bakılır. Devletin 2005 tarihli rehberinin adı *Birlikte Çalışabilirlik Esasları Rehberi*dir ([İTÜ CBS 2007 bildirisi](https://web.itu.edu.tr/tahsin/CBS2007/bildiri/S_20.pdf)). Terim `birlikte çalışabilirlik`tir.

**`Scalability`.** Kavram ölçülebilir bir özelliktir. `Ölçeklemek`, edilgeni `ölçeklenmek`, `-(y)AbilIr`, `-lIk`. `terim` sonucu doğrular: `ölçeklenebilirlik`, %88'i.

**`Overfitting`.** Bir açık çeviri projesinde `aşırı öğrenme` diye geçiyor. Sözcüğü sözcüğüne `aşırı uydurma` olurdu, `uydurma` ise `yalan` çağrıştırır ve sınamadan kalır.

**`Uncertainty quantification`.** Tabloda yalnız `belirsizliğin nicelendirilmesi` var, derlemde iki kez. Parçalardan `belirsizlik tayini`, `belirsizlik miktar tayini`, `belirsizlik nicelleştirmesi` çıkar. `Tayin` kimya tezlerinden gelir ve bir maddenin miktarını ölçmektir. Burada yapılan, belirsizliği sayıya dökmektir. Makalelerde `nicelleştirme` de `nicelendirme` de geçiyor. Birini seç, ilk geçişte özgün terimi ayraçta ver, sonuna kadar onda kal.

**`Station keeping`.** Tabloda tek tanığı var: `pozisyon koruma`, bir tez cümlesi. Bir cümle yerleşikliği göstermez. `Keep` tezlerde `tutmak`, `-ing` işlem adı kurduğu için `-mA`: `istasyon tutma`. Aday listesindeki `durak tutma` ve `gar tutma` başka alanın sözcüğüdür. Derlemde tanığı olmadığı için `istasyon tutma` da öneridir, alanın yazarları başka bir ad kullanıyorsa o geçer.

**`Surrogate model`.** Tezlerde `vekil model` (4 cümle) ve `temsilî model` (2) geçiyor. Sayılar küçük, iki karşılık da yaşıyor. Kavram pahalı modelin yerine geçen ucuz modeldir, `vekil` bunu tek sözcükle anlatır. Model birinin vekili için kurulmadı, modelin kendisi vekildir. Bu yüzden iyelik eki gelmez: `vekil modeli` değil `vekil model`.

**`Detumbling`.** Uydunun fırlatmadan sonraki denetimsiz dönmesini durdurma işlemi. Tabloda yok. İşlem olduğu için `-mA`, durdurulan şey dönme olduğu için ad tamlaması yerine nesneli bir öbek gerekir: `dönmeyi sönümleme`, kısaltılırsa `dönü sönümleme`. İkisi de öneridir, alanın yazarları başka bir ad kullanıyorsa o geçer.

## Metne girişi

Yazma kipinde, ilk geçişte tanım ve özgün terim verilir, sonra yalnız Türkçesi kullanılır:

> Uydunun fırlatmadan sonraki denetimsiz dönmesini durdurma işlemine bu raporda *dönü sönümleme* (İng. *detumbling*) dendi. Dönü sönümleme 40 dakika sürdü.

- Kurduğun terimi yerleşikmiş gibi yazma. `Dendi`, `adı verildi`, `önerilen karşılık` statüyü açık tutar.
- Başlıkta ve özette önerilmiş terim tek başına kalmaz, özgün terimle birlikte geçer.
- Düzenleme kipinde yeni terim metne girmez. Önerin varsa metnin dışındaki kısa nota yazılır.
- Bir belgede bir kavramın bir adı olur. İki karşılık arasında gidip gelmek yanlış seçilmiş bir terimden daha çok yorar.

## Kaçınılacaklar

- **Parça parça çeviri.** `State of the art` `sanatın durumu` değil, `bugünkü düzey`dir. Tamlama kurucu deyimi tanımaz, bu terim için o da `sanat durumu` önerir. `Trade-off` tezlerde `ödünleşim`.
- **Ek zinciri.** `Kurulabilirliğinin kolaylaştırılabilirliği` bir terim değil, açılmamış bir cümledir. İkiden fazla yapım eki üst üste geldiyse eylemle kur.
- **Her ada `-sAl`.** `Verisel analiz`, `yörüngesel hesap` yerine `veri analizi`, `yörünge hesabı`.
- **Eski sözcüğü diriltmek.** Dîvân'da bulunması bir sözcüğü bugünün terimi yapmaz ([Sözlük](sozluk.md#düzenlerken)).
- **Yaşayan alıntıyı kovmak.** `Program`, `sistem`, `enerji` yerleşiktir.
- **Bellekten "yerleşik karşılığı budur" demek.** Önce `terim` çalıştırılır. Bulunamadıysa bulunamadığı söylenir.

## Sınırlılıklar

- Tez cümleleri 1980–2010 arasındandır, makale anahtar sözcükleri 2026'ya uzanır. Son on yılda doğan terim (derin öğrenme, blokzincir) yalnız anahtar sözcüklerde ve birkaç açık listededir.
- Cümleler otomatik hizalandı. Birkaç kez geçen eşleşmede hata olabilir, `1 makale` ya da `4 tez cümlesi` kanıt olarak zayıftır.
- Sayı kullanımı gösterir, doğruluğu göstermez. Yanlış bir karşılık da yaygın olabilir.
- Alan, özetin otomatik sınıflandırmasından gelir. Elle etiketli özetlerde ilk alanı %63,6, alanlardan birini %84,8 oranında doğru buluyor.
- `turet` ses bilgisine, eke ve benzer terimlerin sayısına bakar, anlama, güzelliğe ve çağrışıma bakmaz. Son sınama insanındır.
- İki sözcüklü terimlerin yaklaşık beşte biri parçalarından kurulamaz (`exchange rate` → `döviz kuru`, `saline solution` → `serum fizyolojik`). Aday listesi boş ya da tuhafsa kavramı tanımlayıp baştan kur.
- Uzay ve havacılık tezi azdır. Bu alanın 240 terimi elle yazılıp derlemde sayıldı: `Türkçesi derlemde 43` satırı terimin İngilizcesiyle eşlenmemiş tanığıdır, `elle eklendi` yazanın derlemde tanığı yoktur. `Gimbal`, `cislunar`, `transponder` hâlâ tabloda yok. Kendi listeni eklemek boşluğu kapatır.

Kaynaklar: Karabacak (2009), Şaş (2020), Zülfikar (1991), Yazıcı (2019), ISO 704, [literatür tabanı](turkce-dil-literaturu.md). Derlem ve lisanslar: [`sozluk/README.md`](../sozluk/README.md).
