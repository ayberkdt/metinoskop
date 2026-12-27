#!/usr/bin/env python3
"""Metnin ses profili: Türkçede insan ile yapay zekâ metnini ayıran ölçülmüş özellikler.

Usage:
    python scripts/ses-profili.py metin.md --tur haber
    python scripts/ses-profili.py ani.md --tur kişisel                         # anı, deneme, kişisel blog
    python scripts/ses-profili.py metin.md --tur haber --zaman                 # yüklem ekleri: harita ve insan dağılımı
    python scripts/ses-profili.py cikti.md --tur akademik --kaynak kaynak.md   # düzenleme sesi hangi yöne taşıdı?
    python scripts/ses-profili.py metin.md --tur blog --json
    python scripts/ses-profili.py --gold                                       # deponun kendi gold'ları
    python scripts/ses-profili.py --olc yontu-derlem/tr --blog blog-derlemi    # tabloyu yeniden üret (blog-derlemi.py indir)
    python scripts/ses-profili.py --bagimsiz all_data.csv                      # MAiDE-up ile bağımsız sınama
    python scripts/ses-profili.py --self-test

Each feature is compared with the P5-P95 range of human texts of the same register in
``references/insan-yz-olcumu.csv``. The tool never prints a single score and never says who wrote a
text: every feature also occurs in human writing, about one human text in twenty leaves the range of any
one feature, and the profile only points at a passage to reread. Method, corpora and limits:
``references/insan-yz-olcumu.md``.
"""

from __future__ import annotations

import argparse
import bisect
import collections
import csv
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLO = ROOT / "references" / "insan-yz-olcumu.csv"
SOZCUKLER = ROOT / "references" / "insan-yz-sozcukleri.csv"
YUKLEMLER = ROOT / "references" / "yuklem-eki-olcumu.csv"
SAYIMLAR = ROOT / "references" / "sayim-olcumu.csv"
KAYITLAR = ("akademik", "haber", "blog", "teknik", "hukuk", "kisisel")
TUR_ADI = {"kişisel": "kisisel", "anı": "kisisel", "deneme": "kisisel", "öykü": "oyku", "hikâye": "oyku"}
YALNIZ_INSAN = ("oyku",)  # yapay zekâ karşılaştırması olmayan ikinci insan tabanı; ölçüt özellikleri kişisel yazıdan alınır


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


lint = load("style_lint", "style-lint.py")
kullanim = load("sozluk", "sozluk.py").katman("kullanim")  # sözcük paleti: sozluk/veri/palet.csv

W = re.compile(r"\w+(?:['’]\w+)?")
KOD = re.compile(r"```.*?```|`[^`]*`", re.S)
ISLEV = frozenset(
    "ve ile için bir bu şu o de da ki ne mi mı mu mü ama ancak fakat veya ya ise gibi kadar daha en çok az her tüm bütün hem olarak olan olduğu "
    "olması oldu olur olup var yok değil ben sen biz siz onlar bunu buna bunun bunlar şey sonra önce göre karşı üzere artık böyle öyle şöyle çünkü "
    "eğer hiç diye yani hiçbir bazı birçok birkaç kendi iki üç dört beş".split())
SOYLEM = ("ancak", "fakat", "ama", "ayrıca", "bununla birlikte", "öte yandan", "buna ek olarak", "bu nedenle", "bu yüzden", "dolayısıyla", "sonuç olarak",
          "bu bağlamda", "üstelik", "öncelikle", "böylece", "buna karşılık", "bunun yanı sıra", "diğer yandan", "özellikle", "nitekim", "bu doğrultuda",
          "bu sayede", "bu kapsamda", "bu çerçevede", "bu noktada", "son olarak", "ilk olarak")
SOYLEM_RE = re.compile("(?:" + "|".join(map(re.escape, SOYLEM)) + r")(?!\w)")
UCLU_RE = re.compile(r"\w[\w'’-]*(?: \w[\w'’-]*){0,2}, \w[\w'’-]*(?: \w[\w'’-]*){0,3} ve \w")
# Ton ve anlatı: listeler ölçümden önce yazıldı, kişisel yazıda geliştirme bölmesine bakılarak genişletilmedi.
SAHNE_RE = re.compile(
    r"(?<!\w)(?:koku(?:su|lu|lar\w*|yu|yla|nun|yor\w*)?|kokan|ses(?:i|in|ini|iyle|ler\w*|siz\w*)?|ışı[kğ]\w*|karanlı\w+|gölge\w*|sıca[kc]\w*|soğu[kğm]\w*|serin\w*|yağmur\w*|rüzg[aâ]r\w*|"
    r"güneş\w*|pencere\w*|perde\w*|sabah\w*|akşam\w*|gece(?:si|nin|yi|leri?|leyin|ye|ki)?|çay(?:ı|ım\w*|lar\w*|la)?|kahve\w*|fincan\w*|barda[kğ]\w*|demle\w+|mutfa[kğ]\w*|balkon\w*|"
    r"deniz(?:in|i|e|de|den|ler\w*)?|topra[kğ]\w*|ağa[çc]\w*|soka[kğ]\w*|defter\w*|masa(?:nın|da|ya|dan|sı\w*|mın|mda|lar\w*)?|battaniye\w*|yastı\w+)(?!\w)")
BEDEN_RE = re.compile(
    r"(?<!\w)(?:nefes\w*|gülümse\w*|kalbim\w*|yüreğim\w*|içim(?:i|de|den|e|deki|in)?|gözlerim\w*|yüzüm\w*|elim\w*|ellerim\w*|midem\w*|boğazım\w*|parmaklarım\w*|omuzlarım\w*|göğsüm\w*|"
    r"dizlerim\w*|sırtım\w*|titr\w+)(?!\w)")
AD_DUYGU_RE = re.compile(
    r"(?<!\w)(?:mutlu\w*|üzül\w+|üzgün\w*|üzücü\w*|kork\w+|sevin\w+|sinirlen\w+|kız(?:dım|dık|gın\w*|ıyor\w*)|sıkıl\w+|heyecan\w*|utan\w+|gurur\w*|şaşır\w+|özle(?:dim|m\w*|r\w*|yor\w*)|pişman\w*|keyi?f\w*|"
    r"huzur\w*|minnet\w*|umu[td]\w*|yalnızlık\w*|hafifle\w+|tedirgin\w*|şaşkın\w*|endişe\w*|kaygı\w*|öfke\w*|hüz[nü]\w*|panik\w*|rahatla\w+|memnun\w*|hoşuma|bayıl\w+|sevd\w+|seviyor\w*|nefret\w*|bıkt\w+|hisset\w+|hissed(?!ar)\w+|hissi\w*|his(?:ler\w*)?|duygu\w*)(?!\w)")
SESLENME_RE = re.compile(
    r"(?<!\w)(?:siz(?:i|e|in|den|de|ler\w*)?|sen(?:i|in|den|de)?|sana|\w+(?:yor|[aeıiuü]r|m[ae]z|m[ae]l[ıi]|[ae]c[ae]k|m[ıiuü]ş)s[ıiuü]n(?:[ıiuü]z)?|\w+[dt][ıiuü]n[ıiuü]z)(?!\w)")
AYDINLANMA_RE = re.compile(
    r"(?<!\w)(?:fark ett\w+|fark ediyor\w*|farkına var\w+|anladım|anlıyorum|anlamış\w*|öğrendim|öğrenmiş\w*|öğretti\w*|kavradım|keşfettim|hatırlattı|meğer\w*|demek ki|gördüm ki|itiraf ed\w+|itiraf etmeli\w+)(?!\w)")
DERS_RE = re.compile(
    r"(?<!\w)(?:önemli olan|asıl|aslında|hayat\w*|insan\w*|bazen|her şey\w*|hiçbir şey\w*|küçük şey\w*|yolculuk\w*|sabı?r\w*|cesaret\w*|başarı\w*|umu[td]\w*|değer\w{0,3}|öğren\w+|anla\w+|hisset\w+|hissed(?!ar)\w+|hissi\w*|his(?:ler\w*)?)(?!\w)")
