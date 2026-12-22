#!/usr/bin/env python3
"""Flag AI-like rhetorical and structural patterns in Turkish prose for review.

The linter never rejects a text on its own. It reports where inspection is
needed: which sentences carry a suspicious rhetorical function, how dense those
functions are, and whether the document architecture is fragmented or
suspiciously uniform. Every family below is a trigger for inspection, not a
forbidden word list.

Usage:
    python scripts/style-lint.py output.txt
    python scripts/style-lint.py output.txt --source evals/case.md
    python scripts/style-lint.py output.txt --source source.txt --fail-on-introduced
    python scripts/style-lint.py output.txt --json
    python scripts/style-lint.py --self-test

With ``--source`` the report separates patterns the edit *introduced* (present in
the output more often than in the source, compared pattern by pattern) from
patterns that *remain* from the source. Only introduced *hard-suppression*
patterns are a deterministic failure signal (``--fail-on-introduced-hard``);
context-sensitive families such as ``yani``, ``öte yandan`` or ``işaret etmek``
only warn, because the skill itself forbids deleting them automatically.
``--fail-on-introduced-any`` is the strict mode.

Clarity signals adapt ASD-STE100's descriptive-writing limits and are review
findings only: sentences over 25 words, paragraphs over six sentences,
sentence pairs that share most of their content stems (a restated proposition)
and terms defined by their own stem (``Kalibrasyon, ... kalibre edilmesidir``).
Stem overlap cannot see a paraphrase built from synonyms; the judge decides.

Source-language-shadow (translationese) signals are reported as review
findings only: frame-noun stacks (``açısından / kapsamında / noktasında``),
``bir`` density, ``olan`` chains, runs of sentences opening with the same
subject, ``ve`` clause chains, converb pile-ups, genitive stacks and
connector-initial sentence density. None of them is a deterministic failure;
a single ``bir``, ``olan``, ``ve`` or ``açısından`` is never flagged.

Discourse signals (epistemic architecture, lexical fit, textual coherence) are
likewise review-only: hedge stacks, booster/hedge conflicts, attribution
followed by an unattributed "bu nedenle", unmotivated tense alternation,
passive + nominalization clusters, light-verb density, postposition clusters,
synonym drift among generic nouns, per-section topic resets, parenthetical
load and register clashes. No regex decides epistemic correctness.

Orthography (``yazim``, hard) flags spellings that clearly break the TDK Yazım
Kılavuzu (``Türkçe'de``, ``herşey``, ``farketti``, ``kayıt etmek``, ``8.'inci``,
``hatı``, ``kontrolu``); ``yazim_adayi`` (context) flags candidates that an
official name or a table may legitimately keep (``Kurumu'na``, ``makina``,
``25%``). Code spans, quoted speech and ``>`` quotes are never checked.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


# --------------------------------------------------------------------------- #
# Pattern catalog, organised by rhetorical function.
# level "sert": hard-suppression families (almost always filler).
# level "bağlam": context-sensitive families (inspect, do not auto-delete).
# --------------------------------------------------------------------------- #

# Etiket ailesi: cümle başı (isteğe bağlı emoji ve kalın işaret), değerlendirici niteleyici, meta ad.
ETIKET_PREFIX = r"^(?:[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]+\s*)?(?:\*\*|__)?\s*"
ETIKET_MOD = (r"kavramsal|sezgisel|detaylı|ayrıntılı|kısa|uzun|temel|ana|asıl|kilit|kritik|önemli|pratik|teknik|genel"
              r"|somut|basit|net|hızlı|gerçek|altın|can alıcı|en önemli")
ETIKET_NOUN = (r"açıklama|ayrım|fark|fikir|nokta|özet|sonuç|çıkarım|yorum|değerlendirme|gözlem|ders|mesaj|ipucu|cevap"
               r"|yanıt|tespit|vurgu|bakış|anlatım|tanım|sezgi|mantık|kural|husus|mesele|neden|gerekçe|özü"
               r"|not|bilgi|hatırlatma")
# Başlık olarak etiket: "### Sezgisel açıklama". Çıplak "Özet", "Sonuç" başlığı raporda meşrudur; niteleyici şart.
ETIKET_HEADING_RE = re.compile(
    r"^(?:kavramsal|sezgisel|detaylı|ayrıntılı|kısa|temel|ana|asıl|kilit|kritik|önemli|pratik|basit|net|altın)\s+"
    r"(?:açıklama|ayrım|fark|fikir|nokta|cevap|yanıt|sezgi|çıkarım|mesaj|ders|ipucu)\w{0,4}\s*:?$")

# Belgeyi özne yapan duyuru: metin kendi bölümünün ne yaptığını anlatır, bilgi vermez. 42.004 insan cümlesinde iki eşleşme var, ikisi
# de gerçek duyurudur (yontu-derlem, kişisel bloglar, öykü tabanı). `Dosya`, `ek`, `sayfa` ve `rapor` dışarıdadır: teknik metinde nesnedir.
BELGE_ADI = r"(?:bölüm|kısım|slayt|sunum|yazı|metin|belge|doküman)"
BELGE_DUYURUSU = (
    rf"^(?:bu|şu|benim|sonraki|izleyen|aşağıdaki) {BELGE_ADI}(?:[ıiuü]?m|l[ae]r[ıi]m|l[ae]r)?,? [^:.!?]*\b"
    r"(?:(?:aç|özetl|anlat|açıkl|tanıt|ele al|incel|sıral)(?:[ıiuü]?yor|makta|mekte|amakta|emekte)(?:d[ıi]r)?|açar|özetler|anlatır|açıklar|tanıtır|ele alır|inceler|sıralar)\b",
    rf"^bu {BELGE_ADI}\w*[ıiuü]n (?:iletisi|mesajı|özeti|konusu|ana fikri|özü) ",
    r"^aşağıda (?:önce|ilk olarak|sırayla) .*\b(?:sonra|ardından|en sonda|son olarak)\b",
)

CATEGORIES: tuple[dict[str, object], ...] = (
    {
        "key": "onem",
        "label": "Üretilmiş önem",
        "level": "sert",
        "patterns": (
            r"açısından (?:son derece |oldukça |büyük |özellikle )?(?:önem|kritik)",
            r"(?:önemli|kritik|temel|belirleyici|merkezi|hayati|kilit) (?:bir )?rol (?:oyna|üstlen)",
            r"kritik (?:bir )?önem",
            r"belirleyici (?:bir )?(?:etken|faktör|unsur)|belirleyici olmaktadır|belirleyicidir",
            r"dikkat çekici (?:bir )?(?:sonuç|bulgu|gelişme)",
            r"kayda değer (?:bir )?(?:bulgu|sonuç|gelişme|iyileşme)",
            r"önemli (?:bir )?(?:çıkarım|bilgi|bulgu|gösterge|adım|aşama|iyileşme|katkı)",
            r"değerli (?:bir )?(?:içgörü|bilgi|kaynak)",
            r"içgörü(?:ler)? (?:sun|sağla)",
            r"anlayışımızı geliştir",
            r"daha iyi anlaşılmasını sağla",
            r"literatür(?:e|deki) (?:önemli )?(?:katkı|boşlu)",
            r"boşluğu doldur",
            r"yeni bir (?:perspektif|bakış açısı) (?:sun|kazandır|getir)",
            r"sağlam bir temel|temel oluştur|zemin hazırla",
            r"önemi(?:ni)? (?:bir kez daha )?(?:ortaya|göster|vurgula)",
            r"\bönem (?:taşı|arz)",
            r"göz ardı edilmemesi gereken",
            r"kritik (?:bir )?(?:etken|aşama|faktör)",
            r"açıkça (?:göster|ortaya koy)|güçlü biçimde destekle",
            r"önemli (?:bir )?(?:etki|katkı)",
        ),
    },
    {
        "key": "acimlama",
        "label": "Yeniden ifade",
        "level": "bağlam",
        "patterns": (
            r"^başka bir (?:ifadeyle|deyişle)|^bir başka (?:ifadeyle|deyişle)|^diğer bir deyişle",
            r"^yani\b",
            r"^bu da şu anlama gel|anlamına gelmektedir",
        ),
    },
    {
        "key": "savunma",
        "label": "Savunmacı açıklama",
        "level": "sert",
        "patterns": (
            r"burada (?:amaç|hedef|hedeflenen|kastedilen)",
            r"dikkat edilmesi gereken",
            r"vurgulamak (?:gerek|isterim|lazım|istiyorum)",
            r"belirtmek (?:gerek|isterim|istiyorum)",
            # Yazarın kendi vurgusu; aktarılan "Bakan ... altını çizdi" haberde bildirme fiilidir (UD BOUN/IMST ölçümü).
            r"altını çiz(?:mek (?:gerek|ister|isti|lazım)|mekte fayda|meli|elim|iyorum|eriz)",
            r"tesadüfi değil|tesadüf değil|keyfî değil|keyfi değil|rastgele değil",
            r"bilinçli (?:bir )?(?:seçim|tercih|karar)",
            r"eksiklik olarak (?:görül|değerlendiril)",
            r"zayıflığı değil|bir zayıflık değil",
            r"nedeni (?:oldukça |son derece |gayet )?(?:basit|açık)",
            r"buradaki temel fikir|temel fikir şudur",
            r"(?:asıl|bu noktada) önemli olan",
            r"bu ayrım (?:önemli|kritik)",
            r"bu açıdan bakıldığında|bu çerçevede değerlendir",
            r"yanlış anlaşılmama",
            r"şaşırtıcı değil|sürpriz değil",
            r"beklenen bir (?:sonuç|durum)",
            r"özellikle (?:belirtmek|vurgula)",
            r"unutulmamalıdır ki|unutmamak gerekir ki|unutmayalım ki",
        ),
    },
    {
        "key": "duyuru",
        "label": "Yol haritası ve duyuru",
        "level": "sert",
        "patterns": (
            r"bu (?:bölümde|kısımda|yazıda|makalede|belgede|notta) .*(?:ele alın|incelen|açıklan|değinil|anlatıl|sunul|tartışıl|özetlen)(?!m[ae](?:d|m|y|z))",  # olumsuz biçim (incelenmedi) sınırlılıktır, duyuru değil
            # "Bu çalışmada ... incelendi/incelenmiştir" yapılmış işin raporudur. Şimdiki ve geniş zamanlı "Bu çalışmada X
            # incelenmektedir" özet ve girişteki zorunlu amaç hamlesidir (Demir 2022; Kafes 2015; Kan ve Uzun 2015); duyuru
            # yalnızca metnin sırasını bildiren gelecek zamandır ("... ele alınacak, ardından ... tartışılacaktır").
            r"bu çalışmada .*(?:ele alın|incelen|açıklan|değinil|anlatıl|sunul|tartışıl|özetlen)[ae]c[ae]k",
            r"aşağıda .*(?:incelen|açıklan|sunul|ele alın|anlatıl)",
            r"(?:şimdi|önce|öncelikle) .*(?:bakalım|geçelim|ele alalım|inceleyelim)",
            r"öncelikle .*anlamak gerek|bunu anlamak için önce",
            r"buradan hareketle",
            r"(?:bir sonraki|ilerleyen|sonraki) (?:bölüm|kısım|adım)",
            r"(?:daha sonra|ileride) (?:yeniden |tekrar )?dön",
            r"sorulması gereken soru",
            r"^peki\b.*\?",
            r"bizi şu soruya",
            r"ne anlama geliyor\?",
            r"^gelin,? (?:birlikte )?(?:bakalım|inceleyelim|göz atalım|keşfedelim)",
            r"derinlemesine (?:ele ala|inceleye|bakaca|ele alalım|inceleyelim)",
            r"bu (?:yazıda|yazımızda|bölümde|makalede|rehberde) .*(?:ele alacağız|inceleyeceğiz|bakacağız|değineceğiz|anlatacağız)",
        ),
    },
    {
        # Yol haritası uzun belgede bir kez meşrudur, bu yüzden tek eşleşme inceleme işaretidir; ikincisini teslim kapısı durdurur.
        "key": "belge_duyurusu",
        "label": "Belgenin kendini anlatması",
        "level": "bağlam",
        "patterns": BELGE_DUYURUSU,
    },
    {
        "key": "sarmalayici",
        "label": "Boş bölüm sarmalayıcısı",
        "level": "sert",
        "patterns": (
            r"önemli bileşenlerinden biri",
            r"birkaç noktaya değinmek gerek",
            r"önemi açıkça görülmektedir",
            r"(?:kritik|temel|önemli) rolünü (?:göster|ortaya koy)",
            r"temel önemini ortaya koy",
            r"bu bölüm,? .*(?:ortaya koy|göster)",
        ),
    },
    {
        "key": "gerilim",
        "label": "Yapay gerilim",
        "level": "sert",
        "patterns": (
            r"burada işler değiş",
            r"asıl sorun bundan sonra",
            r"^ilk bakışta",
            r"tam da bu noktada",
            r"beklenmedik bir (?:durum|sonuç)la",
            r"hikâye burada bitm|hikaye burada bitm|hikâye (?:burada |bununla )?bitmiyor",
            r"asıl şaşırtıcı olan",
            r"işin (?:ilginç|garip|tuhaf) (?:yanı|tarafı)",
            r"^daha da önemlisi",
            r"sorun tam olarak burada",
            r"görünüşte basit",
            r"tablo (?:değişmektedir|değişiyor|nettir)",
            r"kritik bir kırılma",
            r"asıl mesele (?:burada|bundan sonra)",
            r"^(?:peki )?(?:sonuç mu|cevap mı|yanıt mı|sır mı|işin sırrı mı|fark mı)\?",
        ),
    },
    {
        "key": "aski",
        "label": "Paragraf sonu askısı",
        "level": "sert",
        "patterns": (
            r"yanıtı bir sonraki bölümde",
            r"bir sonraki bölümde (?:görül|ortaya çık|açıklan|ele alın)",
            r"^ancak burada önemli bir sorun",
            r"sonraki adıma geçmek gerek",
            r"daha temel bir soruya",
            r"asıl cevap ise",
        ),
    },
    {
        "key": "capraz",
        "label": "Çapraz gönderme",
        "level": "bağlam",
        "patterns": (
            r"yukarıda (?:belirtil|değinil|açıklan|anlatıl|görül|verilen|tanımlanan)",
            r"önceki bölümde|bir önceki (?:bölüm|başlık)",
            r"aşağıda görüleceği",
            r"ilerleyen bölüm",
            r"daha önce (?:değinil|belirtil|açıklan|tanımlan)",
            r"ileride (?:tekrar |yeniden )?dön",
            r"(?<![\d.])\d{1,2}\.\d'?(?:de|da|te|ta|deki|daki|teki|taki)\b|bölüm \d+(?:\.\d+)?'?(?:de|da|te|ta)\b",
        ),
    },
    {
        "key": "baglam_tekrari",
        "label": "Bağlam yeniden başlatma",
        "level": "bağlam",
        "patterns": (
            r"bu çalışmada kullanılan",
            r"^bu çalışmada\b",
            r"hatırlanacağı üzere|hatırlatmak gerekirse",
            r"daha önce de (?:belirtil|değinil|vurgulan)",
        ),
    },
    {
        "key": "giris",
        "label": "Kalıp giriş",
        "level": "bağlam",
        "patterns": (
            # Kalıp giriş cümle başındadır; cümle ortasındaki `son yıllarda` sıradan zaman zarfı, `Günümüz
            # Sanatçıları` özel addır (UD BOUN ölçümü).
            r"^günümüzde\b|^günümüz (?:dünyasında|toplumunda|koşullarında)",
            r"^son yıllarda",
            r"hızla (?:değişen|gelişen|dönüşen)",
            r"teknolojinin hızla",
            r"her zamankinden daha",
            r"giderek (?:daha )?(?:artan|kritik|önemli)",
            r"beraberinde getir",
            r"bu gelişmeler ışığında|tüm bunların ışığında",
            r"her geçen gün",
            r"vazgeçilmez bir parça",
        ),
    },
    {
        "key": "sonuc",
        "label": "Kalıp sonuç ve gelecek çalışma",
        "level": "bağlam",
        "patterns": (
            r"^sonuç olarak|^özetle(?:mek gerekirse)?\b|^kısacası",
            r"genel olarak değerlendirildiğinde",
            r"birlikte (?:ele alındığında|değerlendirildiğinde)",
            r"bir bütün olarak",
            r"^nihayetinde|^netice(?:de| itibarıyla)",
            r"göstermektedir ki",
            r"bir kez daha (?:ortaya|göster|kanıtla|görül)",
            r"^dolayısıyla .*(?:önem|belirleyici|kritik|etken)",
            r"gelecek(?:te)? (?:yapılacak )?(?:çalışma|araştırma)",
            r"daha da geliştir",
            r"temel taşlar",
        ),
    },
    {
        "key": "karsitlik",
        "label": "Üretilmiş karşıtlık",
        "level": "bağlam",
        "patterns": (
            r"(?:yalnızca|sadece) .* değil,? aynı zamanda",
            r"^mesele .* değil|mesele (?:yalnızca|sadece) .* değil|asıl mesele",
            r"buradaki soru .* değil",
            r"(?:dan|den|tan|ten) ziyade",
            r"bir yandan .* (?:diğer|öte) yandan",
            r"her ne kadar .* olsa da",
            r"basitçe .* değil",
            r"ile sınırlı değil",
            r"ötesine geç",
            r"olmaktan öte",
            r"bir araçtan (?:fazla|öte)",
            r"(?:tan|ten|dan|den) (?:çok )?daha fazlası",
        ),
    },
    {
        "key": "denge",
        "label": "Zorlama denge",
        "level": "bağlam",
        "patterns": (
            r"^bununla birlikte|^öte yandan",
            r"avantajlarına rağmen|güçlü yönlerine rağmen",
            r"güçlü olmakla birlikte",
            r"bazı sınırl(?:ılık|ama)lar",
            r"her (?:çalışmada|yeniliğin|yöntemin|yaklaşımın) olduğu gibi",
            r"temkinli olmakta fayda|ihtiyatla (?:yaklaş|değerlendir)",
            r"dikkatle izlenmeli",
            r"denge meselesi",
        ),
    },
    {
        "key": "soyut_yuklem",
        "label": "Soyut yüklem",
        "level": "bağlam",
        "patterns": (
            r"ortaya koy",
            r"gözler önüne ser",
            r"işaret et",
            r"yansıt(?:makta|maktadır|ır|ıyor)",
            r"vurgula(?:makta|maktadır|r\b|ıyor)",
            r"öne çık(?:ar|makta|maktadır)",
            r"dikkat çek(?:mekte|mektedir|iyor|er)",
            r"rol oyna",
            r"katkı (?:sağla|sun)",
            r"olanak (?:sağla|tanı)|imkân (?:sağla|tanı)|imkan (?:sağla|tanı)",
            r"mümkün kıl",
            r"(?:çerçeve|perspektif|içgörü|bakış açısı) (?:sun|sağla)",
            r"kapı arala|ışık tut",
            r"şekillendir",
        ),
    },
    {
        "key": "uzun_ifade",
        "label": "Uzun çerçeve ifadesi",
        "level": "bağlam",
        "patterns": (
            r"ortaya çıkmasına neden ol",
            r"durumda bulunmaktadır",
            r"yapılması gerekmektedir",
            r"yapılmasına ihtiyaç",
            r"kullanılması durumunda",
            r"gerçekleştirilen .* sonucunda elde edilen",
            r"açısından değerlendirildiği",
            r"bakımından ele alındığında",
            r"husus olarak karşımıza",
            r"değerlendirilmesi mümkün olan",
            r"hususlardan biri",
            r"\bsöz konusu\b",
        ),
    },
    {
        "key": "bos_ozne",
        "label": "Boş soyut özne",
        "level": "bağlam",
        "patterns": (
            r"^(?:bu|söz konusu|ilgili) (?:durum|yaklaşım|yapı|süreç|çerçeve|bağlam|bulgu|sonuç|özellik|yöntem|perspektif|husus|nokta|veri|karar|gelişme)\b",
        ),
    },
    {
        "key": "sohbet",
        "label": "Sohbet botu kalıntısı",
        "level": "sert",
        "patterns": (
            r"^elbette|^tabii ki|^kesinlikle!",
            r"^harika (?:bir )?soru",
            r"umarım .*(?:faydalı|yardımcı)",
            r"^dilerseniz|dilerseniz .*(?:paylaşabilir|yapabilir|gönderebilir)",
            r"memnuniyetle",
            r"umarım bu (?:e-?posta|mesaj|ileti) (?:sizi )?(?:iyi|sağlıkla) bul",
            # Ajan kimliği: yalnızca ilk tekil şahısla birlikte; "yapay zekâ asistanı olarak tasarlanan ürün" işaretlenmez.
            r"^(?:bir )?(?:yapay zek[aâ]|(?:büyük )?dil modeli)(?: asistanı)? olarak\b(?=.*\b(?:ben|bana|benim|\w+(?:[ıiuü]yorum|[ae]m[ae]m|[ae]bilirim)))",
        ),
    },
    {
        # Konuşmayı görmemiş son okura sızan ajan–kullanıcı konuşması. Aynı biçimler yazışmada,
        # sürüm notunda ve gereksinim metninde içeriktir; bu yüzden bağlamsal. --son-okur sert sayar.
        "key": "sizinti",
        "label": "Konuşma sızıntısı adayı",
        "level": "bağlam",
        "patterns": (
            r"\b(?:konuştuğumuz|görüştüğümüz|yazıştığımız|konuşmamızda|sohbetimizde)\b",
            r"\b(?:paylaştığın|paylaştığınız|gönderdiğin|gönderdiğiniz|verdiğin|verdiğiniz|belirttiğin|belirttiğiniz|istediğin|istediğiniz|sorduğun|sorduğunuz)\b",
            r"\b(?:isteğin|isteğiniz|talebin|talebiniz|talimatın|talimatınız) (?:üzerine|doğrultusunda|uyarınca)",
            r"\bkullanıcının (?:isteğ|talebi|talimat|belirttiğ|istediğ)",
            r"\b(?:önceki|yukarıdaki) (?:mesaj|yanıt|cevap)\w*",
            r"^(?:istersen|isterseniz|dilersen)\b|\bister misin(?:iz)?\b",
            r"\b\w+[ae]bilir(?:im|iz)\b",
            r"\b(?:inceledim|okudum|çalıştırdım|kontrol ettim|baktım|denedim|doğruladım|varsaydım|düzelttim|güncelledim|yeniden yazdım|düzenledim|tamamladım|doğrulayamadım)\b",
            r"\b(?:önceki|ilk|eski) (?:taslak|sürüm|versiyon)\w*",
            r"\((?:düzeltildi|güncellendi|eklendi|kaldırıldı|değiştirildi|yeniden yazıldı)\)",
            r"^işte (?:düzenlenmiş|güncellenmiş|gözden geçirilmiş|hazırladığım|istediğin|istediğiniz)\b",
            # Konuşmanın değerlendirme parçacıkları (Yılmaz 2004): cümle başında `işte` ve söylem `şey`i.
            # `bir şey`, `her şey` addır ve işaretlenmez; `işte` ambalajı yukarıdaki kalıptadır.
            r"^işte\b(?! (?:düzenlenmiş|güncellenmiş|gözden geçirilmiş|hazırladığım|istediğin|istediğiniz)\b)|^şey\b",
            r"\bprompt\w*",
        ),
    },
    {
        # İngilizce "-ing" / ", which" kuyruğunun Türkçe izi (Reinhart 2025: LLM metninde ortaç yan cümlesi
        # insanınkinin 2-5 katı). Türkçe yüklem sonda olduğundan virgülden sonra -arak/-erek ile biten cümle
        # doğal düzenin dışındadır; yüklemden önceki zarf-fiil ("alarak denetledi") işaretlenmez.
        "key": "kuyruk",
        "label": "Cümle sonu kuyruğu",
        "level": "bağlam",
        "patterns": (
            # Anlatıda konuşma etiketinden sonra gelen zarf-fiil (`..., dedi gülerek.`) yayımlanmış kurgunun
            # kuralıdır; `olarak` kuyruğu ad eksiltisidir (`Milletvekili olarak değil, asil olarak.`). UD IMST ölçümü.
            r"^(?!.*\b(?:dedi[mk]?|diye|diyor\w*|sordu|söyledi|mırıldan\w*|haykırd\w*)\b)"
            r".*,\s+(?:\S+\s+){0,8}(?!(?:toprak|yaprak|bayrak|gerek|merak|mübarek|kürek|börek|olarak)\b)\S+(?:[ae]rak|[ae]rek)[.!?…]*$",
            # Gösterme `bu da` (`Bak, bu da bir telefon.`, `bu da nereden çıktı?`, `bu da olabilir`) kuyruk değildir.
            r"^(?!.*\?$)(?:\S+\s+){2,}\S+,\s+bu da\b(?!\s+olabilir)",
        ),
    },
    {
        # Cümlenin türünü adlandıran etiket: "Kavramsal ayrım:", "Sezgisel açıklama:", "**Kısa cevap:**".
        # Okur ayrımı ya da açıklamayı cümlenin kendisinden almalı; etiket onu duyurur. Belgenin dayattığı
        # alan etiketi (Girdi:, Uyarı:, Konu:, sözlükte terim, ADR'de Karar:) bu listede yoktur.
        "key": "etiket",
        "label": "Etiketle açılan cümle",
        "level": "sert",
        "patterns": (
            ETIKET_PREFIX + r"(?:" + ETIKET_MOD + r")\s+(?:" + ETIKET_NOUN + r")\w{0,4}(?:\s+şu(?:dur)?)?\s*(?:\*\*|__)?\s*:",
            ETIKET_PREFIX + r"(?:kısaca|kısacası|özetle|özetlersek|özet|sonuç|sonuç olarak|yani|tl;dr)\s*(?:\*\*|__)?\s*:",
            ETIKET_PREFIX + r"(?:" + ETIKET_NOUN + r")\w{0,4}\s+şu(?:dur)?\s*(?:\*\*|__)?\s*:",
            # Cümle içinde de duyuru: "Başlangıç için kural şudur: ...".
            r"\b(?:" + ETIKET_NOUN + r")\w{0,4}\s+şu(?:dur)?\s*:",
        ),
    },
    {
        # Okura seslenen anons ve pazarlama: duyurur, satar, bilgi vermez.
        "key": "anons",
        "label": "Anons ve pazarlama cümlesi",
        "level": "sert",
        "patterns": (
            r"\b(?:merak|endişe) etmeyin\b|\bendişelenmeyin\b|\bkorkmayın\b",
            r"\b(?:sizin|siz(?:ler)?) için .{0,40}hazırladık",
            r"\btanışın\b|\bsizi\b.{0,30}\bbekliyor\w*|\bkaçırmayın\b|\bkarşınızdayız\b|\bişte karşınızda\b|^karşınızda\b(?:[^.?]*!|:)",
            r"\b(?:sayıda|sayımızda|bültende|bültenimizde|yazıda|yazımızda) neler (?:var|bulacaksınız|göreceksiniz)",
            r"^hazır mısınız\b|\bgelin,? (?:hep )?birlikte\b|\bfarkı (?:hissedin|görün|yaşayın|keşfedin)\b",
            r"\b(?:yepyeni|yeni) bir (?:dönem|çağ|sayfa)(?:in)? (?:başlıyor|açılıyor|aç)|bir dönemin kapılarını",
            r"\bhemen (?:deneyin|keşfedin|indirin|başlayın|katılın)\b|\bkeşfedin\b",
            r"hayatınızı (?:kolaylaştır|değiştir)|(?:her şeyi|oyunun kurallarını) değiştir",
            r"^hadi\b|^haydi\b",
            r"(?:işin|konunun) en (?:heyecan verici|ilginç|can alıcı|eğlenceli) (?:kısm|yer|nokta)",
            r"\bişte (?:tam )?(?:da )?(?:burada|bu noktada)\b",
            r"bu (?:yazıda|yazımızda|bölümde|rehberde|makalede|belgede|yazının devamında) .*(?:öğreneceksiniz|göreceğiz|göreceksiniz|bulacaksınız|keşfedeceğiz|keşfedeceksiniz)",
            r"\bşunları (?:göreceğiz|öğreneceğiz|öğreneceksiniz|ele alacağız|inceleyeceğiz)",
            r"^aşağıda .*(?:anlatıyoruz|açıklıyoruz|sıralıyoruz|bulabilirsiniz|bulacaksınız)",
            r"(?:büyük|güzel|harika|heyecan verici) (?:bir )?haber(?:imiz)? var|^müjde\b|\bmüjde!|\bmüjdemiz\b",
            # Ürünü sunan duyuru: ne yaptığını değil var olduğunu bildirir ("çözümümüzü hazırladık").
            r"\bçözüm\w* (?:hazırladık|sunuyoruz|geliştirdik)\b|\b(?:sizlere|size) sun(?:uyoruz|maktan)",
        ),
    },
    {
        "key": "reklam",
        "label": "Reklam dili",
        "level": "bağlam",
        "patterns": (
            r"\b(?:benzersiz|eşsiz|rakipsiz)(?!li[kğ])",
            r"çığır aç|devrim niteliğinde",
            r"kusursuz|sektör lideri",
            # Olumsuz `fark yaratmaz` bir olgu bildirir, pazarlama değildir (UD BOUN ölçümü).
            r"bir üst seviyeye|fark yarat(?!ma[zd]|mıyor|mamı)|yeniden tanımla",
            r"\bdönüştürücü (?:bir )?(?:etki|deneyim|güç|yolculuk|dokunuş|an|dönem|çözüm|potansiyel)",
            r"sorunsuz (?:bir şekilde|biçimde)|emin ellerde|bir adım önde",
            r"\b(?:güçlü|esnek|ölçeklenebilir|yenilikçi|modern|kullanıcı dostu|sezgisel), (?:güçlü|esnek|ölçeklenebilir|yenilikçi|modern|kullanıcı dostu|sezgisel),? ve ",
        ),
    },
    {
        "key": "mecaz",
        "label": "Hazır mecaz ve vecize",
        "level": "bağlam",
        "patterns": (
            r"\badeta\b",
            r"(?:başarı|çözüm|dönüşüm|büyüme|verimlilik|mutluluk)\w* anahtarı",
            r"\btemel taşı(?!.{0,30}(?:atıl|konul|döşen))",
            r"olmazsa olmaz",
            r"(?:dönüşüm|keşif|öğrenme|büyüme|gelişim|dijital|başarı) yolculuğ|yolculuğ(?:umuz|unuz) (?:daha )?(?:yeni )?başlı",
            r"\bbir \w+, bir \w+(?:,| ve) bir \w+(?:dur|dır|dir|dür|tur|tır|tir|tür)\b",
            r"^her \S+ (?:yeni )?bir (?:kapı|ufuk|fırsat|başlangıç)",
            r"imk[âa]nsız diye bir şey yok",
        ),
    },
    {
        "key": "sus",
        "label": "Süs emojisi",
        "level": "bağlam",
        "patterns": (
            r"[\U0001F300-\U0001FAFF\u2705\u2728\u26A1\u2B50\u2757\u2714]",
        ),
    },
    {
        "key": "klise_gecis",
        "label": "Klişe geçiş",
        "level": "bağlam",
        "patterns": (
            r"^bu (?:bağlamda|noktada|çerçevede|doğrultuda|kapsamda)\b",
            r"hiç şüphesiz|yadsınamaz|bilindiği üzere|önem arz",
        ),
    },
    {
        "key": "sahip",
        "label": "Sahip olmak kalkısı",
        "level": "bağlam",
        "patterns": (
            # Ad olarak `sahipleri` (mal sahipleri) ve deyim `sahip çıkmak` kalkı değildir (UD BOUN haber örnekleri).
            r"\bsahip(?!li[kğ]|len|siz|ler| çık)",
        ),
    },
    {
        "key": "varlik",
        "label": "Varlık kalıbı",
        "level": "bağlam",
        "patterns": (
            r"\bbulunma(?:kta|makta)dır|\byer almaktadır|\bmevcuttur|\bmevcut (?:bulun|değildir)|\biçermektedir",
        ),
    },
    {
        "key": "kalki",
        "label": "Çeviri kalkısı",
        "level": "bağlam",
        "patterns": (
            r"olarak hizmet (?:et|ver|gör)",
            r"hakkında konuş",
            r"günün sonunda",
            r"\bbir (?:değerlendirme|analiz|inceleme|ölçüm|kontrol|uygulama|iyileştirme) (?:yap|gerçekleştir|yürüt)",
            r"karar alma süreci",
            r"(?:etki|rol)y?e sahip|özelli(?:ğ|g)ine sahip",
        ),
    },
    {
        "key": "anlam_kalkisi",
        "label": "Anlamı değiştiren kalkı",
        "level": "sert",
        "patterns": (
            # suggest → önermek: veri öznesi tavsiye edemez; "-dığını önermek" çıkarım değil öneri okunur.
            r"^(?:\S+ ){0,3}(?:sonuç|bulgu|veri|analiz|gözlem|ölçüm)(?:lar|ler)(?:ımız|imiz|ı|i)?,? .{0,120}(?:ğ[ıiuü]n[ıiuü]|kl[ae]r[ıi]n[ıi]) öner(?:mekte|miş|iyor|ir\b|di)",
        ),
    },
    {
        "key": "anlam_kaymasi_adayi",
        "label": "Anlam kayması adayı",
        "level": "bağlam",
        "patterns": (
            r"^(?!.*\b(?:nasıl|neden|niçin|niye|hangi|ne kadar|kim|kaç|olup olma)).*?\S+(?:ğ[ıiuü]n[ıiuü]|kl[ae]r[ıi]n[ıi]) tartış(?:makta|mış|ıyor|ır\b|tı)",
            r"^(?!.*\b(?:nasıl|neden|niçin|niye|hangi|ne kadar|kim|kaç|olup olma)).*?\S+(?:[dt][ıiuü](?:ğ[ıiuü]|kl[ae]r[ıi])|[ae]c[ae](?:ğ[ıi]|kl[ae]r[ıi])) tartışıl(?:makta|mış|ıyor|ır\b)",
            r"^(?:\S+ ){0,2}(?:deney|ölçüm|toplantı|görüşme|kesinti|olay|kaza|tören|çalıştay|konferans|sınav)(?:ler|lar)?\b(?! \S+(?:ı|i|u|ü)\b).{0,60}\byer al(?:dı|mıştır|mıştı|acak)\b",
            r"\baktüel (?:değer|veri|maliyet|ölçüm|sonuç|gider)",
            r"\b\d+(?:[.,]\d+)? faktörü (?:ile|kadar|oranında)",
            r"\d+ (?:k|m|g)?hz(?:'?lik)? örnekleme oranı|örnekleme oranı\w*.{0,15}\b\d+ (?:k|m|g)?hz\b",
            r"\btepkime oranı",
            r"^(?!.*\b(?:hasta|klinik|ilaç|plasebo|doz))(?=.*\btedavi grub).*?tedavi grub",
            r"önemli (?:ölçüde|düzeyde|derecede|bir fark|fark).{0,80}\(?p ?[<=≤]",
            # Azaldıkça iyi olan ölçü + "iyileşti": yön okura kalır (`hata oranı %20 iyileşti` → `azaldı`).
            r"\b(?:hata|kayıp|kayb|gecikme|maliyet|gürültü|sapma|tüketim|yanıt süre|çalışma süre)\w*(?:\s+\S+){0,3}?\s+iyileş",
        ),
    },
    {
        "key": "kiplik",
        "label": "Çekince işareti",
        "level": "bağlam",
        "patterns": (
            r"\bolabilir\b|\bolabileceğ|\bolmayabilir|\bdüşünülebilir|\bdüşünülmektedir|\bdüşünülüyor|\bdüşündür",
            r"\bgörünmektedir|\bgörünüyor|\bgörünüşe göre|\bmuhtemel|\bolası\b|\bolasıdır|\bbelki\b|\bsanılmaktadır|\btahmin edil",
        ),
    },
    {
        "key": "pekistirici",
        "label": "Pekiştirici",
        "level": "bağlam",
        "patterns": (
            r"\baçıkça\b|\bkesin olarak|\bkesinlikle\b|\bgüçlü biçimde|\btartışmasız|\bkuşkusuz|\bşüphesiz|\bnet biçimde",
            r"\bkanıtla(?:maktadır|mıştır|r\b|ıyor)|\bdoğrudan göster",
        ),
    },
    {
        "key": "aktarim",
        "label": "Aktarım işareti",
        "level": "bağlam",
        "patterns": (
            r"(?:rapor|çalışma|araştırma|yazar|üretici|ekip|kurum|görüşme|katılımcı|kaynak|belge|tutanak|yönetim|müşteri)\w* göre",
            r"\bbildir(?:di|miştir|mektedir|ilmiştir|ildi|iyor|mişlerdir)|\bbelirt(?:ti|miştir|mektedir|ilmiştir|ildi|iyor|mişlerdir)",
            r"\böne sür|\bifade et(?:ti|miştir|mektedir|ilmiştir)|\baktar(?:dı|mıştır|maktadır|ıldı|ıyor)|\bsavun(?:du|maktadır|muştur|uyor)|\biddia et",
        ),
    },
    {
        "key": "hafif_fiil",
        "label": "Hafif fiil",
        "level": "bağlam",
        "patterns": (
            r"\bgerçekleştir|\bmeydana getir",
            r"(?:iyileştirme|artış|azalma|gelişme|katkı|fayda|yarar|cevap|yanıt|çözüm|sonuç) (?:sağla|üret)",
            r"işlemi (?:yap|gerçekleştir)|(?:değerlendirme|analiz|inceleme|ölçüm|kontrol|karşılaştırma|uygulama) (?:yap|gerçekleştir|yürüt)",
        ),
    },
    {
        # Sayı uyumu (references/yazim-ve-dil-bilgisi.md › Sayı uyumu; turkce-dil-literaturu.md):
        # cansız çoğul özneyle yüklem teklik kalır (Bamyacı, Häussler ve Kabak 2014); sayı sıfatından
        # sonra ad çokluk eki almaz (Sağ 2022). İnsan özne ve tür göndermesi işaretlenmez; `altı`, `yüz`,
        # `on` adla karışabildiği (`yüz ifadeleri`, `on yıllardır`) ve rakam tablo numarası olabildiği
        # (`Tablo 3 sonuçları`) için listede yoktur.
        "key": "sayi_uyumu",
        "label": "Sayı uyumu adayı",
        "level": "bağlam",
        "patterns": (
            r"^(?:\S+ ){0,3}(?:sonuç|bulgu|veri|değer|ölçüm|analiz|deney|test|grafik|tablo|şekil|sistem|model|yöntem|araç|cihaz|sensör|örnek)l[ae]r(?:ımız|imiz|ı|i)?\b"
            r".*\b\w+(?:yorl[ae]r|m[ae]kt[ae]d[ıi]rl[ae]r|m[ıiuü]şl[ae]rd[ıi]r|m[ıiuü]şt[ıiuü]rl[ae]r)[.!?]*$",
            # Yaklaşık yaş (`sekiz yaşlarında`, `üç yaşları civarında`) sayı + çoğul olsa da doğrudur (UD BOUN/IMST).
            r"\b(?:iki|üç|dört|beş|yedi|sekiz|dokuz|birkaç|birçok)\s+(?!yaşl[ae]r|yüzlü)\w{3,}l[ae]r(?:\w*)\b",
        ),
    },
    {
        # Eyleyenli edilgen: `tarafından` Osmanlı Türkçesine 18. ve 19. yüzyılda girmiştir (Erdem 2007)
        # ve modern Türkçede de kurallı edilgen sayılacak sıklıkta değildir (Sebzecioğlu ve Oktar 2010).
        # Eyleyen biliniyorsa etken çatı aday olur; kurumsal ve hukuki eyleyen vurgusu meşrudur, eyleyensiz
        # edilgen (`örnekler toplandı`) hiç işaretlenmez.
        "key": "tarafindan",
        "label": "Eyleyenli edilgen",
        "level": "bağlam",
        "patterns": (
            r"\btarafından\b",
        ),
    },
    {
        # TDK Yazım Kılavuzu'na açıkça aykırı yazım (references/yazim-ve-dil-bilgisi.md). AI izi değil,
        # biçim doğruluğudur. Kod, tırnak içi alıntı ve `>` alıntı bloğu denetlenmez (YAZIM_KEYS).
        "key": "yazim",
        "label": "Yazım yanlışı",
        "level": "sert",
        "patterns": (
            # Dil adı yapım ekiyle türer; ardından gelen ek kesmeyle ayrılmaz: Türkçede, İngilizceye.
            r"\b(?:türkçe|ingilizce|almanca|fransızca|arapça|farsça|rusça|ispanyolca|italyanca|japonca|çince|korece|latince|yunanca|osmanlıca)['’]",
            # Ayrı yazılanlar: her şey, bir şey, pek çok, fark etmek; bitişik yazılanlar: birkaç, herhangi.
            r"\b(?:her|bir)şey|\bpekçok\b|\bfarket|\bbir kaç\b|\bher hangi\b",
            # Bağlaç ki ayrı yazılır.
            r"\b(?:dedi|öyle|şöyle|böyle|demek|kaldı|bilmem)ki\b",
            # Ses olayına uğrayan ad + etmek bitişik yazılır: kaybetmek, hissetmek, reddetmek, kaydetmek.
            r"\b(?:kayıp|his|af|ret|zan|emir|kayıt|sabır|seyir|kahır|hapis|keşif|şükür) (?:et(?:mek|me|ti|tir|miş|se)|ed(?:er|en|ip|ecek|eceğ|ebil|il|iyor|erek|ince))",
            # Sıra sayısında rakamdan sonra nokta ile ek birlikte kullanılmaz: 8'inci ya da 8.
            r"\d\.['’](?:inci|ıncı|uncu|üncü|nci|ncı|ncu|ncü)\b",
            # Arapça ikiz ünsüz ünlüyle başlayan ekte geri gelir: hakkı, hissi, hattı, zannı, tıbbı.
            r"\b(?:hakı|hakın|hisi|zanı|tıpı|hatı)\b",
            # İnce söylenen son ünsüz ince ünlülü ek alır: kontrolü, protokolde, rolü, saate.
            r"\b(?:alkol|kontrol|protokol|sembol|rol|petrol|kabul|usul)(?:u|un|a|da|dan|lar|ları|ların)\b|\bsaat(?:a|ı|ın|lar|tan)\b",
            r"\b(?:orjinal|yanlız|herkez|yalnış|malesef)\w*",
        ),
    },
    {
        # Bağlam isteyen yazım adayları: resmî ad kendi yazımını korur (Makina Mühendisleri Odası),
        # `yada` bir ad da olabilir, `hiç bir araya` ve `bir çok yönlü` doğrudur, tabloda `25%` biçimi dayatılmış olabilir.
        "key": "yazim_adayi",
        "label": "Yazım adayı",
        "level": "bağlam",
        "patterns": (
            # Kurum adına gelen ek kesmeyle ayrılmaz (Türk Dil Kurumuna); unvan (Başkanı'na) ayrılır.
            r"\b(?:kurumu|bakanlığı|başkanlığı|müdürlüğü|rektörlüğü|üniversitesi|fakültesi|enstitüsü|derneği|vakfı|meclisi|bankası|şirketi|kurulu|ajansı|belediyesi|odası|birliği|federasyonu)['’]",
            r"\byada\b|\bhiç bir\b|\bbir çok\b",
            r"\b\d+(?:[.,]\d+)?\s?%",
            r"\blaboratuar\w*|\bmakina(?:\b|sı|lar|da|nın)|\bmetod(?:\b|lar)",
        ),
    },
)
# Yazım aileleri kod, tırnak içi alıntı ve `>` alıntı bloğunda çalışmaz: alıntı ve kod kaynağın yazımıyla kalır.
YAZIM_KEYS = frozenset({"yazim", "yazim_adayi"})
YAZIM_MASK_RE = re.compile(r"`[^`]*`|“[^”]*”|«[^»]*»|\"[^\"]*\"")
DIALOGUE_RE = re.compile(r"^\s*[–—]\s")

COMPILED: dict[str, tuple[re.Pattern[str], ...]] = {
    str(category["key"]): tuple(re.compile(p) for p in category["patterns"])  # type: ignore[union-attr]
    for category in CATEGORIES
}
LABELS: dict[str, str] = {str(c["key"]): str(c["label"]) for c in CATEGORIES}
LEVELS: dict[str, str] = {str(c["key"]): str(c["level"]) for c in CATEGORIES}
# Okurun konuşmayı görmediği bilindiğinde (--son-okur) sert sayılan bağlamsal aileler.
SON_OKUR_SERT = frozenset({"sizinti"})


def level_of(category: str, son_okur: bool = False) -> str:
    return "sert" if son_okur and category in SON_OKUR_SERT else LEVELS[category]

MAKTADIR_RE = re.compile(r"m[ae]kt[ae]d[ıi]r(?:l[ae]r)?[.!?]*$")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9\"'«(`])")
STRUCTURE_SKIP_PREFIXES = ("#", "|", "```", "- ", "* ", "+ ")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
# Optional leading emoji or check mark, then a bold label ending in a colon.
LABELLED_ITEM_RE = re.compile(r"^(?:[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]+\s*)?\*\*[^*]{1,40}:\*\*")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
LIST_CHAIN_OPENERS = (
    "bu nedenle", "sonuç olarak", "dolayısıyla", "böylece", "bu yüzden", "bu da",
    "ancak", "fakat", "buna karşılık", "daha sonra", "ardından",
)
CONNECTOR_OPENERS = (
    "bununla birlikte", "öte yandan", "bu doğrultuda", "bu bağlamda", "bu noktada",
    "buna ek olarak", "ayrıca", "dolayısıyla", "ancak", "bu nedenle", "diğer yandan",
)
SENTENCE_CONNECTORS = CONNECTOR_OPENERS + ("sonuç olarak", "buna karşılık", "bu yüzden", "üstelik")

# Source-language-shadow (translationese) signals. All review-only.
FRAME_RE = re.compile(
    r"\b(?:açısından|bakımından|kapsamında|bağlamında|çerçevesinde|doğrultusunda|"
    r"noktasında|üzerinden|temelinde|perspektifinden|ekseninde)\b"
)
OLAN_RE = re.compile(r"\bolan\b")
BIR_RE = re.compile(r"\bbir\b")
VE_RE = re.compile(r"\bve\b")
WORD_RE = re.compile(r"\w+")
# Zarf-fiiller: -Ip, -ArAk, -IncA, -mAdAn, -DIkçA ve zaman ekinden ya da kaynaştırmadan sonra -ken
# (düşerken, okurken, doluyken). `gereken`, `geciken` sıfat-fiil, `değişken` ad olduğu için -ken yalnız
# bu bağlamda sayılır; -IncA biçimli ilgeçler (`boyunca`, `uyarınca`) CONVERB_STOP'tadır.
CONVERB_RE = re.compile(r"\w+(?:[ıiuü]p|[ae]r[ae]k|[ıiuü]nc[ae]|m[ae]d[ae]n|[dt][ıiuü]kç[ae]|(?:[ae]r|[ıiuü]r|yor|m[ıiuü]ş|y)ken)$")
CONVERB_STOP = {"ekip", "prensip", "kulüp", "grup", "tip", "yaprak", "toprak", "bayrak", "mübarek", "merak", "gerek", "direk", "börek", "kürek",
                "boyunca", "uyarınca", "süresince", "gereğince", "nispetince", "malzemeden", "erken", "iken",
                # UD BOUN ölçümünde zarf-fiil sanılan adlar ve kalıplaşmış zarflar (VerbForm=Conv değil).
                "sahip", "takip", "garip", "mektup", "mensup", "talip", "galip", "tertip", "terkip", "tayyip", "ragıp",
                "ayıp", "kayıp", "hatip", "nasip", "katip", "kâtip", "tabip",
                "olarak", "oldukça", "yeterince", "bunca", "şunca", "onca", "düşünce", "sakınca", "gittikçe"}
# Dört harfli `-Ip` zarf-fiilleri (`alıp`, `olup`, `edip`) uzunluk eşiğinin altında kalıyordu.
SHORT_CONVERB_RE = re.compile(r"\w{2}[ıiuü]p$")
GENITIVE_RE = re.compile(r"\w{3,}(?:[ıiuü]n|n[ıiuü]n)$")
GENITIVE_STOP = {"için", "bütün", "zaten", "metin", "zemin", "yetkin", "uzun", "derin", "yakın", "bugün", "yarın", "dün", "kalın", "bin", "on", "gün", "esin"}
# Discourse (epistemic / lexical / coherence) signals. All review-only.
HEDGE_RE = re.compile(
    r"\b(?:olabilir|olabileceğ\w*|olmayabilir|düşünülebilir|düşünülmektedir|düşünülüyor|düşündür\w*|"
    r"görünmektedir|görünüyor|görünüşe göre|muhtemel\w*|olası\w*|belki|sanılmaktadır|tahmin edil\w*)"
)
BOOSTER_RE = re.compile(
    r"\b(?:açıkça|kesin olarak|kesinlikle|güçlü biçimde|tartışmasız|kuşkusuz|şüphesiz|net biçimde|"
    r"kanıtla(?:maktadır|mıştır|r|ıyor)|doğrudan göster\w*)\b"
)
CONCLUSION_OPENERS = ("bu nedenle", "dolayısıyla", "bu yüzden", "sonuç olarak", "demek ki", "öyleyse")
NOMINALIZATION_RE = re.compile(r"\w+(?:l|n)m[ae]s[ıi]\w*$")
# Dört biçimli ekler (-DI, -DIr) yuvarlak ünlüden sonra u/ü alır: ölçüldü, görülmüştür.
PASSIVE_FINITE_RE = re.compile(r"\w+(?:[ıiuü]l|n)(?:m[ıiuü]şt[ıiuü]r|m[ıiuü]ş|m[ae]kt[ae]d[ıi]r|d[ıiuü]|[ae]c[ae]kt[ıi]r)$")
PASSIVE_SUFFIX_RE = re.compile(r"(?:m[ıiuü]şt[ıiuü]r|m[ıiuü]ş|m[ae]kt[ae]d[ıi]r|d[ıiuü]|[ae]c[ae]kt[ıi]r)$")
# Kökü zaten -n ya da -l ile biten fiiller (`kullandı`, `kazandı`, `döndü`) edilgen değildir; UD BOUN ölçümünde
# edilgen örüntüsünün yanlış pozitiflerinin çoğu bunlardı. `kullanıldı` gibi gerçek edilgen ayrıca -Il taşır.
NON_PASSIVE_ROOTS = ("kullan", "kazan", "savun", "dön", "in", "düşün", "utan", "sevin", "ayrıl", "kurtul", "yaslan",
                     "uzan", "yan", "inan", "dayan", "kalkın", "ol", "kal", "bil", "gel", "al", "sal", "dal", "çal",
                     "bul", "öl", "dol", "kıl", "sil", "del")
NON_PASSIVE_WORDS = {"kendi", "değildi", "efendi", "şimdi", "hindi", "pendi"}


def is_finite_passive(word: str) -> bool:
    if word in NON_PASSIVE_WORDS or not PASSIVE_FINITE_RE.match(word):
        return False
    return not any(word.startswith(root) and PASSIVE_SUFFIX_RE.fullmatch(word[len(root):]) for root in NON_PASSIVE_ROOTS)
POSTPOSITION_RE = re.compile(r"\b(?:hakkında|ilişkin|yönelik|dair|üzerine)\b")
GENERIC_NOUN_SETS = (
    ("yöntem/yaklaşım/yapı/çözüm", (r"\byöntem\w*", r"\byaklaşım\w*", r"\byapı(?:s[ıi]n?|y[ıi]|ya|da|dan|n[ıi]n|lar\w*|d[ıi]r)?\b", r"\bçözüm\w*", r"\bstrateji\w*", r"\bmekanizma\w*")),
    ("sonuç/bulgu/çıktı/gözlem", (r"\bsonuç\w*", r"\bbulgu\w*", r"\bçıktılar\w*|\bçıktı(?:s[ıi]|y[ıi]|ya|n[ıi]n|da|dan)\b", r"\bgözlem(?!ci|le)\w*")),
)
GENERIC_NOUN_COMPILED = tuple((label, tuple(re.compile(p) for p in patterns)) for label, patterns in GENERIC_NOUN_SETS)
TOPIC_RESET_RE = re.compile(r"^bu (?:çalışmada|çalışma\b|raporda|belgede|bölümde|araştırmada|makalede)")
DASH_RE = re.compile(r"[—–]")
# Ondalık virgüllü listedeki noktalı virgül (`0,2; 0,5`) zorunludur ve sayılmaz.
NUMERIC_SEMICOLON_RE = re.compile(r"(?<=\d);(?=\s*[-−]?\d)")
TENSE_CLASSES = (
    ("mektedir", re.compile(r"m[ae]kt[ae](?:d[ıi]r)?(?:l[ae]r)?$")),
    # Geçmiş içinde zaman ilişkileri, yalın geçmişten önce sınanır: "-mıştı" başka
    # bir geçmiş olaydan önceliği, "-yordu" geçmişte süren artalanı bildirir.
    # ("-ardı" düzenli davranışı bildirir ama "sardı", "kardı" gibi yalın geçmiş
    # biçimlerinden biçim bilgisiyle ayrılamadığı için sınıflandırılmaz.)
    # -mIştI ve -mIştIr dört biçimlidir: görülmüştü, bulunmuştur.
    ("mıştı", re.compile(r"m[ıiuü]şt[ıiuü](?:m|k|n[ıiuü]z|lar|ler)?$")),
    ("miştir", re.compile(r"m[ıiuü]ş(?:t[ıiuü]r|l[ae]rd[ıi]r)?$")),
    ("yordu", re.compile(r"yordu(?:m|k|n|nuz|lar)?$")),
    ("yor", re.compile(r"yor(?:lar|du|um|uz|sunuz)?$")),
    ("dı", re.compile(r"[dt][ıiuü](?:m|k|n|lar|ler|nız|niz)?$")),
    # "-dır/-dir/-tır/-tir" is the copula, so an ambiguous high vowel after d/t is
    # excluded; "-ar/-er" cannot be a copula ("artar", "kaydeder" stay aorist).
    # Kişi ekli geniş zaman (`alırız`, `dersiniz`) ve olumsuz geniş zaman (`yapamaz`, `görülmez`, `anlamazsınız`)
    # da geniş zamandır; UD BOUN ölçümünde bunlar tanınmadığı için duyarlılık 0,61'de kalıyordu.
    ("r", re.compile(r"(?:(?<![dt])[ıiuü]r|[ae]r)$"
                     r"|(?:[ıiuü]|[ae])r(?:[ıiuü]z|s[ıiuü]n[ıiuü]z|s[ıiuü]n)$"
                     r"|m[ae]z(?:s[ıiuü]n(?:[ıiuü]z)?)?$|m[ae]y[ıi]z$")),
)
MONTHS = ("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos",
          "eylül", "ekim", "kasım", "aralık")
# "aralık" (interval) and "ekim" (sowing) are common nouns, so their bare inflected
# forms are left out; a day number or an apostrophe still marks them as dates.
UNAMBIGUOUS_MONTHS = tuple(m for m in MONTHS if m not in ("aralık", "ekim"))
DATE_ANCHOR_RE = re.compile(
    r"\b\d{1,2}\s+(?:" + "|".join(MONTHS) + r")\b"
    r"|\b(?:" + "|".join(MONTHS) + r")['’][dt][ae]\w*"
    r"|\b(?:" + "|".join(UNAMBIGUOUS_MONTHS) + r")(?:t[ae]|d[ae])\w*"
    r"|\b(?:19|20)\d{2}['’][dt][ae]\w*"
    r"|\b(?:19|20)\d{2}\s+yıl\w*"
    r"|\bgeçen\s+(?:ay|yıl|hafta|çeyrek|dönem)\w*"
    r"|\bönceki\s+(?:ay|yıl|hafta|çeyrek|dönem)\w*"
    r"|\bdün\b"
)
COMPLETED_WORK_RE = re.compile(
    r"\bbu (?:çalışma|araştırma|analiz|rapor|inceleme|deneme|deney|test|kampanya)\w*"
    r"|\b(?:deneyde|testte|analizde|ölçümlerde|kampanyada|pilotta|denetimde|saha çalışmasında)\b"
)
# Güncel gönderge + geniş zaman: söylem güncel olanı konu ederken cümlenin
# zamansız tanım gibi kurulup kurulmadığını soran inceleme sinyali. Regex
# anlamı bilemez; yalnızca aday gösterir.
CURRENT_REFERENT_RE = re.compile(
    r"^(?:repo|depo|metinoskop|readme|bu (?:bölüm|örnek|tablo|şekil|belge|dosya|depo|sürüm|uygulama|değişiklik|"
    r"sonuç|bulgu|karşılaştırma|gözlem|hata|denetim|ayrım)|mevcut (?:sürüm|uygulama|yapı|durum)|"
    r"(?:şekil|tablo|bölüm|denklem|ek)\s*\(?\d)"
)
CURRENT_PREDICATE_RE = re.compile(
    r"^(?:göster|gerektir|düşündür|redded|denetle|kapsa|sağla|üret|çalıştır|içer|kaldır|koru|"
    r"düzenle|kullan|dönüştür|uygula|atla|açıkla|yasakla|ekle|çöz|ver|ed|koy|gir|tanımla|özetle|"
    r"karşılaştır)(?:ir|ır|ur|ür|er|ar|r|m[ae]z)$"
)
# Sözcüksel kalkı: yalnızca BİRLEŞİM düzeyinde aday gösterir. Tek başına
# "sağlamak", "çerçeve", "kampanya" ya da "adreslemek" işaretlenmez; kararı
# alan jargonu ve bağlam verir.
LEXICAL_CALQUE_RE = re.compile(
    r"(?:karar|başarı|etki|iyileştirme|iyileşme|değişiklik)\w*\s+gerçekleştir\w*"
    r"|(?:cevap|yanıt|içgörü|görünürlük|anlayış|performans)\w*\s+sağla\w*"
    r"|(?:risk|hassasiyet|performans|eğilim)\w*\s+sergile\w*"
    r"|(?:artış|düşüş|azalış|kayıp|kayb[ıi]|hata)\w*\s+deneyimle\w*"
    r"|(?:problem|sorun|risk|soru|eksiklik)\w*\s+adresle\w*"
    r"|mümkün kıl\w*|olanak sağla\w*|kaldıraçla\w*|leverage et\w*"
)
AORIST_MIN = 3
AORIST_RATIO_MIN = 0.6
FRAME_STACK_MIN = 2
OLAN_CHAIN_MIN = 2
BIR_SENTENCE_MIN = 3
BIR_PER_100_MAX = 6.0
VE_CHAIN_MIN = 3
CONVERB_MIN = 4
GENITIVE_RUN_MIN = 3
SUBJECT_RUN_MIN = 3


# --------------------------------------------------------------------------- #
# Text handling
# --------------------------------------------------------------------------- #


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="backslashreplace")


def tr_lower(text: str) -> str:
    """Turkish-aware lowercase: İ→i and I→ı before the generic lowercase."""
    return text.replace("İ", "i").replace("I", "ı").lower()


def normalize(text: str) -> str:
    return unicodedata.normalize("NFC", text).replace("\r\n", "\n")


@dataclass
class Sentence:
    paragraph: int
    index: int
    text: str
    lowered: str = ""

    def __post_init__(self) -> None:
        self.lowered = tr_lower(self.text.strip())


@dataclass
class Paragraph:
    number: int
    sentences: list[Sentence] = field(default_factory=list)
    prose: bool = True
    heading_index: int | None = None
    quote: bool = False  # `>` ile açılan alıntı bloğu


@dataclass
class Heading:
    index: int
    level: int
    text: str
    direct: int = 0      # paragraphs directly under this heading
    subtree: int = 0     # paragraphs under this heading and all its sub-headings
    parent: int | None = None
    first_sentence: str = ""


@dataclass
class Document:
    paragraphs: list[Paragraph] = field(default_factory=list)
    headings: list[Heading] = field(default_factory=list)
    list_items: int = 0
    list_item_texts: list[str] = field(default_factory=list)


def strip_markup(block: str) -> str:
    lines = []
    for line in block.split("\n"):
        stripped = line.strip()
        if stripped.startswith(">"):
            stripped = stripped.lstrip(">").strip()
        stripped = LIST_ITEM_RE.sub("", stripped)
        lines.append(stripped)
    return " ".join(line for line in lines if line)


def split_sentences(text: str) -> list[str]:
    parts = SENTENCE_SPLIT_RE.split(text.strip())
    return [part.strip() for part in parts if part.strip()]


def parse(text: str) -> Document:
    text = normalize(text)
    doc = Document()
    in_code = False
    number = 0
    stack: list[Heading] = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip("\n")
        if not block.strip():
            continue
        if block.strip().startswith("```"):
            in_code = not in_code if block.count("```") % 2 else in_code
            continue
        if in_code:
            continue
        first = block.lstrip()
        heading_match = HEADING_RE.match(first.split("\n", 1)[0])
        if heading_match:
            level = len(heading_match.group(1))
            while stack and stack[-1].level >= level:
                stack.pop()
            heading = Heading(len(doc.headings), level, heading_match.group(2),
                              parent=stack[-1].index if stack else None)
            doc.headings.append(heading)
            stack.append(heading)
            rest = first.split("\n", 1)[1] if "\n" in first else ""
            if not rest.strip():
                continue
            block = rest
            first = block.lstrip()
        if first.startswith("|"):
            continue
        for line in block.split("\n"):
            if LIST_ITEM_RE.match(line):
                doc.list_items += 1
                doc.list_item_texts.append(tr_lower(LIST_ITEM_RE.sub("", line).strip()))
        prose = not first.startswith(STRUCTURE_SKIP_PREFIXES) and not LIST_ITEM_RE.match(first)
        number += 1
        paragraph = Paragraph(number=number, prose=prose,
                              heading_index=stack[-1].index if stack else None,
                              quote=first.startswith(">"))
        for index, sentence in enumerate(split_sentences(strip_markup(block)), start=1):
            paragraph.sentences.append(Sentence(number, index, sentence))
        if paragraph.sentences:
            doc.paragraphs.append(paragraph)
            if stack and prose:
                stack[-1].direct += 1
                for open_heading in stack:
                    open_heading.subtree += 1
                if not stack[-1].first_sentence:
                    stack[-1].first_sentence = paragraph.sentences[0].lowered
    return doc


# --------------------------------------------------------------------------- #
# Analysis
# --------------------------------------------------------------------------- #


def find_hits(paragraphs: list[Paragraph]) -> list[dict[str, object]]:
    hits: list[dict[str, object]] = []
    for paragraph in paragraphs:
        for sentence in paragraph.sentences:
            masked = YAZIM_MASK_RE.sub(" ", sentence.lowered)
            # Alıntı içindeki klişe yazarın cümlesi değildir (turkce-oruntuler.md › Yanlış pozitifler); diyalog
            # çizgisiyle (`–`, `—`; `-` Markdown listesidir) açılan konuşma da öyle. Sert aileler alıntıyı ve diyalog satırını denetlemez; yazım
            # aileleri diyalogu denetler, `>` bloğunu ve alıntıyı denetlemez.
            dialogue = bool(DIALOGUE_RE.match(sentence.text))
            for key, patterns in COMPILED.items():
                if key in YAZIM_KEYS and paragraph.quote:
                    continue
                hard_quoted = LEVELS[key] == "sert" and key not in YAZIM_KEYS
                if hard_quoted and dialogue:
                    continue
                target = masked if key in YAZIM_KEYS or hard_quoted else sentence.lowered
                for pattern in patterns:
                    match = pattern.search(target)
                    if match:
                        hits.append(
                            {
                                "category": key,
                                "label": LABELS[key],
                                "level": LEVELS[key],
                                "pattern": pattern.pattern,
                                "paragraph": paragraph.number,
                                "sentence": sentence.index,
                                "text": sentence.text,
                                "match": match.group(0),
                            }
                        )
                        break  # one hit per category per sentence
    return hits


def sentence_matches_any(sentence: Sentence, keys: tuple[str, ...]) -> bool:
    return any(p.search(sentence.lowered) for key in keys for p in COMPILED[key])


def lowered_matches_any(lowered: str, keys: tuple[str, ...]) -> bool:
    return any(p.search(lowered) for key in keys for p in COMPILED[key])


def heading_stems(text: str) -> set[str]:
    return {w[:5] for w in re.findall(r"\w+", tr_lower(text)) if len(w) >= 5}


def sentence_words(sentence: Sentence) -> list[str]:
    return WORD_RE.findall(sentence.lowered)


def converb_count(words: list[str]) -> int:
    return sum(
        1 for w in words
        if w not in CONVERB_STOP and (
            (len(w) >= 5 and CONVERB_RE.match(w) and not (w.endswith(("rak", "rek")) and len(w) < 6))
            or (len(w) == 4 and SHORT_CONVERB_RE.match(w)))
    )


def frame_stacked(frames: list[str]) -> bool:
    """Two *different* frame nouns, or three of any kind, in one sentence.
    A parallel pair such as "maliyet açısından ucuz, süre açısından pahalı" is
    a comparison axis, not a stack."""
    return len(set(frames)) >= FRAME_STACK_MIN or len(frames) >= FRAME_STACK_MIN + 1


def longest_genitive_run(words: list[str]) -> int:
    best = run = 0
    for w in words:
        if len(w) >= 5 and w not in GENITIVE_STOP and GENITIVE_RE.match(w):
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def subject_runs(paragraph: Paragraph) -> list[tuple[str, int]]:
    """Runs of consecutive sentences that open with the same one or two tokens.
    This is a *sentence-opening* heuristic, not subject detection: "İlk deney ...
    İlk sonuç ..." also matches. The judge decides whether it is subject repetition."""
    runs: list[tuple[str, int]] = []
    keys: list[tuple[str, str]] = []
    for sentence in paragraph.sentences:
        words = sentence_words(sentence)
        if not words:
            keys.append(("", ""))
            continue
        first = words[0]
        two = " ".join(words[:2]) if len(words) >= 2 else first
        keys.append((first if len(first) > 1 else "", two))
    index = 0
    while index < len(keys):
        first, two = keys[index]
        end = index + 1
        while end < len(keys) and keys[end][0] and (keys[end][0] == first or keys[end][1] == two):
            end += 1
        length = end - index
        if first and length >= SUBJECT_RUN_MIN:
            label = two if all(keys[j][1] == two for j in range(index, end)) else first
            runs.append((label, length))
        index = end if length > 1 else index + 1
    return runs


