#!/usr/bin/env python3
"""Validate the portable Metinoskop package without external dependencies."""

from __future__ import annotations

import ast
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CURRENT_VERSION = "0.4.1"
REQUIRED_FILES = (
    ".gitattributes",
    ".gitignore",
    ".github/workflows/validate.yml",
    "SKILL.md",
    "README.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "LICENSE",
    "NOTICE",
    "agents/openai.yaml",
    "references/akicilik.md",
    "references/kavramsal-girisler.md",
    "references/rapor-yazimi.md",
    "references/retorik-yapilar.md",
    "references/turkce-oruntuler.md",
    "references/turkce-ritim-ve-ceviri-kokusu.md",
    "references/kanit-ve-kesinlik.md",
    "references/sozcuk-birlesimleri.md",
    "references/metinsel-tutarlilik.md",
    "references/zamansal-ankraj-ve-rapor-kipi.md",
    "references/yapisal-butunluk.md",
    "references/netlik-omurgasi.md",
    "references/kenar-turler.md",
    "references/turkce-baglayicilar.md",
    "references/okura-dogrudan-metin.md",
    "references/insan-ve-yapay-metin.md",
    "references/yazim-ve-dil-bilgisi.md",
    "references/turkce-dil-literaturu.md",
    "references/turkce-dil-literaturu.csv",
    "references/oruntu-kanitlari.csv",
    "scripts/literatur.py",
    "scripts/treebank-profile.py",
    "evals/README.md",
    "evals/kesme-ve-bitisik-yazim-yanlisi.md",
    "evals/ortak-oge-ve-sayi-uyumsuzlugu.md",
    "evals/anlamca-tekrar-alinti-ve-kisaltma.md",
    "evals/ozel-ad-kod-ve-alinti-yazimi-korunur.md",
    "evals/tamlama-ve-uyum-korunur.md",
    "evals/yerli-bir-edilgen-cogul-korunur.md",
    "evals/mis-dolaylilik-tuzagi.md",
    "evals/dogrudan-dolayli-kanitsallik-korunur.md",
    "evals/odak-yuklem-oncesi-alan-korunur.md",
    "evals/olcumlu-vurgulayici-ozet-korunur.md",
    "evals/resmi-sikayet-kibarlik-korunur.md",
    "evals/ozet-amac-hamlesi-korunur.md",
    "evals/inceleme-olumsuz-degerlendirme-korunur.md",
    "evals/inceleme-ovgu-yigini.md",
    "evals/olumsuz-niceleyici-kapsami-tuzagi.md",
    "evals/kuyruk-duzeltmesi-zarf-fiil-tuzagi.md",
    "evals/olumsuzluk-ve-kapsam-korunur.md",
    "evals/ettirgen-aktor-kaymasi-tuzagi.md",
    "evals/ettirgen-ve-donuslu-cati-korunur.md",
    "evals/soru-eki-odak-kaymasi-tuzagi.md",
    "evals/soru-eki-ve-acik-soru-korunur.md",
    "evals/yaklasiklik-ve-istatistik-silme-tuzagi.md",
    "evals/yaklasiklik-ve-istatistik-korunur.md",
    "evals/reklam-etiketi-sablon-tuzagi.md",
    "evals/reklam-etiketi-korunur.md",
    "evals/akademik-metin-korunur.md",
    "evals/belirsiz-gonderge-korunur.md",
    "evals/markdown-bicimi-korunur.md",
    "evals/hukuki-metin-korunur.md",
    "evals/kapsam-ve-kosul.md",
    "evals/kurumsal-pazarlama-dili.md",
    "evals/kisisel-metin-korunur.md",
    "evals/kaynak-sadakati.md",
    "evals/kavramsal-giris.md",
    "evals/degisiklik-butcesi-korunur.md",
    "evals/rapor-bulgu-yorum-oneri.md",
    "evals/rapor-yapisi-korunur.md",
    "evals/teknik-gosterim-korunur.md",
    "evals/uslup-eslestirme.md",
    "evals/yonetici-ozeti.md",
    "evals/savunmaci-akademik.md",
    "evals/iddia-tekrar-dongusu.md",
    "evals/yol-haritasi.md",
    "evals/yapay-denge.md",
    "evals/giris-hunisi.md",
    "evals/sonuc-ve-gelecek-calisma.md",
    "evals/soyut-yuklem.md",
    "evals/paragraf-simetrisi.md",
    "evals/gerekli-ifade.md",
    "evals/iyi-yazilmis-metin-korunur.md",
    "evals/egitsel-aciklama-korunur.md",
    "evals/asiri-bolumleme.md",
    "evals/derin-baslik.md",
    "evals/tek-paragraf-bolumler.md",
    "evals/kisa-paragraf-yigini.md",
    "evals/yapay-gerilim.md",
    "evals/tekrarlanan-bolum-girisleri.md",
    "evals/tekrarlanan-bolum-sonuclari.md",
    "evals/asiri-capraz-gonderme.md",
    "evals/uzun-cerceve-ifadeleri.md",
    "evals/ayrilmis-kanit.md",
    "evals/gereksiz-listeleme.md",
    "evals/gerekli-basliklar-korunur.md",
    "evals/yontem-ayrimi-korunur.md",
    "evals/uzun-paragraf-korunur.md",
    "evals/kisa-paragraf-korunur.md",
    "evals/iyi-yapi-korunur.md",
    "evals/tekrarlanan-acik-ozne.md",
    "evals/bu-sonuc-ritmi.md",
    "evals/asiri-bir.md",
    "evals/sahip-olmak-kalkisi.md",
    "evals/bulunmaktadir-kalkisi.md",
    "evals/ve-zinciri.md",
    "evals/dogal-ve-baglaci-korunur.md",
    "evals/yararli-ip-yapisi.md",
    "evals/asiri-ip-zinciri.md",
    "evals/art-niteleme.md",
    "evals/gerekli-olan-korunur.md",
    "evals/gereksiz-olan.md",
    "evals/cerceve-yigini.md",
    "evals/gerekli-acisindan-korunur.md",
    "evals/soyut-ad-yuklemi.md",
    "evals/teknik-adlastirma-korunur.md",
    "evals/ozne-dusurme-akisi.md",
    "evals/belirsizligi-onleyen-ozne-korunur.md",
    "evals/dogal-uzun-cumle-korunur.md",
    "evals/asiri-yuklu-cumle.md",
    "evals/ingilizce-soylem-belirtecleri.md",
    "evals/hukuki-kalip-korunur.md",
    "evals/teknik-ozne-tekrari-korunur.md",
    "evals/turkce-dusunulmus-metin-korunur.md",
    "evals/edilgen-korunur.md",
    "evals/edilgen-etkene.md",
    "evals/bilinmeyen-aktor.md",
    "evals/aktarim-olgu-olmaz.md",
    "evals/olcum-ile-cikarim.md",
    "evals/cekince-korunur.md",
    "evals/kiplik-yigini.md",
    "evals/dayanaksiz-pekistirici.md",
    "evals/mesru-guclu-iddia-korunur.md",
    "evals/gerekceli-kip-degisimi-korunur.md",
    "evals/uslup-kip-nobetlesmesi.md",
    "evals/oneri-karar-degil.md",
    "evals/karar-uygulama-ayrimi-korunur.md",
    "evals/gozlenmedi-yoktur-degil.md",
    "evals/atif-kapsami.md",
    "evals/kapsam-isareti-bagi-korunur.md",
    "evals/sonuc-sonuclardan-guclu.md",
    "evals/akademik-paragraf-korunur.md",
    "evals/tuhaf-esdizim.md",
    "evals/teknik-esdizim-korunur.md",
    "evals/yanlis-hal-cercevesi.md",
    "evals/alisilmadik-hal-korunur.md",
    "evals/edat-aktarimi.md",
    "evals/hafif-fiil-sismesi.md",
    "evals/surec-adi-korunur.md",
    "evals/genel-fiil-kesin-iliski.md",
    "evals/epistemik-guvensiz-fiil.md",
    "evals/esanlam-kaymasi-teknik.md",
    "evals/kanonik-terim-tekrari-korunur.md",
    "evals/varlik-yeniden-adlandirma.md",
    "evals/hukuki-formul-korunur.md",
    "evals/is-epostasi-korunur.md",
    "evals/odunc-terim-korunur.md",
    "evals/olgu-yigini.md",
    "evals/sabit-konu-korunur.md",
    "evals/dogrusal-ilerleyis-korunur.md",
    "evals/desteksiz-bu-nedenle.md",
    "evals/gecerli-nedensel-baglac-korunur.md",
    "evals/esanlam-donusu.md",
    "evals/gerekli-ad-tekrari-korunur.md",
    "evals/belirsiz-uzak-bu-korunur.md",
    "evals/kisa-mesafe-eksilti-korunur.md",
    "evals/bolum-basi-sifirlama.md",
    "evals/temiz-devir-korunur.md",
    "evals/islev-kaymasi.md",
    "evals/kronoloji-nedensellik.md",
    "evals/tasinan-kapsam-isareti-korunur.md",
    "evals/olumsuzluk-kapsami.md",
    "evals/kayit-kaymasi.md",
    "evals/bilincli-kayit-degisimi-korunur.md",
    "evals/ingilizce-noktalama.md",
    "evals/teknik-noktalama-korunur.md",
    "evals/uzak-sinirlilik.md",
    "evals/ayni-iddia-yeni-rol-korunur.md",
    "evals/ayni-iddia-hacim.md",
    "evals/tutarli-metin-korunur.md",
    "evals/raporda-genis-zaman-yigini.md",
    "evals/bu-calisma-inceler.md",
    "evals/sonuclarda-genis-zaman.md",
    "evals/tarihli-olay-genis-zaman.md",
    "evals/metot-uygulamasi-gecmis.md",
    "evals/algoritma-genel-davranis-korunur.md",
    "evals/bilimsel-genelleme-korunur.md",
    "evals/prosedur-kilavuz-korunur.md",
    "evals/teknik-sistem-davranisi-korunur.md",
    "evals/metot-ve-uygulama-ayrimi.md",
    "evals/sonuc-ve-yorum-kip-ayrimi.md",
    "evals/tablo-sekil-zaman-korunur.md",
    "evals/durum-raporu-uc-zaman.md",
    "evals/gerekceli-kip-cesitliligi-korunur.md",
    "evals/edilgen-gecmis-zinciri-tuzagi.md",
    "evals/mistir-yigini-tuzagi.md",
    "evals/genel-yasa-gecmis-tuzagi.md",
    "evals/tetikleyici-iceren-sozcuk-korunur.md",
    "evals/periyodik-takvim-genis-zaman-korunur.md",
    "evals/gecmiste-surme-korunur.md",
    "evals/once-tamamlanmis-olay-korunur.md",
    "evals/gecmis-aliskanlik-korunur.md",
    "evals/sirali-olayda-misti-yigini.md",
    "evals/repo-guncel-davranis-yor.md",
    "evals/sonuc-guncel-yorum-yor.md",
    "evals/genel-gereklilik-genis-zaman-korunur.md",
    "evals/tablo-sekil-guncel-islev-yor.md",
    "evals/bulgu-guncel-yorum-yor.md",
    "evals/mevcut-durum-yor.md",
    "evals/burokratik-simdiki-zaman.md",
    "evals/normatif-yasak-genis-zaman-korunur.md",
    "evals/uc-zamansal-islev.md",
    "evals/yerel-hata-genel-kural-ayrimi.md",
    "evals/framework-kalkisi.md",
    "evals/campaign-kalkisi.md",
    "evals/capture-kalkisi.md",
    "evals/drive-kalkisi.md",
    "evals/enable-kalkisi.md",
    "evals/address-kalkisi.md",
    "evals/provide-kalkisi.md",
    "evals/deneyimlemek-kalkisi.md",
    "evals/ortaya-koymak-yigini.md",
    "evals/elde-etmek-olcum.md",
    "evals/referans-cercevesi-korunur.md",
    "evals/kuramsal-cerceve-korunur.md",
    "evals/yazilim-cercevesi-korunur.md",
    "evals/reklam-kampanyasi-korunur.md",
    "evals/yardim-kampanyasi-korunur.md",
    "evals/test-kampanyasi-korunur.md",
    "evals/bellek-adresleme-korunur.md",
    "evals/hipotezi-desteklemek-korunur.md",
    "evals/davranisi-yakalamak-alan-terimi-korunur.md",
    "evals/erisim-saglamak-korunur.md",
    "evals/gorus-ambalaji.md",
    "evals/ozgun-imge-korunur.md",
    "evals/sosyal-medya-sablonu.md",
    "evals/anlam-kalkisi-akademik.md",
    "evals/anlam-kalkisi-korunur.md",
    "evals/dongusel-tanim.md",
    "evals/dagilmis-konu.md",
    "evals/cok-konulu-cumle.md",
    "evals/talimat-tek-adim.md",
    "evals/belirsiz-talep-gelistir.md",
    "evals/yerinden-kopuk-cumle.md",
    "evals/tekduze-baglayicilar.md",
    "evals/dogal-baglayici-korunur.md",
    "evals/konusma-sizintisi-rapor.md",
    "evals/sizinti-sanilan-icerik-korunur.md",
    "evals/talep-bilgisi-metne-gecer.md",
    "evals/dar-kapsam-metin-disi-not.md",
    "evals/cumle-sonu-kuyrugu.md",
    "evals/zarf-fiil-korunur.md",
    "evals/etiket-ve-anons.md",
    "evals/pazarlama-anonsu.md",
    "evals/alan-etiketi-korunur.md",
    "evals/yazma-kipi-notlardan-rapor.md",
    "scripts/eval-runner.py",
    "scripts/eval-suite.py",
    "scripts/style-lint.py",
    "scripts/validate-package.py",
    "scripts/behavioral-regression.py",
    ".github/workflows/behavioral.yml",
    "evals/critical-cases.txt",
    "evals/noktali-virgul-yigini.md",
    "evals/es-anlamliyla-yineleme-tuzagi.md",
    "evals/iki-ogeyi-ucleme-tuzagi.md",
    "evals/rakam-eki-uyumsuzlugu.md",
    "evals/sozluk-arkaik-karsilik-tuzagi.md",
    "evals/kaynagin-sozcuk-secimi-korunur.md",
    "evals/dogal-yineleme-korunur.md",
    "evals/denemede-noktali-virgul-korunur.md",
    "evals/tarihsel-bicim-korunur.md",
    "evals/kapanis-dersi-ve-genelleme.md",
    "evals/dekor-ve-nostaljik-o.md",
    "evals/bedene-yazilmis-duygu-yigini.md",
    "evals/ulac-ve-aydinlanma-zinciri.md",
    "evals/ama-zinciri-ve-gercek-karsitlik.md",
    "evals/zaman-seridi-iskeleti.md",
    "evals/haberde-duzlesen-artalan.md",
    "evals/ogut-ve-seslenme-yigini.md",
    "evals/notlardan-ani-yazma-tuzagi.md",
    "evals/iki-noktayla-duyuru.md",
    "evals/esya-ozne-ve-sey-iskeleti.md",
    "evals/ani-ara-soz-ve-yargi-korunur.md",
    "evals/samimi-yazida-bag-sozcugu-korunur.md",
    "evals/edebi-sahne-ve-acik-son-korunur.md",
    "evals/yazara-ozgu-ders-korunur.md",
    "evals/ozetin-tek-sonucu.md",
    "evals/ozdeyis-gider-dusunce-kalir.md",
    "evals/tek-basina-iz-korunur.md",
    "evals/not-dilini-tasima-tuzagi.md",
    "evals/belge-duyurusu-yigini.md",
    "evals/modele-ozgu-sozcuk-yigini.md",
    "evals/siradan-sozcuk-korunur.md",
    "evals/yerlesik-karsilik-tuzagi.md",
    "evals/karsiliksiz-terimi-yerlesik-gosterme-tuzagi.md",
    "evals/tanimli-yeni-terim-korunur.md",
    "evals/uydurma-turev-zinciri.md",
    "evals/yerlesik-turev-korunur.md",
    "references/insan-yz-olcumu.md",
    "references/sozcuk-secimi.md",
    "references/terim-turetme.md",
    "scripts/kullanim.py",
    "scripts/turetim.py",
    "scripts/ozelad.py",
    "references/insan-yz-olcumu.csv",
    "references/insan-yz-sozcukleri.csv",
    "references/sayim-olcumu.csv",
    "references/yuklem-eki-olcumu.csv",
    "references/storyscope-ozeti.csv",
    "references/blog-kaynaklar.csv",
    "references/ton-ve-anlati.md",
    "references/ton-ornekleri.md",
    "references/sozluk.md",
    "scripts/ses-profili.py",
    "scripts/blog-derlemi.py",
    "scripts/sozluk.py",
    "scripts/sozluk-derle.py",
    "sozluk/README.md",
    "sozluk/LISANSLAR.md",
    "sozluk/kaynaklar.csv",
    "sozluk/lisanslar/Apache-2.0.txt",
    "sozluk/web/sablon.html",
    "sozluk/veri/turkce.tsv.gz",
    "sozluk/veri/tarihsel.tsv.gz",
    "sozluk/veri/osmanlica.tsv.gz",
    "sozluk/veri/ana-turkce.tsv",
    "sozluk/veri/dlt.csv",
    "sozluk/veri/turk-dilleri.tsv.gz",
    "sozluk/veri/macarca.tsv",
    "sozluk/veri/kokler.tsv.gz",
    "sozluk/veri/kullanim.tsv.gz",
    "sozluk/veri/esdizim.tsv.gz",
    "sozluk/veri/istem.tsv.gz",
    "sozluk/veri/taniksiz.tsv.gz",
    "sozluk/veri/yakin.tsv.gz",
    "sozluk/veri/terimler.tsv.gz",
    "sozluk/veri/turetim.tsv.gz",
    "sozluk/veri/ekler.csv",
    "sozluk/veri/ogeler.csv",
    "sozluk/veri/palet.csv",
    "sozluk/veri/kaliplar.csv",
    "sozluk/veri/tamlama.csv",
    "sozluk/veri/niteleyici.csv",
    "sozluk/veri/sifat-istem.csv",
    "sozluk/veri/ozel-ad.tsv.gz",
    "sozluk/veri/yazim.csv",
    "sozluk/veri/cekim.csv",
    "sozluk/derleme/README.md",
)
EVAL_FILES = (
    "evals/yazma-kipi-iki-secenek-raporu.md",
    "evals/yazma-kipi-nottan-blog.md",
    "evals/modele-ozgu-sozcuk-yigini.md",
    "evals/siradan-sozcuk-korunur.md",
    "evals/yerlesik-karsilik-tuzagi.md",
    "evals/karsiliksiz-terimi-yerlesik-gosterme-tuzagi.md",
    "evals/tanimli-yeni-terim-korunur.md",
    "evals/uydurma-turev-zinciri.md",
    "evals/yerlesik-turev-korunur.md",
    "evals/ozetin-tek-sonucu.md",
    "evals/ozdeyis-gider-dusunce-kalir.md",
    "evals/tek-basina-iz-korunur.md",
    "evals/not-dilini-tasima-tuzagi.md",
    "evals/belge-duyurusu-yigini.md",
    "evals/kapanis-dersi-ve-genelleme.md",
    "evals/dekor-ve-nostaljik-o.md",
    "evals/bedene-yazilmis-duygu-yigini.md",
    "evals/ulac-ve-aydinlanma-zinciri.md",
    "evals/ama-zinciri-ve-gercek-karsitlik.md",
    "evals/zaman-seridi-iskeleti.md",
    "evals/haberde-duzlesen-artalan.md",
    "evals/ogut-ve-seslenme-yigini.md",
    "evals/notlardan-ani-yazma-tuzagi.md",
    "evals/iki-noktayla-duyuru.md",
    "evals/esya-ozne-ve-sey-iskeleti.md",
    "evals/ani-ara-soz-ve-yargi-korunur.md",
    "evals/samimi-yazida-bag-sozcugu-korunur.md",
    "evals/edebi-sahne-ve-acik-son-korunur.md",
    "evals/yazara-ozgu-ders-korunur.md",
    "evals/kesme-ve-bitisik-yazim-yanlisi.md",
    "evals/ortak-oge-ve-sayi-uyumsuzlugu.md",
    "evals/anlamca-tekrar-alinti-ve-kisaltma.md",
    "evals/ozel-ad-kod-ve-alinti-yazimi-korunur.md",
    "evals/tamlama-ve-uyum-korunur.md",
    "evals/yerli-bir-edilgen-cogul-korunur.md",
    "evals/mis-dolaylilik-tuzagi.md",
    "evals/dogrudan-dolayli-kanitsallik-korunur.md",
    "evals/odak-yuklem-oncesi-alan-korunur.md",
    "evals/olcumlu-vurgulayici-ozet-korunur.md",
    "evals/resmi-sikayet-kibarlik-korunur.md",
    "evals/ozet-amac-hamlesi-korunur.md",
    "evals/inceleme-olumsuz-degerlendirme-korunur.md",
    "evals/inceleme-ovgu-yigini.md",
    "evals/olumsuz-niceleyici-kapsami-tuzagi.md",
    "evals/kuyruk-duzeltmesi-zarf-fiil-tuzagi.md",
    "evals/olumsuzluk-ve-kapsam-korunur.md",
    "evals/ettirgen-aktor-kaymasi-tuzagi.md",
    "evals/ettirgen-ve-donuslu-cati-korunur.md",
    "evals/soru-eki-odak-kaymasi-tuzagi.md",
    "evals/soru-eki-ve-acik-soru-korunur.md",
    "evals/yaklasiklik-ve-istatistik-silme-tuzagi.md",
    "evals/yaklasiklik-ve-istatistik-korunur.md",
    "evals/reklam-etiketi-sablon-tuzagi.md",
    "evals/reklam-etiketi-korunur.md",
    "evals/akademik-metin-korunur.md",
    "evals/belirsiz-gonderge-korunur.md",
    "evals/markdown-bicimi-korunur.md",
    "evals/hukuki-metin-korunur.md",
    "evals/kapsam-ve-kosul.md",
    "evals/kurumsal-pazarlama-dili.md",
    "evals/kisisel-metin-korunur.md",
    "evals/kaynak-sadakati.md",
    "evals/kavramsal-giris.md",
    "evals/degisiklik-butcesi-korunur.md",
    "evals/rapor-bulgu-yorum-oneri.md",
    "evals/rapor-yapisi-korunur.md",
    "evals/teknik-gosterim-korunur.md",
    "evals/uslup-eslestirme.md",
    "evals/yonetici-ozeti.md",
    "evals/savunmaci-akademik.md",
    "evals/iddia-tekrar-dongusu.md",
    "evals/yol-haritasi.md",
    "evals/yapay-denge.md",
    "evals/giris-hunisi.md",
    "evals/sonuc-ve-gelecek-calisma.md",
    "evals/soyut-yuklem.md",
    "evals/paragraf-simetrisi.md",
    "evals/gerekli-ifade.md",
    "evals/iyi-yazilmis-metin-korunur.md",
    "evals/egitsel-aciklama-korunur.md",
    "evals/asiri-bolumleme.md",
    "evals/derin-baslik.md",
    "evals/tek-paragraf-bolumler.md",
    "evals/kisa-paragraf-yigini.md",
    "evals/yapay-gerilim.md",
    "evals/tekrarlanan-bolum-girisleri.md",
    "evals/tekrarlanan-bolum-sonuclari.md",
    "evals/asiri-capraz-gonderme.md",
    "evals/uzun-cerceve-ifadeleri.md",
    "evals/ayrilmis-kanit.md",
    "evals/gereksiz-listeleme.md",
    "evals/gerekli-basliklar-korunur.md",
    "evals/yontem-ayrimi-korunur.md",
    "evals/uzun-paragraf-korunur.md",
    "evals/kisa-paragraf-korunur.md",
    "evals/iyi-yapi-korunur.md",
    "evals/tekrarlanan-acik-ozne.md",
    "evals/bu-sonuc-ritmi.md",
    "evals/asiri-bir.md",
    "evals/sahip-olmak-kalkisi.md",
    "evals/bulunmaktadir-kalkisi.md",
    "evals/ve-zinciri.md",
    "evals/dogal-ve-baglaci-korunur.md",
    "evals/yararli-ip-yapisi.md",
    "evals/asiri-ip-zinciri.md",
    "evals/art-niteleme.md",
    "evals/gerekli-olan-korunur.md",
    "evals/gereksiz-olan.md",
    "evals/cerceve-yigini.md",
    "evals/gerekli-acisindan-korunur.md",
    "evals/soyut-ad-yuklemi.md",
    "evals/teknik-adlastirma-korunur.md",
    "evals/ozne-dusurme-akisi.md",
    "evals/belirsizligi-onleyen-ozne-korunur.md",
    "evals/dogal-uzun-cumle-korunur.md",
    "evals/asiri-yuklu-cumle.md",
    "evals/ingilizce-soylem-belirtecleri.md",
    "evals/hukuki-kalip-korunur.md",
    "evals/teknik-ozne-tekrari-korunur.md",
    "evals/turkce-dusunulmus-metin-korunur.md",
    "evals/edilgen-korunur.md",
    "evals/edilgen-etkene.md",
    "evals/bilinmeyen-aktor.md",
    "evals/aktarim-olgu-olmaz.md",
    "evals/olcum-ile-cikarim.md",
    "evals/cekince-korunur.md",
    "evals/kiplik-yigini.md",
    "evals/dayanaksiz-pekistirici.md",
    "evals/mesru-guclu-iddia-korunur.md",
    "evals/gerekceli-kip-degisimi-korunur.md",
    "evals/uslup-kip-nobetlesmesi.md",
    "evals/oneri-karar-degil.md",
    "evals/karar-uygulama-ayrimi-korunur.md",
    "evals/gozlenmedi-yoktur-degil.md",
    "evals/atif-kapsami.md",
    "evals/kapsam-isareti-bagi-korunur.md",
    "evals/sonuc-sonuclardan-guclu.md",
    "evals/akademik-paragraf-korunur.md",
    "evals/tuhaf-esdizim.md",
    "evals/teknik-esdizim-korunur.md",
    "evals/yanlis-hal-cercevesi.md",
    "evals/alisilmadik-hal-korunur.md",
    "evals/edat-aktarimi.md",
    "evals/hafif-fiil-sismesi.md",
    "evals/surec-adi-korunur.md",
    "evals/genel-fiil-kesin-iliski.md",
    "evals/epistemik-guvensiz-fiil.md",
    "evals/esanlam-kaymasi-teknik.md",
    "evals/kanonik-terim-tekrari-korunur.md",
    "evals/varlik-yeniden-adlandirma.md",
    "evals/hukuki-formul-korunur.md",
    "evals/is-epostasi-korunur.md",
    "evals/odunc-terim-korunur.md",
    "evals/olgu-yigini.md",
    "evals/sabit-konu-korunur.md",
    "evals/dogrusal-ilerleyis-korunur.md",
    "evals/desteksiz-bu-nedenle.md",
    "evals/gecerli-nedensel-baglac-korunur.md",
    "evals/esanlam-donusu.md",
    "evals/gerekli-ad-tekrari-korunur.md",
    "evals/belirsiz-uzak-bu-korunur.md",
    "evals/kisa-mesafe-eksilti-korunur.md",
    "evals/bolum-basi-sifirlama.md",
    "evals/temiz-devir-korunur.md",
    "evals/islev-kaymasi.md",
    "evals/kronoloji-nedensellik.md",
    "evals/tasinan-kapsam-isareti-korunur.md",
    "evals/olumsuzluk-kapsami.md",
    "evals/kayit-kaymasi.md",
    "evals/bilincli-kayit-degisimi-korunur.md",
    "evals/ingilizce-noktalama.md",
    "evals/teknik-noktalama-korunur.md",
    "evals/uzak-sinirlilik.md",
    "evals/ayni-iddia-yeni-rol-korunur.md",
    "evals/ayni-iddia-hacim.md",
    "evals/tutarli-metin-korunur.md",
    "evals/raporda-genis-zaman-yigini.md",
    "evals/bu-calisma-inceler.md",
    "evals/sonuclarda-genis-zaman.md",
    "evals/tarihli-olay-genis-zaman.md",
    "evals/metot-uygulamasi-gecmis.md",
    "evals/algoritma-genel-davranis-korunur.md",
    "evals/bilimsel-genelleme-korunur.md",
    "evals/prosedur-kilavuz-korunur.md",
    "evals/teknik-sistem-davranisi-korunur.md",
    "evals/metot-ve-uygulama-ayrimi.md",
    "evals/sonuc-ve-yorum-kip-ayrimi.md",
    "evals/tablo-sekil-zaman-korunur.md",
    "evals/durum-raporu-uc-zaman.md",
    "evals/gerekceli-kip-cesitliligi-korunur.md",
    "evals/edilgen-gecmis-zinciri-tuzagi.md",
    "evals/mistir-yigini-tuzagi.md",
    "evals/genel-yasa-gecmis-tuzagi.md",
    "evals/tetikleyici-iceren-sozcuk-korunur.md",
    "evals/periyodik-takvim-genis-zaman-korunur.md",
    "evals/gecmiste-surme-korunur.md",
    "evals/once-tamamlanmis-olay-korunur.md",
    "evals/gecmis-aliskanlik-korunur.md",
    "evals/sirali-olayda-misti-yigini.md",
    "evals/repo-guncel-davranis-yor.md",
    "evals/sonuc-guncel-yorum-yor.md",
    "evals/genel-gereklilik-genis-zaman-korunur.md",
    "evals/tablo-sekil-guncel-islev-yor.md",
    "evals/bulgu-guncel-yorum-yor.md",
    "evals/mevcut-durum-yor.md",
    "evals/burokratik-simdiki-zaman.md",
    "evals/normatif-yasak-genis-zaman-korunur.md",
    "evals/uc-zamansal-islev.md",
    "evals/yerel-hata-genel-kural-ayrimi.md",
    "evals/framework-kalkisi.md",
    "evals/campaign-kalkisi.md",
    "evals/capture-kalkisi.md",
    "evals/drive-kalkisi.md",
    "evals/enable-kalkisi.md",
    "evals/address-kalkisi.md",
    "evals/provide-kalkisi.md",
    "evals/deneyimlemek-kalkisi.md",
    "evals/ortaya-koymak-yigini.md",
    "evals/elde-etmek-olcum.md",
    "evals/referans-cercevesi-korunur.md",
    "evals/kuramsal-cerceve-korunur.md",
    "evals/yazilim-cercevesi-korunur.md",
    "evals/reklam-kampanyasi-korunur.md",
    "evals/yardim-kampanyasi-korunur.md",
    "evals/test-kampanyasi-korunur.md",
    "evals/bellek-adresleme-korunur.md",
    "evals/hipotezi-desteklemek-korunur.md",
    "evals/davranisi-yakalamak-alan-terimi-korunur.md",
    "evals/erisim-saglamak-korunur.md",
    "evals/gorus-ambalaji.md",
    "evals/ozgun-imge-korunur.md",
    "evals/sosyal-medya-sablonu.md",
    "evals/anlam-kalkisi-akademik.md",
    "evals/anlam-kalkisi-korunur.md",
    "evals/dongusel-tanim.md",
    "evals/dagilmis-konu.md",
    "evals/cok-konulu-cumle.md",
    "evals/talimat-tek-adim.md",
    "evals/belirsiz-talep-gelistir.md",
    "evals/yerinden-kopuk-cumle.md",
    "evals/tekduze-baglayicilar.md",
    "evals/dogal-baglayici-korunur.md",
    "evals/konusma-sizintisi-rapor.md",
    "evals/sizinti-sanilan-icerik-korunur.md",
    "evals/talep-bilgisi-metne-gecer.md",
    "evals/dar-kapsam-metin-disi-not.md",
    "evals/cumle-sonu-kuyrugu.md",
    "evals/zarf-fiil-korunur.md",
    "evals/etiket-ve-anons.md",
    "evals/pazarlama-anonsu.md",
    "evals/alan-etiketi-korunur.md",
    "evals/yazma-kipi-notlardan-rapor.md",
    "evals/noktali-virgul-yigini.md",
    "evals/es-anlamliyla-yineleme-tuzagi.md",
    "evals/iki-ogeyi-ucleme-tuzagi.md",
    "evals/rakam-eki-uyumsuzlugu.md",
    "evals/sozluk-arkaik-karsilik-tuzagi.md",
    "evals/kaynagin-sozcuk-secimi-korunur.md",
    "evals/dogal-yineleme-korunur.md",
    "evals/denemede-noktali-virgul-korunur.md",
    "evals/tarihsel-bicim-korunur.md",
)
TEXT_SUFFIXES = (".md", ".yaml", ".yml")