ZAMAN_ULACI_RE = re.compile(r"\w{2,}(?:[ıiuü]nc[ae]|[dt][ıiuü]ğ[ıiuü]n?m?(?:[ıiuü]z)?d[ae]|[dt][ıiuü]kç[ae]|(?:[ıiuüae]r|m[ae]z|yor|m[ıiuü]ş|[ae]c[ae]k)ken)$")
ULAC_DEGIL = frozenset("düşünce düşünceye güvence eğlence yalnızca".split())
# Metinler okunduktan ve sözcük oranları tarandıktan sonra eklenen ölçüler (insan-yz-olcumu.md › Veri ve yöntem).
ISARET_O_RE = re.compile(r"(?<!\w)o (?!(?:zaman\w*|yüzden|nedenle|sebeple|kadar\w*|da|de|h[aâ]lde|ki|ise|mu|muydu|değil|ol\w*)(?!\w))(?=\w)")
TEKLEME_RE = re.compile(r"(?<!\w)(?:ilk|tek|tam|sadece|yalnızca|en(?! (?:az|fazla|geç|erken|son)(?!\w)))(?!\w)")
IKI_NOKTA_RE = re.compile(r":(?= \S)")
AMA_RE = re.compile(r"(?<!\w)ama(?!\w)")
BAG_RE = re.compile(r"(?<!\w)(?:ile|olarak|olan|ancak|fakat|yani|bu)(?!\w)")
ANLATICI_NESNE_RE = re.compile(r"(?<!\w)(?:beni|bana)(?!\w)")
SEY_ISKELETI = r"\w+(?:[ae]n|[dt][ıiuü]ğ[ıiuü](?:m|n|m[ıiuü]z)?) (?:tek |ilk |asıl )?şey(?:ler)?"  # `en çok sevdiğim şey`, `canımı sıkan şey`
BAGLAC_ACILISI_RE = re.compile(r"(?:ama|fakat|ve|sonra|bir de|derken|üstelik|çünkü|oysa|yine de|şimdi|bugün|artık|belki|bazen|meğer|işte)(?!\w)")
ZAMAN_ACILISI_RE = re.compile(r"(?:ilk|başta|başlarda|önce|sonra|zamanla|ertesi|derken|şimdi|bugün|artık|sonunda|bir gün|o gün|o akşam|birkaç|üçüncü|ikinci|haftalar|günler|aylar|akşam|sabah|geriye)(?!\w)")
YAZILI_SAYI_RE = re.compile(r"(?<!\w)(?:iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin)(?= \w)")
OLUMSUZ_YUKLEM_RE = re.compile(r"(?:değil|yok)\w*|\w+m[ıiuü]yor\w*|\w+m[ae][dt][ıi]\w*|\w+m[ae]z\w*|\w+m[ae]m|\w+m[ae]m[ıi]ş\w*|\w+m[ae]y[ae]c\w*")
IKIZ_RE = re.compile(r"(?<!\w)(\w{3,}) ve (\w{3,})(?!\w)")
SES = str.maketrans("ıiuüaeğkbpcçdt", "IIIIAAKKBBCCDD")  # ek eşitliği için ses sınıfı
# Sayımlar: yaygın inançları ve rehberlerde anılan sözcükleri bütün türlerde sınar. Araç bunları işaretlemez, `--olc` ile sayim-olcumu.csv'ye yazılır.
_ = lambda p: rf"(?<!\w)(?:{p})(?!\w)"  # noqa: E731
SAYIM: dict[str, tuple[str, object]] = {  # ölçü: (birim, örüntü ya da cümle ölçütü)
    "uzun çizgi": ("1.000 sözcükte", r"—|–| - "),
    "düzeltme işareti": ("1.000 sözcükte", r"[âîû]"),
    "virgül": ("1.000 sözcükte", r","),
    "altı sözcük ve altı cümle": ("% cümle", lambda c: len(W.findall(c)) <= 6),
    "edilgen yüklem": ("% cümle", lambda c: lint.is_finite_passive((W.findall(lint.tr_lower(c)) or [""])[-1])),
    "olumsuz yüklem": ("% cümle", lambda c: bool(OLUMSUZ_YUKLEM_RE.fullmatch((W.findall(lint.tr_lower(c)) or [""])[-1]))),
    "tümel söz (`her`, `hep`, `hiç`, `bütün`)": ("1.000 sözcükte", _(r"her|hep|hiç|asla|tüm\w*|bütün\w*|tamamen|daima|hiçbir\w*|herkes\w*|kimse\w*")),
    "eş ekli ikizleme (`hızlı ve güvenli`)": ("1.000 sözcükte", None),
    "konuşma sözcüğü (`yani`, `işte`, `zaten`, `neyse`)": ("1.000 sözcükte", _(r"yani|işte|hani|neyse|falan|filan|vs|valla|vallahi|tabii?|aman|hadi|yahu|bi|inşallah|maşallah|ne bileyim|açıkçası|gel gelelim|malum|zaten")),
    "çekince (`sanırım`, `belki`, `bence`)": ("1.000 sözcükte", _(r"sanırım|galiba|belki(?: de)?|herhâ?lde|bence|bana göre|kanımca|muhtemelen|emin değilim|bilmiyorum|sanıyorum|zannediyorum|zannedersem|düşünüyorum|gibi geliyor|olabilir|olsa gerek|denebilir|diyebilirim")),
    "olumlu yargı (`güzel`, `harika`, `keyifli`)": ("1.000 sözcükte", _(r"güzel\w*|harika\w*|mükemmel\w*|keyif\w*|değerli\w*|güçlü\w*|başarılı\w*|muhteşem\w*|iyi(?:ydi|dir)?|hoş(?:tu|uma)?|şahane\w*|ilham\w*|büyülü\w*|sıcacık\w*|tatlı\w*|sevdiğim\w*|sevd\w+|bayıl\w+|teşekkür\w*")),
    "olumsuz yargı (`kötü`, `berbat`, `maalesef`)": ("1.000 sözcükte", _(r"kötü\w*|berbat\w*|saçma\w*|rezil\w*|sıkıcı\w*|sinir\w*|nefret\w*|bıkt\w+|maalesef|ne yazık ki|yetersiz\w*|başarısız\w*|çirkin\w*|gereksiz\w*|lanet\w*|üzücü\w*|yanlış\w*|beğenmed\w+|sevmed\w+|sevmem|sevmiyorum|rahatsız\w*|kızd\w+|üzüld\w+|zor(?:du|dur|unda)?")),
    "benzetme (`gibi`, `sanki`, `adeta`)": ("1.000 sözcükte", _(r"gibi(?:ydi|yim|dir)?|sanki|[aâ]deta|tıpkı|misali|andır\w+")),
    "soru cümlesi": ("% cümle", r"\?[\s\"”’)»]*$"),
    "ünlem cümlesi": ("% cümle", r"![\s\"”’)»]*$"),
    "gülücük ve emoji": ("1.000 sözcükte", r"[:;=]-?[)d(p]+|[\U0001F300-\U0001FAFF☀-➿]"),
    "ilk üç cümlede selam (`merhaba`, `arkadaşlar`)": ("% metin, açılış", _(r"merhaba\w*|selam\w*|arkadaşlar|dostlar|günaydın|sevgili \w+")),
    "son üç cümlede veda, teşekkür ya da çağrı": ("% metin, kapanış", _(r"görüş(?:mek|ürüz|elim)\w*|sağlıcakla|hoşça ?kal\w*|iyi günler|iyi çalışmalar|iyi okumalar|teşekkür\w*|sevgiler\w*|kolay gelsin|umarım|yorum\w*|bekliyorum|dilerim|selametle|esen kal\w*")),
    "ilk cümlede zaman sözü": ("% metin, ilk cümle", r"geçen |geçtiğimiz|yıllar|uzun (?:zaman|süre)|bu (?:yaz|sabah|hafta|yıl)|dün|bir (?:sabah|akşam|gün)|sabah|akşam|hafta sonu"),
    "çay ya da kahve": ("% metin", _(r"çay\w{0,4}|kahve\w*|fincan\w*|demle\w+")),
    "sabah, akşam ya da gece": ("% metin", _(r"sabah\w*|akşam\w*|gece\w*")),
    "`fark ettim`": ("% metin", _(r"fark ett\w+")), "`meğer`": ("% metin", _(r"meğer\w*")), "`itiraf`": ("% metin", _(r"itiraf\w*")), "`hâlâ`": ("% metin", _(r"hâlâ|hala")),
    "`sanki`": ("% metin", _(r"sanki")), "`küçük`": ("% metin", _(r"küçük\w*")),
    "`sonuç olarak`": ("% metin", _(r"sonuç olarak")), "`Selim`": ("% metin", _(r"selim\w*")),
    # Kişisel yazıda modelin bıraktığı ve sarıldığı sözler (sözcük taramasından seçildi).
    "`yani`": ("% metin", _(r"yani")), "`ile`": ("% metin", _(r"ile")), "`ancak`, `fakat`": ("% metin", _(r"ancak|fakat")), "`olarak`, `olan`": ("% metin", _(r"olarak|olan")),
    "`zaten`, `neyse`, `falan`, `bi`": ("% metin", _(r"zaten|neyse|falan|filan|bi")), "`çok`": ("1.000 sözcükte", _(r"çok")),
    "`şey`": ("% metin", _(r"şey\w*")), "`her`": ("% metin", _(r"her")), "`bile`": ("% metin", _(r"bile")), "`bazen`": ("% metin", _(r"bazen")), "`biraz`, `birkaç`": ("% metin", _(r"biraz|bir ?kaç")),
    "`tabii`, `açıkçası`, `galiba`": ("% metin", _(r"tabii?|açıkçası|galiba")), "`gibi geldi`, `gibi hissettim`": ("% metin", _(r"gibi (?:gel|hisset)\w+")), "`saatlerce`, `yıllardır`": ("% metin", _(r"\w+l[ae]rc[ae]|\w+l[ae]rd[ıi]r")),
    "`-An şey`, `-DIğIm şey` iskeleti": ("% metin", _(SEY_ISKELETI)), "`-DIğIm o` ve ad": ("% metin", _(r"\w+[dt][ıiuü]ğ[ıiuü]m o \w+")),
    "`İlk` ile açılan cümle": ("% metin", r"(?:^|(?<=[.!?…] )|(?<=\n))ilk "), "üç nokta": ("1.000 sözcükte", r"\.\.\.?|…"), "ikileme (`yavaş yavaş`)": ("1.000 sözcükte", r"(?<!\w)(\w{2,}) \1(?!\w)"),
    "`kendime`, `kendimi`": ("1.000 sözcükte", _(r"kendim\w*")), "birinci çoğul kişi (`biz`, `-dIk`, `-yoruz`)": ("1.000 sözcükte", _(r"biz(?:i|e|im|den|de|ler\w*)?|\w+(?:yoruz|[dt][ıiuü]k|m[ae]l[ıi]y[ıi]z|[ae]c[ae]ğ[ıi]z|[aeıiuü]r[ıiuü]z)")), "tırnaklı söz": ("1.000 sözcükte", r"[“«\"](?=\w)"),
}
del _
SAYIM_RE = {ad: re.compile(p) for ad, (_birim, p) in SAYIM.items() if isinstance(p, str)}
# Model sütunları yalnız tonu taşıyan özellikler ve sayımlar için yazılır.
TON_OZELLIKLERI = ("kapanis_dersi", "sahne", "beden", "ad_duygu", "isaret_o", "tekleme")
# Kişisel blog istemlerinden konusu yazılım, sunucu ya da araç olanlar: sahne ve duygunun istemden gelmediğini sınar.
TEKNIK_ISTEMLER = frozenset(f"blog-{i:02d}" for i in (4, 6, 7, 10, 12, 17, 20, 22, 24, 28, 30, 31, 38, 39, 43, 44, 46, 47, 49))
GECMIS_EKLER = ("-DI", "-mIştI", "-Iyordu", "-ArdI", "-AcAktI")
# Aynı işlevde iki seçenek: modellerin ağır bastığı biçim, karşısındaki biçim. `Neden` sorusu ve `adım` sayılmaz.
CIFTLER = (("biçimde", r"\w+ (?:bir )?biçimde", "şekilde", r"\w+ (?:bir )?şekilde"), ("yalnızca", r"yalnızca|yalnız", "sadece", r"sadece"),
           ("kez", r"kez", "kere, defa", r"kere|defa"), ("karşın", r"karşın", "rağmen", r"rağmen"), ("yanıt", r"yanıt\w*", "cevap", r"cevap\w*|cevab\w*"),
           ("koşul", r"koşul\w*", "şart", r"şart\w*"), ("yeniden", r"yeniden", "tekrar", r"tekrar(?!la)\w*"),
           ("birlikte", r"birlikte", "beraber", r"beraber\w*"), ("içinde", r"içinde\w*", "içerisinde", r"içerisinde\w*"), ("yıl", r"yıl\w*", "sene", r"sene\w*"),
           ("ad, adlı", r"ad(?:ı|ını|ının|ıyla|lı|ları\w*)", "isim, isimli", r"isi?m(?:i|ini|inin|iyle|li|leri\w*)?"),
           ("nedeni, nedenle", r"neden(?:i\w*|ler\w*|le|den)", "sebebi, sebeple", r"sebe(?:p|b)\w*"), ("deneyim", r"deneyim\w*", "tecrübe", r"tecrübe\w*"),
           ("örneğin", r"örneğin", "mesela", r"mesel[aâ]"), ("yarar", r"yarar(?:ı\w*|ları\w*|lı\w*)", "fayda", r"fayda(?:s\w*|lar\w*|lı\w*)?"),
           ("belirli", r"belirli", "belli", r"belli"), ("tüm", r"tüm", "bütün", r"bütün"), ("gereksinim", r"gereksinim\w*", "ihtiyaç", r"ihtiya[çc]\w*"))

# id: (ad, birim, yapay zekâ yönü, ne yapılır, ne yapılmaz, kural)
OZELLIKLER: dict[str, tuple[str, str, int, str, str, str]] = {
    "kok_yineleme": ("içerik kökü yinelemesi", "%", -1, "Terimi ve ana sözcüğü sabit tut; eş anlamlıya dönmüş yinelemeyi kaynağın sözcüğüne geri al.",
                     "Oranı yükseltmek için sözcük yineleme.", "turkce-baglayicilar.md › Yakın tekrar: terim sabit, çevresi değişken"),
    "uzunluk_sapmasi": ("cümle uzunluğu sapması", "sözcük", -1, "Tek ilişki taşıyan eşit boylu cümleleri bağla; tek başına duran ana bulguyu kısa ver.",
                        "Cümleleri rastgele kısaltıp uzatma.", "turkce-oruntuler.md › Eş uzunlukta cümleler"),
    "yuklem_cesidi": ("yüklem türü çeşitliliği", "bit", -1, "Yüklem türünü bilgi seçsin: yapılan iş, durum, tanım ve geçmiş olay aynı ekle bitmez.",
                      "Kip ve zamanı çeşitlilik için değiştirme.", "turkce-oruntuler.md › `-maktadır/-mektedir` zinciri"),
    "islev_sozcugu": ("işlev sözcüğü payı", "%", -1, "Adlaştırma zincirini çekimli fiille aç; `olan`, `için`, `ile`, `daha`, `çok` gerekli yerde kalsın.",
                      "Boş bağlayıcı ekleme.", "turkce-oruntuler.md › İsim-fiil yığılması"),
    "de_da": ("`de/da` bağlacı", "1.000 sözcükte", -1, "Ekleme ve odağı kuran `de/da`yı silme.", "Vurgu yokken serpiştirme.", "turkce-baglayicilar.md › İlişkiye göre katalog"),
    "rakam": ("rakam", "1.000 sözcükte", -1, "Kaynakta sayı, tarih, ölçü varsa genel sözün yerine onu yaz.", "Kaynakta yoksa uydurma; eksikse kullanıcıya bildir.", "insan-yz-olcumu.md › Bulgular"),
    "ozel_ad": ("özel ad", "1.000 sözcükte", -1, "Kaynaktaki kişi, kurum, yer adını genel ada çevirme.", "Kaynakta olmayan ad, kaynak ve tanık ekleme.", "insan-yz-olcumu.md › Bulgular"),
    "uclu": ("üçlü sıralama (X, Y ve Z)", "1.000 sözcükte", 1, "Sıralamada kaynağın öge sayısını koru; anlamı aynı üçüncü ögeyi çıkar.", "Gerçek üç ögeyi ikiye indirme.",
             "turkce-oruntuler.md › Üçlü sıralama alışkanlığı"),
    "noktali_virgul": ("noktalı virgül", "1.000 sözcükte", 1, "Bağımsız önermeyi ayrı cümle yap ya da ilişkisini adıyla kur.", "Yasaklama: ögeleri virgüllü sıralamada ve özgün Türkçede yeri var.",
                       "turkce-oruntuler.md › Noktalama ve biçim koruması"),
    "iyla": ("`-(s)IylA` zarfı ve edatı", "1.000 sözcükte", 1, "`yoluyla`, `aracılığıyla`, `amacıyla` zincirini fiille kur: `ölçerek`, `için`.", "Terim ve kalıp edatı bozma.", "turkce-oruntuler.md › İsim-fiil yığılması"),
    "soylem_acilisi": ("söylem belirleyicisiyle açılan cümle", "%", 1, "İlişki önermeler arasında zaten açıksa belirleyiciyi sil.", "Gerçek karşıtlık ve nedeni silme.", "turkce-baglayicilar.md › Yapı seçimi: ek, ilgeç, bağlaç, bağlaçsız"),
    "degil_karsitligi": ("`X değil, Y` karşıtlığı", "1.000 sözcükte", 1, "Okurun gerçekten sandığı şeyi düzeltmiyorsa yalnız Y'yi söyle.", "Gerçek düzeltmeyi silme.", "turkce-oruntuler.md › Olumsuz karşıtlık kalıpları"),
    "en_uzun_cumle": ("en uzun cümle", "sözcük", -1, "Tek ilişkiyi taşıyan düşünceyi yarıda kesme; uzaması gereken cümle uzasın.", "Uzunluk için cümle birleştirme.", "ton-ve-anlati.md › Cümle hep orta boyda"),
    "ad_yuklem": ("ad yüklemli ya da yüklemsiz cümle", "%", -1, "Durumu, düşünceyi ve değerlendirmeyi düz söyle: `Pahalı. Ama değer.`", "Fiilli cümleyi ada çevirme.", "ton-ve-anlati.md › Olay var, yorum yok"),
    "zaman_ulaci": ("`-DIğIndA`, `-IncA`, `-ken` ulacı", "1.000 sözcükte", 1, "Olayı kendi cümlesiyle ver: `Eve vardım.` İkinci cümle ondan sonra gelsin.", "Eş zamanlılığı ve koşulu taşıyan ulacı bozma.", "ton-ve-anlati.md › Her cümle bir ulaçla açılıyor"),
    "baglac_acilisi": ("`Ama`, `Ve`, `Sonra`, `Şimdi` ile açılan cümle", "%", 1, "Dönüş cümleden anlaşılıyorsa bağlacı sil.", "Gerçek karşıtlığı silme.", "ton-ve-anlati.md › Her cümlede küçük dönüş"),
    "sahne": ("sahne ve duyu sözcüğü", "1.000 sözcükte", 1, "Yığılmışsa seyrelt: yapılan işi ve bu yazıya ait ayrıntıyı bırak, hazır ışığı ve havayı çıkar.", "Tek başına duran sahneyi ve yazarın verdiği gerçek ayrıntıyı silme.", "ton-ve-anlati.md › Dekor"),
    "beden": ("bedene yazılmış duygu (`kalbim`, `içim`, `nefes`)", "1.000 sözcükte", 1, "Belirtiler yığılmışsa birini bırak ya da duyguyu kendi adıyla ver.", "Tek belirtiyi ve olayın parçası olan beden sözünü silme.", "ton-ve-anlati.md › Duygu bedende"),
    "ad_duygu": ("adı konmuş duygu (`mutlu`, `korktum`, `hissettim`)", "1.000 sözcükte", 1, "Aynı duyguyu ikinci kez söyleyen cümleyi çıkar.", "Yazarın adını koyduğu duyguyu bedene çevirme ya da nötrleme.", "ton-ve-anlati.md › Duygu bedende"),
    "isaret_o": ("işaret eden `o` (`o eski kasa`, `o an`)", "1.000 sözcükte", 1, "`O`nun gösterdiği şey metinde geçmediyse `o`yu sil ya da şeyin adını yaz.", "Zamir `o`yu, `o gün`ü ve `o yüzden`i silme.", "ton-ve-anlati.md › Nostaljik `o`"),
    "tekleme": ("tekleme ve üstünlük (`ilk`, `tek`, `tam`, `en`, `sadece`)", "1.000 sözcükte", 1, "Sayım ya da karşılaştırma yoksa vurguyu sil: `en sevdiğim tek an` → `sevdiğim an`.", "Kapsamı bildiren `yalnızca`yı ve gerçek sırayı silme.", "ton-ve-anlati.md › Her şey ilk, tek ve en"),
    "ama": ("`ama` bağlacı", "1.000 sözcükte", 1, "Beklenti ve dönüş yoksa iki olayı sırala.", "Gerçek karşıtlığı silme.", "ton-ve-anlati.md › Her cümlede küçük dönüş"),
    "bag_sozcugu": ("düz bağ sözcüğü (`ile`, `olarak`, `olan`, `ancak`, `yani`, `bu`)", "1.000 sözcükte", -1, "Yazı dilinin bağ sözcüğünü bırak: `ancak`, `ile`, `olarak` samimi metinde de durur.", "Oranı yükseltmek için bağ ekleme, `bu durum` paketini geri getirme.", "ton-ve-anlati.md › Sarıldığı ve bıraktığı sözler"),
    "anlatici_nesne": ("anlatıcı nesne (`beni`, `bana`)", "1.000 sözcükte", 1, "Özne eşyaysa anlatıcıyı özne yap: `Ekran beni şaşırttı` → `Ekrana şaşırdım`.", "Kişinin yaptığını (`annem bana sordu`) çevirme.", "ton-ve-anlati.md › Eşya konuşur, anlatıcı dinler"),
    "iki_nokta": ("cümle içinde iki nokta", "1.000 sözcükte", 1, "`Önemli bir ayrıntı var: …` yerine ayrıntıyı doğrudan yaz.", "Listeyi, alıntıyı, kodu ve alan etiketini bozma.", "turkce-oruntuler.md › Noktalama ve biçim koruması"),
    "ve": ("`ve` bağlacı", "1.000 sözcükte", 1, "Ayrı bilgi taşımayan ikinci ögeyi çıkar, iki önermeyi ilişkisiyle bağla.", "Kaynağın iki ögesini teke indirme.", "turkce-ritim-ve-ceviri-kokusu.md › Çekimli cümle zinciri ve bağlaç yoğunluğu"),
    "bir": ("`bir` sözcüğü", "1.000 sözcükte", 1, "Sayı, belirsizlik ya da nitelik taşımayan `bir`i sil.", "`Tek bir`, `birden fazla` ve olumsuzun kapsamındaki `bir`i silme.", "turkce-ritim-ve-ceviri-kokusu.md › `Bir` fazlası"),
    "seslenme": ("okura seslenme (`sen`, `siz`)", "1.000 sözcükte", 1, "Çağrıyı bir kez söyle, yinelenen öğüdü çıkar.", "Yazarın açık çağrısını, kılavuzda ve yazışmada seslenmeyi silme.", "ton-ve-anlati.md › Tavır: sözcük değil duruş"),
    "aydinlanma": ("aydınlanma sözü (`fark ettim`, `anladım`, `meğer`)", "1.000 sözcükte", 1, "Fark edilen şeyi doğrudan yaz.", "Kaynağın bilgi kaynağını (`sonradan öğrendim`) silme.", "ton-ve-anlati.md › Aydınlanma"),
    "yazili_sayi": ("yazıyla küçük sayı", "1.000 sözcükte", 1, "Kaynakta tarih, saat, ölçü varsa onu yaz.", "Kaynağın yazıyla verdiği sayıyı rakama çevirme.", "ton-ve-anlati.md › Ad ve tarih yok"),
    "parantez": ("ayraç", "1.000 sözcükte", -1, "Yazarın ayraç içi sözünü ve yan notunu bırak.", "Süs için ayraç ekleme.", "ton-ve-anlati.md › Yan yol yok"),
    "paragraf_oynakligi": ("paragraf boyu oynaklığı", "%", -1, "Paragraf, taşıdığı işin ağırlığı kadar uzasın: geçiştirilen şey bir cümle, asıl olay uzun.", "Paragrafı rastgele bölme.", "ton-ve-anlati.md › Eşit paragraflar"),
    "tek_cumle_paragraf": ("tek cümlelik paragraf", "%", -1, "Kendi başına duran bilgiyi eşit boylu paragrafa tamamlama.", "Vurgu için cümleyi tek başına bırakma.", "ton-ve-anlati.md › Eşit paragraflar"),
    "zaman_acilisi": ("zaman ya da sıra sözüyle açılan paragraf", "%", 1, "`Başta … Zamanla … Şimdi` sırasını kaldır; paragrafı konusuyla aç.", "Gerçek zaman bilgisini silme.", "ton-ve-anlati.md › Zaman şeridi"),
    "kapanis_dersi": ("kapanışta ders ya da genelleme", "% metin", 1, "Olaydan çıkan düşünceyi sarmalayıcısız bırak, her yazıya uyan özdeyişi çıkar.", "Yazarın duygusunu, yargısını ve tek düşüncesini silme.", "ton-ve-anlati.md › Kapanış dersi"),
    "siradan_sozcuk": ("sıradan sözcük (`konu`, `şekil`, `ilgili`, `bazı`, `sebep`)", "1.000 sözcükte", -1, "İki sözcük aynı işi görüyorsa herkesin kullandığını yaz: `bahsetmek`, `gerekli`, `bütün`.", "Oranı yükseltmek için sözcük serpiştirme.",
                       "sozcuk-secimi.md › Sıradan sözcük önce gelir"),
    "kalip_eylem": ("kalıplaşmış eylem (`söz etmek`, `kabul etmek`, `üzerinde durmak`)", "1.000 sözcükte", -1, "Türkçenin hazır eylemini kullan: `söz konusu`, `ortaya çıkmak`, `dikkate almak` dolgu değildir.", "Yalın fiilin yettiği yere kalıp ekleme.",
                    "sozcuk-secimi.md › Kalıplaşmış eylem"),
    "sisen_sozcuk": ("modele özgü sözcük (`artırmak`, `kritik`, `bütüncül`, `mekanizma`)", "1.000 sözcükte", 1, "Yığılmışsa neyin, ne kadar, nasıl değiştiğini söyle ya da sözcüğü çıkar.", "Kaynağın terimini ve yazarın seçimini değiştirme.",
                     "sozcuk-secimi.md › Modele özgü sözcük"),
    "asiri_ifade": ("modelin aşırı kullandığı ifadeler", "1.000 sözcükte", 1, "Birikmişse işlevine bak; bulguyu kendi fiiliyle söyle.", "Tek sözcüğü yasaklama ya da eş anlamlısıyla değiştirme.",
                    "insan-yz-olcumu.md › Aşırı kullanılan ifadeler"),
}