def translationese_summary(doc: Document, hits: list[dict[str, object]]) -> dict[str, object]:
    prose = [p for p in doc.paragraphs if p.prose]
    sentences = [s for p in prose for s in p.sentences]
    words_total = sum(len(sentence_words(s)) for s in sentences)
    bir_total = sum(len(BIR_RE.findall(s.lowered)) for s in sentences)
    return {
        "sahip_olmak": sum(1 for h in hits if h["category"] == "sahip"),
        "varlik_kalibi": sum(1 for h in hits if h["category"] == "varlik"),
        "cerceve_yigini": sum(1 for s in sentences if frame_stacked(FRAME_RE.findall(s.lowered))),
        "olan_zinciri": sum(1 for s in sentences if len(OLAN_RE.findall(s.lowered)) >= OLAN_CHAIN_MIN),
        "tekrarlanan_cumle_baslangici": sum(len(subject_runs(p)) for p in prose),
        "ve_zinciri": sum(1 for s in sentences if len(VE_RE.findall(s.lowered)) >= VE_CHAIN_MIN),
        "fiilimsi_yigini": sum(1 for s in sentences if converb_count(sentence_words(s)) >= CONVERB_MIN),
        "iyelik_zinciri": sum(1 for s in sentences if longest_genitive_run(sentence_words(s)) >= GENITIVE_RUN_MIN),
        "baglac_baslangici": sum(1 for s in sentences if s.lowered.startswith(SENTENCE_CONNECTORS)),
        "bir_per_100": round(100 * bir_total / words_total, 1) if words_total else 0.0,
    }


