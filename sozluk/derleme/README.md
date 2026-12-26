# Kullanım, terim ve türetim katmanını yeniden derlemek

Metinoskop'u kullanmak için bu klasöre gerek yoktur. Buradaki betikler `sozluk/veri/` altındaki on yedi tabloyu üretir: `kullanim`, `esdizim`, `istem`, `sifat-istem`, `ozel-ad`, `taniksiz`, `yakin`, `terimler`, `turetim`, `ekler`, `ogeler`, `niteleyici`, `palet`, `kaliplar`, `tamlama`, `yazim`, `cekim`. Anlam ve köken katmanı `scripts/sozluk-derle.py`'dedir.

Betikler veriyi bir kez kurmak için yazıldı. Deponun testlerine girmez, standart kitaplık dışında araç ister ve ara dosya bırakır.

## Gerekenler

- Python 3.12 ya da üstü: `pip install zeyrek numpy scipy wordfreq`
- [`fast_align`](https://github.com/clab/fast_align) (Apache-2.0), bir C++ derleyicisi
- 8 GB bellek, 7 GB boş disk. 26 Aralık 2026'daki derleme iki çekirdekte yaklaşık iki saat sürdü. En uzun adımlar tez özetlerinin çözümlenmesi ve hizalamadır.

Ham kaynakların adresi ve sürümü [`../kaynaklar.csv`](../kaynaklar.csv) dosyasındadır. İki klasör ortam değişkeniyle verilir:

```bash
export METINOSKOP_HAM=~/metinoskop-ham          # indirilen kaynaklar
export METINOSKOP_IS=~/metinoskop-derleme       # ara dosyalar
```

Kaynakların `METINOSKOP_HAM` içindeki yeri betiklerde açıkça yazar (`yol.HAM+'/v3/yok_ac/yok.en'` gibi). Metinler bu iki klasörden çıkmaz, depoya yalnız sayımlar yazılır.

## Sıra

| Aşama | Betikler | Çıktı |
|---|---|---|
| 1. Derlem | `derlem_kur`, `donem_hazirla`, `trdizin_hazirla`, `ai_hazirla` | tür tür metin, bir satır bir paragraf |
| 2. Çözümleme | `cozum`, `cozum_tez`, `bilinmeyen` | her sözcüğün maddesi, türü, eki |
| 3. Sayım | `say`, `say_tez`, `vektor` | sıklık, eşdizim ve geçtiği biçim, bağlam vektörü |
| 4. Türetim ağı | `ag_kur`, `ag_karar` (elle eleme), `ag_sec`, `ag_derlem`, `verim` | taban ve ek, işleklik |
| 5. Palet | `palet`, `donem2`, `donem3`, `deyim_eylem`, `deyim_sec` | insan–yapay ve dönem oranları |
| 6. Hizalama | `hiza_hazirla`, `hiza_bol`, `fast_align`, `hiza_etiket2`, `obek.cpp`, `alan`, `alan_tez`, `alan_say.cpp` | İngilizce–Türkçe öbek çiftleri ve alanları |
| 7. Terim | `paralel`, `baslik_terim`, `terim_topla`, `terim_hizala`, `terim_sec`, `ozel_ad`, `yuzey_en`, `terim_kur`, `terim_tablo` | terim adayları ve kanıtı |
| 8. Kullanım ve türetim tabloları | `tablo_kullanim`, `tablo_turetim`, `yazim_guncelle`, `tablo_palet` | `sozluk/veri/` |
| 9. Yazım ve çekim katmanı | `belirtec`, `yazim_kur` (`yazim_aday`, `yazim_say`), `cekim_kur` | `yazim.csv`, `cekim.csv` |
| 10. Terim tablosu | `terim_anlam --alan`, `terim_uzay`, `terim_genis 5 --alan`, `terim_yaz`, `yazilis_say`, `yazilis`, `iyelik_denet`, sonra yeniden `terim_yaz` ve `yazilis` | `terimler.tsv.gz` |
| 11. Terimden çıkan tablolar | `ogeler_yaz`, `tablo_yakin`, `tablo_kalip`, `tablo_tamlama`, `tablo_yazim`, `niteleyici_kur` | `sozluk/veri/` |
| 12. Hâl ve özel ad katmanı | `sifat_istem`, `sifat_istem_yaz`, `ozelad_say`, `ozelad_tablo` | `sifat-istem.csv`, `ozel-ad.tsv.gz` |

Sekizinci aşamadan sonrası yaklaşık altı dakika sürer ve belirlenimlidir: aynı ara dosyadan aynı baytlar çıkar. Bir kararı değiştirmek için çoğu zaman bu aşamalar yeter. `tablo_yazim` öteki tabloların yazımını yerinde düzelttiği için zincir ortadan başlatılmaz: sekizinci aşamadan sona kadar koşulur.

- `terim_anlam`: genel tezlerde ezilen, kendi alanında yaşayan anlamı bulur (`yield` → `akma`).
- `terim_uzay`: elle yazılan uzay ve havacılık adaylarını derlemde sayar.
- `terim_genis`: karşılığı dağınık çok sözcüklü terimi, parçaları tek tek tanıklıysa geri alır (`sliding mode control`).
- `yazilis`: özel ad ve kısaltmanın metindeki büyük harfini ekler (`Avrupa Birliği`, `FTIR`). Genel terimi küçük harfe indirir (`baraj gölü`, `benlik saygısı ölçeği`).
- `iyelik_denet`: tamlamanın başı iyelik eki alıyor mu, `ikili_say.cpp` ile derlemden sayar ve düzeltme listesini yazar. Bu yüzden `terim_yaz` iki kez koşar.
- `terim_denet kesik|olumsuz|soyut|mastar`: tablodaki düzenli yanlışları arar, okunacak liste basar. Yeni kaynak eklenince çalıştırın. `yuzey_say.cpp` derlemdeki sözcük biçimlerini sayar.

`yazim_aday` yazım kararlarını denetlemek için TDK Yazım Kılavuzu'nun sözcük listesini `METINOSKOP_HAM/yazim_ref/` altında arar. Liste depoya girmez.

`ozelad_sina` özel ad denetiminin insan metnindeki bulgularını sayar ve örnek yazar, `niteleyici_sina` ardıl niteleyicili terimleri saklayıp motora sorar, `niteleyici_say` elle seçilmiş örnekleri derlemde sayar. `cekim_sina` ad köklerinin, `eylem_sina` eylemlerin kuralla kurulan biçimini derlemdeki sayılarla karşılaştırır ve ayrılanları listeler. Liste okunup `cekim_kur`'daki kararlara dönüştürüldü.

Türetme motorunun geriye dönük sınaması: `python turet_sina.py` (tek sözcüklü terimler) ve `python tablo_tamlama.py --sina` (iki ve üç sözcüklü terimler). Gerçek bir terim kendi sayımından çıkarılır, motorun onu kaçıncı sırada önerdiğine bakılır.

## Elle verilen kararlar

- `elle/ekler_elle.csv`: 74 yapım ekinin tabanı, işlevi, sınırı.
- `elle/ogeler_elle.csv`: 57 yabancı ögenin yolu ve uyarısı.
- `elle/turetim_elle.csv`: sözlükte ya da terim tablosunda bulunan, bağı köken kaydından çıkmayan 286 türev (`başlatmak` ← `başlamak`).
- `terim_geri.py`: süzgecin düşürdüğü ama terim kuran sözcükler (`problem`, `gene`, `ground`).
- `ag_karar.py`: biçimi tutan, kökeni tutmayan sözcükler (`üzüm` ≠ `üz-` + `-(I)m`).
- `tablo_turetim.py` › `ELLE`: köken metninde açık olup kurala uymayan tabanlar (`yüzey` ← `yüz`).
- `terim_duzelt.py`: yanlış yazılmış anahtar sözcükler, yarım kalan deyimler (`obtain` → `elde etmek`), ayıklanan satırlar.
- `terim_anlam.py` › `KOTU`, `ELLE_AL`: alana özgü anlam adaylarından elenenler ve alınanlar.
- `elle/uzay_elle.csv`: 240 uzay ve havacılık adayı, derlemde aranan deseniyle. `yerlesik` sütununda `e` olan, tanığı bulunmasa da alınır ve öyle işaretlenir.
- `elle/yazim_elle.txt`, `elle/yazim_ayri.txt`: ikinci yazım ve sık yanlış → TDK yazımı. Sol taraftaki `_` boşluktur (`bir_çok→birçok`).
- `niteleyici_kur.py`: `X-based` türünden 62 İngilizce niteleyicinin Türkçe kuruluşları ve tabloda tanığı olmayanların örneği.
- `sifat_istem_yaz.py`: tümleç alan sıfat, ad ve ilgeçler, sayımda en sık geçen örneklerinden seçilmiş örnekleri.
- `ozelad_tablo.py` › `ELLE`: derlemde bulunmayan 36 adın okunuşu.
- `cekim_kur.py`: ses davranışı eklenen ve çıkarılan kökler, iki biçimi de yaşayanlar.
- `say.py` › `YANLIS`, `tablo_kullanim.py` › `KOTU`, `OZNE`, `TUMCEDEN`: çözümleyicinin yanıldığı sözcükler, özne olup nesne sanılan adlar, derece bildirmeyen belirteçler.

Bir satırı düzeltecekseniz `sozluk/veri/` içindeki tabloyu değil bu dosyaları değiştirin, sonra sekizinci aşamadan sona kadar çalıştırın.