YAPI = ("paragraf_oynakligi", "tek_cumle_paragraf", "zaman_acilisi", "kapanis_dersi")  # metnin bütününden ölçülür, kesilmez

# Belge sıklığı ayrışan adaylar elle ikiye ayrıldı: anlatım (biçem) ve konu (içerik). Yalnız anlatım sözcükleri listeye girer;
# `belediye`, `microsoft`, `madde` gibi konu sözcükleri iki tarafın farklı konular yazmasından doğar (yöntem: Kobak ve ark. 2025).
BICEM = {
    ("akademik", "yz"): "bulgular; sonuç olarak; göstermektedir; yalnızca; koymaktadır; benimsenmiş; biçimde; çözümlenmiştir; aracılığıyla; yoluyla; karşın; saptanmıştır; "
                        "belirgin; önerilmektedir; koymuştur; olarak öne; ayrıca; kıyasla; yönde; bütüncül; bu doğrultuda; öne çıkmaktadır; güçlendirilmesi; çoğunlukla; "
                        "göstermiştir; değerlendirilmiştir; belirlenmiştir; oluşturmaktadır; sınırlı; düzeyde; daha yüksek; doğrudan; birlikte; olduğunu ortaya",
    ("haber", "yz"): "belirterek; saatlerinde; özellikle; vurguladı; duyurdu; belirtti; ifade etti; diye konuştu; yoğun; boyunca; törenle; önümüzdeki; beklendiğini; "
                     "etkili; geniş; katkı; kapsamında; yeniden; modern; bildirdi; bildirildi; bekleniyor; ardından",
    ("blog", "yz"): "yalnızca; kez; hâlâ; küçük; unutma; yeniden; asıl; çoğu zaman; yüzden; öneririm; gerçekten; geçen hafta; tek bir; içinde; çünkü; fark; henüz; şunu; "
                    "her zaman; ardından; en çok; saatlerce; doğrudan; üstelik; çok daha; gerekir; o an; sade; karmaşık; işte tam; anında; mutlaka; bazen; adım adım; "
                    "kritik; gereksiz; temiz; ya da; yerine; hiçbir; genellikle; bu noktada; çoğu; bir de",
    ("teknik", "yz"): "ardından; yeniden; biçimde; böylece; kritik; benzersiz; öncelikle; amacıyla; ise; tamamlandıktan; gerçekleştirilir; yalnızca; genellikle; başarıyla; sırasında",
    ("hukuk", "yz"): "biçimde; yalnızca; hâlinde; gerektirir; anlaşılmaktadır; varılmıştır; açıklanan nedenlerle; tek başına; fiilen; güvence altına; altına alınan; belirli; "
                     "amaçla; kapsar; hâllerde; karşın",
    ("kisisel", "yz"): "hâlâ; hissettim; kez; bazen; küçük bir; o an; küçük; sanki; nefes; fark ettim; saatlerce; geçen hafta; anladım; meğer; kendime; nihayet; ama; her şey; mükemmel; hafif; tabii; "
                       "sade; bile; içimde; itiraf edeyim; itiraf; baktım; yeniden; gerçekten; üçüncü; ilk gün; bu kez; ilk kez; ertesi; uzun zamandır; kendimi; asıl; tuhaf; gibiydi; bu sefer; yarım; "
                       "o kadar; birkaç; bir anda; yine de; derin; sonunda; hiçbir; düşündüm; neredeyse; şimdi; en sevdiğim; her gün; dönüp; titriyordu; yıllardır; bir de; yerine; yalnızca",
    ("akademik", "insan"): "içerisinde; ile ilgili; olan; de; da; alanında; bu çalışmada; itibaren; pek; her; ilk; kadar; amaçlanmıştır; birçok; günümüzde; ait; yer alan; önem; "
                           "olması; iyi; diğer; konusu; yapılan; sonucunda; önemli; tüm; biri; üzerinde; bu nedenle; gelen; olup; veya; görülmektedir; uygun; bağlamında; için; "
                           "kendi; oluşan; sahiptir; üzere; hem de",
    ("kisisel", "insan"): "ile; ancak; hiç bir; bir kaç; dolayı; şöyle; çeşitli; daha sonra; yani; bunun; çok fazla; vs; fakat; tarafından; veya; hala; bundan; ilgili; fazla; hakkında; şekilde; sahip; "
                          "olarak; olan; diğer; beraber; birisi; falan; düşünüyorum; pek; böyle; ayrıca; şu; evet; bir şekilde; olacak; farklı; tüm; önemli; güzel bir",
    ("haber", "insan"): "sonra; tarihinde; tarafından; olduğu; hakkında; yılında; şu; yaptı; ilgili; ayrıca; eski; genel; diğer",
    ("blog", "insan"): "içerisinde; tabi; beraber; bir çok; bulunan; imkanı; çok güzel; güzel bir; ile birlikte; konuda; biz; tarafından; yukarıdaki; olursak; vs; pek; hala; genel; "
                       "bazı; yer alan; diğer; istediğimiz; bir şekilde; sahip; daha önce; konusunda; olması; herhangi; olan; vardır; gerek; aşağıdaki; öncelikle; beri; ilk olarak; "
                       "kullanarak; fakat; bize; uygun; bu durumda; ihtiyaç; biraz daha; ufak; farklı; aslında; daha fazla; olduğu",
    ("teknik", "insan"): "aşağıdaki; olan; çok; bulunmaktadır; bunu; daha fazla; hakkında; iyi; gerekmektedir; herhangi bir; diğer; nasıl; de; da; sahip; ancak; eğer; olması; "
                         "birkaç; kendi; bulunan; tarafından; üzerinde; farklı; kullanarak",
    ("hukuk", "insan"): "ile ilgili; halinde; belirterek; tarafından yapılan; sadece; anılan; bir şekilde; içerisinde; dışında; adına; yer alan; bütün; itibarıyla; gerektiğinde; "
                        "hallerde; olan; şekilde",
}


KISI = r"(?:m|n|k|n[ıiuü]z|l[ae]r)?"
# Cümlenin son sözcüğünden yüklem eki. Sıra önemlidir: bileşik ek yalın ekten önce sınanır. UD BOUN ve IMST ile sınandı.
YUKLEM_EKLERI = tuple((ad, re.compile(f"(?:{p})$")) for ad, p in (
    ("-Iyordu", rf"yordu{KISI}|yorlardı"),
    ("-mIştI", rf"m[ıiuü]şt[ıiuü]{KISI}|m[ıiuü]şl[ae]rd[ıi]"),
    ("-AcAktI", rf"[ae]c[ae]kt[ıi]{KISI}|m[ae]kt[ae]yd[ıi]{KISI}"),
    ("-mAlI", rf"m[ae]l[ıi]yd[ıi]{KISI}"),
    ("ad", rf"y[dt][ıiuü]{KISI}|(?:yok|değil|gerek|lazım)[dt][ıiuü]{KISI}|^vardı"),  # `vardık`, `vardım` varmak fiilidir
    ("-ArdI", rf"\w(?:[ıiuüae]r|m[ae]z)[dt][ıiuü]{KISI}|\w(?:[ıiuüae]r|m[ae]z)l[ae]rd[ıi]"),
    ("-mAktA", r"m[ae]kt[ae](?:y[ıi]m|y[ıi]z|d[ıi]r)?(?:l[ae]r)?"),
    ("-mIştIr", r"m[ıiuü]ş(?:t[ıiuü]r(?:l[ae]r)?|l[ae]rd[ıi]r)"),
    ("-Iyor", r"yor(?:um|sun|uz|sunuz|lar)?"),
    ("-AcAk", r"[ae]c[ae](?:k|ğ[ıi]m|ks[ıi]n|ğ[ıi]z|ks[ıi]n[ıi]z|kl[ae]r|kt[ıi]r)"),
    ("-mAlI", r"m[ae]l[ıi](?:y[ıi]m|s[ıi]n(?:[ıi]z)?|y[ıi]z|d[ıi]r|l[ae]r)?"),
    ("-mIş", r"m[ıiuü]ş(?:[ıiuü]m|s[ıiuü]n(?:[ıiuü]z)?|[ıiuü]z|l[ae]r)?"),
    ("-DI", rf"\w[dt][ıiuü]{KISI}"),
    ("-DIr", r"\w[dt][ıiuü]rl[ae]r"),
    ("ad", r"(?<![ıiuüae]r)(?<!m[ae]z)l[ae]r"),  # çoğul ad: `yerler`, `çocuklar`; `gelirler`, `bilmezler` geniş zamandır
    ("-Ir", r"\w(?:(?<![dt])[ıiuü]r|(?<=[aeıioöuürln]t)[ıiuü]r|[ae]r)(?:[ıiuü]m|s[ıiuü]n(?:[ıiuü]z)?|[ıiuü]z|l[ae]r)?|\wm[ae]z(?:s[ıiuü]n(?:[ıiuü]z)?|l[ae]r)?|\wm[ae]m|\wm[ae]y[ıi]z"),
    ("-DIr", r"\w[dt][ıiuü]r(?:l[ae]r)?"),
))
YUKLEM_SINIFLARI = ("-DI", "-mIştI", "-Iyordu", "-ArdI", "-AcAktI", "-mIş", "-mIştIr", "-Iyor", "-Ir", "-mAktA", "-DIr", "-AcAk", "-mAlI", "ad")
DIZI = "en uzun dizi"
GECIS = "ek geçişi"
GECIS_CIFT = 5  # daha az ardışık çiftte oran tek cümleyle oynar
YUKLEM_ISLEVI = {
    "-DI": "olay çizgisi", "-mIştI": "olaydan önce olmuş artalan", "-Iyordu": "olay sırasında süren artalan", "-ArdI": "geçmişte alışkanlık", "-AcAktI": "geçmişte beklenen ya da süren",
    "-mIş": "duyulan, sonradan anlaşılan", "-mIştIr": "resmî bildirim", "-Iyor": "süren durum, güncel yorum", "-Ir": "genel geçer, alışkanlık", "-mAktA": "resmî süren durum",
    "-DIr": "tanım, kesinleme", "-AcAk": "beklenti, plan", "-mAlI": "gereklilik", "ad": "durum, değerlendirme, eksiltili söz"}