def translationese_checks(doc: Document, hits: list[dict[str, object]]) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    prose = [p for p in doc.paragraphs if p.prose]
    sentences = [s for p in prose for s in p.sentences]

    def excerpt(sentence: Sentence) -> str:
        text = sentence.text
        return text if len(text) <= 90 else text[:87] + "..."

    for s in sentences:
        frames = FRAME_RE.findall(s.lowered)
        if frame_stacked(frames):
            findings.append({"check": "cerceve_yigini",
                             "text": f"P{s.paragraph}C{s.index}: {len(frames)} çerçeve adı ({', '.join(frames)}) tek cümlede: ilişkiyi hâl eki, iyelik veya fiil kodlayabilir mi?"})
        olan = len(OLAN_RE.findall(s.lowered))
        if olan >= OLAN_CHAIN_MIN:
            findings.append({"check": "olan_zinciri",
                             "text": f"P{s.paragraph}C{s.index}: {olan} \"olan\" tek cümlede: niteleme adın önüne alınabilir mi? «{excerpt(s)}»"})
        bir = len(BIR_RE.findall(s.lowered))
        if bir >= BIR_SENTENCE_MIN:
            findings.append({"check": "bir_yogunlugu",
                             "text": f"P{s.paragraph}C{s.index}: {bir} \"bir\" tek cümlede: tanımlık kalkısı mı, sayı mı? «{excerpt(s)}»"})
        ve = len(VE_RE.findall(s.lowered))
        if ve >= VE_CHAIN_MIN:
            findings.append({"check": "ve_zinciri",
                             "text": f"P{s.paragraph}C{s.index}: {ve} \"ve\" tek cümlede: çekimli cümle zinciri mi; -ip, -erek, -ince ilişkiyi daha açık kurar mı?"})
        words = sentence_words(s)
        converbs = converb_count(words)
        if converbs >= CONVERB_MIN:
            findings.append({"check": "fiilimsi_yigini",
                             "text": f"P{s.paragraph}C{s.index}: {converbs} -ip/-erek fiilimsisi tek yükleme asılı: kavramsal sınırda bölünebilir mi?"})
        genitive = longest_genitive_run(words)
        if genitive >= GENITIVE_RUN_MIN:
            findings.append({"check": "iyelik_zinciri",
                             "text": f"P{s.paragraph}C{s.index}: {genitive} ardışık iyelik eki: ilişki zinciri fiil veya yan cümleyle açılabilir mi?"})

    words_total = sum(len(sentence_words(s)) for s in sentences)
    bir_total = sum(len(BIR_RE.findall(s.lowered)) for s in sentences)
    if words_total >= 40 and bir_total >= 4 and 100 * bir_total / words_total > BIR_PER_100_MAX:
        findings.append({"check": "bir_yogunlugu",
                         "text": f"{words_total} sözcükte {bir_total} \"bir\" ({100 * bir_total / words_total:.1f} / 100 sözcük): tanımlık kalkısı yoğun olabilir."})

    for paragraph in prose:
        for label, length in subject_runs(paragraph):
            findings.append({"check": "tekrarlanan_cumle_baslangici",
                             "text": f"Paragraf {paragraph.number}: {length} ardışık cümle \"{label}\" ile başlıyor. Bu gerçekten özne tekrarı mı (hakem karar verir)? Öyleyse özne düşürme, birleştirme veya yeni bilgi etrafında yeniden sıralama mümkün mü?"})

    # Connector and demonstrative density are judged per paragraph (a run of
    # labelled transitions inside one paragraph) and across the document.
    scopes: list[tuple[str, list[Sentence]]] = [
        (f"Paragraf {p.number}", p.sentences) for p in prose if len(p.sentences) >= 4
    ]
    if len(sentences) >= 4 and len(prose) > 1:
        scopes.append(("Belge", sentences))
    seen: set[str] = set()
    for scope, group in scopes:
        threshold = 0.5 if scope != "Belge" else 0.4
        connector = [s for s in group if s.lowered.startswith(SENTENCE_CONNECTORS)]
        if len(connector) / len(group) >= threshold and "baglac" not in seen:
            seen.add("baglac")
            findings.append({"check": "baglac_yogunlugu",
                             "text": f"{scope}: {len(group)} cümlenin {len(connector)}'i söylem belirteciyle başlıyor: ilişki yapıdan çıkıyorsa etiket gereksiz olabilir."})
        demonstrative = [s for s in group if sentence_matches_any(s, ("bos_ozne",))]
        if len(demonstrative) / len(group) >= threshold and "gosterme" not in seen:
            seen.add("gosterme")
            findings.append({"check": "gosterme_ritmi",
                             "text": f"{scope}: {len(group)} cümlenin {len(demonstrative)}'i \"bu + söylem adı\" ile başlıyor: önceki önerme her seferinde yeniden paketleniyor."})
    return findings


# Cümle sonundaki kaynak işareti yüklemi örter: `fırlatıldı [11].`, `ölçüldü (Kaya, 2021) [3].`
# Ayraç içinde rakam ya da `bkz.` aranır, çünkü yüklem de ayraçta durabilir: `Süre ayarlanır (varsayılan değer korunur).`
SON_ATIF_RE = re.compile(r"(?:\s*(?:\[[\d,;–\- ]+\]|\((?=[^()]*\d|bkz|krş)[^()]*\)))+(?=[\s.!?…:;]*$)")


