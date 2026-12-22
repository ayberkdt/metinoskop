# Metinoskop sözlük verisi

Bu klasör `scripts/sozluk.py`'nin okuduğu veriyi tutar. Kullanım ve düzenlemedeki sınırı [`references/sozluk.md`](../references/sozluk.md) dosyasındadır.

| Yol | İçerik |
|---|---|
| `kaynaklar.csv` | Her kaynağın adı, lisansı, adresi, okunma tarihi, ham dosyanın SHA-256 özeti (ilk 16 hane), atfı ve yapılan değişiklik |
| `LISANSLAR.md` | Kaynak lisanslarının gerektirdiği atıf ve bildirimler |
| `veri/turkce.tsv.gz` | 22.996 çağdaş Türkçe madde: tür, çekim, İngilizce anlam, eş ve zıt anlamlı, başka yazım, köken dili, köken, Zipf sıklığı |
| `veri/tarihsel.tsv.gz` | 12.896 tarihsel biçim: dil kodu, özgün yazı, çeviriyazı, anlam |
| `veri/osmanlica.tsv.gz`, `veri/ana-turkce.tsv` | Osmanlı Türkçesi (2.501) ve Ana Türkçe (260) maddeleri |
| `veri/dlt.csv` | Dîvânu Lugâti't-Türk seçkisi, 760 kayıt (sekiz makaleden) |
| `veri/turk-dilleri.tsv.gz` | 254 temel kavramın 32 Türk dilindeki karşılığı ve kökdeşlik sınıfı |
| `veri/macarca.tsv` | Macarcadaki 512 Batı Eski Türkçesi alıntısı |
| `veri/kokler.tsv.gz` | 29.180 kök: tür ve köke bağlı ses davranışı |
| `web/sablon.html` | Tarayıcı sürümünün şablonu; veri `sozluk.py web` ile eklenir |

## Yeniden üretmek

Ham dosyalar depoda tutulmaz. `kaynaklar.csv`'deki adreslerden indirilir, sonra:

```bash
python scripts/sozluk-derle.py --help
python scripts/sozluk.py --self-test
```

Çıktı belirlenimlidir: aynı ham dosya aynı `.gz` baytlarını verir.

## `dlt.csv` alanları

`madde`, `anlam` (kısa ve yeniden yazılmış), `alan`, `dlt_yeri`, `yayin`, `guncel` (bugünkü biçim), `bilimsel_ad` (bitkilerde, makale yazarının belirlemesi), `kaynak` (`kaynaklar.csv` kimliği), `dogrulama` (`aktarım denetlendi` ya da `yalnız makale`).

`dlt_yeri` makalenin verdiği biçimde durur, çünkü makaleler ayrı yayınlara gönderir:

| Biçim | Anlamı | `yayin` |
|---|---|---|
| `I:68` | cilt ve sayfa | Atalay |
| `30/16` | makalenin yayına gönderirken verdiği iki sayı. Yazmanın sayfası ve satırı olarak okunur (çıkarım). | Ercilasun–Akkoyunlu |
| `dizin 743` | yayının dizin sayfası. Makaleler yalnız sayfa sayısı verir, sayfalar maddeyle birlikte alfabetik arttığı için dizin sayıldı (çıkarım). | Ercilasun–Akkoyunlu |
| `107-4` | makalede yazıldığı biçimiyle sayfa ve satır. Hangi yayının sayfası olduğu makalede açıkça söylenmiyor. | makaledeki sayfa-satır |
| `—` | okunan metinde yer yok (28 kayıt) | |

Kayıt eklerken: madde, anlam ve yer görülen bir yayından alınır, anlam kendi sözünüzle yazılır, sözlük maddesi olduğu gibi kopyalanmaz. Atalay çevirisinin cümleleri 2035 sonuna kadar korunmaktadır.