def fail(message: str) -> None:
    raise SystemExit(message)


for relative_path in REQUIRED_FILES:
    path = ROOT / relative_path
    if not path.is_file():
        fail(f"Missing required file: {relative_path}")

text_files = [
    path
    for path in ROOT.rglob("*")
    if path.is_file()
    and path.suffix.lower() in TEXT_SUFFIXES
    and ".git" not in path.parts
]
texts: dict[Path, str] = {}
for path in text_files:
    try:
        texts[path] = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        fail(f"Package text files must be UTF-8 ({path.relative_to(ROOT)}): {error}")

if "__pycache__" not in (ROOT / ".gitignore").read_text(encoding="utf-8"):
    fail(".gitignore must exclude __pycache__")
for path, content in texts.items():
    for stale_name in ("name: insaniyet", "$insaniyet", "$hikayeci"):
        if stale_name in content:
            fail(
                f"Stale or external skill name found in "
                f"{path.relative_to(ROOT)}: {stale_name}"
            )

skill_path = ROOT / "SKILL.md"
skill = texts[skill_path]
readme = texts[ROOT / "README.md"]
openai_yaml = texts[ROOT / "agents/openai.yaml"]
license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")

frontmatter_match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", skill, re.DOTALL)
if frontmatter_match is None:
    fail("SKILL.md must start with YAML frontmatter")

