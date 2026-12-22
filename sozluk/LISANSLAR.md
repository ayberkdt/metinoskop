# Sözlük verisinin lisansları

Metinoskop'un metni ve kodu CC BY 4.0'dır (kök dizindeki `LICENSE`). `sozluk/veri/` altındaki dosyalar bunun dışındadır ve aşağıdaki lisanslarla dağıtılır. Veriyi yeniden dağıtan ya da uyarlayan, ilgili satırın koşuluna uyar. Kaynak kimlikleri, adresler ve ham dosya özetleri `kaynaklar.csv`'dedir.

| Dosya | Lisans | Atıf | Değişiklik |
|---|---|---|---|
| `turkce.tsv.gz`, `tarihsel.tsv.gz` | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.tr) | Wiktionary katkıcıları, https://en.wiktionary.org; çıkarım Kaikki.org ve wiktextract; derleme njand/wiktionary-to-kindle. `zipf` sütunu: wordfreq (Robyn Speer), CC BY-SA 4.0 | Türkçe maddeler seçildi, alanlara ayrıldı, tür ve dil adları Türkçeleştirildi, tarihsel biçimler köken metninden ayıklandı |
| `osmanlica.tsv.gz`, `ana-turkce.tsv` | CC BY-SA 4.0 | Wiktionary katkıcıları; derleme Vuizur/Wiktionary-Dictionaries | Alanlara ayrıldı |
| `turk-dilleri.tsv.gz` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.tr) | Savelyev A. ve Robbeets M. (2020), *Journal of Language Evolution* 5(1), 39–53; CLDF paketi lexibank/savelyevturkic | Dil adları Türkçeleştirildi, Türkçe karşılık bugünkü yazıma aktarıldı |
| `macarca.tsv` | CC BY 4.0 | Róna-Tas A. ve Berta Á. (2011), *West Old Turkic*, Harrassowitz; CLDF paketi loanwordbank/ronataswestoldturkic | Dört alan seçildi |
| `kokler.tsv.gz` | [Apache-2.0](lisanslar/Apache-2.0.txt) | Zemberek-NLP, Ahmet A. Akın ve katkıcılar, https://github.com/ahmetaa/zemberek-nlp | Kök, tür ve ses özellikleri seçildi, adları Türkçeleştirildi |
| `dlt.csv` | CC BY 4.0 | Metinoskop; olgular Yıldırım ve Çifci (2012), Çakmak (2015, 2018), Özden (2018), Debreli (2020), Hamişoğlu (2023), Güvenen (2024) ile Yılmaz Erten ve Demirhan Çavuşoğlu (2026) makalelerinden | Madde, yer ve kısaltılarak yeniden yazılmış anlam |

`sozluk.py web` ile üretilen sayfa bu verinin tamamını içerir. Sayfanın veri bölümü CC BY-SA 4.0 koşuluyla paylaşılır.

`sozluk.py kur` ve `ekle` ile eklenen kaynaklar depoya girmez. KeNet GPL-3.0, Türkçe Vikisözlük CC BY-SA 4.0'dır. Türkçe Vikisözlük'ün bir bölüm tanımı telifli sözlüklerin tanımlarıyla örtüşebilir. Bu yüzden depoda dağıtılmaz, yalnız isteyen kendi bilgisayarına indirir. Telif korumasındaki kendi kopyanız yalnız sizin kullanımınız içindir.