YUKLEM_DEGIL = frozenset("var yok değil kadar her bir beraber tekrar kenar pazar yazar sefer haber eser değer yer şehir nehir sır tür kültür çukur hayır şair demir ömür şimdi kendi yedi kedi adı tadı altı dedikodu "
                         "karar zarar nar çınar pınar duvar damar cevher ".split())


_KOKLER: dict[str, set[str]] = {}
YAPIM_EKLERI = tuple(re.compile(p + "$") for p in (  # olumsuzluk, yeterlik, tezlik, ettirgen, edilgen, dönüşlü, işteş
    r"m[ae]", r"y?[ae]bil", r"y?[ıiuü]ver", r"[dt][ıiuü]r", r"(?<=[aeıioöuülr])t", r"[ıiuü]r", r"[ıiuü]l", r"(?:(?<=[aeıioöuü])|[ıiuü])n", r"(?:(?<=[aeıioöuü])|[ıiuü])ş"))
AD_EKI_RE = re.compile(r"(?:l[ae]r[ıi](?:m[ıi]z|n[ıi]z|m|n)?|[ıiuü]?m(?:[ıiuü]z)?|[ıiuü]?n(?:[ıiuü]z)?|l[ae]r|[dt][ae]n)$")  # iyelik, çokluk, çıkma
ADLASTIRMA_RE = re.compile(r"\w{2,}(?:m[ae]k|l[ıiuü]k|s[ıiuü]z|l[ıiuü]|[cç][ıiuü]|s[ae]l)$")
DI_RE = re.compile(rf"[dt][ıiuü]{KISI}$")
AD_YUKLEMI = frozenset("bu buy şuy oy değil yok lazım yakın kesin".split())  # `buydu`, `yakındı`: `buymak`, `yakınmak` seyrektir
KISI_GENIS = r"(?:[ıiuü]m|s[ıiuü]n(?:[ıiuü]z)?|[ıiuü]z|l[ae]r)?"


def kokler() -> dict[str, set[str]]:
    """Zemberek kök dizini: eylem kökleri mastarsız (`getir`), ad soyundan sözcükler yalın biçimleriyle."""
    if not _KOKLER:
        _KOKLER.update(eylem=set("gid tad güd did".split()), ad=set("bu şu o buy şuy oy değil böyle şöyle öyle nasıl kim ne".split()))
        with gzip.open(ROOT / "sozluk" / "veri" / "kokler.tsv.gz", "rt", encoding="utf-8", newline="") as handle:
            for r in csv.DictReader(handle, delimiter="\t"):
                if r["tur"] == "eylem":
                    kok = re.sub(r"m[ae]k$", "", r["kok"])
                    _KOKLER["eylem"] |= {kok, kok[:-1] + "d"} if kok.endswith("et") else {kok}  # `edildi`, `hissedildi`
                elif r["tur"] not in ("ünlem", "soru"):
                    _KOKLER["ad"].add(r["kok"])
        _KOKLER["ad"] -= {"ayırt", "tanın"}
    return _KOKLER


def eylem_govdesi(govde: str, derinlik: int = 4) -> bool:
    """Kök dizininde olan ya da olumsuzluk, yeterlik ve çatı eki soyulunca orada bulunan gövde: `kapatıl`, `yaptırama`, `edil`."""
    if govde in kokler()["eylem"]:
        return True
    return derinlik > 0 and any((m := ek.search(govde)) and m.start() >= 2 and eylem_govdesi(govde[:m.start()], derinlik - 1) for ek in YAPIM_EKLERI)


def ad_govdesi(govde: str, derinlik: int = 2) -> bool:
    """Yalın ya da iyelik, çokluk ve çıkma ekli ad gövdesi: `soğuk`, `işim`, `düşünmek`, `mutsuz`, `çocuklar`."""
    ad = kokler()["ad"]
    if govde in ad or ADLASTIRMA_RE.fullmatch(govde) or govde[-1:] in tuple("bcdğ") and govde[:-1] + {"b": "p", "c": "ç", "d": "t", "ğ": "k"}[govde[-1]] in ad:
        return True
    m = AD_EKI_RE.search(govde)
    return bool(m) and derinlik > 0 and m.start() >= 2 and ad_govdesi(govde[:m.start()], derinlik - 1)


def genis_zaman(govde: str) -> bool:
    """`olur`, `söyler`, `hatırlar`, `gelmezler`: geniş zaman gövdesi mi? `-Ar` yalnız tek heceli eyleme gelir, `sorular` bu yüzden addır."""
    for g in {govde, re.sub(r"(?<=[rz])l[ae]r$", "", govde)}:
        adaylar = [g[:-1]] if re.search(r"[aeıioöuü]r$|m[ae]z$", g) else []
        if re.search(r"[ıiuü]r$", g) or re.search(r"[ae]r$", g) and len(re.findall(r"[aeıioöuü]", g[:-2])) == 1:
            adaylar.append(g[:-2])
        if any(len(a) >= 2 and eylem_govdesi(a) for a in adaylar):
            return True
    return False


def yuklem_eki(cumle: str) -> str:
    """Cümlenin son sözcüğündeki yüklem eki; ek yoksa ya da yüklem adsa ``ad``.

    Ek biçimi ada da benzer: `soğuktu`, `işimdi`, `düşünmekti` ek-fiilli ad yüklemi, `kadın` ile `mantar` yalın addır. `-DI`, `-ArdI`
    ve `-Ir` bu yüzden kök dizininde sınanır. Gövde ne eylem ne ad olarak tanınıyorsa biçime güvenilir."""
    words = W.findall(lint.tr_lower(re.sub(r"[\"“”»)\]]*\s*(?:\([^)]*\))?[\s.!?…:;)]*$", "", lint.SON_ATIF_RE.sub("", cumle))))
    if not words or re.sub(r"l[ae]r$", "", words[-1]) in YUKLEM_DEGIL or re.fullmatch(rf"id[ıi]{KISI}|vardı", words[-1]):
        return "ad"
    w = words[-1]
    ek = next((ad for ad, p in YUKLEM_EKLERI if p.search(w)), "ad")
    if ek in ("-DI", "-ArdI", "ad") and (m := DI_RE.search(w)):
        govde = w[:m.start()]
        if govde in AD_YUKLEMI:
            return "ad"
        if govde in kokler()["eylem"]:
            return "-DI"
        if ek == "-ArdI" and genis_zaman(govde):
            return ek
        unlu = govde[-1:] in tuple("aeıioöuü")  # ünlüyle biten ada ek-fiil `y` ile gelir: `çıkmaydı`; `çıkmadı` eylemdir
        if ek != "ad" and not unlu and govde in kokler()["ad"]:
            return "ad"
        if eylem_govdesi(govde):
            return "-DI"
        if ek != "ad" and (not unlu and ad_govdesi(govde) or ad_govdesi(w) or w[-1] in "ıiuü" and ad_govdesi(w[:-1])):
            return "ad"
    elif ek == "-DIr" and w.endswith(("lar", "ler")) and genis_zaman(w):  # `hatırlar`
        return "-Ir"
    elif ek == "ad" and len(words) > 3 and re.search(r"l[ae]r$", w) and w[:-1] in kokler()["eylem"]:  # `bekler`, `sınırlar`; kısa parçada çoğul ad olabilir
        return "-Ir"
    elif ek == "-Ir" and not genis_zaman(re.sub(rf"(?<=[rz]){KISI_GENIS}$", "", w)) and not re.search(r"m[ae](?:m|y[ıi]z)$", w) and ad_govdesi(w):
        return "ad"
    return ek


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def cumleler(text: str) -> list[str]:
    return [s for p in re.split(r"\n+", text) if p.strip() for s in lint.split_sentences(p.strip()) if W.search(s)]


def paragraflar(text: str) -> list[str]:
    ayrac = r"\n\s*\n" if re.search(r"\n\s*\n", text.strip()) else r"\n"
    return [p.strip() for p in re.split(ayrac, KOD.sub(" ", text)) if len(W.findall(p)) >= 3]


def asiri_ifadeler(kayit: str) -> tuple[str, ...]:
    if not SOZCUKLER.is_file():
        return ()
    with SOZCUKLER.open(encoding="utf-8", newline="") as handle:
        return tuple(r["ifade"] for r in csv.DictReader(handle) if r["kayit"] == kayit and r["yon"] == "yz")


_ASIRI: dict[str, re.Pattern[str]] = {}


def ifade_re(ifadeler) -> re.Pattern[str]:
    ordered = sorted(ifadeler, key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + ("|".join(map(re.escape, ordered)) or r"(?!)") + r")(?!\w)")


def asiri_re(kayit: str) -> re.Pattern[str]:
    if kayit not in _ASIRI:
        _ASIRI[kayit] = ifade_re(asiri_ifadeler(kayit))
    return _ASIRI[kayit]


def yapi(text: str) -> dict[str, float | None]:
    """Metnin bütününden ölçülen özellikler. Üç paragraftan kısa metinde paragraf ölçüsü yoktur."""
    paras = paragraflar(text)
    boylar = [len(W.findall(p)) for p in paras]
    son = lint.tr_lower(" ".join(cumleler(text)[-3:]))
    uzun = len(paras) >= 3
    return {
        "paragraf_oynakligi": 100 * statistics.pstdev(boylar) / statistics.mean(boylar) if uzun else None,
        "tek_cumle_paragraf": 100 * sum(len(cumleler(p)) == 1 for p in paras) / len(paras) if uzun else None,
        "zaman_acilisi": 100 * sum(bool(ZAMAN_ACILISI_RE.match(lint.tr_lower(p).lstrip("-–—\"'“” "))) for p in paras[1:]) / (len(paras) - 1) if uzun else None,
        "kapanis_dersi": 100.0 * bool(DERS_RE.search(son) or AYDINLANMA_RE.search(son)),
    }


def ozellikler(text: str, kayit: str) -> dict[str, float]:
    text = KOD.sub(" ", text)
    low = lint.tr_lower(text)
    words = W.findall(low)
    n = max(1, len(words))
    k = 1000 / n
    sents = cumleler(text)
    lengths = [len(W.findall(s)) for s in sents]
    ns = max(1, len(sents))
    kok = [w[:5] for w in words]
    icerik = [i for i, w in enumerate(words) if w not in ISLEV and len(w) > 3 and not w[0].isdigit()]
    turler = collections.Counter(str(lint.tense_class(lint.Sentence(1, 1, s))) for s in sents)
    palet = kullanim.palet(text)
    return {
        "kok_yineleme": 100 * sum(kok[i] in kok[max(0, i - 50):i] for i in icerik) / max(1, len(icerik)),
        "uzunluk_sapmasi": statistics.pstdev(lengths) if len(lengths) > 1 else 0.0,
        "yuklem_cesidi": -sum(v / ns * math.log2(v / ns) for v in turler.values()),
        "islev_sozcugu": 100 * sum(w in ISLEV for w in words) / n,
        "de_da": (words.count("de") + words.count("da")) * k,
        "rakam": len(re.findall(r"\d+(?:[.,]\d+)*", text)) * k,
        "ozel_ad": len(re.findall(r"(?<=[a-zçğıöşü0-9,;:)] )[A-ZÇĞİÖŞÜ]\w+", text)) * k,
        "uclu": len(UCLU_RE.findall(low)) * k,
        "noktali_virgul": text.count(";") * k,
        "iyla": sum(bool(re.match(r"\w+[ıiuü]yl[ae]$", w)) for w in words) * k,
        "soylem_acilisi": 100 * sum(bool(SOYLEM_RE.match(lint.tr_lower(s).lstrip("-–—\"'“” "))) for s in sents) / ns,
        "degil_karsitligi": len(re.findall(r"\bdeğil[,;]", low)) * k,
        "asiri_ifade": len(asiri_re(kayit).findall(low)) * k,
        "en_uzun_cumle": float(max(lengths, default=0)),
        "ad_yuklem": 100 * sum(yuklem_eki(s) == "ad" for s in sents) / ns,
        "zaman_ulaci": sum(bool(ZAMAN_ULACI_RE.fullmatch(w)) and w not in ULAC_DEGIL for w in words) * k,
        "baglac_acilisi": 100 * sum(bool(BAGLAC_ACILISI_RE.match(lint.tr_lower(s).lstrip("-–—\"'“” "))) for s in sents) / ns,
        "sahne": len(SAHNE_RE.findall(low)) * k,
        "beden": len(BEDEN_RE.findall(low)) * k,
        "ad_duygu": len(AD_DUYGU_RE.findall(low)) * k,
        "isaret_o": len(ISARET_O_RE.findall(low)) * k,
        "tekleme": len(TEKLEME_RE.findall(low)) * k,
        "ama": len(AMA_RE.findall(low)) * k,
        "bag_sozcugu": len(BAG_RE.findall(low)) * k,
        "anlatici_nesne": len(ANLATICI_NESNE_RE.findall(low)) * k,
        "iki_nokta": len(IKI_NOKTA_RE.findall(text)) * k,
        "ve": words.count("ve") * k,
        "bir": words.count("bir") * k,
        "seslenme": len(SESLENME_RE.findall(low)) * k,
        "aydinlanma": len(AYDINLANMA_RE.findall(low)) * k,
        "yazili_sayi": len(YAZILI_SAYI_RE.findall(low)) * k,
        "parantez": text.count("(") * k,
        "siradan_sozcuk": sum(palet["siradanlar"].values()) * k,
        "sisen_sozcuk": sum(palet["sisenler"].values()) * k,
        "kalip_eylem": sum(palet["kaliplar"].values()) * k,
    }