def tense_class(sentence: Sentence) -> str | None:
    words = WORD_RE.findall(SON_ATIF_RE.sub("", sentence.lowered))
    if not words:
        return None
    last = words[-1]
    if last.endswith(("lar", "ler")) and not last.endswith("yorlar"):
        # Çoğul kişi eki zaman ekinden sonra gelir: göstermektedirler, incelemişler, yaptılar.
        # "kalırlar", "gelirler" geniş zamandır; "sensörler", "örnekler" addır.
        if re.search(r"m[ae]kt[ae](?:d[ıi]r)?l[ae]r$", last):
            return "mektedir"
        if re.search(r"m[ıiuü]şl[ae]r$", last):
            return "miştir"
        if re.search(r"[dt][ıiuü]l[ae]r$", last):
            return "dı"
        if re.search(r"m[ae]zl[ae]r$", last):
            return "r"
        return "r" if re.search(r"[ıiuüae]rl[ae]r$", last) else None
    for label, pattern in TENSE_CLASSES:
        if pattern.search(last):
            return label
    return None


def tense_alternation(paragraph: Paragraph) -> tuple[int, int]:
    classes = [c for c in (tense_class(s) for s in paragraph.sentences) if c]
    if len(classes) < 4:
        return 0, 0
    switches = sum(1 for a, b in zip(classes, classes[1:]) if a != b)
    return len(set(classes)), switches


def parenthetical_load(sentence: Sentence) -> bool:
    text = sentence.text
    parens = text.count("(")
    dashes = len(DASH_RE.findall(text))
    return parens >= 2 or dashes >= 2 or (parens >= 1 and dashes >= 1) or text.count(";") >= 3


def discourse_summary(doc: Document, hits: list[dict[str, object]]) -> dict[str, object]:
    findings = discourse_checks(doc, hits)
    counts = {key: 0 for key in DISCOURSE_LABELS}
    for finding in findings:
        counts[str(finding["check"])] = counts.get(str(finding["check"]), 0) + 1
    counts["kiplik"] = sum(1 for h in hits if h["category"] == "kiplik")
    counts["pekistirici"] = sum(1 for h in hits if h["category"] == "pekistirici")
    counts["hafif_fiil"] = sum(1 for h in hits if h["category"] == "hafif_fiil")
    counts["noktali_virgul"] = semicolon_count(doc)
    return counts


def semicolon_count(doc: Document) -> int:
    """Düzyazıdaki noktalı virgül sayısı; kod, tırnak içi alıntı ve sayı listesi ayırıcısı hariç.
    Bulgu değil ölçüdür: özgün Türkçede yoğunluk türe göre değişir (literatür › Depo ölçümü)."""
    total = 0
    for paragraph in doc.paragraphs:
        if not paragraph.prose:
            continue
        for sentence in paragraph.sentences:
            masked = YAZIM_MASK_RE.sub(" ", sentence.text)
            total += masked.count(";") - len(NUMERIC_SEMICOLON_RE.findall(masked))
    return total


def discourse_checks(doc: Document, hits: list[dict[str, object]]) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    prose = [p for p in doc.paragraphs if p.prose]
    sentences = [s for p in prose for s in p.sentences]

    def excerpt(sentence: Sentence) -> str:
        text = sentence.text
        return text if len(text) <= 90 else text[:87] + "..."

    for s in sentences:
        hedges = HEDGE_RE.findall(s.lowered)
        boosters = BOOSTER_RE.findall(s.lowered)
        if len(hedges) >= 2:
            findings.append({"check": "kiplik_yigini",
                             "text": f"P{s.paragraph}C{s.index}: {len(hedges)} çekince işareti ({', '.join(hedges)}) tek cümlede: hangisi olasılık, hangisi atıf, hangisi gereksiz?"})
        if hedges and boosters:
            findings.append({"check": "pekistirici_catismasi",
                             "text": f"P{s.paragraph}C{s.index}: pekiştirici ({', '.join(boosters)}) ile çekince ({', '.join(hedges)}) aynı önermede çekişiyor: kaynağın gerçek kanıt düzeyi hangisi?"})
        words = sentence_words(s)
        nominal = [w for w in words if NOMINALIZATION_RE.match(w)]
        passive = [w for w in words if is_finite_passive(w)]
        if len(nominal) >= 2 and passive:
            findings.append({"check": "edilgen_adlastirma",
                             "text": f"P{s.paragraph}C{s.index}: {len(nominal)} adlaştırma ve edilgen yüklem bir arada: aktör biliniyor mu, doğrudan yüklem mümkün mü? «{excerpt(s)}»"})
        posts = POSTPOSITION_RE.findall(s.lowered)
        if len(posts) >= 2:
            findings.append({"check": "ilgec_yogunlugu",
                             "text": f"P{s.paragraph}C{s.index}: {len(posts)} ilgeç ({', '.join(posts)}) tek cümlede: ilişki konu mu, hedef mi, referans mı; hâl eki yeterli mi?"})
        if parenthetical_load(s):
            findings.append({"check": "parantez_yuku",
                             "text": f"P{s.paragraph}C{s.index}: ara söz yükü (parantez, uzun çizgi veya noktalı virgül yığını): ara söz ana cümleye mi ait, ayrı cümle mi olmalı?"})
        calques = LEXICAL_CALQUE_RE.findall(s.lowered)
        if calques:
            findings.append({"check": "sozcuksel_kalki",
                             "text": f"P{s.paragraph}C{s.index}: şüpheli İngilizce çekirdek («{calques[0].strip()}»): bu birleşim alanın yerleşik terimi mi, yoksa sözcüksel kalkı mı? Türkçe aynı ilişkiyi doğrudan bir fiille kurabiliyor mu?"})
        if CURRENT_REFERENT_RE.match(s.lowered):
            words = sentence_words(s)
            if words and CURRENT_PREDICATE_RE.match(words[-1]):
                findings.append({"check": "genis_zaman_katiligi",
                                 "text": f"P{s.paragraph}C{s.index}: güncel gönderge ile geniş zamanlı yüklem: gerçekten genel bir kural mı, yoksa `-yor` güncel geçerliliği daha iyi mi verir? «{excerpt(s)}»"})
        date_marks = DATE_ANCHOR_RE.findall(s.lowered)
        if date_marks and tense_class(s) == "r":
            findings.append({"check": "zamansal_surtunme",
                             "text": f"P{s.paragraph}C{s.index}: açık tarih belirteci ({date_marks[0].strip()}) ile geniş zamanlı yüklem aynı cümlede: olay sınırlı ve tekil mi, genel davranış mı? «{excerpt(s)}»"})

    for paragraph in prose:
        for index, s in enumerate(paragraph.sentences):
            if sentence_matches_any(s, ("aktarim",)):
                for later in paragraph.sentences[index + 1:]:
                    if later.lowered.startswith(CONCLUSION_OPENERS):
                        findings.append({"check": "aktarim_sonrasi_sonuc",
                                         "text": f"Paragraf {paragraph.number}: atıflı cümleden (C{s.index}) sonra C{later.index} sonuç bağlacıyla başlıyor: atıflı yorum yazar olgusuna dönüşüyor olabilir."})
                        break
                break
        distinct, switches = tense_alternation(paragraph)
        if distinct >= 3 and switches >= 3:
            findings.append({"check": "kip_nobetlesmesi",
                             "text": f"Paragraf {paragraph.number}: {distinct} farklı kip, {switches} geçiş: her kip değişimi gerçek bir bakış açısı değişimine mi karşılık geliyor?"})
        classes = [c for c in (tense_class(s) for s in paragraph.sentences) if c]
        aorist = classes.count("r")
        if len(classes) >= 4 and aorist >= AORIST_MIN and aorist / len(classes) >= AORIST_RATIO_MIN:
            joined_p = " ".join(s.lowered for s in paragraph.sentences)
            anchors = DATE_ANCHOR_RE.findall(joined_p) + COMPLETED_WORK_RE.findall(joined_p)
            if anchors:
                findings.append({"check": "genis_zaman_doygunlugu",
                                 "text": f"Paragraf {paragraph.number}: {len(classes)} yüklemin {aorist} tanesi geniş zaman, ancak paragraf tamamlanmış iş çıpası taşıyor ({anchors[0].strip()}): anlatılan yapılmış bir iş mi, genel davranış mı?"})
        joined = " ".join(s.lowered for s in paragraph.sentences)
        for label, patterns in GENERIC_NOUN_COMPILED:
            present = [p.pattern for p in patterns if p.search(joined)]
            if len(present) >= 3:
                findings.append({"check": "esanlam_kaymasi",
                                 "text": f"Paragraf {paragraph.number}: {label} ailesinden {len(present)} farklı ad: aynı nesneye mi gönderiyorlar?"})
        if any(sentence_matches_any(s, ("gerilim", "sohbet")) for s in paragraph.sentences) and any(
                MAKTADIR_RE.search(s.lowered) or sentence_matches_any(s, ("uzun_ifade", "klise_gecis"))
                for s in paragraph.sentences):
            findings.append({"check": "kayit_kaymasi",
                             "text": f"Paragraf {paragraph.number}: sohbet gerilimi ile bürokratik ya da akademik kayıt aynı paragrafta: kayıt profili tek mi?"})

    resets = [p for p in prose if p.sentences and TOPIC_RESET_RE.search(p.sentences[0].lowered)]
    if len(resets) >= 2:
        findings.append({"check": "konu_sifirlama",
                         "text": f"{len(resets)} paragraf \"bu çalışmada / bu bölümde\" ile açılıyor: amaç, yöntem veya veri kümesi her bölümde yeniden mi tanıtılıyor?"})
    return findings


def structure_summary(doc: Document, hits: list[dict[str, object]]) -> dict[str, object]:
    prose = [p for p in doc.paragraphs if p.prose]
    headings = doc.headings
    short = sum(1 for p in prose if len(p.sentences) <= 2)
    return {
        "headings": len(headings),
        "max_depth": max((h.level for h in headings), default=0),
        "paragraphs_per_heading": round(len(prose) / len(headings), 2) if headings else None,
        "one_paragraph_sections": sum(1 for h in headings if h.subtree <= 1),
        "short_paragraphs": short,
        "prose_paragraphs": len(prose),
        "list_items": doc.list_items,
        "cross_references": sum(1 for h in hits if h["category"] == "capraz"),
        "announcements": sum(1 for h in hits if h["category"] in ("duyuru", "sarmalayici", "belge_duyurusu")),
        "mini_conclusions": sum(1 for h in hits if h["category"] in ("onem", "sonuc")),
    }


def structural_checks(doc: Document, hits: list[dict[str, object]]) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    paragraphs = doc.paragraphs
    prose = [p for p in paragraphs if p.prose]
    all_sentences = [s for p in paragraphs for s in p.sentences]
    headings = doc.headings

    # --- uniformity -----------------------------------------------------------
    counts = [len(p.sentences) for p in prose]
    if len(counts) >= 4:
        if len(set(counts)) == 1 and counts[0] >= 3:
            findings.append({"check": "paragraf_uzunlugu",
                             "text": f"{len(counts)} paragrafın tamamı {counts[0]} cümle: tek biçimli paragraf mimarisi."})
        elif len(counts) >= 5 and max(counts) - min(counts) <= 1 and statistics.pstdev(counts) < 0.5 and max(counts) >= 3:
            findings.append({"check": "paragraf_uzunlugu",
                             "text": f"Paragraf uzunlukları neredeyse eşit ({', '.join(map(str, counts))} cümle)."})

    closers = [p for p in prose if len(p.sentences) >= 2]
    if len(closers) >= 3:
        closing = [p for p in closers
                   if sentence_matches_any(p.sentences[-1], ("onem", "sonuc", "soyut_yuklem", "bos_ozne", "sarmalayici"))]
        if len(closing) / len(closers) >= 0.6:
            findings.append({"check": "onem_ile_kapanis",
                             "text": f"{len(closers)} paragrafın {len(closing)}'i önem, sonuç veya soyut yüklem cümlesiyle bitiyor."})

    openers = [p for p in prose if p.sentences]
    if len(openers) >= 3:
        opening = [p for p in openers if sentence_matches_any(p.sentences[0], ("bos_ozne", "klise_gecis", "giris"))]
        if len(opening) / len(openers) >= 0.5:
            findings.append({"check": "bos_ozne_ile_acilis",
                             "text": f"{len(openers)} paragrafın {len(opening)}'i boş özne, klişe geçiş veya kalıp girişle açılıyor."})

    if len(all_sentences) >= 4:
        maktadir = [s for s in all_sentences if MAKTADIR_RE.search(s.lowered)]
        if len(maktadir) / len(all_sentences) >= 0.5:
            findings.append({"check": "maktadir_zinciri",
                             "text": f"{len(all_sentences)} cümlenin {len(maktadir)}'i -maktadır/-mektedir ile bitiyor."})

    for paragraph in prose:
        lengths = [len(s.text.split()) for s in paragraph.sentences]
        if len(lengths) >= 8:
            diffs = [b - a for a, b in zip(lengths, lengths[1:]) if b != a]
            if len(diffs) >= 7:
                alternations = sum(1 for a, b in zip(diffs, diffs[1:]) if (a > 0) != (b > 0))
                if alternations / (len(diffs) - 1) >= 0.85:
                    findings.append({"check": "cumle_uzunlugu_nobetlesmesi",
                                     "text": f"Paragraf {paragraph.number}: cümle uzunlukları düzenli olarak kısa-uzun nöbetleşiyor."})

    for paragraph in prose:
        if len(paragraph.sentences) >= 3:
            starts = [s.lowered.split()[0] for s in paragraph.sentences if s.lowered.split()]
            for word in set(starts):
                if starts.count(word) >= 3 and len(word) > 1:
                    findings.append({"check": "ayni_cumle_baslangici",
                                     "text": f"Paragraf {paragraph.number}: {starts.count(word)} cümle \"{word}\" ile başlıyor."})

    significance = [s for s in all_sentences if sentence_matches_any(s, ("onem",))]
    if len(significance) >= 3:
        findings.append({"check": "islev_tekrari",
                         "text": f"Önem bildirme işlevi {len(significance)} cümlede tekrarlanıyor (sözcükler farklı olsa da işlev aynı)."})

    # --- fragmentation --------------------------------------------------------
    if len(headings) >= 3:
        ratio = len(prose) / len(headings)
        if ratio < 1.5:
            findings.append({"check": "baslik_yogunlugu",
                             "text": f"{len(headings)} başlık, {len(prose)} paragraf: başlık başına {ratio:.1f} paragraf. Başlıklar içerikten sık."})
        single = [h for h in headings if h.subtree <= 1]
        if len(single) >= 3 and len(single) / len(headings) >= 0.5:
            findings.append({"check": "tek_paragraf_bolum",
                             "text": f"{len(headings)} başlığın {len(single)}'i altında en fazla bir paragraf var: bölme testini uygula."})

    deep = [h for h in headings if h.level >= 4]
    if deep:
        findings.append({"check": "derin_baslik",
                         "text": f"{len(deep)} dördüncü veya daha derin düzey başlık: derinlik testini uygula."})
    level3 = [h for h in headings if h.level == 3]
    if len(level3) >= 3 and all(h.subtree <= 1 for h in level3):
        findings.append({"check": "derin_baslik",
                         "text": f"{len(level3)} üçüncü düzey başlığın hepsi tek paragraflık: hiyerarşi içeriği aşıyor."})

    if len(prose) >= 5:
        short = [p for p in prose if len(p.sentences) <= 2]
        if len(short) / len(prose) >= 0.6:
            findings.append({"check": "kisa_paragraf",
                             "text": f"{len(prose)} paragrafın {len(short)}'i en fazla iki cümle: paragraflar erken bölünmüş olabilir."})

    prose_sentences = sum(len(p.sentences) for p in prose)
    chained = [item for item in doc.list_item_texts if item.startswith(LIST_CHAIN_OPENERS)]
    if len(chained) >= 2:
        findings.append({"check": "liste_yogunlugu",
                         "text": f"{len(chained)} liste ögesi bağlaçla başlıyor (\"{chained[0][:40]}...\"): nedensel akıl yürütme listeye çevrilmiş olabilir."})
    elif doc.list_items >= 6 and doc.list_items >= prose_sentences:
        findings.append({"check": "liste_yogunlugu",
                         "text": f"{doc.list_items} liste ögesi, {prose_sentences} düzyazı cümlesi: metnin çoğu listeye çevrilmiş olabilir."})

    labelled = [item for item in doc.list_item_texts if LABELLED_ITEM_RE.match(item)]
    if len(labelled) >= 3 and len(labelled) == doc.list_items:
        findings.append({"check": "etiketli_liste",
                         "text": f"{len(labelled)} liste ögesinin hepsi \"**Etiket:** açıklama\" kalıbında: etiketler taramaya mı yarıyor, yoksa sunum şablonu mu?"})

    for heading in headings:
        if not heading.first_sentence or heading.level == 1:
            continue
        if lowered_matches_any(heading.first_sentence, ("duyuru", "sarmalayici")):
            findings.append({"check": "baslik_tekrari",
                             "text": f"\"{heading.text}\" başlığının ilk cümlesi duyuru veya sarmalayıcı: doğrudan içerikle başla."})
            continue
        stems = heading_stems(heading.text)
        shared = {s for s in stems if s in heading.first_sentence}
        first = heading.first_sentence
        # A first sentence that reuses the heading's words but delivers a number,
        # or is long enough to carry content, is using the concept, not restating it.
        restates = (
            stems and len(shared) >= 2 and not re.search(r"\d", first)
            and (len(first.split()) <= 8 or lowered_matches_any(first, ("onem", "savunma")))
        )
        if restates:
            findings.append({"check": "baslik_tekrari",
                             "text": f"\"{heading.text}\" başlığı ilk cümlede yalnızca yineleniyor olabilir ({', '.join(sorted(shared))}); cümle yeni bilgi taşıyor mu?"})

    if len(prose) >= 4:
        connector = [p for p in prose if any(p.sentences[0].lowered.startswith(c) for c in CONNECTOR_OPENERS)]
        if len(connector) / len(prose) >= 0.5:
            findings.append({"check": "baglac_ile_acilis",
                             "text": f"{len(prose)} paragrafın {len(connector)}'i bağlaçla açılıyor: zorlama geçiş olabilir."})

    cross = [h for h in hits if h["category"] == "capraz"]
    if len(cross) >= 3:
        findings.append({"check": "capraz_gonderme_sikligi",
                         "text": f"{len(cross)} çapraz gönderme: birleştirme veya yeniden sıralama göndermeleri gereksiz kılabilir."})

    restarts = [h for h in hits if h["category"] == "baglam_tekrari"]
    if len(restarts) >= 2:
        findings.append({"check": "baglam_tekrari",
                         "text": f"{len(restarts)} bağlam hatırlatması: aynı düzenek veya amaç yeniden tanıtılıyor."})

    return findings


# --- clarity spine (ASD-STE100 adaptation) ------------------------------------ #
# Thresholds come from STE's descriptive-writing limits (25 words per sentence,
# six sentences per paragraph). They mark sentences and paragraphs for review;
# a long sentence carrying one relation is fine. Restatement is detected by
# content-stem overlap: two sentences that share most of their content stems
# say the same thing twice unless the second gives it a new role.

STE_SENTENCE_WORDS = 25
STE_PARAGRAPH_SENTENCES = 6
RESTATEMENT_MIN_STEMS = 3
RESTATEMENT_MIN_SHARED = 3
RESTATEMENT_JACCARD = 0.5
STEM_LENGTH = 5
CLARITY_STOP = {
    "ancak", "ayrıca", "aynı", "bunun", "bunlar", "bunların", "böyle", "çünkü", "daha", "değil", "diğer",
    "durum", "durumu", "durumda", "fakat", "gibi", "göre", "hâle", "haline", "hale", "için", "ilgili", "kadar",
    "olarak", "olan", "olduğu", "olduğunu", "olması", "önce", "sonra", "sonuç", "sonucu", "şekilde",
    "tüm", "üzere", "veya", "yani", "yalnızca", "sadece", "zaman", "çok", "kısaca", "deyişle", "başka",
    "olmuştur", "olmaktadır", "gelmiştir", "göstermektedir", "ortaya", "koymaktadır", "açıkça",
    "önemli", "kritik", "açısından", "bakımından", "çalışmada", "çalışma", "bölümde",
}
CIRCULAR_DEFINITION_END_RE = re.compile(r"(?:d[ıiuü]r|t[ıiuü]r|demektir)[.!?]*$")
# "Kalibrasyon, ... kalibre edilmesidir." -- a term (one or two words) set off by
# a comma, then its own stem again inside a copular definition.
DEFINITION_HEAD_RE = re.compile(r"^\W*(\w+)(?:\s+\w+)?\s*,\s*(.+)$")


# Near repetition: the words *around* terms (connectives, generic verbs,
# evaluative adjectives) repeated inside one paragraph. Terms themselves are
# never counted -- "one term, one meaning" wants them repeated.
NEAR_REPEAT_CONNECTIVES = (
    ("ayrıca", r"(?<!\w)ayrıca(?!\w)"),
    ("ancak", r"(?<!\w)ancak(?!\w)"),
    ("bununla birlikte", r"(?<!\w)bununla birlikte(?!\w)"),
    ("bu nedenle", r"(?<!\w)bu nedenle(?!\w)"),
    ("dolayısıyla", r"(?<!\w)dolayısıyla(?!\w)"),
    ("buna ek olarak", r"(?<!\w)buna ek olarak(?!\w)"),
    ("öte yandan", r"(?<!\w)öte yandan(?!\w)"),
    ("bu bağlamda", r"(?<!\w)bu bağlamda(?!\w)"),
    ("bu doğrultuda", r"(?<!\w)bu doğrultuda(?!\w)"),
    ("sonuç olarak", r"(?<!\w)sonuç olarak(?!\w)"),
)
NEAR_REPEAT_WORDS = (
    ("göstermek", r"(?<!\w)göster(?!ge)\w*"),
    ("sağlamak", r"(?<!\w)sağla(?!m)\w*"),
    ("ortaya koymak", r"(?<!\w)ortaya koy\w*"),
    ("gerçekleştirmek", r"(?<!\w)gerçekleştir\w*"),
    ("katkı", r"(?<!\w)katkı\w*"),
    ("rol oynamak", r"(?<!\w)rol oyna\w*"),
    ("olanak", r"(?<!\w)olana(?:k|ğ)\w*"),
    ("önemli", r"(?<!\w)önemli\w*"),
    ("etkili", r"(?<!\w)etkili\w*"),
    ("kritik", r"(?<!\w)kritik(?!\w)"),
    ("oldukça", r"(?<!\w)oldukça(?!\w)"),
    ("büyük ölçüde", r"(?<!\w)büyük ölçüde(?!\w)"),
)
NEAR_REPEAT_COMPILED = tuple((label, re.compile(p), True) for label, p in NEAR_REPEAT_CONNECTIVES) + \
    tuple((label, re.compile(p), False) for label, p in NEAR_REPEAT_WORDS)


NEAR_REPEAT_CONNECTIVE_LABELS = {label for label, _ in NEAR_REPEAT_CONNECTIVES}


def near_repetitions(doc: Document) -> list[tuple[Paragraph, str, list[int]]]:
    found: list[tuple[Paragraph, str, list[int]]] = []
    for paragraph in (p for p in doc.paragraphs if p.prose):
        for label, pattern, connective in NEAR_REPEAT_COMPILED:
            hits = [s.index for s in paragraph.sentences if pattern.search(s.lowered)]
            if connective:
                repeated = len(hits) >= 2
            else:
                repeated = len(hits) >= 3 or any(b - a == 1 for a, b in zip(hits, hits[1:]))
            if repeated:
                found.append((paragraph, label, hits))
    return found


def content_stems(sentence: Sentence) -> set[str]:
    stems: set[str] = set()
    for word in WORD_RE.findall(sentence.lowered):
        if word.isdigit():
            stems.add(word)
        elif len(word) >= 4 and word not in CLARITY_STOP:
            stems.add(word[:STEM_LENGTH])
    return stems