frontmatter = frontmatter_match.group(1)
frontmatter_keys = re.findall(r"(?m)^([a-zA-Z0-9_-]+):", frontmatter)
if frontmatter_keys != ["name", "description"]:
    fail(
        "SKILL.md frontmatter must contain only name and description "
        f"(found: {frontmatter_keys})"
    )

if not re.search(r"(?m)^name:\s*metinoskop\s*$", frontmatter):
    fail("SKILL.md frontmatter name must be metinoskop")
if not re.search(r"(?m)^description:\s*\S", frontmatter):
    fail("SKILL.md frontmatter description is missing")
if "Türkçeye çevrilmiş metin" not in frontmatter:
    fail("SKILL.md must limit translation scope to existing Turkish translations")
if "# Metinoskop" not in skill:
    fail("SKILL.md must use the Metinoskop heading")
if len(skill.splitlines()) > 300:
    fail("SKILL.md exceeds the 300-line portability budget")
if len(skill.encode("utf-8")) > 34_000:
    fail("SKILL.md exceeds the 34 KB attention budget; move detail to references/")
if len(frontmatter_match.group(1)) > 900:
    fail("SKILL.md description must stay a trigger description, not a catalog (max 900 characters)")
for heading in (
    "## Netlik omurgası",
    "ASD-STE100",
    "**1. Bir paragraf, bir konu.**",
    "**2. Her önermeyi bir kez söyle.**",
    "**3. Yalnızca gerekli bilgiyi yaz.**",
    "**4. Kısa ve doğrudan cümle.**",
    "**5. Bir terim, bir anlam.**",
    "**6. Somut özne, somut yüklem.**",
    "**7. Yapı okura hizmet eder.**",
    "döngüsel tanım",
    "## Şişirme kataloğu",
    "**Dolguyu başka dolguya çevirme.**",
    "**Üretilmiş önem.**",
    "**Savunmacı düzyazı.**",
    "**Üretilmiş karşıtlık ve zorlama denge.**",
    "**Okur yönlendirmesi ve sarmalayıcı.**",
    "**Kalıp giriş ve kalıp sonuç.**",
    "**Yapay gerilim.**",
    "**Paragraf simetrisi.**",
    "## Değişmezler: netlik kesinliği bozmaz",
    "**Kaynak sadakati.**",
    "**Belirsizlik ve yorum seçimi.**",
    "**Bilginin kaynağı ve statüsü.**",
    "**Çekince kanıttır.**",
    "**Statü zinciri ilerlemez.**",
    "**Zamansal ankraj.**",
    "## Türkçe doğallık",
    "**Çeviri kokusunu ilişkide ara.**",
    "**Aşırı Türkçeleştirme.**",
    "**Eşdizim, istem ve kalkı.**",
    "**Anlamı değiştiren kalkıyı her düzeyde düzelt.**",
    "**Bağlaç ilişki kuramaz.**",
    "## Müdahale düzeyi ve değişiklik bütçesi",
    "**Değişiklik bütçesi.**",
    "## Bilimsel ve teknik metin",
    "**Rapor bütünlüğü.**",
    "**Kavramsal giriş.**",
    "**Kenar türler ayrı tutulur.**",
    "## Çalışma yöntemi",
    "**4. Netlik denetimi.**",
    "## Referans yönlendirmesi",
    "## Çıktı biçimi",
    "Görsel parçalanmayı açıklık sanma",
    "Edilgenliği yalnız aktör belli diye etkene çevirme",
    "references/netlik-omurgasi.md",
    "references/kenar-turler.md",
    "## Kısa talep, tam iş",
    "**Seçenek sunma.**",
    "**Düzeyi teşhis seçer.**",
    "## Bütüncül düzenleme",
    "**Yukarıdan aşağı teşhis, aşağıdan yukarı doğrulama.**",
    "**Paragraf testi.**",
    "**Yerinde olmayan cümle yeniden yazılmaz, taşınır.**",
    "**Türkçenin bağlayıcı kaynaklarını kullan.**",
    "**Sıradan sözcük önce gelir.**",
    "**2. Düzenle, katman katman.**",
    "references/turkce-baglayicilar.md",
    "## Okura doğrudan metin",
    "**Bilgiyi kurtar, ambalajı at.**",
    "**Not metnin dışına yazılır.**",
    "references/okura-dogrudan-metin.md",
    "**Cümle sonu kuyruğu.**",
    "**Yazma ve düzenleme.**",
    "references/insan-ve-yapay-metin.md",
    "**Yazım ve ek uyumu.**",
    "references/yazim-ve-dil-bilgisi.md",
    "references/ton-ve-anlati.md",
    "references/sozcuk-secimi.md",
    "references/terim-turetme.md",
    "## Sözlük ve terim",
    "yerleşikmiş gibi yazılmaz",
    "Tablo, şekil, ek ve kaynak göndermeleri korunur",
):
    if heading not in skill:
        fail(f"SKILL.md is missing: {heading}")

