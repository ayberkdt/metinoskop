#!/usr/bin/env python3
"""Metnin ses profili: Türkçede insan ile yapay zekâ metnini ayıran ölçülmüş özellikler.

Usage:
    python scripts/ses-profili.py metin.md --tur haber
    python scripts/ses-profili.py cikti.md --tur akademik --kaynak kaynak.md   # düzenleme sesi hangi yöne taşıdı?
    python scripts/ses-profili.py metin.md --tur blog --json
    python scripts/ses-profili.py --gold                                       # deponun kendi gold'ları
    python scripts/ses-profili.py --olc yontu-derlem/tr                        # tabloyu yeniden üret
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
import hashlib
import importlib.util
import json
import math
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLO = ROOT / "references" / "insan-yz-olcumu.csv"
SOZCUKLER = ROOT / "references" / "insan-yz-sozcukleri.csv"
KAYITLAR = ("akademik", "haber", "blog", "teknik", "hukuk")


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


lint = load("style_lint", "style-lint.py")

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
# Aynı işlevde iki seçenek: modellerin ağır bastığı biçim, karşısındaki biçim.
CIFTLER = (("biçimde", r"\w+ (?:bir )?biçimde", "şekilde", r"\w+ (?:bir )?şekilde"), ("yalnızca", r"yalnızca|yalnız", "sadece", r"sadece"),
           ("kez", r"kez", "kere, defa", r"kere|defa"), ("karşın", r"karşın", "rağmen", r"rağmen"), ("yanıt", r"yanıt\w*", "cevap", r"cevap\w*|cevab\w*"),
           ("koşul", r"koşul\w*", "şart", r"şart\w*"), ("yeniden", r"yeniden", "tekrar", r"tekrar(?!la)\w*"))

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
    "soylem_acilisi": ("söylem belirleyicisiyle açılan cümle", "%", 1, "İlişki öneriler arasında zaten açıksa belirleyiciyi sil.", "Gerçek karşıtlık ve nedeni silme.", "turkce-baglayicilar.md › Yapı seçimi: ek, ilgeç, bağlaç, bağlaçsız"),
    "degil_karsitligi": ("`X değil, Y` karşıtlığı", "1.000 sözcükte", 1, "Okurun gerçekten sandığı şeyi düzeltmiyorsa yalnız Y'yi söyle.", "Gerçek düzeltmeyi silme.", "turkce-oruntuler.md › Olumsuz karşıtlık kalıpları"),
    "asiri_ifade": ("modelin aşırı kullandığı ifadeler", "1.000 sözcükte", 1, "Birikmişse işlevine bak; bulguyu kendi fiiliyle söyle.", "Tek sözcüğü yasaklama ya da eş anlamlısıyla değiştirme.",
                    "insan-yz-olcumu.md › Aşırı kullanılan ifadeler"),
}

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
    ("akademik", "insan"): "içerisinde; ile ilgili; olan; de; da; alanında; bu çalışmada; itibaren; pek; her; ilk; kadar; amaçlanmıştır; birçok; günümüzde; ait; yer alan; önem; "
                           "olması; iyi; diğer; konusu; yapılan; sonucunda; önemli; tüm; biri; üzerinde; bu nedenle; gelen; olup; veya; görülmektedir; uygun; bağlamında; için; "
                           "kendi; oluşan; sahiptir; üzere; hem de",
    ("haber", "insan"): "sonra; tarihinde; tarafından; olduğu; hakkında; yılında; şu; yaptı; ilgili; ayrıca; eski; genel; diğer",
    ("blog", "insan"): "içerisinde; tabi; beraber; bir çok; bulunan; imkanı; çok güzel; güzel bir; ile birlikte; konuda; biz; tarafından; yukarıdaki; olursak; vs; pek; hala; genel; "
                       "bazı; yer alan; diğer; istediğimiz; bir şekilde; sahip; daha önce; konusunda; olması; herhangi; olan; vardır; gerek; aşağıdaki; öncelikle; beri; ilk olarak; "
                       "kullanarak; fakat; bize; uygun; bu durumda; ihtiyaç; biraz daha; ufak; farklı; aslında; daha fazla; olduğu",
    ("teknik", "insan"): "aşağıdaki; olan; çok; bulunmaktadır; bunu; daha fazla; hakkında; iyi; gerekmektedir; herhangi bir; diğer; nasıl; de; da; sahip; ancak; eğer; olması; "
                         "birkaç; kendi; bulunan; tarafından; üzerinde; farklı; kullanarak",
    ("hukuk", "insan"): "ile ilgili; halinde; belirterek; tarafından yapılan; sadece; anılan; bir şekilde; içerisinde; dışında; adına; yer alan; bütün; itibarıyla; gerektiğinde; "
                        "hallerde; olan; şekilde",
}


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def cumleler(text: str) -> list[str]:
    return [s for p in re.split(r"\n+", text) if p.strip() for s in lint.split_sentences(p.strip()) if W.search(s)]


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
    }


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


def profil(text: str, kayit: str, uzunluk: float) -> dict[str, float]:
    parts = [ozellikler(p, kayit) for p in pencereler(text, uzunluk)]
    return {f: statistics.mean(p[f] for p in parts) for f in OZELLIKLER}


def tabloyu_oku() -> dict[str, dict[str, dict[str, float]]]:
    found: dict[str, dict[str, dict[str, float]]] = {k: {} for k in KAYITLAR}
    with TABLO.open(encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle):
            found[r["kayit"]][r["ozellik"]] = {k: float(v) for k, v in r.items() if k not in ("kayit", "ozellik")}
    return found


def ayirt_eder(row: dict[str, float]) -> bool:
    """Fark iki bölmede de aynı yönde, |AUC − 0,5| ≥ 0,1 ve yedi model ailesinin en az beşinde görülüyor."""
    a, b = row["auc_gelistirme"] - 0.5, row["auc_ayrilmis"] - 0.5
    return a * b > 0 and round(min(abs(a), abs(b)), 2) >= 0.1 and row["aile"] >= 5


def degerlendir(values: dict[str, float], kayit: str, tablo: dict) -> list[dict[str, object]]:
    rows = []
    for f, (ad, birim, yon, yap, yapma, kural) in OZELLIKLER.items():
        t = tablo[kayit][f]
        olculen_yon = 1 if t["auc_gelistirme"] > 0.5 else -1
        disinda = values[f] > t["insan_p95"] if yon > 0 else values[f] < t["insan_p5"]
        durum = "ölçüt değil" if not ayirt_eder(t) or olculen_yon != yon else "aralık dışı" if disinda else "aralıkta"
        rows.append({"ozellik": f, "ad": ad, "birim": birim, "deger": round(values[f], 1), "insan": [t["insan_p5"], t["insan_p50"], t["insan_p95"]], "yz": t["yz_p50"],
                     "durum": durum, "yap": yap, "yapma": yapma, "kural": kural})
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


def derlemi_oku(derlem: Path) -> list[dict]:
    csv.field_size_limit(10**9)
    rows = []
    for taraf, klasor in (("insan", "insan"), ("insan", "insan2"), ("insan", "insan-nc"), ("yz", "karsi")):
        with (derlem / klasor / "manifest.tsv").open(encoding="utf-8") as handle:
            for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE):
                if r["register"] in KAYITLAR:
                    key = r.get("prompt") or r["sha256"]
                    rows.append({"taraf": taraf, "kayit": r["register"], "model": r.get("model") or "", "key": key,
                                 "ayrilmis": int(hashlib.sha256(key.encode()).hexdigest(), 16) % 10 < 3, "text": (derlem / klasor / r["path"]).read_text(encoding="utf-8")})
    return rows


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


def olc(derlem: Path, yaz: bool = True) -> int:
    rows = derlemi_oku(derlem)
    uzunluk = {k: statistics.median(len(W.findall(r["text"])) for r in rows if r["kayit"] == k and r["taraf"] == "yz") for k in KAYITLAR}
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
        r["f"] = ozellikler(r["kesik"], r["kayit"])
        r["kor"] = 1000 * len(kor[r["kayit"]].findall(lint.tr_lower(r["kesik"]))) / max(1, len(W.findall(r["kesik"])))
    out = []
    for kayit in KAYITLAR:
        sec = lambda t, **kw: [r for r in rows if r["kayit"] == kayit and r["taraf"] == t and all(r[a] == b for a, b in kw.items())]  # noqa: E731
        modeller = sorted({r["model"] for r in sec("yz")})
        for f in OZELLIKLER:
            deger = lambda group: [r["f"][f] for r in group]  # noqa: E731
            h, y = deger(sec("insan")), deger(sec("yz"))
            olc_deger = deger if f != "asiri_ifade" else (lambda group: [r["kor"] for r in group])
            a = [auc(olc_deger(sec("yz", ayrilmis=x)), olc_deger(sec("insan", ayrilmis=x))) for x in (False, True)]
            aile = [auc(deger(sec("yz", model=m)), h) for m in modeller]
            nums = {"insan_p5": yuzdelik(h, 0.05), "insan_p50": yuzdelik(h, 0.5), "insan_p95": yuzdelik(h, 0.95), "insan_ort": statistics.mean(h), "yz_p50": yuzdelik(y, 0.5), "yz_ort": statistics.mean(y)}
            out.append({"kayit": kayit, "ozellik": f, **{k: f"{v:.1f}" if f != "yuklem_cesidi" else f"{v:.2f}" for k, v in nums.items()}, "auc_gelistirme": f"{a[0]:.2f}", "auc_ayrilmis": f"{a[1]:.2f}",
                        "aile": sum(x > 0.5 if a[0] >= 0.5 else x < 0.5 for x in aile), "uzunluk": f"{uzunluk[kayit]:.0f}", "n_insan": len(h), "n_yz": len(y)})
    if yaz:
        with TABLO.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, list(out[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(out)
    print("özellik | " + " | ".join(KAYITLAR) + "   (insan→yz ortalama, AUC geliştirme/ayrılmış, model ailesi)")
    for f in OZELLIKLER:
        cells = [next(o for o in out if o["kayit"] == k and o["ozellik"] == f) for k in KAYITLAR]
        print(f"{f} | " + " | ".join(f"{c['insan_ort']}→{c['yz_ort']} {c['auc_gelistirme']}/{c['auc_ayrilmis']}({c['aile']})" for c in cells))
    # Aralık geliştirme bölmesinde kurulur, işaret oranı ayrılmış bölmede sayılır.
    print("\nAyrılmış bölmede aralık dışı özellik sayısı (aralık yalnız geliştirme bölmesinden)")
    for kayit in KAYITLAR:
        t = {f: next(o for o in out if o["kayit"] == kayit and o["ozellik"] == f) for f in OZELLIKLER}
        kullan = [f for f in OZELLIKLER if ayirt_eder({k: float(v) for k, v in t[f].items() if k not in ("kayit", "ozellik")}) and (float(t[f]["auc_gelistirme"]) > 0.5) == (OZELLIKLER[f][2] > 0)]
        for r in rows:
            r["g"] = {**r["f"], "asiri_ifade": r["kor"]}
        dev = [r["g"] for r in rows if r["kayit"] == kayit and r["taraf"] == "insan" and not r["ayrilmis"]]
        sinir = {f: yuzdelik([d[f] for d in dev], 0.95 if OZELLIKLER[f][2] > 0 else 0.05) for f in kullan}
        say = {}
        for taraf in ("insan", "yz"):
            counts = [sum(r["g"][f] > sinir[f] if OZELLIKLER[f][2] > 0 else r["g"][f] < sinir[f] for f in kullan) for r in rows if r["kayit"] == kayit and r["taraf"] == taraf and r["ayrilmis"]]
            say[taraf] = f"{taraf}: ort. {statistics.mean(counts):.1f}, ≥2 %{100 * sum(c >= 2 for c in counts) / len(counts):.0f}, ≥3 %{100 * sum(c >= 3 for c in counts) / len(counts):.0f} (n={len(counts)})"
        print(f"  {kayit} ({len(kullan)} özellik): {say['insan']} | {say['yz']}")
    print("\nAynı işlevde iki biçim: ilk biçimin payı, insan→yz")
    for ad, a, karsi, b in CIFTLER:
        cells = []
        for kayit in (*KAYITLAR, None):
            shares = []
            for taraf in ("insan", "yz"):
                low = "\n".join(lint.tr_lower(KOD.sub(" ", r["text"])) for r in rows if r["taraf"] == taraf and kayit in (None, r["kayit"]))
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
    print(f"{len(kaynak)} dönüşüm vakası, kaynak → gold (birleşik oran)")
    for f, (ad, birim, yon, *_rest) in OZELLIKLER.items():
        a, b = values[0][f], values[1][f]
        fark = (b - a) * yon
        print(f"  {ad} ({birim}): {a:.1f} → {b:.1f}" + ("  · yapay zekâ yönünde" if fark > 0.1 * max(a, 1) else "  · insan yönünde" if fark < -0.1 * max(a, 1) else ""))
    for ad, a, karsi, b in CIFTLER:
        cells = []
        for texts in (kaynak, cikti):
            low = lint.tr_lower("\n".join(texts))
            cells.append("/".join(str(len(re.findall(rf"(?<!\w)(?:{p})(?!\w)", low))) for p in (a, b)))
        print(f"  {ad} / {karsi}: {cells[0]} → {cells[1]}")
    return 0


# --------------------------------------------------------------------------- #

def yazdir(rows: list[dict[str, object]], onceki: dict[str, float] | None, tam: bool) -> None:
    sayi = lambda x: f"{x:.1f}".replace(".", ",")  # noqa: E731
    disari = [r for r in rows if r["durum"] == "aralık dışı"]
    print(f"Aynı türdeki insan metinlerinin P5–P95 aralığı dışında kalan özellik: {len(disari)}")
    for r in rows:
        p5, p50, p95 = r["insan"]  # type: ignore[misc]
        if r["durum"] == "ölçüt değil" and not tam:
            continue
        isaret = "!" if r["durum"] == "aralık dışı" else " "
        once = ""
        if onceki is not None:
            fark = (float(r["deger"]) - onceki[str(r["ozellik"])]) * OZELLIKLER[str(r["ozellik"])][2]  # type: ignore[arg-type]
            once = f"; kaynak {sayi(onceki[str(r['ozellik'])])}" + (" (düzenleme yapay zekâ yönüne taşıdı)" if fark > 0.25 * max(1.0, p95 - p5) else "")
        print(f"{isaret} {r['ad']}: {sayi(r['deger'])} {r['birim']} — insan {sayi(p5)}–{sayi(p95)} (ortanca {sayi(p50)}), yapay ortanca {sayi(r['yz'])}{once}" + (" [bu türde ölçüt değil]" if r["durum"] == "ölçüt değil" else ""))
        if isaret == "!":
            print(f"    yap: {r['yap']}\n    yapma: {r['yapma']}\n    kural: references/{r['kural']}")
    print("Bu profil yazarın kim olduğunu söylemez. Her özellikte insan metinlerinin yaklaşık yirmide biri aralığın dışındadır. İşaret, bölümü yeniden okuma çağrısıdır.")


def self_test() -> None:
    tablo = tabloyu_oku()
    for kayit in KAYITLAR:
        assert set(tablo[kayit]) == set(OZELLIKLER), f"{kayit}: tablo ve özellik listesi ayrışmış"
        for f, t in tablo[kayit].items():
            assert t["insan_p5"] <= t["insan_p50"] <= t["insan_p95"], (kayit, f)
            assert 0 <= t["auc_gelistirme"] <= 1 and 0 <= t["aile"] <= 7 and t["n_insan"] >= 60, (kayit, f)
        assert len(asiri_ifadeler(kayit)) >= 5, kayit
    assert ayirt_eder(tablo["haber"]["kok_yineleme"]) and tablo["haber"]["kok_yineleme"]["auc_gelistirme"] < 0.3
    for *_x, kural in OZELLIKLER.values():
        dosya, baslik = kural.split(" › ")
        assert re.search(rf"(?m)^#+ {re.escape(baslik)}$", (ROOT / "references" / dosya).read_text(encoding="utf-8")), kural
    v = ozellikler("Şirket maliyeti düşürdü, süreyi kısalttı ve hatayı azalttı; ekip ölçüm yaptı. Bu bir hata değil, tercih. Ayrıca ekip analiz yoluyla karar verdi.", "blog")
    assert v["noktali_virgul"] > 0 and v["degil_karsitligi"] > 0 and v["iyla"] > 0 and v["soylem_acilisi"] > 0
    assert ozellikler("Hız, maliyet ve kalite ölçüldü.", "blog")["uclu"] > 0 and ozellikler("Hız ve maliyet ölçüldü.", "blog")["uclu"] == 0
    assert ozellikler("Sensör ölçtü. Sensör durdu. Sensör yeniden başladı.", "blog")["kok_yineleme"] > ozellikler("Sensör ölçtü. Aygıt durdu. Cihaz yeniden başladı.", "blog")["kok_yineleme"]
    assert auc([2, 3], [0, 1]) == 1 and auc([1], [1]) == 0.5 and yuzdelik([0, 10], 0.5) == 5
    uzun = "Bu cümle altı sözcükten oluşan örnek metindir. " * 100
    assert len(pencereler(uzun, 140)) == 5, len(pencereler(uzun, 140))
    print("Ses profili öz sınaması geçti.")


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Metnin ses profili", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=(__doc__ or "").split("Usage:")[1])
    parser.add_argument("metin", nargs="?", type=Path)
    parser.add_argument("--tur", choices=KAYITLAR, help="karşılaştırma yapılacak metin türü")
    parser.add_argument("--kaynak", type=Path, help="düzenlemeden önceki metin")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--tam", action="store_true", help="bu türde ölçüt olmayan özellikleri de göster")
    parser.add_argument("--olc", type=Path, metavar="DERLEM", help="yontu-derlem/tr klasöründen tabloyu yeniden üret")
    parser.add_argument("--bagimsiz", type=Path, metavar="CSV", help="MAiDE-up all_data.csv ile bağımsız sınama")
    parser.add_argument("--gold", action="store_true", help="deponun dönüşüm gold'larını kaynaklarıyla karşılaştır")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.olc:
        return olc(args.olc)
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
    if n < 0.6 * uzunluk:
        print(f"Metin {n} sözcük; {args.tur} profili en az {0.6 * uzunluk:.0f} sözcük ister. Kısa metinde oranlar tek cümleyle değişir.")
        return 0
    rows = degerlendir(profil(text, args.tur, uzunluk), args.tur, tablo)
    onceki = profil(args.kaynak.read_text(encoding="utf-8"), args.tur, uzunluk) if args.kaynak else None
    if args.json:
        print(json.dumps({"tur": args.tur, "sozcuk": n, "ozellikler": rows, "kaynak": onceki}, ensure_ascii=False, indent=1))
    else:
        yazdir(rows, onceki, args.tam)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:  # `| head` borusu kapandı
        sys.stderr.close()