def yerler(text: str, kayit: str) -> dict[str, list[str]]:
    """Sayılan sözlerin kendisi. Rapor işaretin metnin neresinden geldiğini gösterir, yanlış alarm da böyle görülür."""
    text = KOD.sub(" ", text)
    low = lint.tr_lower(text)
    words = W.findall(low)
    bas = lambda s: lint.tr_lower(s).lstrip("-–—\"'“” ")  # noqa: E731
    acilis = lambda parcalar, desen: [" ".join(W.findall(bas(p))[:2]) for p in parcalar if desen.match(bas(p))]  # noqa: E731
    son = lint.tr_lower(" ".join(cumleler(text)[-3:]))
    found = {f: [" ".join(m.group(0).split()) for m in desen.finditer(low)] for f, desen in (
        ("sahne", SAHNE_RE), ("beden", BEDEN_RE), ("ad_duygu", AD_DUYGU_RE), ("tekleme", TEKLEME_RE), ("ama", AMA_RE), ("anlatici_nesne", ANLATICI_NESNE_RE),
        ("seslenme", SESLENME_RE), ("aydinlanma", AYDINLANMA_RE), ("yazili_sayi", YAZILI_SAYI_RE), ("asiri_ifade", asiri_re(kayit)))}
    found["uclu"] = [m.group(0) + re.match(r"\w*", low[m.end():]).group(0) for m in UCLU_RE.finditer(low)]  # type: ignore[union-attr]
    found["isaret_o"] = [re.match(r"o \w+(?: \w+)?", low[m.start():]).group(0) for m in ISARET_O_RE.finditer(low)]  # type: ignore[union-attr]
    found["degil_karsitligi"] = [" ".join(m.group(0).split()) for m in re.finditer(r"(?:\w+ )?\bdeğil[,;](?: \w+)?", low)]
    found["iki_nokta"] = [" ".join(low[:m.start()].split()[-2:]) + ":" for m in IKI_NOKTA_RE.finditer(low)]
    found["zaman_ulaci"] = [w for w in words if ZAMAN_ULACI_RE.fullmatch(w) and w not in ULAC_DEGIL]
    found["iyla"] = [w for w in words if re.match(r"\w+[ıiuü]yl[ae]$", w)]
    found["sisen_sozcuk"] = list(kullanim.palet(text)["sisenler"].elements())
    found["soylem_acilisi"] = acilis(cumleler(text), SOYLEM_RE)
    found["baglac_acilisi"] = acilis(cumleler(text), BAGLAC_ACILISI_RE)
    found["zaman_acilisi"] = acilis(paragraflar(text)[1:], ZAMAN_ACILISI_RE)
    found["kapanis_dersi"] = [m.group(0) for desen in (DERS_RE, AYDINLANMA_RE) for m in desen.finditer(son)]
    return found


def bulunan(sozler: list[str], en_cok: int = 6) -> str:
    sirali = collections.Counter(sozler).most_common()
    return ", ".join(f"`{s}`" + (f" ×{n}" if n > 1 else "") for s, n in sirali[:en_cok]) + (f" ve {len(sirali) - en_cok} söz daha" if len(sirali) > en_cok else "")


def sayimlar(text: str) -> collections.Counter[str]:
    """Oran değil adet: kısa metinde (eval vakası, tek paragraf) ton ve yüklem eki denetimi. Bulunmayan ölçü sıfırdır."""
    n = max(1, len(W.findall(lint.tr_lower(KOD.sub(" ", text)))))
    v = ozellikler(text, "kisisel")
    found = collections.Counter({f: round(v[f] * n / 1000) for f in ("sahne", "beden", "ad_duygu", "aydinlanma", "isaret_o", "tekleme", "ama", "zaman_ulaci", "seslenme", "iki_nokta", "ve", "bir", "bag_sozcugu", "anlatici_nesne")})
    p = kullanim.palet(text)
    found.update({"siradan_sozcuk": sum(p["siradanlar"].values()), "kalip_eylem": sum(p["kaliplar"].values()), "sisen_sozcuk": sum(p["sisenler"].values())})  # type: ignore[attr-defined]
    found["kapanis_dersi"] = int(bool(yapi(text)["kapanis_dersi"]))
    found["sey_iskeleti"] = len(re.findall(rf"(?<!\w)(?:{SEY_ISKELETI})(?!\w)", lint.tr_lower(KOD.sub(" ", text))))
    found.update(yuklem_eki(c) for c in cumleler(KOD.sub(" ", text)))
    return found


def kes(text: str, uzunluk: float) -> str:
    """Metnin ilk `uzunluk` sözcüğü, cümle sınırında."""
    return pencereler(text, uzunluk)[0]


def pencereler(text: str, uzunluk: float) -> list[str]:
    """Uzun metin, ölçüldüğü metinlerle aynı boyda pencerelere bölünür; artan kısa parça atılır."""
    found: list[str] = []
    parca, n = "", 0
    for block in re.split(r"(\n+)", KOD.sub(" ", text)):
        if not block.strip():
            parca += block
            continue
        for s in lint.split_sentences(block.strip()):
            parca += s + " "
            n += len(W.findall(s))
            if n >= uzunluk:
                found.append(parca)
                parca, n = "", 0
    if parca.strip() and (n >= 0.6 * uzunluk or not found):
        found.append(parca)
    return found or [text]


def profil(text: str, kayit: str, uzunluk: float) -> dict[str, float | None]:
    parts = [ozellikler(p, kayit) for p in pencereler(text, uzunluk)]
    return {**{f: statistics.mean(p[f] for p in parts) for f in OZELLIKLER if f not in YAPI}, **yapi(text)}


def yalniz_orani_artan(once: str, sonra: str, kayit: str) -> set[str]:
    """Sayısı artmadığı hâlde metin kısaldığı için oranı yükselen özellikler. Yapay yönü artış olanlarda bu bir kayma değildir."""
    v = [ozellikler(t, kayit) for t in (once, sonra)]
    n = [len(W.findall(KOD.sub(" ", t))) for t in (once, sonra)]
    return {f for f, (_ad, birim, yon, *_rest) in OZELLIKLER.items()
            if birim == "1.000 sözcükte" and yon > 0 and v[1][f] > v[0][f] and round(v[1][f] * n[1] / 1000) <= round(v[0][f] * n[0] / 1000)}


def tabloyu_oku() -> dict[str, dict[str, dict[str, float]]]:
    found: dict[str, dict[str, dict[str, float]]] = {k: {} for k in (*KAYITLAR, *YALNIZ_INSAN)}
    with TABLO.open(encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle):
            found[r["kayit"]][r["ozellik"]] = {k: float(v) if v else math.nan for k, v in r.items() if k not in ("kayit", "ozellik")}
    return found


def ayirt_eder(row: dict[str, float]) -> bool:
    """Fark iki bölmede de aynı yönde, |AUC − 0,5| ≥ 0,1 ve yedi model ailesinin en az beşinde görülüyor.

    Ölçülebilen metin iki tarafta da 40'tan azsa (tek paragraflık özet, yönerge) özellik o türde ölçüt sayılmaz."""
    a, b = row["auc_gelistirme"] - 0.5, row["auc_ayrilmis"] - 0.5
    return a * b > 0 and round(min(abs(a), abs(b)), 2) >= 0.1 and row["aile"] >= 5 and min(row["n_insan"], row["n_yz"]) >= 40


def degerlendir(values: dict[str, float | None], kayit: str, tablo: dict) -> list[dict[str, object]]:
    rows = []
    for f, (ad, birim, yon, yap, yapma, kural) in OZELLIKLER.items():
        t = tablo[kayit][f]
        if values[f] is None:
            continue
        dayanak = tablo["kisisel"][f] if kayit in YALNIZ_INSAN else t
        olculen_yon = 1 if dayanak["auc_gelistirme"] > 0.5 else -1
        disinda = values[f] > t["insan_p95"] if yon > 0 else values[f] < t["insan_p5"]
        if f == "kapanis_dersi":
            disinda = bool(values[f])
        durum = "ölçüt değil" if not ayirt_eder(dayanak) or olculen_yon != yon else "aralık dışı" if disinda else "aralıkta"
        rows.append({"ozellik": f, "ad": ad, "birim": birim, "deger": round(values[f], 1), "insan": [t["insan_p5"], t["insan_p50"], t["insan_p95"]], "yz": t["yz_p50"],
                     "ortalama": [t["insan_ort"], t["yz_ort"]], "durum": durum, "yap": yap, "yapma": yapma, "kural": kural})
    return rows


# --------------------------------------------------------------------------- #
# Ölçüm: tabloyu ve ifade listesini derlemden yeniden üretir.
# --------------------------------------------------------------------------- #

def auc(yz: list[float], insan: list[float]) -> float:
    """Rastgele bir yapay metnin değeri rastgele bir insan metnininkinden büyük olma olasılığı."""
    h = sorted(insan)
    return sum(0.5 * (bisect.bisect_left(h, x) + bisect.bisect_right(h, x)) for x in yz) / (len(yz) * len(h))


def yuzdelik(values: list[float], q: float) -> float:
    v = sorted(values)
    pos = q * (len(v) - 1)
    lo = int(pos)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (pos - lo)


def ayrilmis_mi(key: str) -> bool:
    return int(hashlib.sha256(key.encode()).hexdigest(), 16) % 10 < 3


def blog_yazarlari(rows: list[dict], tavan: int = 8) -> list[dict]:
    """yontu-derlem'in blog insan metinleri dört yazardandır; yazar başına en çok ``tavan`` yazı kalır, bölme yazara göre yapılır."""
    gruplar: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        gruplar[re.sub(r"^https://github\.com/([^/]+)/.*$", r"\1", r["yazar"])].append(r)
    found = []
    for yazar, group in gruplar.items():
        for r in sorted(group, key=lambda r: hashlib.sha256(r["key"].encode()).hexdigest())[:tavan]:
            found.append({**r, "key": yazar, "ayrilmis": ayrilmis_mi(yazar)})
    return found


def derlemi_oku(derlem: Path, blog: Path | None = None) -> list[dict]:
    csv.field_size_limit(10**9)
    rows = []
    for taraf, klasor in (("insan", "insan"), ("insan", "insan2"), ("insan", "insan-nc"), ("yz", "karsi")):
        with (derlem / klasor / "manifest.tsv").open(encoding="utf-8") as handle:
            for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                if r["register"] in KAYITLAR:
                    key = r.get("prompt") or r["sha256"]
                    rows.append({"taraf": taraf, "kayit": r["register"], "model": r.get("model") or "", "key": key, "yazar": r.get("source") or "",
                                 "ayrilmis": ayrilmis_mi(key), "text": (derlem / klasor / r["path"]).read_text(encoding="utf-8")})
    with (derlem / "karsi-blog-kisisel" / "manifest.tsv").open(encoding="utf-8") as handle:
        for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
            rows.append({"taraf": "yz", "kayit": "kisisel", "model": r["model"], "key": r["prompt"], "yazar": "", "ayrilmis": ayrilmis_mi(r["prompt"]),
                         "text": (derlem / "karsi-blog-kisisel" / r["path"]).read_text(encoding="utf-8")})
    if blog:
        with (blog / "manifest.tsv").open(encoding="utf-8") as handle:
            for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                rows.append({"taraf": "insan", "kayit": r["register"], "model": "", "key": r["author"] if r["register"] == "kisisel" else r["sha256"], "yazar": f"https://github.com/{r['author']}/",
                             "ayrilmis": ayrilmis_mi(r["author"]), "text": (blog / r["path"]).read_text(encoding="utf-8")})
    bloglar = blog_yazarlari([r for r in rows if r["kayit"] == "blog" and r["taraf"] == "insan"])
    return [r for r in rows if not (r["kayit"] == "blog" and r["taraf"] == "insan")] + bloglar


def ifadeleri_bul(rows: list[dict], kayit: str, dogrula: bool = True) -> list[dict[str, object]]:
    """Belge sıklığı ayrışan anlatım sözcükleri ve ikili öbekler.

    Aday geliştirme bölmesinde seçilir: oran en az 2 kat, fark en az 6 puan; yapay zekâ yönünde en az 8 ayrı istem ve 5 model
    ailesi. ``dogrula`` açıksa ayrılmış bölmede en az 1,5 kat oranla doğrulanmayan aday düşer."""
    birimler: dict[int, set[str]] = {}
    for r in rows:
        if r["kayit"] == kayit:
            ws = W.findall(lint.tr_lower(r["kesik"]))
            birimler[id(r)] = set(ws) | {f"{a} {b}" for a, b in zip(ws, ws[1:])}
    secim = {(t, a): [r for r in rows if r["kayit"] == kayit and r["taraf"] == t and r["ayrilmis"] == a] for t in ("insan", "yz") for a in (False, True)}

    def pay(ifade: str, taraf: str, ayrilmis: bool) -> float:
        group = secim[(taraf, ayrilmis)]
        return (sum(ifade in birimler[id(r)] for r in group) + 0.5) / (len(group) + 1)

    found = []
    for yon, karsi in (("yz", "insan"), ("insan", "yz")):
        adaylar = []
        for ifade in BICEM[(kayit, yon)].split("; "):
            gecen = [r for r in secim[("yz", False)] if ifade in birimler[id(r)]]
            if yon == "yz" and (len({r["key"] for r in gecen}) < 8 or len({r["model"] for r in gecen}) < 5):
                continue
            p, q = pay(ifade, yon, False), pay(ifade, karsi, False)
            if p / q < 2 or p - q < 0.06 or dogrula and pay(ifade, yon, True) / pay(ifade, karsi, True) < 1.5:
                continue
            adaylar.append(((p - q) * math.log(p / q), ifade))
        for _s, ifade in sorted(adaylar, key=lambda x: (-x[0], x[1])):
            hepsi = {t: [r for a in (False, True) for r in secim[(t, a)]] for t in ("insan", "yz")}
            oran = {t: 100 * sum(ifade in birimler[id(r)] for r in g) / len(g) for t, g in hepsi.items()}
            found.append({"kayit": kayit, "yon": yon, "ifade": ifade, "yz_belge_yuzde": f"{oran['yz']:.0f}", "insan_belge_yuzde": f"{oran['insan']:.0f}",
                          "aile": len({r["model"] for r in hepsi["yz"] if ifade in birimler[id(r)]})})
    return found