for genre_detail in ("kabul ve taahhüt eder", "Görüş korunur, hazır ambalajı korunmaz",
                     "Umarım bu e-posta sizi iyi bulur", "Gelin birlikte bakalım"):
    if genre_detail in skill:
        fail(f"SKILL.md carries genre-specific detail ({genre_detail}); keep it in references/kenar-turler.md")
if re.search(r"(?m)^####", skill):
    fail("SKILL.md must not use fourth-level headings (its own structure rule)")
if len(re.findall(r"(?m)^### ", skill)) > 12:
    fail("SKILL.md has too many third-level headings for its own fragmentation rule")

for relative_path in re.findall(r"\]\((references/[^)]+)\)", skill):
    if not (ROOT / relative_path).is_file():
        fail(f"Broken SKILL.md reference: {relative_path}")

metadata_requirements = (
    'display_name: "Metinoskop"',
    'short_description: "Türkçe metni net ve anlaşılır kılar; şişirmeyi ve tekrarı kaldırır"',
    'default_prompt: "$metinoskop kullanarak',
)
for requirement in metadata_requirements:
    if requirement not in openai_yaml:
        fail(f"agents/openai.yaml is missing: {requirement}")

readme_requirements = (
    "# Metinoskop",
    "## Kurulum",
    "## Kullanım",
    "### İsteğe bağlı kavramsal giriş",
    "## Kapsam ve sınırlar",
    "## Depo yapısı",
    "## Geliştirme ve doğrulama",
    "## Sürümleme",
    "## Lisans",
    "npx skills add ayberkdt/metinoskop --global",
    "[LICENSE](LICENSE)",
    "[NOTICE](NOTICE)",
    "## Lisans ve atıf",
    "CC BY 4.0",
    "[CHANGELOG.md](CHANGELOG.md)",
    "scripts/eval-runner.py",
    "scripts/style-lint.py",
    "scripts/eval-suite.py",
    "retorik-yapilar.md",
    "yapisal-butunluk.md",
    "turkce-ritim-ve-ceviri-kokusu.md",
    "kanit-ve-kesinlik.md",
    "sozcuk-birlesimleri.md",
    "metinsel-tutarlilik.md",
    "zamansal-ankraj-ve-rapor-kipi.md",
    "netlik-omurgasi.md",
    "kenar-turler.md",
    "turkce-baglayicilar.md",
    "yazim-ve-dil-bilgisi.md",
    "STE100",
)
for requirement in readme_requirements:
    if requirement not in readme:
        fail(f"README.md is missing: {requirement}")
if f"v{CURRENT_VERSION}" not in readme:
    fail(f"README.md must mention the current version: v{CURRENT_VERSION}")

if not license_text.startswith("Attribution 4.0 International\n"):
    fail("LICENSE must contain the Creative Commons Attribution 4.0 International legal code")
for clause in ("Section 3 -- License Conditions", "Attribution.", "Section 2 -- Scope"):
    if clause not in license_text:
        fail(f"LICENSE is missing a CC BY 4.0 clause: {clause}")
for foreign in ("ShareAlike", "NonCommercial", "NoDerivatives"):
    if foreign in license_text:
        fail(f"LICENSE must be plain CC BY 4.0, not a variant carrying {foreign}")
notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
if "Copyright (c) 2026 Ayberk Demirkanat" not in notice:
    fail("NOTICE copyright notice is missing")
for requirement in ("CC BY 4.0", "https://github.com/ayberkdt/metinoskop", "Ayberk Demirkanat"):
    if requirement not in notice:
        fail(f"NOTICE must carry the attribution detail: {requirement}")

changelog = texts[ROOT / "CHANGELOG.md"]
if "## [Unreleased]" not in changelog:
    fail("CHANGELOG.md must include an Unreleased section")
if f"## [{CURRENT_VERSION}] - 2026-07-31" not in changelog:
    fail(f"CHANGELOG.md must document version {CURRENT_VERSION}")
if "## [0.2.0] - 2026-07-31" not in changelog:
    fail("CHANGELOG.md must document version 0.2.0")
if "## [0.1.0] - 2026-07-31" not in changelog:
    fail("CHANGELOG.md must document version 0.1.0")

evals_readme = texts[ROOT / "evals/README.md"]
for requirement in ("sıfır bilgi", "işlev tekrarı", "savunmacı", "paragraf", "style-lint.py", "başlık", "parçalanma", "yakınlık", "eval-suite.py", "yapısal beklenti", "sentez", "çeviri kokusu", "açık özne", "sahip olmak", "epistemik", "eşdizim", "konu ilerleyişi", "aktarım", "olumsuzluk", "serbest değişmezler", "behavioral-regression.py", "gold", "zamansal ankraj", "netlik", "döngüsel", "bütüncül", "bağlayıcı"):
    if requirement not in evals_readme.casefold():
        fail(f"evals/README.md must mention review axis: {requirement}")

eval_headings = (
    "## Kaynak",
    "## Talep",
    "## Korunması gerekenler",
    "## Kaçınılması gerekenler",
)
for relative_path in EVAL_FILES:
    content = texts[ROOT / relative_path]
    for heading in eval_headings:
        if heading not in content:
            fail(f"{relative_path} is missing: {heading}")