def restatement_pairs(doc: Document) -> list[tuple[Sentence, Sentence, float]]:
    sentences = [s for p in doc.paragraphs if p.prose for s in p.sentences]
    stems = [content_stems(s) for s in sentences]
    pairs: list[tuple[Sentence, Sentence, float]] = []
    for i, first in enumerate(sentences):
        if len(stems[i]) < RESTATEMENT_MIN_STEMS:
            continue
        for j in range(i + 1, len(sentences)):
            if len(stems[j]) < RESTATEMENT_MIN_STEMS:
                continue
            shared = stems[i] & stems[j]
            if len(shared) < RESTATEMENT_MIN_SHARED:
                continue
            score = len(shared) / len(stems[i] | stems[j])
            if score >= RESTATEMENT_JACCARD:
                pairs.append((first, sentences[j], round(score, 2)))
    return pairs


def circular_definition(sentence: Sentence) -> bool:
    match = DEFINITION_HEAD_RE.match(sentence.lowered)
    if match is None or CIRCULAR_DEFINITION_END_RE.search(sentence.lowered) is None:
        return False
    term = match.group(1)
    if len(term) < STEM_LENGTH or term.isdigit():
        return False
    return any(w.startswith(term[:STEM_LENGTH]) for w in WORD_RE.findall(match.group(2)))


def clarity_summary(doc: Document) -> dict[str, object]:
    prose = [p for p in doc.paragraphs if p.prose]
    return {
        "uzun_cumle": sum(1 for p in prose for s in p.sentences if len(sentence_words(s)) > STE_SENTENCE_WORDS),
        "kalabalik_paragraf": sum(1 for p in prose if len(p.sentences) > STE_PARAGRAPH_SENTENCES),
        "dongusel_tekrar": len(restatement_pairs(doc)),
        "dongusel_tanim": sum(1 for p in prose for s in p.sentences if circular_definition(s)),
        "yakin_tekrar": len(near_repetitions(doc)),
    }


def clarity_checks(doc: Document) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    prose = [p for p in doc.paragraphs if p.prose]
    for paragraph in prose:
        for sentence in paragraph.sentences:
            count = len(sentence_words(sentence))
            if count > STE_SENTENCE_WORDS:
                findings.append({"check": "uzun_cumle",
                                 "text": f"P{sentence.paragraph}C{sentence.index}: {count} sözcük (STE betimleme eşiği {STE_SENTENCE_WORDS}); tek ilişki mi taşıyor, yoksa ilgisiz önermeler mi yığılmış?"})
            if circular_definition(sentence):
                findings.append({"check": "dongusel_tanim",
                                 "text": f"P{sentence.paragraph}C{sentence.index}: terim kendi kökeniyle tanımlanıyor olabilir: «{sentence.text[:80]}»"})
        if len(paragraph.sentences) > STE_PARAGRAPH_SENTENCES:
            findings.append({"check": "kalabalik_paragraf",
                             "text": f"P{paragraph.number}: {len(paragraph.sentences)} cümle (STE eşiği {STE_PARAGRAPH_SENTENCES}); paragraf tek konu mu taşıyor?"})
    for paragraph, label, hits in near_repetitions(doc):
        where = ", ".join(f"C{i}" for i in hits)
        advice = ("ilişkiyi eke, ilgece ya da bağlaçsız yapıya taşı" if label in NEAR_REPEAT_CONNECTIVE_LABELS
                  else "yapıyı değiştir ya da ilişkinin gerektirdiği kesin sözcüğü seç; terimse dokunma")
        findings.append({"check": "yakin_tekrar",
                         "text": f"P{paragraph.number}: «{label}» aynı paragrafta {len(hits)} kez ({where}); {advice}."})
    for first, second, score in restatement_pairs(doc):
        findings.append({"check": "dongusel_tekrar",
                         "text": f"P{first.paragraph}C{first.index} ile P{second.paragraph}C{second.index} içerik köklerinin %{round(score * 100)}'ini paylaşıyor: aynı önerme yeni rol kazanmadan yineleniyor mu?"})
    return findings


# Bağlamdan bağımsız yasaklar. Sızıntı adayı bağlama bağlıdır (okurun tarafı olduğu yazışma, sürüm notu);
# onu `--son-okur` ayrıca karar verir.
TESLIM_FAMILIES = ("etiket", "anons")
# Yol haritası uzun belgede bir kez meşrudur (SKILL.md › Okur yönlendirmesi ve sarmalayıcı): tek duyuru uyarıdır, ikincisi kapıyı kapatır.
YOL_HARITASI_SINIRI = 1
BELGE_DUYURUSU_RE = tuple(re.compile(pattern) for pattern in BELGE_DUYURUSU)


# Listede olmayan etiket biçimi için yapısal aday: cümle başında 1-3 sözcük ve iki nokta. Sözlük maddesi
# (`Gecikme: ...`) aynı biçimde olduğu için engel değil uyarıdır; belgenin bilinen alanları hiç listelenmez.
# `[^1]:` dipnot tanımı Markdown yapısıdır, etiket değildir.
ETIKET_ADAY_RE = re.compile(r"^(?:\*\*|__)?\s*([^\s:*_`\[][^:\n*_`]{0,40}?)\s*(?:\*\*|__)?\s*:(?:\s|$)")
ALAN_ETIKETLERI = frozenset((
    "girdi", "çıktı", "uyarı", "dikkat", "not", "konu", "tarih", "yer", "saat", "kayıt", "karar", "gerekçe",
    "bağlam", "sonuçlar", "örnek", "kaynak", "adres", "telefon", "e-posta", "kimden", "kime", "özellikler",
    "uç nokta", "yöntem", "sayfa boyutu", "komut", "gereksinimler", "kurulum", "lisans", "sürüm",
))


def etiket_adaylari(text: str) -> list[str]:
    """Sentence-initial `X:` lead-ins of one to three words that neither the etiket family nor the
    list of document fields covers. Review items for unlisted phrasings; they do not block delivery."""
    body = re.split(r"(?m)^---\s*$", text.lstrip("\ufeff"))[0]
    found = []
    for paragraph in parse(body).paragraphs:
        if paragraph.quote:
            continue
        for sentence in paragraph.sentences:
            match = ETIKET_ADAY_RE.match(sentence.text.strip())
            if not match:
                continue
            label = tr_lower(match.group(1).strip())
            if len(label.split()) > 3 or label in ALAN_ETIKETLERI or re.match(r"(?:tablo|şekil|adım|ek)\s*\d", label):
                continue
            if any(p.search(sentence.lowered) for p in COMPILED["etiket"]):
                continue
            found.append(sentence.text.strip()[:100])
    return found


def belge_duyurulari(text: str) -> list[dict[str, object]]:
    """Belgenin kendi bölümünü anlattığı cümleler (`Bu bölüm önce … özetliyor`); alıntı ve metin dışı not sayılmaz."""
    doc = parse(re.split(r"(?m)^---\s*$", text.lstrip("\ufeff"))[0])
    found: list[dict[str, object]] = []
    for paragraph in doc.paragraphs:
        for sentence in () if paragraph.quote else paragraph.sentences:
            match = next((m for m in (pat.search(sentence.lowered) for pat in BELGE_DUYURUSU_RE) if m), None)
            if match:
                found.append({"category": "belge_duyurusu", "label": LABELS["belge_duyurusu"], "level": LEVELS["belge_duyurusu"],
                              "pattern": match.re.pattern, "paragraph": paragraph.number,
                              "sentence": sentence.index, "text": sentence.text, "match": match.group(0)})
    return found


def teslim_gate(text: str) -> list[dict[str, object]]:
    """Hits that block delivery: label lead-ins, reader-addressed announcement or
    marketing, and a second sentence that announces the document itself. A note after a `---` line is outside the text and is not checked; nor is a
    `>` quotation, which the skill keeps as it is."""
    body = re.split(r"(?m)^---\s*$", text.lstrip("\ufeff"))[0]
    doc = parse(body)
    # Yalnız iki aile ve başlık denetimi: tam analyse() yapı, çeviri ve netlik ölçülerini de hesaplar.
    hits: list[dict[str, object]] = []
    for heading in doc.headings:
        heading_text = tr_lower(heading.text.strip().strip("*_ "))
        if ETIKET_HEADING_RE.match(heading_text):
            hits.append({"category": "etiket", "label": LABELS["etiket"], "level": LEVELS["etiket"],
                         "pattern": ETIKET_HEADING_RE.pattern, "paragraph": 0, "sentence": 0,
                         "text": heading.text, "match": heading_text})
    for paragraph in doc.paragraphs:
        if paragraph.quote:
            continue  # alıntı korunur (SKILL.md › Görevin sınırı); kapı yazarın kendi cümlelerine bakar
        for sentence in paragraph.sentences:
            for key in TESLIM_FAMILIES:
                match = next((m for m in (pat.search(sentence.lowered) for pat in COMPILED[key]) if m), None)
                if match:
                    hits.append({"category": key, "label": LABELS[key], "level": LEVELS[key],
                                 "pattern": match.re.pattern, "paragraph": paragraph.number,
                                 "sentence": sentence.index, "text": sentence.text, "match": match.group(0)})
    duyuru = belge_duyurulari(text)
    return hits + (duyuru if len(duyuru) > YOL_HARITASI_SINIRI else [])


def analyse(text: str, son_okur: bool = False) -> dict[str, object]:
    doc = parse(text)
    hits = find_hits(doc.paragraphs)
    for heading in doc.headings:
        heading_text = tr_lower(heading.text.strip().strip("*_ "))
        if ETIKET_HEADING_RE.match(heading_text):
            hits.append({"category": "etiket", "label": LABELS["etiket"], "level": LEVELS["etiket"],
                         "pattern": ETIKET_HEADING_RE.pattern, "paragraph": 0, "sentence": 0,
                         "text": heading.text, "match": heading_text})
    for hit in hits:
        hit["level"] = level_of(str(hit["category"]), son_okur)
    sentences = sum(len(p.sentences) for p in doc.paragraphs)
    per_category: dict[str, int] = {}
    for hit in hits:
        per_category[str(hit["category"])] = per_category.get(str(hit["category"]), 0) + 1
    density = round(100 * len(hits) / sentences, 1) if sentences else 0.0
    return {
        "sentences": sentences,
        "paragraphs": len(doc.paragraphs),
        "hits": hits,
        "per_category": per_category,
        "hard_hits": sum(1 for h in hits if h["level"] == "sert"),
        "sizinti": per_category.get("sizinti", 0),
        "kuyruk": per_category.get("kuyruk", 0),
        "etiket": per_category.get("etiket", 0),
        "anons": per_category.get("anons", 0),
        "yazim": per_category.get("yazim", 0),
        "sayi_uyumu": per_category.get("sayi_uyumu", 0),
        "son_okur": son_okur,
        "density_per_100": density,
        "structure_summary": structure_summary(doc, hits),
        "structure": structural_checks(doc, hits),
        "ceviri_kokusu": translationese_summary(doc, hits),
        "ceviri": translationese_checks(doc, hits),
        "soylem_olculeri": discourse_summary(doc, hits),
        "soylem": discourse_checks(doc, hits),
        "netlik_olculeri": clarity_summary(doc),
        "netlik": clarity_checks(doc),
    }


def pattern_counts(report: dict[str, object]) -> dict[tuple[str, str], int]:
    counts: dict[tuple[str, str], int] = {}
    for hit in report["hits"]:  # type: ignore[union-attr]
        key = (str(hit["category"]), str(hit["pattern"]))
        counts[key] = counts.get(key, 0) + 1
    return counts


def compare(source_report: dict[str, object], output_report: dict[str, object]) -> dict[str, object]:
    """Compare at pattern level so a filler phrase swapped for a sibling phrase
    in the same family still counts as newly introduced."""
    src = pattern_counts(source_report)
    out = pattern_counts(output_report)
    examples: dict[tuple[str, str], str] = {}
    for hit in output_report["hits"]:  # type: ignore[union-attr]
        examples.setdefault((str(hit["category"]), str(hit["pattern"])), str(hit["match"]))

    introduced: list[dict[str, object]] = []
    for key, count in out.items():
        extra = count - src.get(key, 0)
        if extra > 0:
            introduced.append({"category": key[0], "label": LABELS[key[0]],
                               "level": level_of(key[0], bool(output_report.get("son_okur"))),
                               "count": extra, "example": examples[key]})
    introduced_hard = [item for item in introduced if item["level"] == "sert"]
    introduced_context = [item for item in introduced if item["level"] != "sert"]

    src_cat = source_report["per_category"]
    out_cat = output_report["per_category"]
    remaining = {k: min(out_cat[k], src_cat[k]) for k in out_cat if k in src_cat}  # type: ignore[index]
    removed = {k: src_cat[k] - out_cat.get(k, 0) for k in src_cat if src_cat[k] > out_cat.get(k, 0)}  # type: ignore[index]

    src_struct = source_report["structure_summary"]
    out_struct = output_report["structure_summary"]
    structure_delta = {
        key: {"kaynak": src_struct[key], "çıktı": out_struct[key]}  # type: ignore[index]
        for key in ("headings", "max_depth", "one_paragraph_sections", "short_paragraphs",
                    "prose_paragraphs", "list_items", "cross_references", "announcements")
        if src_struct[key] != out_struct[key]  # type: ignore[index]
    }
    source_checks = {s["check"] for s in source_report["structure"]}  # type: ignore[union-attr]
    new_structure = [f["text"] for f in output_report["structure"]  # type: ignore[union-attr]
                     if f["check"] not in source_checks]
    src_tr = source_report["ceviri_kokusu"]
    out_tr = output_report["ceviri_kokusu"]
    translationese_delta = {
        key: {"kaynak": src_tr[key], "çıktı": out_tr[key]}  # type: ignore[index]
        for key in TRANSLATIONESE_LABELS
        if src_tr[key] != out_tr[key]  # type: ignore[index]
    }
    source_tr_checks = {s["check"] for s in source_report["ceviri"]}  # type: ignore[union-attr]
    new_translationese = [f["text"] for f in output_report["ceviri"]  # type: ignore[union-attr]
                          if f["check"] not in source_tr_checks]
    source_ds_checks = {s["check"] for s in source_report["soylem"]}  # type: ignore[union-attr]
    new_discourse = [f["text"] for f in output_report["soylem"]  # type: ignore[union-attr]
                     if f["check"] not in source_ds_checks]
    src_ds = source_report["soylem_olculeri"]
    out_ds = output_report["soylem_olculeri"]
    discourse_delta = {
        key: {"kaynak": src_ds[key], "çıktı": out_ds[key]}  # type: ignore[index]
        for key in DISCOURSE_LABELS
        if src_ds[key] != out_ds[key]  # type: ignore[index]
    }
    source_cl_checks = {s["check"] for s in source_report["netlik"]}  # type: ignore[union-attr]
    new_clarity = [f["text"] for f in output_report["netlik"]  # type: ignore[union-attr]
                   if f["check"] not in source_cl_checks]
    src_cl = source_report["netlik_olculeri"]
    out_cl = output_report["netlik_olculeri"]
    clarity_delta = {
        key: {"kaynak": src_cl[key], "çıktı": out_cl[key]}  # type: ignore[index]
        for key in CLARITY_LABELS
        if src_cl[key] != out_cl[key]  # type: ignore[index]
    }
    return {"introduced": introduced, "introduced_hard": introduced_hard,
            "introduced_context": introduced_context, "remaining": remaining, "removed": removed,
            "structure_delta": structure_delta, "introduced_structure": new_structure,
            "translationese_delta": translationese_delta, "introduced_translationese": new_translationese,
            "discourse_delta": discourse_delta, "introduced_discourse": new_discourse,
            "clarity_delta": clarity_delta, "introduced_clarity": new_clarity}


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #

SUMMARY_LABELS = {
    "headings": "başlık", "max_depth": "en derin düzey", "paragraphs_per_heading": "paragraf/başlık",
    "one_paragraph_sections": "tek paragraflık bölüm", "short_paragraphs": "≤2 cümlelik paragraf",
    "prose_paragraphs": "düzyazı paragrafı", "list_items": "liste ögesi",
    "cross_references": "çapraz gönderme", "announcements": "duyuru/sarmalayıcı",
    "mini_conclusions": "önem/sonuç cümlesi",
}
CLARITY_PRINT_LIMIT = 7  # restatement pairs grow with the square of the sentence count
CLARITY_LABELS = {
    "uzun_cumle": "uzun cümle", "kalabalik_paragraf": "kalabalık paragraf",
    "dongusel_tekrar": "döngüsel tekrar", "dongusel_tanim": "döngüsel tanım",
    "yakin_tekrar": "yakın tekrar",
}
TRANSLATIONESE_LABELS = {
    "sahip_olmak": "sahip olmak", "varlik_kalibi": "varlık kalıbı", "cerceve_yigini": "çerçeve yığını",
    "olan_zinciri": "olan zinciri", "tekrarlanan_cumle_baslangici": "tekrarlanan cümle başlangıcı", "ve_zinciri": "ve zinciri",
    "fiilimsi_yigini": "fiilimsi yığını", "iyelik_zinciri": "iyelik zinciri",
    "baglac_baslangici": "bağlaçla başlayan cümle", "bir_per_100": "bir / 100 sözcük",
}
DISCOURSE_LABELS = {
    "kiplik": "çekince işareti", "pekistirici": "pekiştirici", "hafif_fiil": "hafif fiil",
    "kiplik_yigini": "kiplik yığını", "pekistirici_catismasi": "pekiştirici çatışması",
    "kip_nobetlesmesi": "kip nöbetleşmesi", "edilgen_adlastirma": "edilgen adlaştırma",
    "aktarim_sonrasi_sonuc": "aktarım sonrası sonuç", "ilgec_yogunlugu": "ilgeç yoğunluğu",
    "esanlam_kaymasi": "eş anlamlı kayması", "konu_sifirlama": "konu sıfırlama",
    "parantez_yuku": "parantez yükü", "kayit_kaymasi": "kayıt kayması",
    "zamansal_surtunme": "zamansal sürtünme", "genis_zaman_doygunlugu": "geniş zaman doygunluğu",
    "genis_zaman_katiligi": "geniş zaman katılığı", "sozcuksel_kalki": "sözcüksel kalkı",
    "noktali_virgul": "noktalı virgül",
}


def print_report(path: str, report: dict[str, object], comparison: dict[str, object] | None,
                 source_path: str | None) -> None:
    print(f"Stil denetimi: {path}")
    print(f"Cümle: {report['sentences']} | Paragraf: {report['paragraphs']} | "
          f"İşaret: {len(report['hits'])} ({report['density_per_100']} / 100 cümle) | "
          f"Sert bastırma ailesi: {report['hard_hits']}")
    summary: dict[str, object] = report["structure_summary"]  # type: ignore[assignment]
    print("Parçalanma yoğunluğu: " + " | ".join(
        f"{SUMMARY_LABELS[k]}: {v}" for k, v in summary.items() if v is not None))

    hits: list[dict[str, object]] = report["hits"]  # type: ignore[assignment]
    by_category: dict[str, list[dict[str, object]]] = {}
    for hit in hits:
        by_category.setdefault(str(hit["category"]), []).append(hit)
    for key, items in sorted(by_category.items(), key=lambda kv: (kv[1][0]["level"] != "sert", kv[0])):
        print(f"\n[{LABELS[key]} · {items[0]['level']}] {len(items)} işaret")
        for hit in items:
            text = str(hit["text"])
            excerpt = text if len(text) <= 140 else text[:137] + "..."
            print(f"  - P{hit['paragraph']}C{hit['sentence']} «{hit['match']}»: {excerpt}")

    structure: list[dict[str, object]] = report["structure"]  # type: ignore[assignment]
    if structure:
        print("\n[Yapı]")
        for finding in structure:
            print(f"  - {finding['text']}")

    clarity: dict[str, object] = report["netlik_olculeri"]  # type: ignore[assignment]
    print("\nNetlik ölçüleri (STE100 uyarlaması): " + " | ".join(
        f"{CLARITY_LABELS[k]}: {v}" for k, v in clarity.items()))
    netlik: list[dict[str, object]] = report["netlik"]  # type: ignore[assignment]
    if netlik:
        print("[Netlik · inceleme]")
        for finding in netlik[:CLARITY_PRINT_LIMIT]:
            print(f"  - {finding['text']}")
        if len(netlik) > CLARITY_PRINT_LIMIT:
            print(f"  … ve {len(netlik) - CLARITY_PRINT_LIMIT} bulgu daha (tamamı için --json)")

    translationese: dict[str, object] = report["ceviri_kokusu"]  # type: ignore[assignment]
    print("\nÇeviri kokusu ölçüleri: " + " | ".join(
        f"{TRANSLATIONESE_LABELS[k]}: {v}" for k, v in translationese.items()))
    ceviri: list[dict[str, object]] = report["ceviri"]  # type: ignore[assignment]
    if ceviri:
        print("[Çeviri kokusu · inceleme]")
        for finding in ceviri:
            print(f"  - {finding['text']}")

    discourse: dict[str, object] = report["soylem_olculeri"]  # type: ignore[assignment]
    print("\nSöylem ölçüleri (kanıt, sözcük uyumu, tutarlılık): " + " | ".join(
        f"{DISCOURSE_LABELS[k]}: {v}" for k, v in discourse.items() if v))
    soylem: list[dict[str, object]] = report["soylem"]  # type: ignore[assignment]
    if soylem:
        print("[Söylem · inceleme]")
        for finding in soylem:
            print(f"  - {finding['text']}")

    if comparison is not None:
        print(f"\nKaynakla karşılaştırma ({source_path}):")
        introduced = comparison["introduced"]
        remaining = comparison["remaining"]
        removed = comparison["removed"]
        if comparison["introduced_hard"]:
            print("  Kaynakta olmayıp çıktıda beliren SERT kalıplar (deterministik hata adayı; dolgu başka dolguya çevrilmiş olabilir):")
            for item in comparison["introduced_hard"]:  # type: ignore[union-attr]
                print(f"    - {item['label']}: +{item['count']} «{item['example']}»")
        if comparison["introduced_context"]:
            print("  Kaynakta olmayıp çıktıda beliren bağlamsal kalıplar (uyarı; işlevini incele):")
            for item in comparison["introduced_context"]:  # type: ignore[union-attr]
                print(f"    - {item['label']}: +{item['count']} «{item['example']}»")
        if not introduced:
            print("  Çıktı kaynakta bulunmayan bir kalıp eklememiş.")
        if comparison["introduced_structure"]:
            print("  Kaynakta olmayıp çıktıda beliren yapı bulguları:")
            for text in comparison["introduced_structure"]:  # type: ignore[union-attr]
                print(f"    - {text}")
        if comparison["structure_delta"]:
            print("  Yapı ölçülerindeki değişim:")
            for key, pair in comparison["structure_delta"].items():  # type: ignore[union-attr]
                print(f"    - {SUMMARY_LABELS[key]}: {pair['kaynak']} → {pair['çıktı']}")
        if comparison["introduced_clarity"]:
            print("  Kaynakta olmayıp çıktıda beliren netlik bulguları (uyarı; yeni tekrar ya da yığılmış cümle olabilir):")
            for text in comparison["introduced_clarity"]:  # type: ignore[union-attr]
                print(f"    - {text}")
        if comparison["clarity_delta"]:
            print("  Netlik ölçülerindeki değişim:")
            for key, pair in comparison["clarity_delta"].items():  # type: ignore[union-attr]
                print(f"    - {CLARITY_LABELS[key]}: {pair['kaynak']} → {pair['çıktı']}")
        if comparison["introduced_translationese"]:
            print("  Kaynakta olmayıp çıktıda beliren çeviri kokusu bulguları (uyarı; aşırı düzeltme veya yeni kalkı olabilir):")
            for text in comparison["introduced_translationese"]:  # type: ignore[union-attr]
                print(f"    - {text}")
        if comparison["translationese_delta"]:
            print("  Çeviri kokusu ölçülerindeki değişim:")
            for key, pair in comparison["translationese_delta"].items():  # type: ignore[union-attr]
                print(f"    - {TRANSLATIONESE_LABELS[key]}: {pair['kaynak']} → {pair['çıktı']}")
        if comparison["introduced_discourse"]:
            print("  Kaynakta olmayıp çıktıda beliren söylem bulguları (uyarı; kanıt düzeyi, sözcük uyumu veya tutarlılık değişmiş olabilir):")
            for text in comparison["introduced_discourse"]:  # type: ignore[union-attr]
                print(f"    - {text}")
        if comparison["discourse_delta"]:
            print("  Söylem ölçülerindeki değişim:")
            for key, pair in comparison["discourse_delta"].items():  # type: ignore[union-attr]
                print(f"    - {DISCOURSE_LABELS[key]}: {pair['kaynak']} → {pair['çıktı']}")
        if remaining:
            print("  Kaynakta olup çıktıda kalan aileler (işlevini incele; sert aileler için silme testini uygula):")
            for key, count in remaining.items():  # type: ignore[union-attr]
                print(f"    - {LABELS[key]} · {LEVELS[key]}: {count}")
        if removed:
            print("  Kaynakta olup çıktıda azalan:")
            for key, count in removed.items():  # type: ignore[union-attr]
                print(f"    - {LABELS[key]}: -{count}")

    print("\nNot: İşaretler inceleme içindir; tek bir işaret metni yapay yapmaz. "
          "Sert bastırma ailesindeki cümleler için \"bunu silersem hangi bilgi kaybolur?\", "
          "yapı bulguları için \"bu sınır kavramsal mı?\", "
          "netlik bulguları için \"bu cümle tek ilişki mi taşıyor, bu önerme yeni rol kazanmadan mı yineleniyor?\", çeviri kokusu bulguları için "
          "\"bu yapı Türkçede bağımsız olarak doğal mı, yoksa gizli İngilizce cümle mi dayatıyor?\", "
          "söylem bulguları için \"kim biliyor, nasıl biliyor, ne kadar kesin; sözcükler doğal mı birleşiyor; "
          "cümle öncekinden mi büyüyor?\" sorusunu sor.")
    if report["son_okur"]:
        if report["sizinti"]:
            print(f"\nSon okur denetimi: {report['sizinti']} konuşma sızıntısı adayı; metin bu hâliyle okura gitmez. "
                  "Sonraki adım: her adayı references/okura-dogrudan-metin.md ile çöz (bilgiyi kurtar, ambalajı at).")
        else:
            print("\nSon okur denetimi: konuşma sızıntısı adayı yok.")