def en_uzun_dizi(ekler: list[str]) -> tuple[int, int, str]:
    """Aynı ekin art arda en uzun dizisi: uzunluk, ilk cümlenin sırası, ek. Ad yüklemi diziye girmez."""
    en = (0, 0, "")
    sira = 0
    for ek, grup in itertools.groupby(ekler):
        n = len(list(grup))
        if ek != "ad" and n > en[0]:
            en = (n, sira, ek)
        sira += n
    return en


def ek_gecisi(text: str) -> tuple[float | None, int]:
    """Paragraf içinde yan yana duran cümlelerin yüzde kaçında ek değişiyor? Paragraf sınırı sayılmaz."""
    ekler = [[yuklem_eki(c) for c in cumleler(p)] for p in paragraflar(KOD.sub(" ", text))]
    cift = [a != b for e in ekler for a, b in zip(e, e[1:])]
    return (100 * sum(cift) / len(cift) if len(cift) >= GECIS_CIFT else None), len(cift)


def yuklemleri_olc(rows: list[dict]) -> list[dict[str, object]]:
    """Türe göre yüklem eki dağılımı (metin başına cümle payı), en uzun aynı ek dizisi (cümle) ve ek geçişi (ardışık çift payı)."""
    out = []
    for r in rows:
        dizi = [yuklem_eki(c) for c in cumleler(KOD.sub(" ", r["kesik"]))]
        ekler = collections.Counter(dizi)
        toplam = max(1, sum(ekler.values()))
        r["yuklem"] = {**{ek: 100 * ekler[ek] / toplam for ek in YUKLEM_SINIFLARI}, DIZI: float(en_uzun_dizi(dizi)[0]), GECIS: ek_gecisi(r["text"])[0]}
    for kayit in (*KAYITLAR, *YALNIZ_INSAN):
        sec = lambda t, **kw: [r for r in rows if r["kayit"] == kayit and r["taraf"] == t and all(r[a] == b for a, b in kw.items())]  # noqa: E731
        h, y = sec("insan"), sec("yz")
        for ek in (*YUKLEM_SINIFLARI, DIZI, GECIS):
            deger = lambda group: [r["yuklem"][ek] for r in group if r["yuklem"][ek] is not None]  # noqa: E731, B023
            row = {"kayit": kayit, "ek": ek, "insan_ort": f"{statistics.mean(deger(h)):.1f}", "insan_p95": f"{yuzdelik(deger(h), 0.95):.0f}", "yz_ort": "", "auc_gelistirme": "", "auc_ayrilmis": "", "aile": ""}
            if y:
                a = [auc(deger(sec("yz", ayrilmis=x)), deger(sec("insan", ayrilmis=x))) for x in (False, True)]
                aile = [auc(deger(sec("yz", model=m)), deger(h)) for m in sorted({r["model"] for r in y})]
                row |= {"yz_ort": f"{statistics.mean(deger(y)):.1f}", "auc_gelistirme": f"{a[0]:.2f}", "auc_ayrilmis": f"{a[1]:.2f}", "aile": sum(x > 0.5 if a[0] >= 0.5 else x < 0.5 for x in aile)}
            out.append(row)
    return out


def say(text: str, kesik: str) -> dict[str, float]:
    """`SAYIM` ölçüleri: oranlar kesilmiş metinden, açılış ve kapanış ölçüleri metnin bütününden."""
    low = lint.tr_lower(KOD.sub(" ", kesik))
    n = max(1, len(W.findall(low)))
    hepsi, parca = [lint.tr_lower(c) for c in cumleler(text)], cumleler(kesik)
    alan = {"% metin": low, "% metin, ilk cümle": " ".join(hepsi[:1]), "% metin, açılış": " ".join(hepsi[:3]), "% metin, kapanış": " ".join(hepsi[-3:])}
    found = {}
    for ad, (birim, olcut) in SAYIM.items():
        if ad.startswith("eş ekli"):
            found[ad] = 1000 * sum(a.translate(SES)[-2:] == b.translate(SES)[-2:] for a, b in IKIZ_RE.findall(low)) / n
        elif birim == "1.000 sözcükte":
            found[ad] = 1000 * len(SAYIM_RE[ad].findall(low)) / n
        elif birim == "% cümle":
            sina = olcut if callable(olcut) else SAYIM_RE[ad].search
            found[ad] = 100 * sum(bool(sina(c)) for c in parca) / max(1, len(parca))
        else:
            found[ad] = 100.0 * bool(SAYIM_RE[ad].search(alan[birim]))
    return found


def sayimlari_olc(rows: list[dict]) -> list[dict[str, object]]:
    """Sayımlar ve tonu taşıyan özellikler: iki taraf, AUC, öykü tabanı, model başına ortalama."""
    out = []
    for r in rows:
        r["say"] = {**say(r["text"], r["kesik"]), **{f: r["f"][f] for f in TON_OZELLIKLERI}}
    modeller = sorted({r["model"] for r in rows if r["taraf"] == "yz"}, key=lambda m: m.split("/")[-1])
    for kayit in KAYITLAR:
        for olcu in (*TON_OZELLIKLERI, *SAYIM):
            sec = lambda t, **kw: [r["say"][olcu] for r in rows if r["kayit"] == kayit and r["taraf"] == t and all(r[a] == b for a, b in kw.items())]  # noqa: E731, B023
            a = [auc(sec("yz", ayrilmis=x), sec("insan", ayrilmis=x)) for x in (False, True)]
            birim = OZELLIKLER[olcu][1] if olcu in OZELLIKLER else SAYIM[olcu][0]
            out.append({"kayit": kayit, "olcu": olcu, "birim": birim, "insan": f"{statistics.mean(sec('insan')):.1f}", "yz": f"{statistics.mean(sec('yz')):.1f}", "auc_gelistirme": f"{a[0]:.2f}", "auc_ayrilmis": f"{a[1]:.2f}",
                        "oyku": f"{statistics.mean(r['say'][olcu] for r in rows if r['kayit'] == 'oyku'):.1f}", **{m.split("/")[-1]: f"{statistics.mean(sec('yz', model=m)):.1f}" for m in modeller}})
    return out


def saglamlik(rows: list[dict], olcutler: list[str]) -> None:
    """Kişisel yazı ölçütleri istemden ya da insan yazılarının konusundan mı geliyor?"""
    deger = lambda group, f: [r["f"][f] for r in group if r["f"][f] is not None]  # noqa: E731
    h, y = ([r for r in rows if r["kayit"] == "kisisel" and r["taraf"] == t] for t in ("insan", "yz"))
    teknik = [r for r in y if r["key"] in TEKNIK_ISTEMLER]
    anlati = [r for r in h if sum(r["yuklem"][e] for e in GECMIS_EKLER) >= 45]
    print(f"\nKişisel yazıda sağlamlık (AUC): bütün metinler | yalnız teknik konulu istemler (n={len(teknik)}) | yalnız geçmiş zaman ağırlıklı insan yazıları (n={len(anlati)}, {len({r['key'] for r in anlati})} yazar)")
    for f in olcutler:
        a = [auc(deger(b, f), deger(c, f)) for b, c in ((y, h), (teknik, h), (y, anlati))]
        print(f"  {f}: " + " | ".join(f"{x:.2f}" for x in a) + ("" if all((x - 0.5) * (a[0] - 0.5) > 0 for x in a) else "  · yön değişti"))