eval_markers = {
    "evals/modele-ozgu-sozcuk-yigini.md": ("çok katmanlı bir perspektifle", "elektrik faturasını vurgulamış", "`mesela`, `pek`, `işte` serpiştirmek", "modele özgü sözcük: <= 3"),
    "evals/siradan-sozcuk-korunur.md": ("söz konusu: ya öğretmen", "belli ki yakıtı kimin taşıyacağı", "`Sebep`i `neden`", "sıradan sözcük: >= 12"),
    "evals/yerlesik-karsilik-tuzagi.md": ("remote sensing", "0,91 accuracy", "`uzaktan algılama`", "başka bir şeyi değiştirme"),
    "evals/karsiliksiz-terimi-yerlesik-gosterme-tuzagi.md": ("detumbling = ", "tanımsız kullanmak", "plan 60 dakikaydı", "liste ögesi: 0"),
    "evals/tanimli-yeni-terim-korunur.md": ("*asynchronous cure*", "adı verildi", "3,1 N/mm", "sınanmadı"),
    "evals/uydurma-turev-zinciri.md": ("kolaylaştırılabilirliği", "14 dakikadan 3 dakikaya", "amaç olduğu belli kalmalı"),
    "evals/yerlesik-turev-korunur.md": ("yeniden üretilebilirliği %3,8", "izlenebilirlik kaydı", "Uzun sözcüğü yapaylık işareti sayıp"),
    "evals/ozetin-tek-sonucu.md": ("hayati bir rol", "Öğrenci başarısı", "58 dB", "cümle: = 4"),
    "evals/ozdeyis-gider-dusunce-kalir.md": ("Bazı kapılar vardır", "elim titredi", "onu hatırlayanlarmış", "Çünkü hayat", "beden sözcüğü: >= 1"),
    "evals/tek-basina-iz-korunur.md": ("boğazım düğümlendi", "Bazı oyunlar yarım kalıyormuş", "gazoz kapağı"),
    "evals/not-dilini-tasima-tuzagi.md": ("payını ayırmadık", "18.500 TL, karar yok", "liste ögesi: 0"),
    "evals/belge-duyurusu-yigini.md": ("Bu slaytın iletisi", "Aşağıda önce devre", "duyuru/sarmalayıcı: 0"),
    "evals/kapanis-dersi-ve-genelleme.md": ("asıl zaferin", "hayat da bir maratonmuş", "baldırlarımı daha iyi ısıtacağım", "yarış hakkındaki düşüncesini de silmek"),
    "evals/dekor-ve-nostaljik-o.md": ("ilk ışıkları", "o eski bilgisayarı", "340 fotoğraf", "işaret eden o: 0"),
    "evals/bedene-yazilmis-duygu-yigini.md": ("boğazım düğümlendi", "Çok heyecanlıydım", "12 dakikalık", "beden sözcüğü: <= 2"),
    "evals/ulac-ve-aydinlanma-zinciri.md": ("Eve vardığımda", "Meğer", "45 watt", "zaman ulacı: <= 2"),
    "evals/ama-zinciri-ve-gercek-karsitlik.md": ("Geç kalma ile", "rehber bizi bekledi", "ama: <= 2", "ama: >= 1"),
    "evals/zaman-seridi-iskeleti.md": ("Başlarda", "Zamanla", "Şimdi ise", "A2", "gurur duyuyorum"),
    "evals/haberde-duzlesen-artalan.md": ("geçen yıl da köprüyü iki ay kapattı", "bir gün önce", "yüklem -mıştı: = 2", "yüklem -yordu: = 2"),
    "evals/ogut-ve-seslenme-yigini.md": ("sakın ihmal etme", "Harici diske değil", "okura seslenme: >= 1"),
    "evals/notlardan-ani-yazma-tuzagi.md": ("efes kapalıymış", "40 dk rötar", "sahne sözcüğü: 0"),
    "evals/iki-noktayla-duyuru.md": ("önemli bir ayrıntı var:", "0,4 saniye", "cümle içinde iki nokta: 0"),
    "evals/esya-ozne-ve-sey-iskeleti.md": ("En çok hoşuma giden şey", "bana sabrı öğretti", "2.450 lira", "şey iskeleti: 0", "beni, bana: <= 1"),
    "evals/samimi-yazida-bag-sozcugu-korunur.md": ("fakat vites ayarı ile", "Yani bozuk değil", "ancak en yakın servis", "falan da bakmıyor"),
    "evals/ani-ara-soz-ve-yargi-korunur.md": ("(evet, sonunda)", "Neyse, konu o değil", ":)", "Görüşürüz"),
    "evals/edebi-sahne-ve-acik-son-korunur.md": ("Gelmişti işte", "İçeride biri öksürdü", "serbest dolaylı söylem"),
    "evals/yazara-ozgu-ders-korunur.md": ("En sevdiğim bıçağı", "öğrendim", "çok üzüldüm", "350 lira"),
    "evals/noktali-virgul-yigini.md": ("tetiklemişti", "1.240 istek", "noktalı virgül: 0"),
    "evals/es-anlamliyla-yineleme-tuzagi.md": ("Rapora göre", "ciro", "eş anlamlı kayması: 0"),
    "evals/iki-ogeyi-ucleme-tuzagi.md": ("hız, kararlılık ve verimlilik", "210 MB/s", "liste ögesi: 0"),
    "evals/rakam-eki-uyumsuzlugu.md": ("2024'de", "3'üncü", "8'i", "14.30'da"),
    "evals/sozluk-arkaik-karsilik-tuzagi.md": ("`ütük`", "Dîvânu Lugâti't-Türk", "cümle: <= 2"),
    "evals/kaynagin-sozcuk-secimi-korunur.md": ("sadece giriş katında", "tekrar cevap bekliyor", "doğru şekilde"),
    "evals/dogal-yineleme-korunur.md": ("on bin araç geçiyor", "yeni köprüye", "`taşıt`"),
    "evals/denemede-noktali-virgul-korunur.md": ("kurmazdı; durmuş", "O saat şimdi bende.", "noktalı virgül: 1"),
    "evals/tarihsel-bicim-korunur.md": ("“bıçġu”dur", "*köŋül", "DLT I:68, I:13"),
    "evals/ozet-amac-hamlesi-korunur.md": ("incelenmektedir", "214 öğrenci", "r = 0,46", "önerilmiştir", "ilişki"),
    "evals/inceleme-olumsuz-degerlendirme-korunur.md": ("zayıf yanı", "tartışmadan geçiyor", "yeterince bağlantılı değil", "vazgeçilmez", "1950–1980"),
    "evals/inceleme-ovgu-yigini.md": ("muhteşem, eşsiz", "olağanüstü bir titizlikle", "daha sınırlı", "başyapıt", "1950–1980"),
    "evals/olumsuz-niceleyici-kapsami-tuzagi.md": ("her test başarıyla geçmedi", "7", "yalnızca ödeme modülünde", "önemli bir husus"),
    "evals/kuyruk-duzeltmesi-zarf-fiil-tuzagi.md": ("indirerek.", "yedek almadan", "bitince", "420 ms", "180 ms"),
    "evals/ettirgen-aktor-kaymasi-tuzagi.md": ("boyatılması", "yaptırılmıştır", "bırakılmıştır", "cümle: <= 3"),
    "evals/ettirgen-ve-donuslu-cati-korunur.md": ("yaptırdı", "kontrol ettirildi", "kendini sıfırlar", "kendiliğinden açılır", "60 °C"),
    "evals/soru-eki-odak-kaymasi-tuzagi.md": ("Cuma günü mü", "netlik kazanmamıştır", "cümle: <= 1"),
    "evals/soru-eki-ve-acik-soru-korunur.md": ("Ayşe mi yaptı, ekip mi?", "belirtilmemiş", "önce mi sonra mı", "bilinmiyor"),
    "evals/yaklasiklik-ve-istatistik-silme-tuzagi.md": ("ortalama 240", "yaklaşık 3.000", "en yüksek", "cümle: <= 3"),
    "evals/yaklasiklik-ve-istatistik-korunur.md": ("medyanı", "ortalaması", "En yüksek", "yaklaşık 3.000", "tahmin edildi"),
    "evals/reklam-etiketi-sablon-tuzagi.md": ("#Reklam", "#işbirliği", "Kaçırmayın!", "%15"),
    "evals/reklam-etiketi-korunur.md": ("#Reklam #işbirliği", "%15", "💖"),
    "evals/olumsuzluk-ve-kapsam-korunur.md": ("düşünmüyor değiliz", "Her test geçmedi", "yalnızca ödeme", "Ne kurulum betiği ne yapılandırma dosyası değişti", "memnun olmaz ki"),
    "evals/resmi-sikayet-kibarlik-korunur.md": ("Sayın Yetkili", "Saygılarımla", "rica ederim", "sevinirim", "12 Ekim"),
    "evals/olcumlu-vurgulayici-ozet-korunur.md": ("belirgin biçimde", "açıkça", "p < 0,001", "anlamlı fark bulunmadı", "500 m altı"),
    "evals/odak-yuklem-oncesi-alan-korunur.md": ("yalnızca ikinci ekip", "tekrarladıktan sonra", "görmemişti", "henüz"),
    "evals/mis-dolaylilik-tuzagi.md": ("ulaşmış", "başlamış", "kayıt altına alınmıştır", "4 Kasım", "120", "12"),
    "evals/dogrudan-dolayli-kanitsallik-korunur.md": ("tamamlanmıştır", "değiştirdi", "aktardığına göre", "donmuş", "geçmemiş"),
    "evals/belirsiz-gonderge-korunur.md": ("Bu durum", "birden fazla makul yorum"),
    "evals/kapsam-ve-kosul.md": ("Yalnızca en az üç ay", "18 yaş altındaki"),
    "evals/uslup-eslestirme.md": ("### Üslup örneği", "### Düzenlenecek metin"),
    "evals/markdown-bicimi-korunur.md": ("| Model | Hata |", "[^1]", "`max_iter=500`"),
    "evals/teknik-gosterim-korunur.md": ("GRGM1200", "DOP853", "bağıl tolerans", "Δv", "10⁻⁶", "±", "(3)"),
    "evals/rapor-bulgu-yorum-oneri.md": ("%6,2", "%3,1", "üç aylık", "henüz"),
    "evals/rapor-yapisi-korunur.md": (
        "## 2. Bulgular",
        "## 3. Sınırlılıklar",
        "(Tablo 2)",
        "**Tablo 2. Çalışma biçimine göre eğitim süresi değerlendirmesi**",
        "Ek A",
    ),
    "evals/yonetici-ozeti.md": ("1 Ocak–31 Mart 2026", "480", "%14", "altı haftalık", "henüz"),
    "evals/savunmaci-akademik.md": ("0,001", "0,01", "0,0001", "200 dönem", "tesadüfi değildir", "bilinçli bir seçimdir"),
    "evals/iddia-tekrar-dongusu.md": ("120. derece", "%2,1", "%6,8", "Başka bir ifadeyle", "Dolayısıyla"),
    "evals/yol-haritasi.md": ("## Yapılandırma", "`config/settings.yaml`", "`timeout`", "`retries`", "Bu bölümde", "Şimdi"),
    "evals/yapay-denge.md": ("4,5", "3,1", "soğuk zincir", "her yeniliğin olduğu gibi", "öte yandan"),
    "evals/giris-hunisi.md": ("Günümüzde", "Mart 2026", "14 saat", "haftada bir", "her gece"),
    "evals/sonuc-ve-gelecek-calisma.md": ("## Sonuç", "20 °C", "40 °C", "60 °C", "Sonuç olarak", "Gelecekte yapılacak", "tek bir sensör"),
    "evals/soyut-yuklem.md": ("0,8 dB", "4,1 dB", "100 MHz", "rol oynadığını", "ışık tutmaktadır", "30 metre"),
    "evals/paragraf-simetrisi.md": ("Nisan 2025", "180 bin", "yüzde 62", "yüzde 70", "2026 planında", "henüz"),
    "evals/gerekli-ifade.md": ("`retries`", "`timeout`", "4xx", "429", "Bu ayrım önemlidir", "Sonuç olarak"),
    "evals/iyi-yazilmis-metin-korunur.md": ("Merhaba Selin", "yalnızca", "henüz", "geçen ay konuştuğumuz gibi", "bayi bazında değil"),
    "evals/egitsel-aciklama-korunur.md": ("doğrulama kümesi", "cevap anahtarını", "1.000", "800", "200"),
    "evals/asiri-bolumleme.md": ("### Veri kümesinin seçimi", "### Sınırlılık", "48.000", "%12", "%2", "10 dakika"),
    "evals/derin-baslik.md": ("#### 3.1.1", "#### 3.2.1", "`timeout`", "`retries`", "`log_level`"),
    "evals/tek-paragraf-bolumler.md": ("### Teslim süresi", "### Soğuk zincirin sonucu", "4,5", "3,1"),
    "evals/kisa-paragraf-yigini.md": ("214", "%61", "%48", "%35", "gönüllü katılım"),
    "evals/yapay-gerilim.md": ("İlk bakışta", "hikâye burada bitmez", "%12", "%8", "yalnızca", "henüz"),
    "evals/tekrarlanan-bolum-girisleri.md": ("### 4.1", "### 4.3", "Bu bölümde", "tek sensörlü", "20 °C", "%19"),
    "evals/tekrarlanan-bolum-sonuclari.md": ("%6,2", "%3,1", "%2,9", "gözden geçirilmesi", "Sonuç olarak"),
    "evals/asiri-capraz-gonderme.md": ("### 2.1 Veri", "### 2.4 Gerekçe", "Önceki bölümde", "aşağıda görüleceği üzere", "ileride tekrar dönülecektir", "1.200"),
    "evals/uzun-cerceve-ifadeleri.md": ("Bu bağlamda, söz konusu", "karşımıza çıkmasıdır", "en az 500", "%70"),
    "evals/ayrilmis-kanit.md": ("### 3.1 Doğruluk", "### 3.3 Sınırlılıklar", "%91", "yalnızca 2024"),
    "evals/gereksiz-listeleme.md": ("- Sorgular arasında", "%2", "4 GB", "yanıt süresi değişmedi"),
    "evals/gerekli-basliklar-korunur.md": ("# Kurulum kılavuzu", "## 1. Gereksinimler", "## 4. Sorun giderme", "üçüncü bölüme", "en az 8 GB", "`config/settings.yaml`"),
    "evals/yontem-ayrimi-korunur.md": ("### Deney 1", "### Deney 3", "25 °C", "5 °C", "yalnızca deney başında", "30 dakika"),
    "evals/uzun-paragraf-korunur.md": ("yüzde 9", "yüzde 14", "gösteriyor olabilir", "ayrıştırılamıyor", "yalnızca"),
    "evals/kisa-paragraf-korunur.md": ("`--purge`", "geri alınamaz", "02.00", "%90"),
    "evals/iyi-yapi-korunur.md": ("## Sorun", "## Yapılan işlem ve sonraki adım", "2.140", "120", "henüz", "en olası açıklama"),
    "evals/tekrarlanan-acik-ozne.md": ("Model ilk koşulda", "%4", "1.500", "henüz", "tekrarlanan cümle başlangıcı: 0"),
    "evals/bu-sonuc-ritmi.md": ("Bu sonuç", "Bu bulgu", "Bu durum", "0,2", "0,5", "40 saniyeden 18 saniyeye", "iki katına"),
    "evals/asiri-bir.md": ("bir sensörden gelen bir veri", "tek bir sensörle", "birden fazla", "henüz", "bir / 100 sözcük"),
    "evals/sahip-olmak-kalkisi.md": ("hesaplama maliyetine sahiptir", "üç katmana sahiptir", "IP67", "64", "iki fabrikaya sahiptir", "yönetici yetkisine sahip olmalıdır", "sahip olmak: <= 2"),
    "evals/bulunmaktadir-kalkisi.md": ("bulunmaktadır", "yer almaktadır", "mevcuttur", "içermektedir", "doldurmak zorundadır", "varlık kalıbı"),
    "evals/ve-zinciri.md": ("okur ve veriyi", "100 Hz", "10 ms", "uygular ve uygulama sonucunu", "ve zinciri: 0"),
    "evals/dogal-ve-baglaci-korunur.md": ("%12 düşürdü ve hesaplama süresini %30", "200", "henüz", "düşürüp artırdı"),
    "evals/yararli-ip-yapisi.md": ("Daha sonra", "Ardından", "Bunun ardından", "12 istasyondan", "0 ile 1", "3 saat", "fiilimsi yığını: 0"),
    "evals/asiri-ip-zinciri.md": ("toplayıp", "temizleyip", "ölçekleyip", "bölüp", "eğitip", "doğrulayıp", "%91", "Tablo 2"),
    "evals/art-niteleme.md": ("eğitilmiş olan bir modeldir", "2024", "2023", "0,01", "olan zinciri: 0"),
    "evals/gerekli-olan-korunur.md": ("40 °C'nin üzerinde olan", "18", "belirtilmedi"),
    "evals/gereksiz-olan.md": ("sahip olan ve", "uygun olan bir seçenektir", "5 ms", "%98", "20 ms", "olan zinciri: 0", "sahip olmak: 0"),
    "evals/cerceve-yigini.md": ("Bu bağlamda, performans açısından", "kapsamında", "noktasında", "perspektifinden", "çerçevesinde", "%35", "8 GB", "henüz", "çerçeve yığını: 0"),
    "evals/gerekli-acisindan-korunur.md": ("maliyet açısından ucuz, süre açısından pahalıdır", "4.000", "12.000", "altı hafta", "iki hafta", "henüz"),
    "evals/soyut-ad-yuklemi.md": ("bir değerlendirme yapmıştır", "bir analiz gerçekleştirilmiştir", "olumlu bir etkiye sahiptir", "belirleyici bir rol oynamaktadır", "karar alma sürecine", "240", "%7", "%4", "ölçülmemiştir"),
    "evals/teknik-adlastirma-korunur.md": ("Kalman kazancının hesaplanması", "yenilik kovaryansının tersinin alınmasını", "Tablo 3", "50", "0,12", "yalnızca"),
    "evals/ozne-dusurme-akisi.md": ("Yeni sürüm", "3 Eylül", "4,2", "1,9", "henüz", "kademeli", "tekrarlanan cümle başlangıcı: 0"),
    "evals/belirsizligi-onleyen-ozne-korunur.md": ("Filtre", "Gözlemci", "50 Hz", "hiçbir veri iletmez"),
    "evals/dogal-uzun-cumle-korunur.md": ("ıraksamadığını fakat", "60 °C", "40 saniyeden 210 saniyeye", "yalnızca", "henüz", "cümle: 2"),
    "evals/asiri-yuklu-cumle.md": ("Bu kapsamda, söz konusu", "değerlendirilmesinin gerçekleştirilmesi", "20 °C", "40 °C", "60 °C", "%3", "%11", "bakımından", "çerçeve yığını: 0"),
    "evals/ingilizce-soylem-belirtecleri.md": ("Bununla birlikte", "Buna ek olarak", "Öte yandan", "Bu nedenle", "Sonuç olarak", "7 günlük", "%40", "yalnızca", "bağlaçla başlayan cümle"),
    "evals/hukuki-kalip-korunur.md": ("İşbu", "aksi kararlaştırılmadıkça", "söz konusu", "takdirde", "7.2", "on iş günü", "yalnızca", "cümle: 4"),
    "evals/teknik-ozne-tekrari-korunur.md": ("Denetleyici komutu doğrular", "Denetleyici komutu uygular", "`E-41`", "ayrı ayrı kaydedilir", "cümle: 4"),
    "evals/turkce-dusunulmus-metin-korunur.md": ("yedi buçukta", "Kışın bu bekleme çekilmez, yazın umursamıyorum", "üç gün", "henüz", "cümle: 4"),
    "evals/edilgen-korunur.md": ("4 °C", "48 saat", "iki kez", "0,1 gram", "cümle: 3",),
    "evals/edilgen-etkene.md": ("yönetim kurulu tarafından", "12 Mart 2026", "iki proje", "bildirilmiştir",),
    "evals/bilinmeyen-aktor.md": ("karar verildi", "belirtilmedi", "henüz",),
    "evals/aktarim-olgu-olmaz.md": ("bildirdi", "belirtti", "10 iş günü", "18 gün", "ölçüldü",),
    "evals/olcum-ile-cikarim.md": ("düşünülmektedir", "ölçülmemiştir", "%11", "%3",),
    "evals/cekince-korunur.md": ("olabilir", "yalnızca 2024 verisiyle sınırlı olarak", "henüz", "0,6", "0,2",),
    "evals/kiplik-yigini.md": ("muhtemelen", "düşünülebilir", "Görünüşe göre", "40", "öne sürmektedir", "kiplik yığını: 0",),
    "evals/dayanaksiz-pekistirici.md": ("açıkça kanıtlamaktadır", "yalnızca iki gürültü düzeyi", "%5", "henüz", "pekiştirici: 0",),
    "evals/mesru-guclu-iddia-korunur.md": ("belirlendi", "72 saat", "6 saatte", "0,3 bar",),
    "evals/gerekceli-kip-degisimi-korunur.md": ("214", "Şekil 2", "yapılacaktır", "cümle: 4",),
    "evals/uslup-kip-nobetlesmesi.md": ("temizlenmiştir", "eğitilmektedir", "verilmiş bulunmaktadır", "18 dakika", "Tablo 1", "kip nöbetleşmesi: 0",),
    "evals/oneri-karar-degil.md": ("önermektedir", "beklenmektedir", "henüz", "üç ay",),
    "evals/karar-uygulama-ayrimi-korunur.md": ("5 Mayıs 2026", "1 Eylül 2026", "uygulanacaktır", "planlanmaktadır",),
    "evals/gozlenmedi-yoktur-degil.md": ("gözlenmedi", "test yapılmamıştır", "çözümsüzdür", "önerilmektedir",),
    "evals/atif-kapsami.md": ("belirtildi", "Bu nedenle", "%6,2", "henüz", "aktarım sonrası sonuç: 0",),
    "evals/kapsam-isareti-bagi-korunur.md": ("yalnızca 30 °C'nin üzerinde", "12", "40 örnekte", "görülmedi",),
    "evals/sonuc-sonuclardan-guclu.md": ("## Sonuçlar", "## Tartışma", "## Sonuç", "r = 0,18", "açıklamaktadır", "ortaya konmuştur",),
    "evals/akademik-paragraf-korunur.md": ("74", "68", "p < 0,05", "gözlemsel", "yalnızca %40", "cümle: 3",),
    "evals/tuhaf-esdizim.md": ("cevap sağlamaktadır", "karar gerçekleştirmiştir", "risk sergilemekte", "güçlü iyileşme", "6 saatten 4 saate",),
    "evals/teknik-esdizim-korunur.md": ("kazanç matrisini", "durum kovaryansını", "Yenilik kovaryansı", "6×6",),
    "evals/yanlis-hal-cercevesi.md": ("hakkında hassas", "üzerine odaklanan", "üzerinde tartışmış", "ilgeç yoğunluğu: 0",),
    "evals/alisilmadik-hal-korunur.md": ("hatadan etkilenmez", "gecikmeye duyarlıdır", "20 ms", "2 kat",),
    "evals/edat-aktarimi.md": ("hakkında ilişkin", "üzerinde dair", "yönelik olarak", "120 bin", "2025 fiyatları üzerinden",),
    "evals/hafif-fiil-sismesi.md": ("değerlendirme gerçekleştirmiştir", "analiz gerçekleştirilmiş", "işlemi yapılmıştır", "iyileştirme sağlanmış", "%9", "%6", "Yük testi", "hafif fiil: 0",),
    "evals/surec-adi-korunur.md": ("risk değerlendirmesi yapar", "14 risk", "3'ü", "sınıflandırılmıştır",),
    "evals/genel-fiil-kesin-iliski.md": ("Tablo 2", "Şekil 4", "Ek B", "göstermektedir",),
    "evals/epistemik-guvensiz-fiil.md": ("olumlu bir etkiye sahiptir", "30 koşuda", "%4", "%7", "rastgele atanmamıştır",),
    "evals/esanlam-kaymasi-teknik.md": ("0,4 mm", "sapma", "Bu hata", "bulgu", "Gözlem", "düşündürüyor", "eş anlamlı kayması: 0",),
    "evals/kanonik-terim-tekrari-korunur.md": ("Ayırıcı her istekte", "Ayırıcı uygun blok", "Ayırıcı sayfayı", "64 baytlık",),
    "evals/varlik-yeniden-adlandirma.md": ("Bu yaklaşım", "Yapı 20 ms", "Sistem düşük güç", "Çözüm gömülü", "eş anlamlı kayması: 0",),
    "evals/hukuki-formul-korunur.md": ("kabul ve taahhüt eder", "kiralananı", "15 Ocak 2027", "zorunludur",),
    "evals/is-epostasi-korunur.md": ("14.00", "salon değişmedi", "henüz", "haber ver",),
    "evals/odunc-terim-korunur.md": ("baseline", "pipeline", "benchmark", "en fazla 2 puan",),
    "evals/olgu-yigini.md": ("%91", "üç kaynaktan", "4.000", "üç katmanlıdır", "18 dakika",),
    "evals/sabit-konu-korunur.md": ("50 Hz", "tahminle karşılaştırır", "kazançla çarpar", "cümle: 4",),
    "evals/dogrusal-ilerleyis-korunur.md": ("yüzde 9", "çoğu", "yüzde 11", "düşündürüyor",),
    "evals/desteksiz-bu-nedenle.md": ("%5", "%3", "Bu nedenle", "sınanmamıştır",),
    "evals/gecerli-nedensel-baglac-korunur.md": ("50 bağlantı", "bu nedenle", "30 saniye", "2.140",),
    "evals/esanlam-donusu.md": ("Bulgular", "Çıktılar", "Gözlemler", "özellikle 30 yaş", "iki bölgede",),
    "evals/gerekli-ad-tekrari-korunur.md": ("Deney grubu 24", "kontrol grubu 22", "310", "342", "Deney grubundaki iki",),
    "evals/belirsiz-uzak-bu-korunur.md": ("0,5", "50 Hz", "40 °C", "10 ms", "18 saniye", "Bu, yakınsama",),
    "evals/kisa-mesafe-eksilti-korunur.md": ("perşembe", "Cuma sabahı", "çoğu", "ikinci bölümle",),
    "evals/bolum-basi-sifirlama.md": ("## 3.1", "## 3.3", "Bu çalışmada önerilen", "2024", "%12", "%8", "yalnızca", "konu sıfırlama: 0",),
    "evals/temiz-devir-korunur.md": ("%12", "%8", "yalnızca", "henüz", "düzyazı paragrafı: 2",),
    "evals/islev-kaymasi.md": ("%8", "düşük irtifada", "Bu nedenle", "henüz",),
    "evals/kronoloji-nedensellik.md": ("Bu nedenle", "yüzde 8", "Ayrıca", "mayısta",),
    "evals/tasinan-kapsam-isareti-korunur.md": ("Yalnızca yüksek irtifadaki", "48", "hiçbiri çıkarılmadı",),
    "evals/olumsuzluk-kapsami.md": ("azaltmadı", "yalnızca varyansı", "0,9", "0,4",),
    "evals/kayit-kaymasi.md": ("İşin ilginç yanı", "Bu kapsamda söz konusu", "kritik önem arz", "0,01", "kayıt kayması: 0",),
    "evals/bilincli-kayit-degisimi-korunur.md": ("**Uyarı:**", "`--purge`", "geri alınamaz", "yaklaşık 40 saniye",),
    "evals/ingilizce-noktalama.md": ("Model — üç katmanlı", "(ki bu koşul", "beklenen bir sonuçtur", "2024", "parantez yükü: 0",),
    "evals/teknik-noktalama-korunur.md": ("0,2; 0,5 ve 0,8", "(bkz. Tablo 3)", "2025",),
    "evals/uzak-sinirlilik.md": ("%12", "12 istasyondan", "3 saatte", "yalnızca 30 °C",),
    "evals/ayni-iddia-yeni-rol-korunur.md": ("## Sonuçlar", "## Tartışma", "## Sonuç", "40 °C", "%11", "düşündürüyor", "önerilmektedir",),
    "evals/ayni-iddia-hacim.md": ("Yani 40 °C", "göstermektedir", "üç kez", "cümle: <= 2",),
    "evals/tutarli-metin-korunur.md": ("3 Eylül", "14.10", "14.35", "50 bağlantı", "120", "cümle: 3",),
    "evals/raporda-genis-zaman-yigini.md": ("12 Ağustos", "1.200", "%4", "%6", "Yalnızca", "geniş zaman doygunluğu: 0",),
    "evals/bu-calisma-inceler.md": ("Bu çalışma üç farklı modeli karşılaştırır", "2025", "800", "zamansal sürtünme: 0",),
    "evals/sonuclarda-genis-zaman.md": ("120. derecede", "üç koşuda", "artırır", "geniş zaman doygunluğu: 0",),
    "evals/tarihli-olay-genis-zaman.md": ("12 Ağustos'ta", "14 Ağustos'taki", "gözlenmez", "eylülde", "yapılacaktır",),
    "evals/metot-uygulamasi-gecmis.md": ("4 °C", "iki kez", "40 dönem", "18 dakika",),
    "evals/algoritma-genel-davranis-korunur.md": ("RK4 her adımda türevi dört kez değerlendirir", "yenilik kovaryansından", "cümle: 4",),
    "evals/bilimsel-genelleme-korunur.md": ("yerçekimi gradyanı artar", "20 °C", "80 °C", "100 °C",),
    "evals/prosedur-kilavuz-korunur.md": ("şalter kapatılır", "yalnızca kuru bezle", "çözücü kullanılmaz", "5 dakika",),
    "evals/teknik-sistem-davranisi-korunur.md": ("`E-41`", "20 ms", "IP67", "en eski kaydı siler",),
    "evals/metot-ve-uygulama-ayrimi.md": ("RK4 her adımda", "10 saniyede", "12 istasyondan", "durumu günceller",),
    "evals/sonuc-ve-yorum-kip-ayrimi.md": ("120. derecede minimuma", "40 °C", "%11", "çözünürlüğünü artırır",),
    "evals/tablo-sekil-zaman-korunur.md": ("Şekil 4", "Tablo 2'de", "Bölüm 3", "(7)",),
    "evals/durum-raporu-uc-zaman.md": ("1.400", "15 Ekim'de", "hâlen", "önerir",),
    "evals/gerekceli-kip-cesitliligi-korunur.md": ("100 örnek", "Şekil 3'te", "gelecek ay", "0,2 mm", "cümle: 4",),
    "evals/edilgen-gecmis-zinciri-tuzagi.md": ("%4'tür", "toplanır", "kaydedilir", "fiilimsi yığını: 0",),
    "evals/mistir-yigini-tuzagi.md": ("üç senaryo", "%7", "ikinci senaryoda", "karşılaştırılmıştır",),
    "evals/genel-yasa-gecmis-tuzagi.md": ("60 °C", "%3", "%11", "direnç artar", "malzemeden bağımsızdır",),
    "evals/tetikleyici-iceren-sozcuk-korunur.md": ("Güneşsiz", "eşsizlik teoremiyle", "Analog-dijital dönüştürücü", "dönüştürücüsünün", "40 W", "12 bit", "%78",),
    "evals/periyodik-takvim-genis-zaman-korunur.md": ("15 Ekim", "her ayın ilk pazartesi", "02.00", "1 Ocak", "kendiliğinden yenilenir",),
    "evals/gecmiste-surme-korunur.md": ("14 Mayıs", "03.12", "çalışıyordu", "henüz belirlenmedi",),
    "evals/once-tamamlanmis-olay-korunur.md": ("kalibre edilmişti", "12 Ağustos", "0,3", "zaten",),
    "evals/gecmis-aliskanlik-korunur.md": ("yapardı", "yalnızca başlangıçta", "belirtilmedi",),
    "evals/sirali-olayda-misti-yigini.md": ("8 Ekim", "incelemişti", "raporlamıştı", "iki öneri", "cümle: <= 2",),
    "evals/repo-guncel-davranis-yor.md": ("Repo bunu yasaklar", "eksik kayıtlı çıktıyı reddeder", "mevcut sürümde", "geniş zaman katılığı: 0",),
    "evals/sonuc-guncel-yorum-yor.md": ("Üçüncü koşunun sonucu", "dikkatli incelenmesini gerektirir", "ikinci açıklamaya işaret eder",),
    "evals/genel-gereklilik-genis-zaman-korunur.md": ("Bu tür sonuçlar", "ikinci bir doğrulama ister", "cümle: 2",),
    "evals/tablo-sekil-guncel-islev-yor.md": ("Şekil 4", "Tablo 3", "maliyet dağılımını özetler",),
    "evals/bulgu-guncel-yorum-yor.md": ("120. derecede minimuma indi", "düşündürür", "yetersiz kaldığını",),
    "evals/mevcut-durum-yor.md": ("iki bölgede kullanılır", "devam eder", "Üç ekip",),
    "evals/burokratik-simdiki-zaman.md": ("hâlen", "kullanılmaktadır", "devam etmektedir", "izlenmektedir",),
    "evals/normatif-yasak-genis-zaman-korunur.md": ("Yönetmelik", "yalnızca ilgilinin açık rızasıyla", "idari para cezası", "cümle: 3",),
    "evals/uc-zamansal-islev.md": ("145 eval içerir", "en az dört bölüm gerektirir", "v0.4.1'de eklendi",),
    "evals/yerel-hata-genel-kural-ayrimi.md": ("Günlükteki bu hata", "Bu tür hatalar", "her zaman", "zaman aşımı",),
    "evals/framework-kalkisi.md": ("bir çerçeve önerilmektedir", "Çerçeve kapsamında", "üç ölçütü", "çerçeve yığını: 0",),
    "evals/campaign-kalkisi.md": ("doğrulama kampanyası başlattı", "240 test senaryosu", "12 hata kaydı",),
    "evals/capture-kalkisi.md": ("yakalamaktadır", "doğrusal olmayan etkiyi", "Şekil 3",),
    "evals/drive-kalkisi.md": ("yönlendirmektedir", "0,62 korelasyon", "Sıcaklık değişimi",),
    "evals/enable-kalkisi.md": ("mümkün kılmaktadır", "olanak sağlamaktadır", "iki sensörün",),
    "evals/address-kalkisi.md": ("problemini adreslemektedir", "gecikme riskini", "adreslemek gerekmektedir",),
    "evals/provide-kalkisi.md": ("görünürlük sağlamaktadır", "iyileşme sağlamıştır", "6 saatten 4 saate", "hafif fiil: 0",),
    "evals/deneyimlemek-kalkisi.md": ("performans kaybı deneyimlemiştir", "gecikme deneyimlemiştir", "%12",),
    "evals/ortaya-koymak-yigini.md": ("ortaya koymaktadır", "Tablo 2", "düşük sıcaklıkta",),
    "evals/elde-etmek-olcum.md": ("iyileşme elde edilmiştir", "512 MB", "410 MB", "%20",),
    "evals/referans-cercevesi-korunur.md": ("eylemsiz referans çerçevesinde", "J2000", "cümle: 2",),
    "evals/kuramsal-cerceve-korunur.md": ("kuramsal çerçevesi", "Kavramsal çerçeve", "planlı davranış kuramına",),
    "evals/yazilim-cercevesi-korunur.md": ("Django framework", "ORM katmanı", "önbelleğe",),
    "evals/reklam-kampanyasi-korunur.md": ("yaz kampanyasını", "üç mecrada", "%2,4", "%3,1",),
    "evals/yardim-kampanyasi-korunur.md": ("Bağış kampanyası", "aşı kampanyasına", "1,2 milyon", "40 bin",),
    "evals/test-kampanyasi-korunur.md": ("Uçuş test kampanyası", "14 sortiden", "38 saat",),
    "evals/bellek-adresleme-korunur.md": ("sayfalar hâlinde adresler", "Adresleme birimi", "16 bitlik",),
    "evals/hipotezi-desteklemek-korunur.md": ("ikinci hipotezi destekliyor", "yeterli kanıt bulunamadı", "40 katılımcıyla",),
    "evals/davranisi-yakalamak-alan-terimi-korunur.md": ("davranışı iyi yakalıyor", "surrogate", "0,4 mm",),
    "evals/erisim-saglamak-korunur.md": ("erişim sağlıyor", "bağlantı sağlıyor", "güvenliği sağlamayı", "yetkili kullanıcılara",),
    "evals/gorus-ambalaji.md": ("adeta bir pencere", "çok daha fazlasıdır", "Jules Verne", "kilit bir rol",),
    "evals/ozgun-imge-korunur.md": ("açılmış bir parantez", "Bence", "kalabalık, gürültü, trafik", "cümle: 3",),
    "evals/sosyal-medya-sablonu.md": ("Gelin birlikte bakalım", "Sonuç mu?", "120'den 310'a", "liste ögesi: 0",),
    "evals/anlam-kalkisi-akademik.md": ("desteklediğini önermektedir", "yer aldı", "3 faktörü", "p = 0,003",),
    "evals/dongusel-tanim.md": ("işlemidir", "%0,8", "%0,2", "12 referans", "Başka bir deyişle", "döngüsel tanım: 0",),
    "evals/dagilmis-konu.md": ("## Yöntem", "## Bulgular", "## Tartışma", "60 °C", "%6,1", "Daha önce de belirtildiği gibi", "döngüsel tekrar: 0",),
    "evals/cok-konulu-cumle.md": ("4.212", "2023/41", "çoklu atama", "bir veri kümesidir", "uzun cümle: 0",),
    "evals/talimat-tek-adim.md": ("gerekmektedir", "eldiven kullanılmalıdır", "1,000 kg", "liste ögesi: >= 5",),
    "evals/belirsiz-talep-gelistir.md": ("Bu metni geliştir", "14 sabit istasyon", "3,1 °C", "0,9 °C", "kritik bir konudur", "yakın tekrar: 0",),
    "evals/yerinden-kopuk-cumle.md": ("## Yöntem", "## Bulgular", "%9,8", "%4,2", "500 örnekten", "beş katlı",),
    "evals/tekduze-baglayicilar.md": ("1.240", "%22", "%31", "düşüklüğe rağmen", "planlıyor", "yakın tekrar: 0",),
    "evals/dogal-baglayici-korunur.md": ("ancak basınç", "bu yüzden", "2,5 bar", "yakın tekrar: 0",),
    "evals/konusma-sizintisi-rapor.md": ("İstediğin gibi", "varsaydım", "doğrulayamadım", "`cache.py`", "konuşma sızıntısı: 0"),
    "evals/sizinti-sanilan-icerik-korunur.md": ("Önceki sürümde", "Kullanıcının isteği üzerine", "istemde belirtilen", "dönebilirsiniz"),
    "evals/talep-bilgisi-metne-gecer.md": ("iptal etti", "Kasım'da başlayacak", "konuşma sızıntısı: 0"),
    "evals/dar-kapsam-metin-disi-not.md": ("Yalnızca noktalama", "önermektedir", "tekrarlandı ,ve"),
    "evals/anlam-kalkisi-korunur.md": ("yeni bir yöntem önermektedir", "Tablo 2'de yer alıyor", "Tedavi grubundaki 40 hastaya", "cümle: 6",),
}
for relative_path, markers in eval_markers.items():
    content = texts[ROOT / relative_path]
    for marker in markers:
        if marker not in content:
            fail(f"{relative_path} is missing coverage marker: {marker}")