# --------------------------------------------------------------------------- #
# Self-test
# --------------------------------------------------------------------------- #

SYNTHETIC_AI_TEXT = """Günümüzde teknolojinin hızla gelişmesiyle birlikte veri analizi her zamankinden daha önemli hale gelmiştir. Kurumlar giderek artan veri hacmiyle karşı karşıya kalmaktadır. Bu durum, analiz yöntemlerinin gözden geçirilmesini kritik bir konu haline getirmektedir.

Bu bölümde yöntemin temel bileşenleri ele alınacaktır. Model 120. derecede en düşük hatayı vermektedir. Başka bir ifadeyle bu derece diğer seçeneklerden daha başarılı olmaktadır. Bu sonuç, derece seçiminin kritik önemini açıkça ortaya koymaktadır.

Bu tercih tesadüfi değildir. Şunu vurgulamak gerekir ki bu seçim bilinçli bir seçimdir. Bu durum bir eksiklik olarak görülmemelidir. Bu yaklaşım, sürecin daha iyi anlaşılmasını sağlamaktadır.

Bir yandan hata azalmakta, öte yandan hesaplama süresi artmaktadır. Her ne kadar sonuçlar olumlu olsa da temkinli olmakta fayda bulunmaktadır. Bu bulgu, yöntemin sağlamlığı açısından önemli çıkarımlar sunmaktadır. Bu da yöntemin önemini bir kez daha ortaya koymaktadır.

Sonuç olarak elde edilen bulgular yöntemin etkinliğini açıkça göstermektedir. Tüm bu bulgular birlikte ele alındığında yöntemin literatürdeki önemli bir boşluğu doldurduğu görülmektedir. Gelecekte yapılacak çalışmalar bu yaklaşımı daha da geliştirebilir. Umarım bu açıklama faydalı olmuştur.
"""

FRAGMENTED_TEXT = """## 3. Yöntem

### 3.1 Veri

#### 3.1.1 Kaynak

Bu bölümde veri kaynağı ele alınmaktadır. Analizde 2024 yılına ait 1.200 kayıt kullanılmıştır.

#### 3.1.2 Eksik değerler

Yukarıda belirtilen kayıtların %12'si eksik değer içermektedir.

### 3.2 Gruplar

Önceki bölümde açıklanan kayıtlar üç gruba ayrılmıştır. Bu ayrımın nedenine ileride tekrar dönülecektir.

### 3.3 Gerekçe

İlk bakışta bu ayrım keyfî görünmektedir. Ancak hikâye burada bitmez. Bu bağlamda, söz konusu grupların değerlendirilmesi gereken hususlardan biri hizmet düzeyi sınıflarıdır.

### 3.4 Sonuç

Bu değerlendirmeler grup ayrımının kritik rolünü göstermektedir. Asıl cevap ise bir sonraki bölümde ortaya çıkmaktadır.

Gruplar şu nedenlerle seçilmiştir:

- Hizmet sınıflarıyla örtüşmektedir.
- Bu nedenle karşılaştırma kolaylaşmaktadır.
- Sonuç olarak gruplar korunmuştur.
- Dolayısıyla analiz bu gruplarla yapılmıştır.
"""

CLEAN_TEXT = """Deney grubunda ortalama tepki süresi 310 milisaniye, kontrol grubunda 342 milisaniyeydi. Hata sayısı iki grupta da ortalama 1,2 olarak ölçüldü.

Ölçümler 24 katılımcıyla tek oturumda yapıldı; ikinci oturum planlanmadı.

Ekip, tepki süresi farkının kaynağını belirlemek için göz izleme verisini ayrıca inceleyecek. Bu inceleme için henüz tarih verilmedi.
"""

WELL_STRUCTURED_TEXT = """## Sorun

Ödeme servisi 3 Eylül'de 14.10 ile 14.35 arasında istek zaman aşımı verdi. Etkilenen istek sayısı 2.140'tı; bunların 310'u müşteri tarafından yeniden denendi ve başarılı oldu. Kesinti, veritabanı bağlantı havuzunun 50 bağlantı sınırına ulaşmasıyla başladı.

Havuz doluyken yeni istekler 30 saniye bekleyip zaman aşımına düştü. Aynı dakikalarda rapor işi uzun süreli bağlantılar açıyordu; bu işin havuzu doldurup doldurmadığı henüz doğrulanmadı.

## Yapılan işlem

Havuz sınırı 14.35'te 120'ye çıkarıldı ve zaman aşımları bu değişiklikten sonra durdu. Ekip, rapor işini ayrı bir havuza taşımayı önerdi; karar perşembe toplantısında verilecek. Değişiklik geri alınırsa aynı kesintinin yinelenmesi bekleniyor.

Bu arada havuz doluluğu dakikada bir izleniyor ve %80'i aştığında ekibe uyarı gidiyor. Uyarı eşiği geçici olarak düşük tutuldu; kalıcı değer toplantıda belirlenecek.
"""

NESTED_TEXT = """## Yöntem

### Veri

Analizde 2024 yılına ait 1.200 kayıt kullanılmıştır. Kayıtların %12'si eksik değer içermektedir ve bunlar komşu ölçümlerin ortalamasıyla doldurulmuştur. Ön denemelerde bu yöntem medyanla doldurmaya göre doğrulama hatasını %2 azaltmıştır.

Doldurma yalnızca 10 dakikadan kısa boşluklara uygulanmıştır; daha uzun boşluklu kayıtlar çıkarılmıştır. Çıkarılan kayıtların dağılımı Ek A'da verilmiştir.

### Gruplar

Kayıtlar teslim süresine göre üç gruba ayrılmıştır: 2 günden kısa, 2 ile 5 gün arası ve 5 günden uzun teslimatlar. Gruplar şirketin hizmet düzeyi sınıflarıyla örtüştüğü için seçilmiştir. Eşikler analiz boyunca sabit tutulmuştur. Eşik değişikliğinin sonuçlara etkisi ayrıca sınanmamıştır.

Grup büyüklükleri sırasıyla 410, 520 ve 270 kayıttır. En küçük grup bile ayrı raporlama için yeterli sayılmıştır. Gruplar arasında kayıt geçişi yoktur.

### Doğrulama sonuçları

Doğrulama sonuçlarında ortalama hata %3'tür. En yüksek hata 5 günden uzun teslimat grubunda görülmüştür; bu grupta hata %5'e çıkmaktadır. Diğer iki grupta hata %3'ün altında kalmıştır.

Hata dağılımı üç grupta da tek tepeli olduğundan medyan ve ortalama birbirine yakındır. Aykırı değer temizliği yapılmamıştır.
"""

TRANSLATED_TEXT = """Bu, bir sensörden gelen bir veri akışını bir filtreden geçiren bir yöntemdir. Bu yöntem yüksek bir hesaplama maliyetine sahiptir. Bu yöntem üç katmana sahip olan bir model kullanmaktadır. Bu yöntem ayrıca bir hata günlüğüne sahiptir. Tabloda üç farklı hata türü bulunmaktadır.

Bu bağlamda, performans açısından, yöntem kapsamında değerlendirilmesi gereken temel husus bellek kullanımı noktasında ortaya çıkan artıştır. Yüksek doğruluğa sahip olan ve düşük gecikmeye sahip olan filtre, gerçek zamanlı sistemler için uygun olan bir seçenektir. Yöntemin performansının değerlendirilmesinin yapılmasının gerekliliği ortaya çıkmaktadır.

Sensör veriyi okur ve veriyi filtreler ve filtrelenmiş veriyi denetleyiciye gönderir ve denetleyici komut üretir. Ekip veriyi toplayıp temizleyip ölçekleyip bölüp modeli eğitip doğrulayıp raporlamıştır. Bununla birlikte, hata birikmektedir. Buna ek olarak, süre artmaktadır. Bu nedenle, düzeltme gerekmektedir. Bu yöntem, bir temel olarak hizmet etmektedir.
"""

NATIVE_TEXT = """Yöntem maliyet açısından ucuz, süre açısından pahalıdır: lisans yıllık 4.000 lira, kurulum altı haftadır. Sıcaklığı 40 °C'nin üzerinde olan sensörler devre dışı bırakıldı; kalan 18 sensörün verisi analize alındı. Yeni yöntem konum hatasını %12 düşürdü ve hesaplama süresini %30 artırdı. Şirket üç fabrikaya sahiptir ve bu fabrikaların ikisi Bursa'dadır.

Filtre ölçümü alır. Gözlemci durumu günceller. Filtre kazancı yeniden hesaplar. Ekip veriyi toplayıp temizledikten sonra modeli eğitti; eğitim 3 saat sürdü. Bir sonraki sürüm için tarih verilmedi.
"""

DISCOURSE_TEXT = """Bu farkın muhtemelen örneklem büyüklüğünden kaynaklanıyor olabileceği düşünülebilir. Sonuçlar, etkinin açıkça var olabileceğini güçlü biçimde düşündürmektedir. Çalışan görüşmelerinde manuel girişin hataları artırdığı belirtildi. İade oranı %6,2 idi. Bu nedenle manuel giriş hataları artırmaktadır.

Örnekler üç kaynaktan toplandı. Ardından aykırı değerlerden temizlenmiştir. Model bu veriyle eğitilmektedir. Eğitim 18 dakika sürüyor. Sonuçlar tabloda verilir. Kontrollerin düzenli biçimde gerçekleştirilmesinin sağlanması planlanmaktadır.

Bu çalışmada önerilen yöntem üç sensörü birleştirir. Bu yaklaşım kalibrasyon gerektirmez; yapı 20 ms gecikmeyle çalışır ve çözüm gömülü platformlara uygundur. Rapor, gecikmeler hakkında ilişkin bulguları tedarikçilere yönelik olarak sunmaktadır. Ekip bir değerlendirme gerçekleştirmiş ve analiz gerçekleştirilmiştir.

Bu çalışmada model — üç katmanlı olan — ilk koşulda (ki en zor olanıdır) kararlı davranır. İşin ilginç yanı sonuçların beklenen eğilimden ayrılmasıdır. Bu kapsamda söz konusu parametrenin kritik önem arz ettiği görülmektedir.
"""

REPORT_TENSE_TEXT = """Bu çalışmada 12 Ağustos'ta toplanan kayıtlar incelenir. Çalışma üç veri kümesini kullanır. Her kümeye aynı filtre uygulanır. Ardından model çıktıları karşılaştırılır. Son olarak hata dağılımları değerlendirilir.
"""

# Sözcük içinde tetikleyici barındıran ama hiçbir aileye ait olmayan ifadeler.
# Kalıplar sözcük sınırına saygı göstermezse burada yakalanır.
LEAK_TEXT = """İstediğin gibi önbellek sorununu inceledim. Önce `cache.py` dosyasına baktım, sonra yük testini çalıştırdım. Verdiğin günlük dosyasına göre 14 Ekim'deki 37 zaman aşımının 29'u önbellek yenilemesiyle aynı dakikada oluştu. Burada sunucu saatlerinin senkron olduğunu varsaydım; bunu doğrulayamadım.

Yenileme aralığını 5 dakikadan 15 dakikaya çıkarırsak zaman aşımları azalabilir. İstersen bir sonraki adımda bunu deneyebilirim ya da yük testini tekrarlayabiliriz. Bu bölümü önceki taslağa göre daha net olsun diye yeniden yazdım (düzeltildi).
"""
LEAK_REPAIRED = """`cache.py` incelendi ve yük testi çalıştırıldı. Günlük kayıtlarına göre 14 Ekim'deki 37 zaman aşımının 29'u önbellek yenilemesiyle aynı dakikada oluştu. Bu eşleşme, sunucu saatlerinin senkron olduğu varsayımına dayanır; varsayım doğrulanmadı.

Yenileme aralığı 5 dakikadan 15 dakikaya çıkarılırsa zaman aşımları azalabilir.
"""
AI_SELF_REFERENCE = "Bir yapay zekâ olarak bu konuda kişisel görüş bildiremem."
AI_TOPIC = "Bir yapay zekâ asistanı olarak tasarlanan ürün iki dilde çalışıyor."

INNOCENT_WORDS = (
    "Güneşsiz bir günde panel çıkışı 40 W'a düştü.",
    "Ateşsiz yanma odasında sıcaklık 300 °C'ye çıktı.",
    "Çözümün eşsizliği eşsizlik teoremiyle gösterildi.",
    "Benzersizlik koşulu iki kısıtla sağlanıyor.",
    "Analog-dijital dönüştürücü 12 bit çözünürlükte çalışır.",
    "Isı dönüştürücüsünün verimi %78 ölçüldü.",
    "Gerilim dönüştürücü kartı değiştirildi.",
    "Otobüs yolculuğu altı saat sürdü.",
    "Binanın temel taşı 1923'te atıldı.",
    "Kapının anahtarı masada kaldı.",
)
# TDK Yazım Kılavuzu'na aykırı yazım ve doğru karşılıkları (references/yazim-ve-dil-bilgisi.md).
YAZIM_WRONG = (
    "Raporun Türkçe'si hazırlandı.",
    "Taslakta herşey tamamdı.",
    "Ekip hatayı geç farketti.",
    "Bir kaç sensör yeniden kalibre edildi.",
    "Kayıtlar her hangi bir sırayla alınmadı.",
    "Sistem verileri kayıt ediyor.",
    "Şikâyet ret edildi.",
    "Bu 8.'inci denemeydi.",
    "Veri hatı kesildi.",
    "Kalite kontrolu iki kez yapıldı.",
    "Öyleki hiçbir ölçüm tekrarlanmadı.",
    "Sabır ederek bekledik.",
)
YAZIM_RIGHT = (
    "Raporun Türkçesi hazırlandı; İngilizceye sonra çevrilecek.",
    "Taslakta her şey tamamdı; bir şey eksik değildi.",
    "Ekip hatayı geç fark etti ve birkaç sensörü değiştirdi.",
    "Sistem verileri kaydediyor; şikâyet reddedildi ve kayıp olarak işlendi.",
    "Bu 8'inci denemeydi; 8. deneme Nisan'da yapıldı.",
    "Veri hattı kesildi; hakkı saklıdır, hissi doğrudur.",
    "Kalite kontrolü iki kez yapıldı; protokolde rolü belliydi.",
    "Belge Türk Dil Kurumu Başkanı'na sunuldu; Cannes'a ve Linux'ta.",
    "Demek ki ölçüm tekrarlanmadı; hiçbir sapma yoktu.",
    "Kullanıcı “sistem herşeyi siliyor” diye yazdı.",
    "Fonksiyon `herSeyiFarket()` adıyla çağrıldı.",
    "Tablodaki metodu ve metotları karşılaştırdık; saate göre sıraladık.",
)
YAZIM_WRONG_PARAGRAPH = """Raporun Türkçe'si hazırlandı. Taslakta herşey tamam değildi. Veri hatı kesintisi geç farkedildi. Bir kaç sensör yeniden kayıt edildi. Kalite kontrolu iki kez yapıldı.
"""
# Olumsuz biçim sınırlılık bildirir; yol haritası duyurusu değildir.
NEGATED_SCOPE = "Bu çalışmada yaş etkisi incelenmedi; bu belgede maliyet ele alınmamıştır."

# İngilizceden anlam değiştirerek gelen akademik kalkılar ve doğru kullanımları.
MEANING_CALQUE_TEXT = """Deney 12 Mart'ta Ankara'daki laboratuvarda yer aldı. Sinyaller 500 Hz örnekleme oranıyla kaydedildi. Yeni filtre gürültüyü 3 faktörü ile azalttı. Tedavi grubundaki öğrencilerin sınav puanları önemli ölçüde yüksekti (p = 0,003). Bu bulgular, geri bildirimin öğrenmeyi desteklediğini önermektedir. Bazı araştırmacılar etkinin yaşa bağlı olduğunu tartışmaktadır. Aktüel değerler tahminden %4 düşüktü.
"""
MEANING_CORRECT = (
    "Yazarlar, eksik verileri doldurmak için yeni bir yöntem önermektedir.",
    "Rapor, izleme süresinin altı aya çıkarılmasını önermektedir.",
    "Yöntemin sınırlılıkları beşinci bölümde tartışılmıştır.",
    "Kuralın kimlere uygulanacağı tartışılıyor; etkinin yaşa bağlı olup olmadığı tartışılmaktadır.",
    "Bu yazıda eğitimin nasıl değiştiğini tartışıyorum.",
    "Karşılaştırılan üç model Tablo 2'de yer alıyor.",
    "Toplantıda üç konu yer aldı.",
    "Tedavi grubundaki 40 hastaya ilaç, kontrol grubundaki 38 hastaya plasebo verildi.",
    "Risk faktörü olarak sigara kullanımı incelendi; nüfusun %5'i seçildi, örnekleme oranı %5 idi.",
    "Aktüel konular listesi her ay güncellenir.",
)

# Sosyal medya, blog ve kişisel deneme kaydındaki hazır şablon.
SOCIAL_TEXT = """🚀 Bugün sizlerle çok özel bir haberi paylaşmak istiyorum!

Gelin birlikte bakalım 👇

- ✅ **İnsan odaklılık:** Başarının anahtarı insandır.
- ✅ **Çeviklik:** Ayakta kalmanın olmazsa olmaz koşulu.
- ✅ **Şeffaflık:** Güvenin temel taşı.

Sonuç mu? Müşteri sayımız 120'den 310'a çıktı. Unutulmamalıdır ki okumak bir alışkanlıktan çok daha fazlasıdır; o, bir keşif, bir dönüşüm, bir yolculuktur.

Umarım bu e-posta sizi iyi bulur. Araç mevcut altyapınıza sorunsuz bir şekilde entegre olur ve metin adeta bir pencere işlevi görür.
"""

FILLER_SOURCE = "Model 120. derecede en düşük hatayı verdi. Bu sonuç derece seçiminin kritik önemini ortaya koymaktadır."
FILLER_TRANSLATED = "Model 120. derecede en düşük hatayı verdi. Sonuç olarak derece seçimi önemli bir etkendir; bu bulgu derece seçiminin önemini bir kez daha ortaya koymaktadır."
CONTEXT_ONLY = "Yani model 120. derecede en düşük hatayı verdi; öte yandan derece seçimi kritik önemini korumaktadır."
FILLER_DELETED = "Model 120. derecede en düşük hatayı verdi."


CIRCULAR_TEXT = """Kalibrasyon, ölçüm sisteminin kalibre edilmesi işlemidir. Kalibrasyon 12 referans ağırlıkla yapıldı ve doğrusallık hatası %0,8'den %0,2'ye indi. Kalibrasyon sayesinde doğrusallık hatası %0,8'den %0,2'ye indi.

Yeni pompa, eski pompaya göre daha az enerji tüketen ve bakım aralığı 600 saatten 900 saate çıkarılmış olan, ayrıca tedarikçisi değiştirilmiş ve montajı iki kişi yerine tek kişiyle yapılabilen bir model olarak 2024 yılında hatta takıldı.
"""
CLEAR_TEXT = """Ölçüm sistemi 12 referans ağırlıkla kalibre edildi; doğrusallık hatası %0,8'den %0,2'ye indi.

Yeni pompa 2024'te hatta takıldı. Eski pompaya göre daha az enerji tüketiyor ve bakım aralığı 600 saatten 900 saate çıkarıldı.
"""
MONOTONE_TEXT = """Yeni tasarım çekirdek sıcaklığını 12 °C düşürdü. Ayrıca fan gürültüsü 4 dB azaldı. Ancak maliyet %18 arttı. Ancak ekip tasarımı onayladı. Ayrıca tasarım iki ayda üretime alınacak.

Sonuçlar yöntemin hatayı azalttığını göstermektedir. Tablo 3 aynı eğilimi göstermektedir. Şekil 2 sapmanın düşük frekanslarda yoğunlaştığını göstermektedir.
"""
NEAR_REPEAT_INNOCENT = (
    "Gösterge paneli sağlam bir kasaya yerleştirildi. Gösterge her saniye güncellenir. Kasa sağlam kaldı.",
    "Gözlemci durumu tahmin eder. Gözlemci ölçümü 50 Hz'de alır. Gözlemci sonucu kaydeder.",
)
NOT_DEFINITIONS = (
    "Katılımcıların yalnızca %40'ı ikinci ölçüme katıldığı için sonuçlar bu alt grupla sınırlıdır.",
    "Model, modelin önceki sürümünden iki kat hızlı çalıştı.",
    "Sistem, üç bileşenden oluşan bir düzenektir.",
)


# Etiket ve anons: her cümle tek başına işaretlenmeli.
ETIKET_ANONS_TEXTS = (
    ("etiket", "Kavramsal ayrım: önbellek veriyi saklar, tampon ise aktarır."),
    ("etiket", "Detaylı açıklama: model iki aşamada eğitildi."),
    ("etiket", "Sezgisel açıklama: filtre gürültüyü ortalamayla bastırır."),
    ("etiket", "**Kısa cevap:** Evet, hata oranı düştü."),
    ("etiket", "Ana fikir şu: veri önce temizlenir."),
    ("etiket", "Kısaca: gecikme 40 ms azaldı."),
    ("etiket", "Başlangıç için kural şudur: paylaşılan dalda rebase yapmayın."),
    ("etiket", "### Sezgisel açıklama\n\nFiltre gürültüyü bastırır."),
    ("anons", "Merak etmeyin, kurulum çok kolay."),
    ("anons", "Hayatınızı kolaylaştıracak bu özellikle tanışın."),
    ("anons", "Sizin için en iyi çözümü hazırladık."),
    ("anons", "Bu yazıda önbelleğin nasıl çalıştığını öğreneceksiniz."),
    ("anons", "İşte tam da burada önbellek devreye giriyor."),
    ("anons", "Hadi başlayalım."),
    ("anons", "Hazır mısınız?"),
    ("anons", "Bulut yedeklemede yepyeni bir dönem başlıyor!"),
    ("anons", "Sizi bekliyoruz, gelin birlikte öğrenelim!"),
    ("anons", "Teknoloji günümüzle karşınızdayız."),
    ("anons", "Farkı hissedin."),
    ("anons", "Bu sayıda neler var?"),
    ("anons", "Gelin hep birlikte göz atalım!"),
    ("anons", "Sizi yeni sayımızda bekliyoruz!"),
    ("etiket", "Önemli not: Ofis ağı bakımda olacak."),
    ("etiket", "Kritik bilgi: VPN çalışmayacak."),
    ("anons", "Bulut yedekleme çözümümüzü hazırladık."),
    ("anons", "Yeni uygulamamızı sizlere sunmaktan mutluluk duyuyoruz."),
)
# Belgenin dayattığı alan etiketi, raporun Özet başlığı, sözlük ve sıradan cümle işaretlenmez.
ETIKET_INNOCENT_TEXT = """### Özet

Model iki koşulda sınandı ve hata %4'e indi.

### Temel kavramlar

Gecikme: isteğin gönderilmesiyle yanıtın gelmesi arasındaki süre.

Girdi: CSV dosyası. Çıktı: bozuk satırların listesi.

Uyarı: Cihazı açmadan önce fişi çekin.

Konu: Nöbet düzeni

Karar: Önbellek Redis ile kurulacak. Gerekçe: ekip Redis'i biliyor.

Tablo 2: Koşullara göre hata oranı.

Temel fark iki ölçümün zamanlamasındadır. Ekip yeni üyelerle cuma günü tanıştı. Kısaca anlatmak gerekirse yöntem iki aşamalıdır.

---
Not: kapsam dışı olduğundan değiştirilmedi.
"""