def olc(derlem: Path, blog: Path | None = None, yaz: bool = True) -> int:
    if blog is None:
        print("--blog gerekli: python scripts/blog-derlemi.py indir KLASÖR", file=sys.stderr)
        return 2
    rows = derlemi_oku(derlem, blog)
    uzunluk = {k: statistics.median(len(W.findall(r["text"])) for r in rows if r["kayit"] == k and r["taraf"] == "yz") for k in KAYITLAR}
    uzunluk |= {k: uzunluk["kisisel"] for k in YALNIZ_INSAN}
    for r in rows:
        r["kesik"] = kes(r["text"], uzunluk[r["kayit"]])
    ifadeler = [x for k in KAYITLAR for x in ifadeleri_bul(rows, k)]
    # Ayrılmış bölmenin ölçümü, o bölmeyi görmemiş listeyle yapılır.
    kor = {k: ifade_re(x["ifade"] for x in ifadeleri_bul(rows, k, dogrula=False) if x["yon"] == "yz") for k in KAYITLAR}
    if yaz:
        with SOZCUKLER.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, list(ifadeler[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(ifadeler)
        _ASIRI.clear()
    for r in rows:
        r["f"] = {**ozellikler(r["kesik"], r["kayit"]), **yapi(r["text"])}
        r["kor"] = 1000 * len(kor[r["kayit"]].findall(lint.tr_lower(r["kesik"]))) / max(1, len(W.findall(r["kesik"]))) if r["kayit"] in kor else 0.0
    yuklem = yuklemleri_olc(rows)
    sayimlar = sayimlari_olc(rows)
    out = []
    for kayit in KAYITLAR:
        sec = lambda t, **kw: [r for r in rows if r["kayit"] == kayit and r["taraf"] == t and all(r[a] == b for a, b in kw.items())]  # noqa: E731
        modeller = sorted({r["model"] for r in sec("yz")})
        for f in OZELLIKLER:
            deger = lambda group: [r["f"][f] for r in group if r["f"][f] is not None]  # noqa: E731
            h, y = deger(sec("insan")), deger(sec("yz"))
            if min(len(deger(sec(t, ayrilmis=x))) for t in ("insan", "yz") for x in (False, True)) < 5 or min(len(deger(sec("yz", model=m))) for m in modeller) == 0:
                nums = {"insan_p5": yuzdelik(h, 0.05), "insan_p50": yuzdelik(h, 0.5), "insan_p95": yuzdelik(h, 0.95), "insan_ort": statistics.mean(h)} if h else {}
                out.append({"kayit": kayit, "ozellik": f, **{k: f"{nums[k]:.1f}" if k in nums else "0.0" for k in ("insan_p5", "insan_p50", "insan_p95", "insan_ort")}, "yz_p50": "0.0", "yz_ort": "0.0",
                            "auc_gelistirme": "0.50", "auc_ayrilmis": "0.50", "aile": 0, "uzunluk": f"{uzunluk[kayit]:.0f}", "n_insan": len(h), "n_yz": len(y)})
                continue
            olc_deger = deger if f != "asiri_ifade" else (lambda group: [r["kor"] for r in group])
            a = [auc(olc_deger(sec("yz", ayrilmis=x)), olc_deger(sec("insan", ayrilmis=x))) for x in (False, True)]
            aile = [auc(deger(sec("yz", model=m)), h) for m in modeller]
            nums = {"insan_p5": yuzdelik(h, 0.05), "insan_p50": yuzdelik(h, 0.5), "insan_p95": yuzdelik(h, 0.95), "insan_ort": statistics.mean(h), "yz_p50": yuzdelik(y, 0.5), "yz_ort": statistics.mean(y)}
            out.append({"kayit": kayit, "ozellik": f, **{k: f"{v:.1f}" if f != "yuklem_cesidi" else f"{v:.2f}" for k, v in nums.items()}, "auc_gelistirme": f"{a[0]:.2f}", "auc_ayrilmis": f"{a[1]:.2f}",
                        "aile": sum(x > 0.5 if a[0] >= 0.5 else x < 0.5 for x in aile), "uzunluk": f"{uzunluk[kayit]:.0f}", "n_insan": len(h), "n_yz": len(y)})
    for kayit in YALNIZ_INSAN:
        for f in OZELLIKLER:
            h = [r["f"][f] for r in rows if r["kayit"] == kayit and r["f"][f] is not None]
            nums = {"insan_p5": yuzdelik(h, 0.05), "insan_p50": yuzdelik(h, 0.5), "insan_p95": yuzdelik(h, 0.95), "insan_ort": statistics.mean(h)}
            out.append({"kayit": kayit, "ozellik": f, **{k: f"{v:.1f}" if f != "yuklem_cesidi" else f"{v:.2f}" for k, v in nums.items()}, "uzunluk": f"{uzunluk[kayit]:.0f}", "n_insan": len(h)})
    if yaz:
        for path, table in ((TABLO, out), (YUKLEMLER, yuklem), (SAYIMLAR, sayimlar)):
            with path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, list(table[0]), restval="", lineterminator="\n")
                writer.writeheader()
                writer.writerows(table)
    print("özellik | " + " | ".join(KAYITLAR) + "   (insan→yz ortalama, AUC geliştirme/ayrılmış, model ailesi)")
    for f in OZELLIKLER:
        cells = [next(o for o in out if o["kayit"] == k and o["ozellik"] == f) for k in KAYITLAR]
        print(f"{f} | " + " | ".join(f"{c['insan_ort']}→{c['yz_ort']} {c['auc_gelistirme']}/{c['auc_ayrilmis']}({c['aile']})" for c in cells))
    # Aralık geliştirme bölmesinde kurulur, işaret oranı ayrılmış bölmede sayılır.
    print("\nAyrılmış bölmede aralık dışı özellik sayısı (aralık yalnız geliştirme bölmesinden)")
    for kayit in KAYITLAR:
        t = {f: next(o for o in out if o["kayit"] == kayit and o["ozellik"] == f) for f in OZELLIKLER}
        kullan = [f for f in OZELLIKLER if f != "kapanis_dersi" and ayirt_eder({k: float(v) for k, v in t[f].items() if k not in ("kayit", "ozellik")}) and (float(t[f]["auc_gelistirme"]) > 0.5) == (OZELLIKLER[f][2] > 0)]
        for r in rows:
            r["g"] = {**r["f"], "asiri_ifade": r["kor"]}
        dev = [r["g"] for r in rows if r["kayit"] == kayit and r["taraf"] == "insan" and not r["ayrilmis"]]
        sinir = {f: yuzdelik([d[f] for d in dev if d[f] is not None], 0.95 if OZELLIKLER[f][2] > 0 else 0.05) for f in kullan}
        say = {}
        for taraf in ("insan", "yz"):
            counts = [sum(r["g"][f] > sinir[f] if OZELLIKLER[f][2] > 0 else r["g"][f] < sinir[f] for f in kullan if r["g"][f] is not None) for r in rows if r["kayit"] == kayit and r["taraf"] == taraf and r["ayrilmis"]]
            say[taraf] = f"{taraf}: ort. {statistics.mean(counts):.1f}, ≥2 %{100 * sum(c >= 2 for c in counts) / len(counts):.0f}, ≥3 %{100 * sum(c >= 3 for c in counts) / len(counts):.0f} (n={len(counts)})"
        print(f"  {kayit} ({len(kullan)} özellik): {say['insan']} | {say['yz']}")
        olcutler = kullan
    saglamlik(rows, olcutler)  # son tür kişisel yazıdır
    print("\nAynı işlevde iki biçim: ilk biçimin payı, insan→yz")
    for ad, a, karsi, b in CIFTLER:
        cells = []
        for kayit in (*KAYITLAR, None):
            shares = []
            for taraf in ("insan", "yz"):
                low = "\n".join(lint.tr_lower(KOD.sub(" ", r["text"])) for r in rows if r["taraf"] == taraf and r["kayit"] in ((kayit,) if kayit else KAYITLAR))
                x, z = (len(re.findall(rf"(?<!\w)(?:{p})(?!\w)", low)) for p in (a, b))
                shares.append(f"%{100 * x / (x + z):.0f}" if x + z >= 10 else "—")
            cells.append("→".join(shares))
        print(f"  {ad} / {karsi} | " + " | ".join(cells))
    return 0


def bagimsiz(path: Path) -> int:
    """MAiDE-up: 1.000 gerçek Booking yorumu ile 1.000 GPT-4 yorumu (Türkçe). Tablo bu veriyi görmedi."""
    csv.field_size_limit(10**9)
    gruplar: dict[str, list[dict[str, float]]] = {"insan": [], "yz": []}
    with path.open(encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle):
            if r["Review_Language"] != "Turkish":
                continue
            parts = []
            for alan, bos in (("Upside_Review", "na_up_review"), ("Downside_Review", "na_down_review")):
                v = (r[alan] or "").strip()
                if r[bos] != "True" and v.lower() not in ("", "na", "nan", "n/a", "yok"):
                    parts.append(v if v[-1] in ".!?…" else v + ".")
            text = "\n\n".join(parts)
            if len(W.findall(text)) >= 40:
                gruplar["yz" if r["source"] == "1" else "insan"].append(ozellikler(text, "blog"))
    print(f"En az 40 sözcüklü yorum: insan {len(gruplar['insan'])}, yapay {len(gruplar['yz'])}")
    for f, (ad, birim, yon, *_rest) in OZELLIKLER.items():
        if f in YAPI:
            continue
        h, y = ([d[f] for d in gruplar[t]] for t in ("insan", "yz"))
        a = auc(y, h)
        print(f"  {ad} ({birim}): {statistics.mean(h):.1f}→{statistics.mean(y):.1f}, AUC {a:.2f} {'aynı yön' if (a - 0.5) * yon > 0.05 else 'ters yön' if (a - 0.5) * yon < -0.05 else 'fark yok'}")
    return 0


def gold() -> int:
    """Deponun dönüşüm gold'ları kaynaklarına göre hangi yöne gidiyor? Metinler kısa olduğu için birleştirilir."""
    research = load("research_profile", "research-profile.py")
    kaynak, cikti = [], []
    for case in sorted((ROOT / "evals").glob("*.md")):
        target = ROOT / "evals" / "outputs" / f"{case.stem}.txt"
        if case.stem in research.SHOULD_REMAIN or not target.is_file():
            continue
        source = research.source_of(case.read_text(encoding="utf-8"))
        if source.strip():
            kaynak.append(re.sub(r"(?m)^>\s?", "", source))
            cikti.append(re.sub(r"(?m)^>\s?", "", target.read_text(encoding="utf-8")))
    values = [ozellikler("\n\n".join(x), "blog") for x in (kaynak, cikti)]
    yalniz_oran = yalniz_orani_artan("\n\n".join(kaynak), "\n\n".join(cikti), "blog")
    print(f"{len(kaynak)} dönüşüm vakası, kaynak → gold (birleşik oran)")
    for f, (ad, birim, yon, *_rest) in OZELLIKLER.items():
        if f in YAPI or f == "en_uzun_cumle":  # birleştirilmiş metinde anlamsız
            continue
        a, b = values[0][f], values[1][f]
        fark = (b - a) * yon
        print(f"  {ad} ({birim}): {a:.1f} → {b:.1f}" + ("  · sayısı artmadı, metin kısaldı" if fark > 0.1 * max(a, 1) and f in yalniz_oran else "  · yapay zekâ yönünde" if fark > 0.1 * max(a, 1) else "  · insan yönünde" if fark < -0.1 * max(a, 1) else ""))
    for ad, a, karsi, b in CIFTLER:
        cells = []
        for texts in (kaynak, cikti):
            low = lint.tr_lower("\n".join(texts))
            cells.append("/".join(str(len(re.findall(rf"(?<!\w)(?:{p})(?!\w)", low))) for p in (a, b)))
        print(f"  {ad} / {karsi}: {cells[0]} → {cells[1]}")
    return 0


# --------------------------------------------------------------------------- #

def karsiliksiz(kaynak: str, metin: str) -> list[str]:
    """Kaynağın, düzenlenmiş metinde karşılığı kalmayan cümleleri: içerik köklerinin yarısından azı duruyorsa cümle gitmiş sayılır.

    Kör A/B'de kaybeden düzenlemelerin ortak yanı yazarın duygusunu ya da özetin tek sonucunu sessizce silmeleriydi. Bu liste karar
    vermez, silineni görünür kılar."""
    kok = lambda t: {w[:5] for w in W.findall(lint.tr_lower(KOD.sub(" ", t))) if len(w) > 2 and w not in lint.CLARITY_STOP}  # noqa: E731
    govde = kok(re.split(r"(?m)^---\s*$", metin)[0])
    return [c for c in cumleler(KOD.sub(" ", kaynak)) if (k := kok(c)) and len(k & govde) < 0.5 * len(k)]


def eksilen_duygu(kaynak: str, metin: str) -> list[str]:
    """Kaynakta geçip düzenlenmiş metinde kökü bile kalmayan duygu ve beden sözleri: cümlenin yarısı dururken giden duyguyu gösterir."""
    govde = lint.tr_lower(re.split(r"(?m)^---\s*$", metin)[0])
    return [s for f in ("ad_duygu", "beden") for s in dict.fromkeys(yerler(kaynak, "kisisel")[f]) if s[:5] not in govde]


def silinenleri_yazdir(kaynak: str, metin: str) -> None:
    a, b = (len(W.findall(KOD.sub(" ", t))) for t in (kaynak, re.split(r"(?m)^---\s*$", metin)[0]))
    print(f"Kaynaktan kalan sözcük: %{100 * b / max(1, a):.0f} ({a} → {b})")
    giden = karsiliksiz(kaynak, metin)
    if giden:
        print(f"Karşılığı kalmayan kaynak cümlesi: {len(giden)}. Aralarında duygu, yargı, düşünce, tek sonuç ya da olgu varsa geri koy.")
        for c in giden:
            print(f"  - {c.strip()}")
    if duygu := eksilen_duygu(kaynak, metin):
        print(f"Eksilen duygu sözü: {bulunan(duygu)}. Yığın seyreldiyse iş yoktur, yazarın tek duygusuysa geri koy.")


def yazdir(rows: list[dict[str, object]], onceki: dict[str, float | None] | None, tam: bool, tur: str = "", yalniz_oran: frozenset[str] | set[str] = frozenset(),
           yer: dict[str, list[str]] | None = None) -> None:
    sayi = lambda x: "—" if x is None or math.isnan(x) else f"{x:.1f}".replace(".", ",")  # noqa: E731
    disari = [r for r in rows if r["durum"] == "aralık dışı" and r["ozellik"] != "kapanis_dersi"]
    nerede = lambda f: f"    bulunan: {bulunan((yer or {})[f])}\n" if (yer or {}).get(f) else ""  # noqa: E731
    print(f"Aynı türdeki insan metinlerinin P5–P95 aralığı dışında kalan özellik: {len(disari)}")
    if tur in YALNIZ_INSAN:
        print("Öykü aralığı üç yazarın 1910–1943 arası 58 metnindendir; yapay öykü ölçülmedi. Hangi özelliğe bakılacağı kişisel yazı ölçümünden alındı.")
    for r in rows:
        p5, p50, p95 = r["insan"]  # type: ignore[misc]
        if r["durum"] == "ölçüt değil" and not tam:
            continue
        isaret = "!" if r["durum"] == "aralık dışı" else " "
        if r["ozellik"] == "kapanis_dersi":
            insan, yz = r["ortalama"]  # type: ignore[misc]
            if isaret == "!":
                oran = f"insan metinlerinin %{insan:.0f}'inde" + ("" if math.isnan(yz) else f", yapay metinlerin %{yz:.0f}'inde") + " var"
                once = "" if onceki is None else "; kaynakta da vardı" if onceki["kapanis_dersi"] else "; kaynakta yoktu"
                print(f"· kapanış: son üç cümlede ders ya da genelleme sözü geçiyor ({oran}{once})\n{nerede('kapanis_dersi')}    yap: {r['yap']}\n    yapma: {r['yapma']}\n    kural: references/{r['kural']}")
            continue
        once = ""
        if onceki is not None and onceki[str(r["ozellik"])] is not None:
            fark = (float(r["deger"]) - onceki[str(r["ozellik"])]) * OZELLIKLER[str(r["ozellik"])][2]  # type: ignore[arg-type]
            once = f"; kaynak {sayi(onceki[str(r['ozellik'])])}" + ("" if fark <= 0.25 * max(1.0, p95 - p5) else " (sayısı artmadı, metin kısaldığı için oranı yükseldi)" if r["ozellik"] in yalniz_oran else " (düzenleme yapay zekâ yönüne taşıdı)")
        print(f"{isaret} {r['ad']}: {sayi(r['deger'])} {r['birim']} — insan {sayi(p5)}–{sayi(p95)} (ortanca {sayi(p50)}), yapay ortanca {sayi(r['yz'])}{once}" + (" [bu türde ölçüt değil]" if r["durum"] == "ölçüt değil" else ""))
        if isaret == "!":
            print(f"{nerede(r['ozellik'])}    yap: {r['yap']}\n    yapma: {r['yapma']}\n    kural: references/{r['kural']}")
    print("Bu profil yazarın kim olduğunu söylemez. Her özellikte insan metinlerinin yaklaşık yirmide biri aralığın dışındadır. İşaret, bölümü yeniden okuma çağrısıdır.")


def zaman(text: str, kayit: str) -> int:
    """Cümle cümle yüklem eki haritası ve aynı türdeki insan dağılımı."""
    with YUKLEMLER.open(encoding="utf-8", newline="") as handle:
        olcum = {r["ek"]: r for r in csv.DictReader(handle) if r["kayit"] == kayit}
    cumle = cumleler(KOD.sub(" ", text))
    ekler = [yuklem_eki(c) for c in cumle]
    sayi = lambda x: str(x).replace(".", ",")  # noqa: E731
    print(f"Yüklem ekleri: {len(cumle)} cümle, tür {kayit}")
    for ek, n in collections.Counter(ekler).most_common():
        o = olcum[ek]
        print(f"  {ek if ek != 'ad' else 'ad/eksiltili':<13}{n:>4} cümle  %{100 * n / len(ekler):<4.0f} insan %{sayi(o['insan_ort'])}" + (f", yapay %{sayi(o['yz_ort'])}" if o["yz_ort"] else "") + f"  · {YUKLEM_ISLEVI[ek]}")
    uzunluk, sira, ek = en_uzun_dizi(ekler)
    sinir = int(olcum[DIZI]["insan_p95"])
    print(f"En uzun aynı ek dizisi: {ek or '—'} × {uzunluk} (cümle {sira + 1}–{sira + uzunluk}); insan metinlerinin %95'inde en çok {sinir}" + (". Dizinin içinde artalan, alışkanlık ya da yorum var mı, ona bak." if uzunluk > sinir else "."))
    gecis, cift = ek_gecisi(text)
    if gecis is not None:
        o = olcum[GECIS]
        print(f"Ek geçişi: yan yana duran {cift} çiftin %{gecis:.0f}'inde ek değişiyor; insan metinlerinde ortalama %{float(o['insan_ort']):.0f}, %95'inde en çok %{o['insan_p95']}"
              + (". Her değişimin metinde karşılığı var mı (zaman sözü, genel geçer bilgi, yorum), ona bak." if gecis > float(o["insan_p95"]) else "."))
    print("Harita (cümle sırası, ek, cümlenin sonu)")
    for i, (c, e) in enumerate(zip(cumle, ekler), 1):
        print(f"  {i:>3}  {e if e != 'ad' else 'ad/eksiltili':<13}… {' '.join(c.split()[-5:])}")
    print("Ek, cümlenin işine göre seçilir (references/zamansal-ankraj-ve-rapor-kipi.md › Ek seçimi ölçümü). Dağılımı tutturmak için ek değiştirme.")
    return 0


def self_test() -> None:
    tablo = tabloyu_oku()
    for kayit in (*KAYITLAR, *YALNIZ_INSAN):
        assert set(tablo[kayit]) == set(OZELLIKLER), f"{kayit}: tablo ve özellik listesi ayrışmış"
        for f, t in tablo[kayit].items():
            assert t["insan_p5"] <= t["insan_p50"] <= t["insan_p95"], (kayit, f)
            if kayit in YALNIZ_INSAN:
                assert math.isnan(t["yz_ort"]) and t["n_insan"] >= 50, (kayit, f)
            else:
                assert 0 <= t["auc_gelistirme"] <= 1 and 0 <= t["aile"] <= 7 and (f in YAPI or t["n_insan"] >= 60), (kayit, f)
        assert kayit in YALNIZ_INSAN or len(asiri_ifadeler(kayit)) >= 5, kayit
    with YUKLEMLER.open(encoding="utf-8", newline="") as handle:
        yuklem = {(r["kayit"], r["ek"]) for r in csv.DictReader(handle)}
    assert yuklem == {(k, e) for k in (*KAYITLAR, *YALNIZ_INSAN) for e in (*YUKLEM_SINIFLARI, DIZI, GECIS)}
    with SAYIMLAR.open(encoding="utf-8", newline="") as handle:
        assert {(r["kayit"], r["olcu"]) for r in csv.DictReader(handle)} == {(k, o) for k in KAYITLAR for o in (*TON_OZELLIKLERI, *SAYIM)}
    assert KAYITLAR[-1] == "kisisel"  # saglamlik() son türün ölçütlerini kullanır
    ornek = "Merhaba arkadaşlar! Dün kahve içtim :) Sanırım işte böyle. Hızlı ve güvenli gelmedi. Görüşmek üzere."
    t = say(ornek, ornek)
    assert all(t[o] > 0 for o in t if o.startswith(("konuşma", "çekince", "ünlem", "gülücük", "ilk üç", "son üç", "çay", "eş ekli", "olumsuz yüklem"))) and t["soru cümlesi"] == 0 == t["ilk cümlede zaman sözü"], t
    v = ozellikler("O eski kasa duruyordu ama o zaman ilk kez en az üç gün en çok onu sevdim. Sorun şu: saat 14:30.", "kisisel")
    n = len(W.findall("O eski kasa duruyordu ama o zaman ilk kez en az üç gün en çok onu sevdim. Sorun şu: saat 14:30."))
    assert [round(v[f] * n / 1000) for f in ("isaret_o", "tekleme", "ama", "iki_nokta")] == [1, 2, 1, 1], v
    v = ozellikler("Annem bana sordu ancak bu kasa ile gelmedik, yani olarak bir şey yok. Bunu beni tanıyan bilir.", "kisisel")
    assert [round(v[f] * 17 / 1000) for f in ("bag_sozcugu", "anlatici_nesne")] == [5, 2], v
    t = say("İlk gün hissettiğim o huzur. En çok sevdiğim şey yavaş yavaş açılması oldu...", "İlk gün hissettiğim o huzur. En çok sevdiğim şey yavaş yavaş açılması oldu...")
    assert all(t[o] > 0 for o in ("`-An şey`, `-DIğIm şey` iskeleti", "`-DIğIm o` ve ad", "`İlk` ile açılan cümle", "üç nokta", "ikileme (`yavaş yavaş`)")), t
    v = ozellikler("Kalbim hızla çarptı. Çok korktum. Sen de denersen görürsün. Hissedar gelmedi, içerik değişti.", "kisisel")
    assert v["beden"] and v["ad_duygu"] and v["seslenme"] and round(v["ad_duygu"] * 14 / 1000) == 1, v
    assert ayirt_eder(tablo["haber"]["kok_yineleme"]) and tablo["haber"]["kok_yineleme"]["auc_gelistirme"] < 0.3
    for *_x, kural in OZELLIKLER.values():
        dosya, baslik = kural.split(" › ")
        assert re.search(rf"(?m)^#+ {re.escape(baslik)}$", (ROOT / "references" / dosya).read_text(encoding="utf-8")), kural
    v = ozellikler("Şirket maliyeti düşürdü, süreyi kısalttı ve hatayı azalttı; ekip ölçüm yaptı. Bu bir hata değil, tercih. Ayrıca ekip analiz yoluyla karar verdi.", "blog")
    assert v["noktali_virgul"] > 0 and v["degil_karsitligi"] > 0 and v["iyla"] > 0 and v["soylem_acilisi"] > 0
    assert ozellikler("Hız, maliyet ve kalite ölçüldü.", "blog")["uclu"] > 0 and ozellikler("Hız ve maliyet ölçüldü.", "blog")["uclu"] == 0
    assert ozellikler("Sensör ölçtü. Sensör durdu. Sensör yeniden başladı.", "blog")["kok_yineleme"] > ozellikler("Sensör ölçtü. Aygıt durdu. Cihaz yeniden başladı.", "blog")["kok_yineleme"]
    for cumle, ek in (("Kapıyı açtı.", "-DI"), ("O sırada yağmur yağıyordu.", "-Iyordu"), ("Işıkları kapatmıştı.", "-mIştI"), ("Her sabah erken kalkardı.", "-ArdI"), ("Mektubu verdi.", "-DI"),
                      ("Masaya koydu.", "-DI"), ("Evde yoktu.", "ad"), ("Hava soğuktu ve evdeydi.", "ad"), ("Kimse gelmemiş.", "-mIş"), ("Sonuç değerlendirilmiştir.", "-mIştIr"), ("Su yüz derecede kaynar.", "-Ir"),
                      ("Veri üretir.", "-Ir"), ("Bu bir ölçüdür.", "-DIr"), ("Sayı artmaktadır.", "-mAktA"), ("Yarın gelecek.", "-AcAk"), ("Süzgeç değiştirilmeli.", "-mAlI"), ("Bunlar eski yerler.", "ad"),
                      ("“Gidelim” dedi.", "-DI"), ("Ankara'ya vardık.", "-DI"), ("Araç 2009'da fırlatıldı [11].", "-DI"), ("Araç insansızdır [2, 4, 19].", "-DIr"), ("Hata azaldı (Kaya, 2021) [3–5].", "-DI"),
                      ("Hava çok soğuktu.", "ad"), ("İkinci hatam çevirerek düşünmekti.", "ad"), ("Bu benim ilk işimdi.", "ad"), ("Sonuç buydu.", "ad"), ("Karar yanlıştı.", "ad"), ("Ekip hazırdı.", "ad"), ("Salonda üç kadın.", "ad"),
                      ("Kimse eve dönmedi.", "-DI"), ("Dosya sunucuya yazdırıldı.", "-DI"), ("Toplantı ertelendi.", "-DI"), ("Bu ayar bellek kullanımını sınırlar.", "-Ir"), ("Ekip bunu hatırlar.", "-Ir"), ("Herkes onu severdi.", "-ArdI"),
                      ("Yanıtlanması gereken bütün sorulardı.", "ad"), ("Üyeler çok önemlidirler.", "-DIr")):
        assert yuklem_eki(cumle) == ek, (cumle, yuklem_eki(cumle), ek)
    c = sayimlar("Kapıyı açtı. Yağmur yağıyordu ama o eski kasa duruyordu.")
    assert (c["ama"], c["isaret_o"], c["-Iyordu"], c["-DI"], c["-mIştI"], c["kapanis_dersi"]) == (1, 1, 1, 1, 0, 0), c
    assert en_uzun_dizi(["-DI", "-DI", "ad", "ad", "ad", "-Iyor"]) == (2, 0, "-DI")
    assert ek_gecisi("Kapıyı açtı. İçeri girdi. Yağmur yağıyordu. Işık yandı. Oturdu. Kalktı.\n\nBu bir ölçüdür.") == (40.0, 5) and ek_gecisi("Kapıyı açtı. İçeri girdi.") == (None, 1)
    kaynak = "Kediyi kısırlaştırmaya götürdüm. Veteriner iki saat sürdü. Koridorda beklerken ellerim titredi. Hayat bize sabrı öğretir."
    assert karsiliksiz(kaynak, "Kediyi kısırlaştırmaya götürdüm, veterinerde iki saat sürdü.") == ["Koridorda beklerken ellerim titredi.", "Hayat bize sabrı öğretir."]
    assert karsiliksiz(kaynak, kaynak) == [] and karsiliksiz("Ellerim titredi.", "Metin.\n\n---\nEllerim titredi cümlesi çıkarıldı.") == ["Ellerim titredi."]  # nottaki söz metinde sayılmaz
    assert eksilen_duygu("Havalandırdığını söyleyince çok utandım.", "Her bahar havalandırıyormuş.") == ["utandım"] and eksilen_duygu("Çok utandım.", "Utandığımı söyledim.") == []
    ani = "Kahvemi aldım, içimde bir huzur vardı. Eve vardığımda fark ettim ki yağmur başlamış. Ama üç gün geçti."
    v = ozellikler(ani, "kisisel")
    assert all(v[f] > 0 for f in ("sahne", "beden", "ad_duygu", "aydinlanma", "zaman_ulaci", "baglac_acilisi", "yazili_sayi")), v
    assert ozellikler("Düşünce özgürlüğü hisse senedinden önce gelir, masaüstü simgesi değil.", "kisisel")["zaman_ulaci"] == 0
    y = yapi("Kısa.\n\nBu paragraf ötekinden belirgin biçimde uzundur ve iki cümle taşır. İkincisi budur.\n\nŞimdi hayatın bana öğrettiği şeyi biliyorum.")
    assert y["paragraf_oynakligi"] is None and y["kapanis_dersi"] == 100, y  # tek sözcüklük parça paragraf sayılmaz
    assert yapi("Bir iki üç.\n\nBir iki üç dört beş altı yedi.\n\nSonra eve gittik biz.")["zaman_acilisi"] == 50
    # Gösterilen söz sayısı, ölçülen sayıyla aynı olmalı.
    metin = ani + " Kalbim çarptı, sen de o eski kasayı bana sor. Tasarım değil, tercih: ilk üç gün hız, maliyet ve kalite yoluyla ölçüldü. Ayrıca mutluyum."
    v, n, yer = ozellikler(metin, "kisisel"), len(W.findall(metin)), yerler(metin, "kisisel")
    for f in ("sahne", "beden", "ad_duygu", "tekleme", "ama", "anlatici_nesne", "seslenme", "aydinlanma", "yazili_sayi", "uclu", "asiri_ifade", "isaret_o", "degil_karsitligi", "iki_nokta", "zaman_ulaci", "iyla"):
        assert len(yer[f]) == round(v[f] * n / 1000), (f, yer[f], v[f] * n / 1000)
    assert yer["isaret_o"] == ["o eski kasayı"] and yer["soylem_acilisi"] == ["ama üç", "ayrıca mutluyum"] and yer["iki_nokta"] == ["değil, tercih:"] and yer["uclu"] == ["üç gün hız, maliyet ve kalite"], yer
    assert set(yer) <= set(OZELLIKLER) and bulunan(["su", "at", "su"]) == "`su` ×2, `at`" and bulunan(list("abcdefgh")).endswith("ve 2 söz daha")
    uzun_ani, kisa_ani = "Sabah kahve içtim. Sonra uzun uzun yürüdüm ve eve döndüm. Ama kimse yoktu.", "Sabah kahve içtim. Kimse yoktu."
    assert "sahne" in yalniz_orani_artan(uzun_ani, kisa_ani, "kisisel") and "sahne" not in yalniz_orani_artan(kisa_ani, uzun_ani + " Akşam yağmur yağdı.", "kisisel")
    assert "ama" not in yalniz_orani_artan("Geldi, gitti ve hiç durmadan yürüdü.", "Geldi ama gitti.", "kisisel")
    assert auc([2, 3], [0, 1]) == 1 and auc([1], [1]) == 0.5 and yuzdelik([0, 10], 0.5) == 5
    uzun = "Bu cümle altı sözcükten oluşan örnek metindir. " * 100
    assert len(pencereler(uzun, 140)) == 5, len(pencereler(uzun, 140))
    print("Ses profili öz sınaması geçti.")


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Metnin ses profili", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=(__doc__ or "").split("Usage:")[1])
    parser.add_argument("metin", nargs="?", type=Path)
    parser.add_argument("--tur", type=lambda t: TUR_ADI.get(t, t), choices=(*KAYITLAR, *YALNIZ_INSAN), help="karşılaştırma yapılacak metin türü (kişisel ve öykü biçimleri de olur)")
    parser.add_argument("--kaynak", type=Path, help="düzenlemeden önceki metin")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--tam", action="store_true", help="bu türde ölçüt olmayan özellikleri de göster")
    parser.add_argument("--zaman", action="store_true", help="yüklem eklerinin haritasını ve aynı türdeki insan dağılımını göster")
    parser.add_argument("--olc", type=Path, metavar="DERLEM", help="yontu-derlem/tr klasöründen tabloları yeniden üret")
    parser.add_argument("--blog", type=Path, metavar="KLASÖR", help="--olc için: scripts/blog-derlemi.py indir çıktısı")
    parser.add_argument("--bagimsiz", type=Path, metavar="CSV", help="MAiDE-up all_data.csv ile bağımsız sınama")
    parser.add_argument("--gold", action="store_true", help="deponun dönüşüm gold'larını kaynaklarıyla karşılaştır")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.olc:
        return olc(args.olc, args.blog)
    if args.bagimsiz:
        return bagimsiz(args.bagimsiz)
    if args.gold:
        return gold()
    if not args.metin or not args.tur:
        parser.error("metin dosyası ve --tur gerekli")
    tablo = tabloyu_oku()
    text = args.metin.read_text(encoding="utf-8")
    uzunluk = tablo[args.tur]["uclu"]["uzunluk"]
    n = len(W.findall(KOD.sub(" ", text)))
    if args.zaman:
        return zaman(text, args.tur)
    if args.kaynak and not args.json:
        silinenleri_yazdir(args.kaynak.read_text(encoding="utf-8"), text)
    if n < 0.6 * uzunluk:
        print(f"Metin {n} sözcük; {args.tur} profili en az {0.6 * uzunluk:.0f} sözcük ister. Kısa metinde oranlar tek cümleyle değişir.")
        return 0
    rows = degerlendir(profil(text, args.tur, uzunluk), args.tur, tablo)
    kaynak = args.kaynak.read_text(encoding="utf-8") if args.kaynak else None
    onceki = profil(kaynak, args.tur, uzunluk) if kaynak is not None else None
    yer = yerler(text, args.tur)
    if args.json:
        rows = [{**r, **({"bulunan": yer[str(r["ozellik"])]} if yer.get(str(r["ozellik"])) else {})} for r in rows]
        print(json.dumps({"tur": args.tur, "sozcuk": n, "ozellikler": rows, "kaynak": onceki, **({"karsiliksiz": karsiliksiz(kaynak, text), "eksilen_duygu": eksilen_duygu(kaynak, text)} if kaynak is not None else {})}, ensure_ascii=False, indent=1))
    else:
        yazdir(rows, onceki, args.tam, args.tur, yalniz_orani_artan(kaynak, text, args.tur) if kaynak is not None else frozenset(), yer)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:  # `| head` borusu kapandı
        sys.stderr.close()