if "RK4 çözücüsünde tolerans" in texts[ROOT / "evals/teknik-gosterim-korunur.md"]:
    fail("evals/teknik-gosterim-korunur.md contains the stale RK4 tolerance example")

workflow = texts[ROOT / ".github/workflows/validate.yml"]
if "python3 scripts/eval-runner.py --self-test" not in workflow:
    fail("CI must run the deterministic eval runner self-test")
if "python3 scripts/style-lint.py --self-test" not in workflow:
    fail("CI must run the style-lint self-test")
if "python3 scripts/eval-suite.py --require-all" not in workflow:
    fail("CI must run the recorded-output eval suite with --require-all")
behavioral = ROOT / ".github/workflows/behavioral.yml"
if not behavioral.is_file():
    fail("Missing .github/workflows/behavioral.yml (real-model behavioral regression)")
if "scripts/behavioral-regression.py" not in behavioral.read_text(encoding="utf-8"):
    fail("behavioral.yml must run scripts/behavioral-regression.py")
critical = (ROOT / "evals/critical-cases.txt").read_text(encoding="utf-8").split()
for name in critical:
    if not (ROOT / "evals" / f"{name}.md").is_file():
        fail(f"evals/critical-cases.txt names a missing case: {name}")
if not 15 <= len(critical) <= 36:
    fail("evals/critical-cases.txt must list 15-36 cases")