BACK_VOWELS, FRONT_VOWELS = "aıou", "eiöü"
ROUNDED_VOWELS = "ouöü"
VOICELESS = "fstkçşhp"


def turet(govde: str, arketip: str) -> str:
    """Türkçe ek arketipini gövdeye uyumla ekle (yalnızca öz sınama için).

    Arketip harfleri: A → a/e (büyük ünlü uyumu), I → ı/i/u/ü (büyük ve küçük ünlü uyumu),
    D → d/t (ötümsüz ünsüzden sonra t). Her ünlü kendinden önceki son ünlüye uyar; bu
    yüzden "mIştIr" yuvarlak gövdeden sonra "müştür", "mAktAdIr" ise "mektedir" olur.
    """
    sozcuk = govde
    for harf in arketip:
        son_unlu = next((c for c in reversed(sozcuk) if c in BACK_VOWELS + FRONT_VOWELS), "a")
        kalin = son_unlu in BACK_VOWELS
        if harf == "A":
            sozcuk += "a" if kalin else "e"
        elif harf == "I":
            yuvarlak = son_unlu in ROUNDED_VOWELS
            sozcuk += ("u" if yuvarlak else "ı") if kalin else ("ü" if yuvarlak else "i")
        elif harf == "D":
            sozcuk += "t" if sozcuk[-1] in VOICELESS else "d"
        else:
            sozcuk += harf
    return sozcuk


# Edilgen gövdeler: l ile biten ya da ünlüyle biten kök -In/-n, öteki kökler -Il alır.
EDILGEN_GOVDELER = ("görül", "bulun", "ölçül", "kurul", "yapıl", "incelen", "kullanıl", "veril", "alın", "tutul", "düşürül")
ETKEN_GOVDELER = ("gör", "bul", "ölç", "kur", "yap", "incele", "kullan", "ver", "al", "tut", "düşür", "göster")
ZAMAN_ARKETIPLERI = (("mIştIr", "miştir"), ("mIştI", "mıştı"), ("DI", "dı"), ("mAktAdIr", "mektedir"),
                     ("mAktA", "mektedir"), ("mAktAdIrlAr", "mektedir"), ("DIlAr", "dı"), ("mIşlArdIr", "miştir"))