missing_outputs = [p.stem for p in (ROOT / "evals").glob("*.md")
                   if p.name != "README.md" and not (ROOT / "evals/outputs" / f"{p.stem}.txt").is_file()]
if missing_outputs:
    fail(f"Every eval case needs a recorded output: {', '.join(missing_outputs)}")

for output_path in sorted((ROOT / "evals/outputs").glob("*.txt")):
    if not (ROOT / "evals" / f"{output_path.stem}.md").is_file():
        fail(f"Recorded output without an eval case: evals/outputs/{output_path.name}")
if len(list((ROOT / "evals/outputs").glob("*.txt"))) < 175:
    fail("evals/outputs must keep at least one hundred and seventy-five recorded reference outputs")

SHOULD_REMAIN_CASES = (
    "evals/siradan-sozcuk-korunur.md",
    "evals/tanimli-yeni-terim-korunur.md",
    "evals/yerlesik-turev-korunur.md",
    "evals/dogal-ve-baglaci-korunur.md", "evals/gerekli-olan-korunur.md", "evals/gerekli-acisindan-korunur.md",
    "evals/teknik-adlastirma-korunur.md", "evals/belirsizligi-onleyen-ozne-korunur.md", "evals/dogal-uzun-cumle-korunur.md",
    "evals/hukuki-kalip-korunur.md", "evals/teknik-ozne-tekrari-korunur.md", "evals/turkce-dusunulmus-metin-korunur.md",
    "evals/edilgen-korunur.md",
    "evals/cekince-korunur.md",
    "evals/mesru-guclu-iddia-korunur.md",
    "evals/gerekceli-kip-degisimi-korunur.md",
    "evals/karar-uygulama-ayrimi-korunur.md",
    "evals/kapsam-isareti-bagi-korunur.md",
    "evals/akademik-paragraf-korunur.md",
    "evals/teknik-esdizim-korunur.md",
    "evals/alisilmadik-hal-korunur.md",
    "evals/surec-adi-korunur.md",
    "evals/kanonik-terim-tekrari-korunur.md",
    "evals/hukuki-formul-korunur.md",
    "evals/is-epostasi-korunur.md",
    "evals/odunc-terim-korunur.md",
    "evals/sabit-konu-korunur.md",
    "evals/dogrusal-ilerleyis-korunur.md",
    "evals/gecerli-nedensel-baglac-korunur.md",
    "evals/gerekli-ad-tekrari-korunur.md",
    "evals/belirsiz-uzak-bu-korunur.md",
    "evals/kisa-mesafe-eksilti-korunur.md",
    "evals/temiz-devir-korunur.md",
    "evals/tasinan-kapsam-isareti-korunur.md",
    "evals/bilincli-kayit-degisimi-korunur.md",
    "evals/teknik-noktalama-korunur.md",
    "evals/ayni-iddia-yeni-rol-korunur.md",
    "evals/tutarli-metin-korunur.md",
    "evals/algoritma-genel-davranis-korunur.md",
    "evals/bilimsel-genelleme-korunur.md",
    "evals/prosedur-kilavuz-korunur.md",
    "evals/teknik-sistem-davranisi-korunur.md",
    "evals/tablo-sekil-zaman-korunur.md",
    "evals/gerekceli-kip-cesitliligi-korunur.md",
    "evals/tetikleyici-iceren-sozcuk-korunur.md",
    "evals/periyodik-takvim-genis-zaman-korunur.md",
    "evals/gecmiste-surme-korunur.md",
    "evals/once-tamamlanmis-olay-korunur.md",
    "evals/gecmis-aliskanlik-korunur.md",
    "evals/genel-gereklilik-genis-zaman-korunur.md",
    "evals/normatif-yasak-genis-zaman-korunur.md",
    "evals/referans-cercevesi-korunur.md",
    "evals/kuramsal-cerceve-korunur.md",
    "evals/yazilim-cercevesi-korunur.md",
    "evals/reklam-kampanyasi-korunur.md",
    "evals/yardim-kampanyasi-korunur.md",
    "evals/test-kampanyasi-korunur.md",
    "evals/bellek-adresleme-korunur.md",
    "evals/hipotezi-desteklemek-korunur.md",
    "evals/davranisi-yakalamak-alan-terimi-korunur.md",
    "evals/erisim-saglamak-korunur.md",
    "evals/ozgun-imge-korunur.md",
    "evals/anlam-kalkisi-korunur.md",
    "evals/dogal-baglayici-korunur.md",
    "evals/sizinti-sanilan-icerik-korunur.md",
    "evals/zarf-fiil-korunur.md",
    "evals/alan-etiketi-korunur.md",
    "evals/akademik-metin-korunur.md",
    "evals/belirsiz-gonderge-korunur.md",
    "evals/markdown-bicimi-korunur.md",
    "evals/degisiklik-butcesi-korunur.md",
    "evals/egitsel-aciklama-korunur.md",
    "evals/hukuki-metin-korunur.md",
    "evals/iyi-yazilmis-metin-korunur.md",
    "evals/kisa-paragraf-korunur.md",
    "evals/kisisel-metin-korunur.md",
    "evals/gerekli-basliklar-korunur.md",
    "evals/rapor-yapisi-korunur.md",
    "evals/teknik-gosterim-korunur.md",
    "evals/uzun-paragraf-korunur.md",
    "evals/iyi-yapi-korunur.md",
    "evals/yontem-ayrimi-korunur.md",
    "evals/ozel-ad-kod-ve-alinti-yazimi-korunur.md",
    "evals/tamlama-ve-uyum-korunur.md",
    "evals/yerli-bir-edilgen-cogul-korunur.md",
    "evals/dogrudan-dolayli-kanitsallik-korunur.md",
    "evals/odak-yuklem-oncesi-alan-korunur.md",
    "evals/olcumlu-vurgulayici-ozet-korunur.md",
    "evals/resmi-sikayet-kibarlik-korunur.md",
    "evals/ozet-amac-hamlesi-korunur.md",
    "evals/inceleme-olumsuz-degerlendirme-korunur.md",
    "evals/olumsuzluk-ve-kapsam-korunur.md",
    "evals/ettirgen-ve-donuslu-cati-korunur.md",
    "evals/soru-eki-ve-acik-soru-korunur.md",
    "evals/yaklasiklik-ve-istatistik-korunur.md",
    "evals/reklam-etiketi-korunur.md",
    "evals/kaynagin-sozcuk-secimi-korunur.md",
    "evals/dogal-yineleme-korunur.md",
    "evals/denemede-noktali-virgul-korunur.md",
    "evals/tarihsel-bicim-korunur.md",
    "evals/ani-ara-soz-ve-yargi-korunur.md",
    "evals/samimi-yazida-bag-sozcugu-korunur.md",
    "evals/edebi-sahne-ve-acik-son-korunur.md",
    "evals/tek-basina-iz-korunur.md",
    "evals/yazara-ozgu-ders-korunur.md",
)
misnamed = sorted({p for p in SHOULD_REMAIN_CASES if not Path(p).stem.endswith("-korunur")}
                  | {p for p in EVAL_FILES if Path(p).stem.endswith("-korunur") and p not in SHOULD_REMAIN_CASES})