def self_test() -> None:
    for text in ("Bu eşsiz platform sektörü yeniden tanımlıyor.",
                 "Ürün dönüştürücü bir deneyim sunuyor."):
        if not any(h["category"] == "reklam" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: gerçek reklam dili işaretlenmedi: {text!r}")

    ai = analyse(SYNTHETIC_AI_TEXT)
    expected = {"onem", "acimlama", "savunma", "duyuru", "giris", "sonuc", "karsitlik", "denge",
                "soyut_yuklem", "bos_ozne", "sohbet"}
    missing = expected - set(ai["per_category"])  # type: ignore[arg-type]
    if missing:
        raise SystemExit(f"Öz sınama: yapay metinde beklenen aileler bulunamadı: {sorted(missing)}")
    checks = {f["check"] for f in ai["structure"]}  # type: ignore[union-attr]
    for check in ("paragraf_uzunlugu", "onem_ile_kapanis", "islev_tekrari", "maktadir_zinciri"):
        if check not in checks:
            raise SystemExit(f"Öz sınama: yapay metinde beklenen yapı bulgusu yok: {check}")

    fragmented = analyse(FRAGMENTED_TEXT)
    expected_frag = {"gerilim", "aski", "capraz", "uzun_ifade", "duyuru", "sarmalayici"}
    missing = expected_frag - set(fragmented["per_category"])  # type: ignore[arg-type]
    if missing:
        raise SystemExit(f"Öz sınama: parçalanmış metinde beklenen aileler bulunamadı: {sorted(missing)}")
    checks = {f["check"] for f in fragmented["structure"]}  # type: ignore[union-attr]
    for check in ("baslik_yogunlugu", "tek_paragraf_bolum", "derin_baslik", "kisa_paragraf",
                  "liste_yogunlugu", "baslik_tekrari", "capraz_gonderme_sikligi"):
        if check not in checks:
            raise SystemExit(f"Öz sınama: parçalanmış metinde beklenen yapı bulgusu yok: {check}")

    for label, text in (("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT)):
        report = analyse(text)
        if report["hard_hits"] != 0:
            raise SystemExit(f"Öz sınama: {label} metinde sert bastırma işareti bulundu: {report['hits']}")
        if report["structure"]:
            raise SystemExit(f"Öz sınama: {label} metinde yapı bulgusu üretildi: {report['structure']}")
        if len(report["hits"]) > 1:  # type: ignore[arg-type]
            raise SystemExit(f"Öz sınama: {label} metinde fazla işaret: {report['hits']}")

    src = analyse(FILLER_SOURCE)
    translated = compare(src, analyse(FILLER_TRANSLATED))
    if not translated["introduced_hard"]:
        raise SystemExit("Öz sınama: dolguyu dolguya çeviren çıktı 'yeni sert kalıp' olarak işaretlenmedi")
    context_only = compare(src, analyse(CONTEXT_ONLY))
    if context_only["introduced_hard"] or not context_only["introduced_context"]:
        raise SystemExit("Öz sınama: yalnızca bağlamsal kalıp ekleyen çıktı sert/bağlam ayrımında yanlış sınıflandı")
    deleted = compare(src, analyse(FILLER_DELETED))
    if deleted["introduced"]:
        raise SystemExit("Öz sınama: dolguyu silen çıktı yanlışlıkla 'yeni kalıp' olarak işaretlendi")
    if not deleted["removed"]:
        raise SystemExit("Öz sınama: dolguyu silen çıktıda azalma görülmedi")

    repaired = compare(fragmented, analyse(WELL_STRUCTURED_TEXT))
    if repaired["introduced_structure"]:
        raise SystemExit("Öz sınama: iyi yapılı çıktı yeni yapı bulgusu üretti")
    if repaired["structure_delta"].get("headings", {}).get("çıktı") != 2:  # type: ignore[union-attr]
        raise SystemExit("Öz sınama: yapı ölçüsü değişimi başlık sayısını yanlış raporladı")

    nested = analyse(NESTED_TEXT)
    summary = nested["structure_summary"]
    if summary["one_paragraph_sections"] != 0:  # type: ignore[index]
        raise SystemExit(f"Öz sınama: alt bölümleri dolu üst başlık tek paragraflık bölüm sayıldı: {summary}")
    if nested["structure"]:
        raise SystemExit(f"Öz sınama: iç içe başlıklı sağlıklı belgede yapı bulgusu üretildi: {nested['structure']}")
    doc = parse(NESTED_TEXT)
    if doc.headings[0].direct != 0 or doc.headings[0].subtree != 6 or doc.headings[1].parent != 0:
        raise SystemExit("Öz sınama: başlık ağacı sayımı hatalı")

    # Türetilmiş biçimler: her gövde × her zaman arketipi doğru sınıflanır, edilgenler edilgen tanınır.
    if [turet(g, "mIştIr") for g in ("gör", "yap", "incele", "düşür")] != ["görmüştür", "yapmıştır", "incelemiştir", "düşürmüştür"]:
        raise SystemExit("Öz sınama: ek türetici ünlü uyumunu yanlış uyguluyor")
    if turet("ölç", "DI") != "ölçtü" or turet("göster", "mAktAdIr") != "göstermektedir":
        raise SystemExit("Öz sınama: ek türetici ünsüz benzeşmesini ya da A uyumunu yanlış uyguluyor")
    for govdeler, edilgen in ((EDILGEN_GOVDELER, True), (ETKEN_GOVDELER, False)):
        for govde in govdeler:
            for arketip, beklenen in ZAMAN_ARKETIPLERI:
                sozcuk = turet(govde, arketip)
                bulunan = tense_class(Sentence(0, 0, f"Sonuç {sozcuk}."))
                if bulunan != beklenen:
                    raise SystemExit(f"Öz sınama: türetilmiş {sozcuk!r} zaman sınıfı {bulunan!r}, beklenen {beklenen!r}")
                if edilgen and arketip in ("mIştIr", "DI", "mAktAdIr") and not PASSIVE_FINITE_RE.search(sozcuk):
                    raise SystemExit(f"Öz sınama: türetilmiş edilgen yüklem tanınmadı: {sozcuk!r}")
    # Dört biçimli ekler: yuvarlak ünlüden sonra -DI, -DIr, -mIştI, -mIştIr u/ü alır.
    for word, expected in (("incelenmiştir", "miştir"), ("görülmüştür", "miştir"), ("bulunmuştur", "miştir"),
                           ("görülmüştü", "mıştı"), ("kurulmuştu", "mıştı"), ("incelenmişti", "mıştı"),
                           ("ölçüldü", "dı"), ("bulundu", "dı"), ("yaptılar", "dı"), ("göstermektedirler", "mektedir"),
                           ("incelemişler", "miştir"), ("kalırlar", "r"), ("bulunur", "r"), ("sensörler", None),
                           # Kişi ekli ve olumsuz geniş zaman (UD BOUN/IMST ölçümünde kaçırılan biçimler).
                           ("alırız", "r"), ("dersiniz", "r"), ("görürsün", "r"), ("yapamaz", "r"), ("görülmez", "r"),
                           ("anlamazsınız", "r"), ("çalışmazlar", "r"), ("bilmeyiz", "r"), ("beyaz", None)):
        found = tense_class(Sentence(0, 0, f"Sonuç {word}."))
        if found != expected:
            raise SystemExit(f"Öz sınama: {word!r} zaman sınıfı {found!r}, beklenen {expected!r}")
    for text in ("Sonuçlar bu ilişkiyi göstermektedirler.", "Veriler iki kez doğrulanmışlardır.",
                 "Üç sensörler arızalandı.", "Birkaç örnekler yeniden ölçüldü."):
        if not any(h["category"] == "sayi_uyumu" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: sayı uyumu adayı işaretlenmedi: {text!r}")
    # UD Türkçe ağaç bankalarındaki (BOUN, IMST) yayımlanmış cümlelerde görülen kullanım türleri; cümleler bu
    # türlerden yeniden yazıldı, derlemden alınmadı (scripts/treebank-profile.py).
    for text in ("Hele karşınızda bir arkadaşınız varsa durum zorlaşır.",
                 "Karşınızda düzenli bir ordu yok, bu yüzden saldıramazsınız.",
                 "Bakan, mükelleflere ocakta müjde verebileceklerini söyledi.",
                 "Rapor, personelin kusurlu olmadığının altını çiziyor.",
                 "Başkan, bölgedeki kredi notunun düşebileceğinin altını çizdi.",
                 'Öğretmen sınıfa "Haydi arkadaşlar, başlayalım" dedi.',
                 "– Peki bu çadırı nereye kuracağız?",
                 "– Elbette gelirim, merak etmeyin."):
        stray = [h for h in analyse(text)["hits"] if h["level"] == "sert"]  # type: ignore[union-attr]
        if stray:
            raise SystemExit(f"Öz sınama: gerçek anlam, aktarılan söz, alıntı ya da diyalog sert işaret üretti (yanlış pozitif): {text!r} -> {stray}")
    for key, text in (("anons", "Karşınızda yeni sürümümüz!"), ("anons", "Müjde! Kampanya başladı."),
                      ("anons", "İşte karşınızda yeni panel."), ("savunma", "Burada altını çizmek isterim ki yöntem yenidir."),
                      ("savunma", "Şunun altını çizmeliyiz: ölçüm tektir."), ("duyuru", "Peki bu ne anlama geliyor?")):
        if key not in analyse(text)["per_category"]:  # type: ignore[operator]
            raise SystemExit(f"Öz sınama: daraltılan örüntü hedef kullanımı kaçırdı: {key} {text!r}")
    for key, text in (("giris", "Bu kurum son yıllarda iki kez taşındı."), ("giris", "Günümüz Sanatçıları Sergisi açılıyor."),
                      ("reklam", "Dosya uzantısı herhangi bir fark yaratmaz.")):
        if key in analyse(text)["per_category"]:  # type: ignore[operator]
            raise SystemExit(f"Öz sınama: zaman zarfı, özel ad ya da olumsuz olgu {key} sayıldı (yanlış pozitif): {text!r}")
    for key, text in (("giris", "Son yıllarda yapay zekâ hayatımızın her alanına girdi."),
                      ("giris", "Günümüzde teknoloji hızla ilerliyor."), ("reklam", "Bu özellik gerçekten fark yaratıyor.")):
        if key not in analyse(text)["per_category"]:  # type: ignore[operator]
            raise SystemExit(f"Öz sınama: daraltılan örüntü hedef kullanımı kaçırdı: {key} {text!r}")
    # Yerleşik uzatım (`denildi`, `konuldu`; Doğan 2019) ve Arapça tekil–çoğul ikilemesi (`fakir fukara`; Kalaycı 2025)
    # yazım ya da anlam tekrarı bulgusu üretmez.
    for text in ("Toplantıda takvimin değiştiği denildi.", "Ürün rafa konuldu.", "Fakir fukara yardım bekliyor."):
        stray = [h for h in analyse(text)["hits"] if h["category"] in YAZIM_KEYS]  # type: ignore[union-attr]
        if stray:
            raise SystemExit(f"Öz sınama: yerleşik uzatım ya da ikileme yazım bulgusu üretti (yanlış pozitif): {text!r}")
    for text in ("Bankalar eski sahiplerine iade edildi.", "Ekip kendi koduna sahip çıktı.", "Kent turnuvaya ev sahipliği yaptı."):
        if "sahip" in analyse(text)["per_category"]:  # type: ignore[operator]
            raise SystemExit(f"Öz sınama: ad ya da deyim olan `sahip` kalkı adayı sayıldı (yanlış pozitif): {text!r}")
    for text in ("İşte bu yüzden ölçüm tekrarlandı.", "Şey, ikinci sensör de arızalıydı."):
        if not any(h["category"] == "sizinti" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: konuşma parçacığı sızıntı adayı sayılmadı: {text!r}")
    for text in ("Her şey hazırdı; bir şey eksik değildi.", "Bu şey değil, ölçüm hatası."):
        if any(h["category"] == "sizinti" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: ad olan `şey` sızıntı sayıldı (yanlış pozitif): {text!r}")
    for text in ("Kız on sekiz yaşlarındaydı.", "O sırada üç yaşları civarındaydı.", "İki yüzlüleri umursamadı."):
        if any(h["category"] == "sayi_uyumu" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: yaklaşık yaş sayı uyumu adayı sayıldı (yanlış pozitif): {text!r}")
    for text in ("Katılımcılar formu iki kez doldurdular.", "Sonuçlar bu ilişkiyi gösteriyor.",
                 "Bu sorun on yıllardır biliniyor.", "Yüz ifadeleri iki kez kodlandı.",
                 "Tablo 3 sonuçları özetliyor.", "Bazı sorunlar yalnızca yük altında görüldü.",
                 "Üç sensör iki hafta boyunca ölçüm aldı.", "İki grubun ortalamaları karşılaştırıldı."):
        stray = [h for h in analyse(text)["hits"] if h["category"] == "sayi_uyumu"]  # type: ignore[union-attr]
        if stray:
            raise SystemExit(f"Öz sınama: doğru sayı uyumu aday sayıldı (yanlış pozitif): {text!r} -> {stray}")
    for word in ("ölçüldü", "bulundu", "görülmüştür", "kullanılmıştır", "sunulmaktadır", "alındı", "bilindi"):
        if not PASSIVE_FINITE_RE.search(word) or not is_finite_passive(word):
            raise SystemExit(f"Öz sınama: edilgen çekimli yüklem tanınmadı: {word!r}")
    # UD BOUN ölçümündeki yanlış pozitif türleri: kökü -n/-l ile biten etken fiil ve ad.
    for word in ("kullandı", "kazandı", "döndü", "indi", "oldu", "aldı", "kendi", "değildi"):
        if is_finite_passive(word):
            raise SystemExit(f"Öz sınama: etken fiil ya da ad edilgen sayıldı (yanlış pozitif): {word!r}")
    if converb_count(["sahip", "takip", "mektup", "ayıp", "kayıp", "olarak", "oldukça", "düşünce"]) != 0:
        raise SystemExit("Öz sınama: `-Ip` ile biten ad, `olarak` ya da kalıplaşmış zarf zarf-fiil sayıldı (yanlış pozitif)")
    if converb_count(["alıp", "olup", "edip", "açıp"]) != 4:
        raise SystemExit("Öz sınama: dört harfli `-Ip` zarf-fiili sayılmadı")
    for text in ("Sonuçlar modellerin daha doğru olduklarını önermektedir.",
                 "Etkinin yaşa bağlı oldukları tartışılmaktadır."):
        if not any(h["category"] in ("anlam_kalkisi", "anlam_kaymasi_adayi") for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: çoğul -DIklArI biçimli anlam kalkısı işaretlenmedi: {text!r}")
    if not MAKTADIR_RE.search("göstermektedirler."):
        raise SystemExit("Öz sınama: çoğul -mAktAdIr zincir sayımına girmedi")

    if tr_lower("İSTANBUL IŞIK") != "istanbul ışık":
        raise SystemExit("Öz sınama: Türkçe küçük harf dönüşümü hatalı")

    for text in INNOCENT_WORDS:
        report = analyse(text)
        if report["hits"]:
            raise SystemExit(
                "Öz sınama: sözcük içinde kalan tetikleyici işaret üretti (yanlış pozitif): "
                f"{text!r} -> {report['hits']}"
            )

    if any(h["category"] == "duyuru" for h in analyse(NEGATED_SCOPE)["hits"]):  # type: ignore[union-attr]
        raise SystemExit("Öz sınama: olumsuz kapsam cümlesi (incelenmedi) duyuru sayıldı")
    if not any(h["category"] == "duyuru" for h in analyse("Bu bölümde maliyet ele alınacaktır.")["hits"]):  # type: ignore[union-attr]
        raise SystemExit("Öz sınama: gerçek bölüm duyurusu işaretlenmedi")

    meaning = analyse(MEANING_CALQUE_TEXT)
    flagged = [h for h in meaning["hits"] if h["category"] in ("anlam_kalkisi", "anlam_kaymasi_adayi")]  # type: ignore[union-attr]
    if not any(h["category"] == "anlam_kalkisi" for h in flagged) or len(flagged) < 7:
        raise SystemExit(f"Öz sınama: anlam değiştiren kalkılar eksik işaretlendi ({len(flagged)}/7): {flagged}")
    for text in MEANING_CORRECT:
        stray = [h for h in analyse(text)["hits"] if h["category"] in ("anlam_kalkisi", "anlam_kaymasi_adayi")]  # type: ignore[union-attr]
        if stray:
            raise SystemExit(f"Öz sınama: doğru kullanım anlam kalkısı sayıldı (yanlış pozitif): {text!r} -> {stray}")

    direction = [h for h in analyse("Yeni ayarla hata oranı %20 iyileşti.")["hits"] if h["category"] == "anlam_kaymasi_adayi"]  # type: ignore[union-attr]
    if not direction:
        raise SystemExit("Öz sınama: azaldıkça iyi olan ölçü + `iyileşti` yön adayı işaretlenmedi")
    for text in ("Yeni ayarla hata oranı %20 azaldı.", "Doğruluk %3 iyileşti.", "Hasta iki haftada iyileşti."):
        if any(h["category"] == "anlam_kaymasi_adayi" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: yönü açık cümle anlam kayması adayı sayıldı (yanlış pozitif): {text!r}")

    for text in ("Sistem yanıt süresini 800 ms'den 240 ms'ye indirdi, kullanıcı deneyimini önemli ölçüde iyileştirerek.",
                 "Model hatayı %12 azalttı, bu da yöntemin güvenilirliğini artırmaktadır."):
        if not any(h["category"] == "kuyruk" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: cümle sonu kuyruğu işaretlenmedi: {text!r}")
    for text in ("Ekip, ölçümleri iki kez alarak tutarlılığı denetledi.",
                 "Bu iş için zaman, emek ve sabır gerek.",
                 "Pompa, basınç düşerken çalışmaya devam etti."):
        if any(h["category"] == "kuyruk" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: doğal zarf-fiil ya da ad cümle sonu kuyruğu sayıldı (yanlış pozitif): {text!r}")
    # UD IMST/BOUN anlatı ve diyalog türleri; cümleler derlemden alınmadı, yeniden yazıldı.
    for text in ("Geç bakalım, dedi öğretmen eliyle kapıyı göstererek.", "Çok yoruldum, diye fısıldadı gülerek.",
                 "Danışman olarak değil, üye olarak.", "Bak, bu da yeni panel.", "Allah Allah, bu da nereden çıktı?",
                 "Kimse bilemez, bu da olabilir."):
        if "kuyruk" in analyse(text)["per_category"]:  # type: ignore[operator]
            raise SystemExit(f"Öz sınama: anlatıdaki konuşma etiketi, `olarak` eksiltisi ya da gösterme `bu da` kuyruk sayıldı (yanlış pozitif): {text!r}")
    if "kuyruk" not in analyse("Filtre gecikmeyi azalttı, bu da kullanıcı deneyimini iyileştirdi.")["per_category"]:  # type: ignore[operator]
        raise SystemExit("Öz sınama: `, bu da` kuyruğu işaretlenmedi")

    for text in YAZIM_WRONG:
        if not any(h["category"] == "yazim" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: TDK'ye aykırı yazım işaretlenmedi: {text!r}")
    for text in YAZIM_RIGHT:
        stray = [h for h in analyse(text)["hits"] if h["category"] in YAZIM_KEYS]  # type: ignore[union-attr]
        if stray:
            raise SystemExit(f"Öz sınama: doğru yazım, alıntı ya da kod yazım bulgusu üretti (yanlış pozitif): {text!r} -> {stray}")
    if analyse(YAZIM_WRONG_PARAGRAPH)["yazim"] < 5:  # cümle başına bir bulgu
        raise SystemExit("Öz sınama: yazım yanlışlı paragrafta beklenen yazım bulguları eksik")
    for text in ("Belge Türk Dil Kurumu'na gönderildi.", "Örnekler 12 Mart'ta makinada test edildi."):
        if not any(h["category"] == "yazim_adayi" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: bağlamsal yazım adayı işaretlenmedi: {text!r}")

    social = analyse(SOCIAL_TEXT)
    expected_social = {"duyuru", "gerilim", "savunma", "sohbet", "karsitlik", "reklam", "mecaz", "sus"}
    missing = expected_social - set(social["per_category"])  # type: ignore[arg-type]
    if missing:
        raise SystemExit(f"Öz sınama: sosyal medya metninde beklenen aileler bulunamadı: {sorted(missing)}")
    if "etiketli_liste" not in {f["check"] for f in social["structure"]}:  # type: ignore[union-attr]
        raise SystemExit("Öz sınama: etiketli emoji listesi yapı bulgusu üretmedi")
    for label, text in (("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT), ("yerli", NATIVE_TEXT), ("iç içe", NESTED_TEXT)):
        stray = [h for h in analyse(text)["hits"] if h["category"] in ("mecaz", "sus")]  # type: ignore[union-attr]
        if stray:
            raise SystemExit(f"Öz sınama: {label} metinde hazır mecaz/emoji işareti üretildi (yanlış pozitif): {stray}")

    leak = analyse(LEAK_TEXT)
    leak_levels = [h["level"] for h in leak["hits"] if h["category"] == "sizinti"]  # type: ignore[union-attr]
    if len(leak_levels) < 6 or "sert" in leak_levels:
        raise SystemExit(f"Öz sınama: sızıntılı rapor eksik ya da varsayılan kipte sert işaretlendi: {leak_levels}")
    leak_reader = analyse(LEAK_TEXT, son_okur=True)
    if leak_reader["hard_hits"] != leak["hard_hits"] + len(leak_levels):  # type: ignore[operator]
        raise SystemExit("Öz sınama: --son-okur kipinde sızıntı adayları sert sayılmadı")
    repaired_leak = compare(leak_reader, analyse(LEAK_REPAIRED, son_okur=True))
    if analyse(LEAK_REPAIRED)["sizinti"] or repaired_leak["introduced"]:
        raise SystemExit("Öz sınama: sızıntısı temizlenmiş rapor yeni ya da kalan sızıntı adayı üretti")
    if "sizinti" not in repaired_leak["removed"]:  # type: ignore[operator]
        raise SystemExit("Öz sınama: sızıntı temizliği azalma olarak raporlanmadı")
    if not any(h["category"] == "sohbet" for h in analyse(AI_SELF_REFERENCE)["hits"]):  # type: ignore[union-attr]
        raise SystemExit("Öz sınama: ajan kimliği cümlesi sohbet kalıntısı sayılmadı")
    if analyse(AI_TOPIC)["hits"]:
        raise SystemExit(f"Öz sınama: yapay zekâyı konu edinen cümle işaretlendi (yanlış pozitif): {analyse(AI_TOPIC)['hits']}")
    for label, text in (("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT), ("yerli", NATIVE_TEXT), ("iç içe", NESTED_TEXT)):
        if analyse(text)["sizinti"]:
            raise SystemExit(f"Öz sınama: {label} metinde konuşma sızıntısı adayı üretildi (yanlış pozitif)")

    translated = analyse(TRANSLATED_TEXT)
    expected_tr = {"sahip", "varlik", "kalki", "bos_ozne"}
    missing = expected_tr - set(translated["per_category"])  # type: ignore[arg-type]
    if missing:
        raise SystemExit(f"Öz sınama: çeviri metninde beklenen aileler bulunamadı: {sorted(missing)}")
    if translated["hard_hits"] != 0:
        raise SystemExit(f"Öz sınama: çeviri kokusu aileleri sert bastırma sayıldı: {translated['hits']}")
    checks = {f["check"] for f in translated["ceviri"]}  # type: ignore[union-attr]
    for check in ("cerceve_yigini", "olan_zinciri", "bir_yogunlugu", "ve_zinciri", "fiilimsi_yigini",
                  "iyelik_zinciri", "tekrarlanan_cumle_baslangici", "baglac_yogunlugu", "gosterme_ritmi"):
        if check not in checks:
            raise SystemExit(f"Öz sınama: çeviri metninde beklenen çeviri kokusu bulgusu yok: {check}")
    summary = translated["ceviri_kokusu"]
    if summary["bir_per_100"] <= BIR_PER_100_MAX or summary["fiilimsi_yigini"] != 1 or summary["ve_zinciri"] != 1:  # type: ignore[index]
        raise SystemExit(f"Öz sınama: çeviri kokusu ölçüleri hatalı: {summary}")

    for label, text in (("yerli", NATIVE_TEXT), ("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT), ("iç içe", NESTED_TEXT)):
        report = analyse(text)
        if report["ceviri"]:
            raise SystemExit(f"Öz sınama: {label} metinde çeviri kokusu bulgusu üretildi (yanlış pozitif): {report['ceviri']}")
    native = analyse(NATIVE_TEXT)
    if native["ceviri_kokusu"]["sahip_olmak"] != 1:  # type: ignore[index]
        raise SystemExit("Öz sınama: gerçek mülkiyet bildiren tek 'sahip' bir kez işaretlenmeli, reddedilmemeli")
    if native["ceviri_kokusu"]["tekrarlanan_cumle_baslangici"] != 0:  # type: ignore[index]
        raise SystemExit("Öz sınama: dönüşümlü özneler tekrarlanan cümle başlangıcı sayıldı")
    if native["structure"]:
        raise SystemExit(f"Öz sınama: yerli metinde yapı bulgusu üretildi: {native['structure']}")

    repaired_tr = compare(translated, native)
    if repaired_tr["introduced_translationese"]:
        raise SystemExit("Öz sınama: yerli çıktı yeni çeviri kokusu bulgusu üretti")
    if repaired_tr["translationese_delta"].get("cerceve_yigini", {}).get("çıktı") != 0:  # type: ignore[union-attr]
        raise SystemExit("Öz sınama: çeviri kokusu ölçü değişimi çerçeve yığınını yanlış raporladı")
    if converb_count(["çıkınca", "bitmeden", "arttıkça", "düşerken", "doluyken"]) != 5:
        raise SystemExit("Öz sınama: -IncA, -mAdAn, -DIkçA ve -ken zarf-fiilleri sayılmadı")
    if converb_count(["boyunca", "uyarınca", "gereken", "değişken", "geciken", "malzemeden"]) != 0:
        raise SystemExit("Öz sınama: ilgeç, sıfat-fiil ya da ad zarf-fiil sayıldı (yanlış pozitif)")
    if converb_count(["ekip", "toplayıp", "yaprak", "okuyarak", "gerek"]) != 2:
        raise SystemExit("Öz sınama: fiilimsi sayımı durak listesini yanlış uyguladı")
    if longest_genitive_run(["yöntemin", "performansının", "değerlendirilmesinin", "yapılmasının"]) != 4:
        raise SystemExit("Öz sınama: iyelik zinciri sayımı hatalı")
    if longest_genitive_run(["bunun", "için", "metin", "uzun"]) != 1:
        raise SystemExit("Öz sınama: iyelik zinciri durak listesi hatalı")

    discourse = analyse(DISCOURSE_TEXT)
    expected_ds = {"kiplik", "pekistirici", "aktarim", "hafif_fiil"}
    missing = expected_ds - set(discourse["per_category"])  # type: ignore[arg-type]
    if missing:
        raise SystemExit(f"Öz sınama: söylem metninde beklenen aileler bulunamadı: {sorted(missing)}")
    checks = {f["check"] for f in discourse["soylem"]}  # type: ignore[union-attr]
    for check in ("kiplik_yigini", "pekistirici_catismasi", "aktarim_sonrasi_sonuc", "kip_nobetlesmesi",
                  "edilgen_adlastirma", "esanlam_kaymasi", "ilgec_yogunlugu", "konu_sifirlama",
                  "parantez_yuku", "kayit_kaymasi"):
        if check not in checks:
            raise SystemExit(f"Öz sınama: söylem metninde beklenen bulgu yok: {check}")
    for text, expected in (("Model ilk koşulda kararlı davrandı; ikinci koşulda hata üretti.", 1),
                           ("Eşikler sırasıyla 0,2; 0,5 ve 0,8 olarak seçildi.", 0),
                           ("Komut `a; b` biçiminde yazılır.", 0)):
        got = analyse(text)["soylem_olculeri"]["noktali_virgul"]  # type: ignore[index]
        if got != expected:
            raise SystemExit(f"Öz sınama: noktalı virgül sayımı {got}, beklenen {expected}: {text}")
    for label, text in (("yerli", NATIVE_TEXT), ("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT), ("iç içe", NESTED_TEXT)):
        report = analyse(text)
        if report["soylem"]:
            raise SystemExit(f"Öz sınama: {label} metinde söylem bulgusu üretildi (yanlış pozitif): {report['soylem']}")
    if tense_class(Sentence(1, 1, "Deney 100 örnek üzerinde yürütüldü.")) != "dı":
        raise SystemExit("Öz sınama: kip sınıfı -dı tanınmadı")
    if tense_class(Sentence(1, 1, "Sonuç önemlidir.")) is not None or tense_class(Sentence(1, 1, "Üç sensörler.")) is not None:
        raise SystemExit("Öz sınama: koşaç ya da çoğul ad kip sınıfı sayıldı")
    if tense_class(Sentence(1, 1, "Model kararsız davranır.")) != "r":
        raise SystemExit("Öz sınama: geniş zaman tanınmadı")
    if tense_class(Sentence(1, 1, "Düşük irtifada hata artar.")) != "r":
        raise SystemExit("Öz sınama: -ar geniş zamanı koşaç sanıldı")
    if tense_class(Sentence(1, 1, "Grup büyüklüğü 410 kayıttır.")) is not None:
        raise SystemExit("Öz sınama: -tır koşacı geniş zaman sayıldı")
    for text, expected in (("Basınç düşerken pompa hâlâ çalışıyordu.", "yordu"),
                           ("İkinci test başlamadan önce sensör kalibre edilmişti.", "mıştı"),
                           ("Analiz gerçekleştirilmiştir.", "miştir"),
                           ("Model bu veriyle eğitiliyor.", "yor"),
                           ("Deney 100 örnek üzerinde yürütüldü.", "dı")):
        if tense_class(Sentence(1, 1, text)) != expected:
            raise SystemExit(f"Öz sınama: geçmiş içi kip sınıfı hatalı ({expected}): {text!r}")
    for text in ("Ekip üç önemli karar gerçekleştirmiştir.", "Protokol daha hızlı cevap sağlamaktadır.",
                 "Yöntem yüksek risk sergilemektedir.", "Sistem performans kaybı deneyimlemiştir.",
                 "Rapor veri kaybı problemini adreslemektedir.", "Tasarım iki sensörün kullanılmasını mümkün kılmaktadır."):
        if not any(f["check"] == "sozcuksel_kalki" for f in analyse(text)["soylem"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: sözcüksel kalkı adayı işaretlenmedi: {text!r}")
    for text in ("Hesaplamalar eylemsiz referans çerçevesinde yapıldı.",
                 "Uçuş test kampanyası 14 sortiden oluştu.",
                 "Denetleyici belleği 16 bitlik sayfalar hâlinde adresler.",
                 "Bulgular ikinci hipotezi destekliyor.",
                 "Kurum her yıl risk değerlendirmesi yapar.",
                 "Marka yaz kampanyasını mayısta başlattı.",
                 "Ekip saha denetimi yürüttü.",
                 "Yeni hat erişim sağlamaktadır."):
        if any(f["check"] == "sozcuksel_kalki" for f in analyse(text)["soylem"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: alan terimi ya da doğal eşdizim sözcüksel kalkı sayıldı: {text!r}")
    for text in ("Repo bunu yasaklar.", "Bu sonuç ek inceleme gerektirir.",
                 "Şekil 4 iki yöntem arasındaki farkı gösterir."):
        if not any(f["check"] == "genis_zaman_katiligi" for f in analyse(text)["soylem"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: güncel gönderge + geniş zaman adayı işaretlenmedi: {text!r}")
    for text in ("Yerçekimi gradyanı irtifa azaldıkça artar.",
                 "Yönetmelik veri aktarımını yasaklar.",
                 "RK4 her adımda türevi dört kez değerlendirir.",
                 "Başvurular her yıl 15 Ekim'de kapanır.",
                 "Bu tür sonuçlar ek doğrulama gerektirir."):
        if any(f["check"] == "genis_zaman_katiligi" for f in analyse(text)["soylem"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: genel önerme geniş zaman katılığı sayıldı (yanlış pozitif): {text!r}")
    report_tense = analyse(REPORT_TENSE_TEXT)
    checks = {f["check"] for f in report_tense["soylem"]}  # type: ignore[union-attr]
    for check in ("zamansal_surtunme", "genis_zaman_doygunlugu"):
        if check not in checks:
            raise SystemExit(f"Öz sınama: tamamlanmış iş geniş zamanla anlatılan metinde beklenen bulgu yok: {check}")
    if DATE_ANCHOR_RE.search("güven aralığında") or DATE_ANCHOR_RE.search("tohum ekiminde"):
        raise SystemExit("Öz sınama: ortak ad ile ay adı karıştırıldı")
    if not DATE_ANCHOR_RE.search("14 mayıs'taki testte"):
        raise SystemExit("Öz sınama: açık geçmiş tarih tanınmadı")
    repaired_ds = compare(discourse, analyse(WELL_STRUCTURED_TEXT))
    if repaired_ds["introduced_discourse"]:
        raise SystemExit("Öz sınama: iyi yapılı çıktı yeni söylem bulgusu üretti")

    for text in ("Bu çalışmada 120 bataryanın 18 aylık kapasite verileri incelendi.",
                 "Bu çalışmada üç veri kümesi incelenmiştir.",
                 # Özet ve girişteki amaç hamlesi (Türkçe özetlerin hepsinde bulunur; Demir 2022).
                 "Bu çalışmada kentsel ısı adası etkisi incelenmektedir.",
                 "Bu çalışmanın amacı öğretmen görüşlerini belirlemektir."):
        if any(h["category"] == "duyuru" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: yapılmış işin raporu ya da amaç hamlesi duyuru sayıldı (yanlış pozitif): {text!r}")
    for text in ("Bu çalışmada önce veri toplama süreci ele alınacaktır.",
                 "Bu çalışmada ilk olarak kavramsal çerçeve sunulacak, ardından bulgular tartışılacaktır.",
                 "Bu bölümde yöntem incelenmiştir."):
        if not any(h["category"] == "duyuru" for h in analyse(text)["hits"]):  # type: ignore[union-attr]
            raise SystemExit(f"Öz sınama: duyuru işaretlenmedi: {text!r}")
    for text in ("Bu bölüm sunumu sırayla açıyor.", "Bu bölüm tek başına okunabilsin diye önce sensörü ve görevi özetliyor.",
                 "Benim slaytlarım bu sensörün iki kipini anlatıyor: sürekli ölçüm ile tetikli ölçüm.",
                 "Bu slaytın iletisi tek cümledir: gürültü sıcaklıkla artar.", "Aşağıda önce devre, sonra yazılım, en sonda sorular geliyor."):
        if len(belge_duyurulari(text)) != 1:
            raise SystemExit(f"Öz sınama: belgeyi özne yapan duyuru işaretlenmedi: {text!r}")
    for text in ("Bu ek yönelme bildirir ve özneyi açıklar.", "Bu bölüm 2019'da kuruldu.", "Bu belge 12 Mart'ta imzalandı.", "Bu dosya bağlantı ayarlarını açıklar.",
                 "Bu rapor üç bölgedeki satışları inceliyor.", "Aşağıda dere, yukarıda yol vardı.", "Şekil 1 ilk üç yörüngeyi gösteriyor.", "Bu yöntem hatanın kaynağını açıklar."):
        if belge_duyurulari(text):
            raise SystemExit(f"Öz sınama: belge duyurusu olmayan cümle işaretlendi (yanlış pozitif): {text!r}")
    roadmap = "Bu bölüm kurulumu anlatır. Sunucu 8 GB bellek ister."
    if teslim_gate(roadmap) or len(teslim_gate(roadmap + " Bu bölüm sonra yedeklemeyi açıklar.")) != 2:
        raise SystemExit("Öz sınama: teslim kapısı tek yol haritasını engelledi ya da ikincisini geçirdi")
    cited = [tense_class(sent) for sent in parse("Araç 2009'da fırlatıldı [11]. Hata azaldı (Kaya, 2021) [3–5]. Çalışma sürüyor [9]. Geri kalanı değişmedi (eski değer korunur).").paragraphs[0].sentences]
    if cited != ["dı", "dı", "yor", "r"]:
        raise SystemExit(f"Öz sınama: cümle sonundaki kaynak işareti yüklemi örttü: {cited}")
    circular = analyse(CIRCULAR_TEXT)
    clarity = {f["check"] for f in circular["netlik"]}  # type: ignore[union-attr]
    for check in ("dongusel_tanim", "dongusel_tekrar", "uzun_cumle"):
        if check not in clarity:
            raise SystemExit(f"Öz sınama: döngüsel ve yığılmış metinde beklenen netlik bulgusu yok: {check}")
    clear = analyse(CLEAR_TEXT)
    if clear["netlik"]:
        raise SystemExit(f"Öz sınama: net metinde netlik bulgusu üretildi: {clear['netlik']}")
    if not compare(circular, clear)["clarity_delta"]:
        raise SystemExit("Öz sınama: netleştirilmiş çıktıda netlik ölçüleri değişmedi")
    for label, text in (("yerli", NATIVE_TEXT), ("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT)):
        found = [f for f in analyse(text)["netlik"] if f["check"] in ("dongusel_tekrar", "dongusel_tanim")]  # type: ignore[union-attr]
        if found:
            raise SystemExit(f"Öz sınama: {label} metinde döngüsel tekrar ya da tanım işaretlendi: {found}")
    monotone = {(f["check"], f["text"].split("»")[0]) for f in analyse(MONOTONE_TEXT)["netlik"]}  # type: ignore[union-attr]
    for word in ("ayrıca", "ancak", "göstermek"):
        if ("yakin_tekrar", f"P{1 if word != 'göstermek' else 2}: «{word}") not in monotone:
            raise SystemExit(f"Öz sınama: tekdüze paragrafta yakın tekrar işaretlenmedi: {word}")
    for label, text in (("yerli", NATIVE_TEXT), ("temiz", CLEAN_TEXT), ("iyi yapılı", WELL_STRUCTURED_TEXT)) + \
            tuple(("terim", t) for t in NEAR_REPEAT_INNOCENT):
        if analyse(text)["netlik_olculeri"]["yakin_tekrar"]:  # type: ignore[index]
            raise SystemExit(f"Öz sınama: {label} metinde yakın tekrar işaretlendi (yanlış pozitif): {text[:60]!r}")
    for text in NOT_DEFINITIONS:
        if analyse(text)["netlik_olculeri"]["dongusel_tanim"]:  # type: ignore[index]
            raise SystemExit(f"Öz sınama: tanım olmayan cümle döngüsel tanım sayıldı (yanlış pozitif): {text!r}")

    for family, text in ETIKET_ANONS_TEXTS:
        found = {h["category"]: h["level"] for h in analyse(text)["hits"]}  # type: ignore[union-attr]
        if found.get(family) != "sert":
            raise SystemExit(f"Öz sınama: {family} sert işaret üretmedi: {text!r} -> {found}")
    if etiket_adaylari("Öğretmen gözüyle: bu ayrım dersin ilk haftasında kurulur.") != ["Öğretmen gözüyle: bu ayrım dersin ilk haftasında kurulur."]:
        raise SystemExit("Öz sınama: listede olmayan etiket biçimi aday olarak gösterilmedi")
    if etiket_adaylari("Girdi: CSV dosyası.\n\nTablo 2: Hata oranı.\n\nKavramsal ayrım: A saklar.\n\n---\nKısa not: kapsam dışı."):
        raise SystemExit("Öz sınama: alan etiketi, bilinen etiket ya da metin dışı not aday sayıldı")
    if teslim_gate(ETIKET_INNOCENT_TEXT):
        raise SystemExit("Öz sınama: teslim kapısı alan etiketi ya da metin dışı notu engelledi")
    if {h["category"] for h in teslim_gate("Kavramsal ayrım: A saklar. Merak etmeyin, kolay.")} != set(TESLIM_FAMILIES):
        raise SystemExit("Öz sınama: teslim kapısı etiketi ya da anonsu kaçırdı")
    if teslim_gate("Önceki sürümde zaman aşımı 30 saniyeydi. İstersen bölge kırılımını da eklerim."):
        raise SystemExit("Öz sınama: teslim kapısı bağlama bağlı sızıntı adayını engelledi")
    quoted = "Eski duyuru iki gün yayında kaldı.\n\n> Kısa cevap: evet.\n>\n> Merak etmeyin, hemen deneyin!\n\nYeni sürümde bu iki cümle yok."
    if teslim_gate(quoted) or etiket_adaylari(quoted):
        raise SystemExit("Öz sınama: teslim kapısı alıntı bloğundaki etiketi ya da anonsu engelledi")
    if len(teslim_gate(quoted.replace("> ", ""))) != 2:
        raise SystemExit("Öz sınama: alıntı dışındaki etiket ve anons kapıdan geçti")
    stray = [h["text"] for h in analyse(ETIKET_INNOCENT_TEXT)["hits"] if h["category"] in ("etiket", "anons")]  # type: ignore[union-attr]
    if stray:
        raise SystemExit(f"Öz sınama: alan etiketi ya da sıradan cümle etiket/anons sayıldı (yanlış pozitif): {stray}")

    print("Stil denetimi öz sınaması geçti (netlik omurgası, yapay metin, parçalanmış belge, temiz metin, iyi yapılı belge, iç içe başlıklar, sert/bağlam ayrımı, dolgu silme, çeviri kokusu, yerli metin, söylem sinyalleri, zamansal ankraj, konuşma sızıntısı, cümle sonu kuyruğu, etiket ve anons, yazım).")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def read_text(path: Path) -> str:
    # utf-8-sig: Windows düzenleyicilerinin eklediği BOM ilk cümleyi `^` kalıplarından saklamasın.
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".md":
        match = re.search(r"(?ms)^## Kaynak\s*\n(.*?)(?=^## (?:Talep|Korunması|Kaçınılması)|\Z)", text)
        if match:
            return match.group(1)
    return text


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Türkçe metinde yapay retorik ve yapısal örüntüleri inceleme için işaretler; tek başına reddetmez."
    )
    parser.add_argument("output", nargs="?", type=Path, help="Denetlenecek metin (model çıktısı)")
    parser.add_argument("--source", type=Path, help="Kaynak metin veya evals/*.md vakası; karşılaştırma için")
    parser.add_argument("--json", action="store_true", help="Raporu JSON olarak yazdır")
    parser.add_argument("--fail-on-introduced-hard", "--fail-on-introduced", dest="fail_on_introduced_hard",
                        action="store_true",
                        help="Çıktı kaynakta olmayan bir SERT bastırma kalıbı eklemişse 1 ile çık; bağlamsal aileler yalnızca uyarır (yalnızca --source ile)")
    parser.add_argument("--fail-on-introduced-any", action="store_true",
                        help="Bağlamsal aileler dahil, kaynakta olmayan herhangi bir kalıp eklenmişse 1 ile çık (katı mod)")
    parser.add_argument("--son-okur", action="store_true",
                        help="Metin konuşmayı görmemiş son okura gidecek: konuşma sızıntısı adayları sert sayılır, "
                             "çıktıda bir tane bile varsa 1 ile çık (yanıt e-postası gibi okurun tarafı olduğu yazışmada kullanma)")
    parser.add_argument("--teslim", action="store_true",
                        help="Teslim kapısı: etiketle açılan cümle ya da anons/pazarlama cümlesi varsa cümleleri "
                             "listele ve 1 ile çık; `---` sonrası not ve `>` alıntısı denetlenmez, sızıntı için --son-okur")
    parser.add_argument("--self-test", action="store_true", help="Yerleşik öz sınamayı çalıştır")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return 0
    if args.output is None:
        parser.error("denetlenecek metin dosyası verilmelidir")

    if args.teslim:
        try:
            text = read_text(args.output)
        except (OSError, UnicodeError) as error:
            print(f"Hata: {error}", file=sys.stderr)
            return 2
        gate = teslim_gate(text)
        counts = {key: sum(1 for h in gate if h["category"] == key) for key in (*TESLIM_FAMILIES, "belge_duyurusu")}
        candidates = etiket_adaylari(text)
        single = [] if counts["belge_duyurusu"] else belge_duyurulari(text)
        if args.json:
            print(json.dumps({"teslim": not gate, "sayilar": counts, "bulgular": gate, "etiket_adaylari": candidates,
                              "tek_duyuru": [h["text"] for h in single]},
                             ensure_ascii=False, indent=2))
        else:
            for hit in sorted(gate, key=lambda h: (int(h["paragraph"]) > 0, h["paragraph"], h["sentence"])):
                where = f"P{hit['paragraph']}C{hit['sentence']}" if hit["paragraph"] else "başlık"
                print(f"{where} · {hit['category']} · «{hit['match']}» · {str(hit['text'])[:100]}")
            for text in candidates:
                print(f"uyarı · etiket adayı · {text}")
            for hit in single:
                print(f"uyarı · tek duyuru · {str(hit['text'])[:100]}")
            summary = (f"{counts['etiket']} etiket · {counts['anons']} anons · {counts['belge_duyurusu']} duyuru · "
                       f"{len(candidates) + len(single)} uyarı (engellemez)")
            print(f"Teslim kapısı: {summary} — " + ("TESLİM" if not gate else
                  "TESLİM YOK: işaretli cümlelerin bilgisini doğrudan yaz, etiketi, anonsu ve yinelenen duyuruyu çıkar."))
        return 1 if gate else 0

    try:
        report = analyse(read_text(args.output), son_okur=args.son_okur)
        comparison = None
        if args.source is not None:
            comparison = compare(analyse(read_text(args.source), son_okur=args.son_okur), report)
    except (OSError, UnicodeError) as error:
        print(f"Hata: {error}", file=sys.stderr)
        return 2

    if args.json:
        payload = dict(report)
        if comparison is not None:
            payload["comparison"] = comparison
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_report(str(args.output), report, comparison, str(args.source) if args.source else None)

    if comparison is not None:
        if args.fail_on_introduced_any and comparison["introduced"]:
            return 1
        if args.fail_on_introduced_hard and comparison["introduced_hard"]:
            return 1
    if args.son_okur and report["sizinti"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