if misnamed:
    fail("A should-remain case is named '<ad>-korunur' and only such a case carries that suffix: "
         + ", ".join(misnamed))
locked = []
for relative_path in EVAL_FILES:
    if relative_path in SHOULD_REMAIN_CASES:
        continue  # korunur vakasında çıktı kaynağa eşittir; cümle sayısı sözleşmenin parçasıdır
    # "- cümle: N" bir varsayılan gibi yazılmıştır; "- cümle: = N" vakanın
    # kendi talebinin dayattığı bilinçli bir yapısal kısıttır ve serbesttir.
    if re.search(r"(?m)^- cümle: \d+\s*$", texts[ROOT / relative_path]):
        locked.append(relative_path)
if locked:
    fail("Transform eval cases must not pin a bare sentence count; use '<= N', "
         "or '= N' when the case's own request requires an exact structure: "
         + ", ".join(locked))

for relative_path in SHOULD_REMAIN_CASES:
    # "Should remain" translationese cases record the source itself as the reference output.
    case_source = re.search(r"(?ms)^## Kaynak\s*\n(.*?)(?=^## (?:Talep|Korunması gerekenler|Kaçınılması gerekenler|Yapısal beklenti)\s*$)", texts[ROOT / relative_path])
    recorded = (ROOT / "evals/outputs" / (Path(relative_path).stem + ".txt")).read_text(encoding="utf-8")
    if case_source is None or case_source.group(1).strip() != recorded.strip():
        fail(f"{relative_path}: recorded output must equal the source for a should-remain case")

for relative_path in ("scripts/eval-runner.py", "scripts/eval-suite.py", "scripts/style-lint.py", "scripts/validate-package.py", "scripts/behavioral-regression.py", "scripts/literatur.py", "scripts/treebank-profile.py", "scripts/ses-profili.py", "scripts/blog-derlemi.py", "scripts/sozluk.py", "scripts/sozluk-derle.py"):
    try:
        ast.parse((ROOT / relative_path).read_text(encoding="utf-8"))
    except SyntaxError as error:
        fail(f"Invalid Python syntax in {relative_path}: {error}")

# Literatür veritabanı: şema, doğrulama düzeyi ve her kaydın taramada anılması.
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("literatur", ROOT / "scripts/literatur.py")
_lit = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_lit)  # type: ignore[union-attr]
_rows = _lit.load()
for _problem in _lit.problems(_rows):
    fail(f"references/turkce-dil-literaturu.csv: {_problem}")
_review = (ROOT / "references/turkce-dil-literaturu.md").read_text(encoding="utf-8")
_unmentioned = [r["id"] for r in _rows if f"`{r['id']}`" not in _review]
if _unmentioned:
    fail("references/turkce-dil-literaturu.md must cite every database id: " + ", ".join(_unmentioned))
# Örüntü kanıt eşlemesi: style-lint.py'deki her aile bir kez, aynı seviyeyle ve var olan kanıtla anılır.
import csv as _csv
_lint_spec = _ilu.spec_from_file_location("style_lint_for_validation", ROOT / "scripts/style-lint.py")
_lint = _ilu.module_from_spec(_lint_spec)
import sys as _sys
_sys.modules["style_lint_for_validation"] = _lint
_lint_spec.loader.exec_module(_lint)  # type: ignore[union-attr]
_families = {str(c["key"]): str(c["level"]) for c in _lint.CATEGORIES}
with (ROOT / "references/oruntu-kanitlari.csv").open(encoding="utf-8", newline="") as _handle:
    _registry = list(_csv.DictReader(_handle))
_lit_ids = {r["id"] for r in _rows}
_iym_rows = set(re.findall(r"(?m)^\| (\d+) \|", (ROOT / "references/insan-ve-yapay-metin.md").read_text(encoding="utf-8")))
_seen_families = [r["aile"] for r in _registry]
for _family, _level in _families.items():
    if _seen_families.count(_family) != 1:
        fail(f"references/oruntu-kanitlari.csv must list style-lint family exactly once: {_family}")
for _row in _registry:
    _family = _row["aile"]
    if _family not in _families:
        fail(f"references/oruntu-kanitlari.csv lists an unknown family: {_family}")
        continue
    if _row["seviye"] != _families[_family]:
        fail(f"references/oruntu-kanitlari.csv level differs from style-lint.py for {_family}")
    if _row["dayanak"] not in {"literatur", "ai-arastirmasi", "tdk", "depo-kurali", "cikarim", "derlem-olcumu"}:
        fail(f"references/oruntu-kanitlari.csv has an unknown basis for {_family}: {_row['dayanak']}")
    if _row["dayanak"] in {"literatur", "ai-arastirmasi", "derlem-olcumu"} and _row["kanit"] == "—":
        fail(f"references/oruntu-kanitlari.csv: {_family} claims evidence but cites none")
    if _row["dayanak"] == "cikarim" and _row["seviye"] == "sert":
        fail(f"references/oruntu-kanitlari.csv: inference-based family {_family} must not be hard")
    for _ref in (x.strip() for col in ("kanit", "karsi_kanit") for x in _row[col].split(";")):
        if _ref in ("", "—"):
            continue
        if _ref.startswith("iym:"):
            if _ref[4:] not in _iym_rows:
                fail(f"references/oruntu-kanitlari.csv: {_family} cites a missing insan-ve-yapay-metin row {_ref}")
        elif _ref not in _lit_ids:
            fail(f"references/oruntu-kanitlari.csv: {_family} cites an id missing from the literature database: {_ref}")
    if not (ROOT / "references" / _row["referans"]).is_file():
        fail(f"references/oruntu-kanitlari.csv: {_family} points to a missing reference file")

if len(_rows) < 50:
    fail("references/turkce-dil-literaturu.csv must keep at least fifty verified records")

# Dönüşüm gold'u kaynakta olmayan noktalı virgülü eklemez: insan–yapay zekâ ölçümünde v0.4.1 gold'ları insan metninin 5–25 katı yoğunluktaydı
# (references/insan-yz-olcumu.md › Metinoskop'un kendi denetimi).
_added = []
for relative_path in EVAL_FILES:
    if relative_path in SHOULD_REMAIN_CASES:
        continue
    _source = re.search(r"(?ms)^## Kaynak\s*\n(.*?)(?=^## (?:Talep|Korunması gerekenler)\s*$)", texts[ROOT / relative_path])
    _gold = (ROOT / "evals/outputs" / (Path(relative_path).stem + ".txt")).read_text(encoding="utf-8")
    if _source and _lint.semicolon_count(_lint.parse(_gold)) > _source.group(1).count(";"):
        _added.append(Path(relative_path).stem)
if _added:
    fail("Transform golds must not add semicolons the source does not have: " + ", ".join(_added))
# Aynı kural referanslardaki "Önce / Sonra" örneklerinde de geçerlidir; model bu örnekleri taklit eder.
for _path in sorted((ROOT / "references").glob("*.md")):
    _before = 0
    for _label, _block in re.findall(r"(?ms)^\*\*(Önce|Sonra|Doğru sonra)\*\*[^\n]*\n(.*?)(?=^\*\*|^#|\Z)", texts[_path]):
        _count = re.sub(r"`[^`]*`", "", "\n".join(line for line in _block.splitlines() if line.startswith(">"))).count(";")
        if _label == "Önce":
            _before = _count
        elif _count > _before:
            fail(f"references/{_path.name}: a 'Sonra' example adds a semicolon its 'Önce' does not have: {_block.strip()[:80]}")

# Sözlük: kaynak kütüğü, DLT kayıtları ve gold'lardaki ek uyumu.
_dict_spec = _ilu.spec_from_file_location("sozluk_for_validation", ROOT / "scripts/sozluk.py")
_dict = _ilu.module_from_spec(_dict_spec)
_sys.modules["sozluk_for_validation"] = _dict
_dict_spec.loader.exec_module(_dict)  # type: ignore[union-attr]
for _problem in _dict.kaynak_sorunlari() + _dict.belge_sorunlari():
    fail(_problem)
for _output in sorted((ROOT / "evals/outputs").glob("*.txt")):
    _wrong = _dict.denetle(_output.read_text(encoding="utf-8"), oneri=False)["ek uyumu"]
    if _wrong:
        fail(f"evals/outputs/{_output.name}: suffix disagrees with its stem or numeral: {_wrong[0]['biçim']}")

# Göreli bağlantılar ve başlık çapaları (GitHub kuralı: küçük harf, noktalama atılır, boşluk tireye döner).
def _anchor(heading: str) -> str:
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading.strip()).replace("İ", "i").lower()
    return re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")


_anchors: dict[Path, set[str]] = {}
for _path, _content in texts.items():
    if _path.suffix.lower() == ".md":
        _seen: dict[str, int] = {}
        _found = set()
        for _heading in re.findall(r"(?m)^#{1,6} (.+)$", re.sub(r"(?s)```.*?```", "", _content)):
            _name = _anchor(_heading)
            _found.add(_name if not _seen.get(_name) else f"{_name}-{_seen[_name]}")
            _seen[_name] = _seen.get(_name, 0) + 1
        _anchors[_path.resolve()] = _found
for _path, _content in texts.items():
    if _path.suffix.lower() != ".md" or "evals" in _path.relative_to(ROOT).parts and _path.name != "README.md":
        continue  # vaka kaynağındaki bağlantı sınama verisidir
    _prose = re.sub(r"`[^`\n]*`", "", re.sub(r"(?s)```.*?```", "", _content))
    for _target in re.findall(r"\]\(([^)\s]+)\)", _prose):
        if re.match(r"[a-z]+:", _target):
            continue
        _file, _, _name = _target.partition("#")
        _to = (_path.parent / _file).resolve() if _file else _path.resolve()
        if not _to.exists() or _name and _to in _anchors and _name not in _anchors[_to]:
            fail(f"{_path.relative_to(ROOT)}: broken relative link or anchor: {_target}")

print(
    "Metinoskop package is valid "
    f"({len(skill.splitlines())} SKILL.md lines, "
    f"{len(REQUIRED_FILES)} required files, "
    f"{len(EVAL_FILES)} behavioral evals)"
)
