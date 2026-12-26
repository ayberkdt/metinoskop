"""Türetim ve terim katmanı: sözcüğün yapısı, sözcük ailesi, yapım ekleri, yabancı ögeler, yerleşik terim ve terim adayı.

`scripts/sozluk.py` bu modülün komut satırıdır:

    python scripts/sozluk.py yapi sürdürülebilirlik       # taban ve ek zinciri
    python scripts/sozluk.py aile ölçmek                  # aynı kökten sözcükler, kullanım sayısıyla
    python scripts/sozluk.py ekler --kavram araç          # işleve göre yapım ekleri, ölçülmüş işleklikle
    python scripts/sozluk.py oge -ization                 # yabancı ögenin Türkçedeki yolu, gerçek seçim oranıyla
    python scripts/sozluk.py terim "remote sensing"       # Türkiye'deki araştırmacıların yazdığı karşılık
    python scripts/sozluk.py turet yakınsamak --kavram özellik

Yerleşik terim türetilmişten önce gelir. `turet` öneri üretir, terim ilan etmez (references/terim-turetme.md).
Veri: `sozluk/veri/{turetim,terimler}.tsv.gz`, `ekler.csv`, `ogeler.csv`. Yalnız standart kitaplık kullanılır.
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from typing import NamedTuple

import sozluk as S

# Tek heceli olduğu hâlde geniş zamanda -Ir alan eylemler.
IR_ALAN = S.IR_ALAN
# Birleşik adın iyeliğini düşürerek alan ekler: sözdizimi → sözdizimsel, yerçekimi → yerçekimli.
IYELIK_DUSUREN = frozenset({"sAl", "lI", "sIz", "CI", "lIk"})
SERTLES = {"ğ": "k", "b": "p", "c": "ç", "d": "t"}
KAVRAMLAR = {
    "işlem": "iş ya da sürecin adı", "sonuç": "işin ürünü, birimi", "araç": "aygıt, yazılım, düzenek", "yapan": "işi yapan kişi ya da etken",
    "özellik": "ölçülebilir ya da soyut nitelik adı", "nitelik": "durum bildiren sıfat", "yatkın": "eğilim ya da yapılabilirlik sıfatı", "yoksun": "yokluk ya da olumsuzluk",
    "ilgi": "-le ilgili sıfatı", "benzer": "andıran", "ortak": "paylaşan, eş", "küçük": "küçük birim, parça", "öğreti": "akım, görüş, uğraş", "yer": "yer, ortam",
    "tarz": "gerçekleşme biçimi", "topluluk": "küme, sınıf, aile", "kılma": "o duruma getirme eylemi", "olma": "o duruma gelme eylemi",
}
# Kalıpta tek ek gibi işleyen iki çatı: biçimi taban seçer (`çöz-ül-`, `oku-n-`; `dön-dür-`, `yakınsa-t-`).
ETTIRGENLER = frozenset({"DIr", "t", "(I)r", "(A)r2"})
EDILGENLER = frozenset({"çatı-(I)l", "çatı-(I)n"})
# Ağda bağı kurulamayan ettirgenler.
OZEL_ETTIRGEN = {"öğren": "öğret", "gör": "göster", "gel": "getir"}
ISLEKLIK = ("kapalı", "yarı açık", "açık")
# terimler.tsv.gz › alan kodları
ALANLAR = {"s": "sağlık", "y": "yaşam ve tarım", "k": "kimya ve malzeme", "f": "fizik ve gök bilimi", "m": "matematik ve istatistik", "b": "bilişim", "h": "mühendislik", "r": "yer bilimleri",
           "e": "eğitim", "i": "iktisat ve işletme", "u": "hukuk ve siyaset", "t": "toplum ve ruh bilimi", "z": "beşerî bilimler"}


# --------------------------------------------------------------------------- #
# Biçim: tabandan türemiş gövdeye. Tarayıcı kopyası sozluk/web/sablon.html içindedir.
# --------------------------------------------------------------------------- #

def son_unlu(kok: str) -> str:
    return next((c for c in reversed(kok) if c in S.UNLULER), "e")


def mastar(govde: str) -> str:
    return govde + ("mak" if son_unlu(govde) in S.KALIN else "mek")


def govde(eylem: str) -> str:
    return re.sub(r"(?:m[ae]k|-)$", "", eylem)


def ozellikler(kok: str, eylem: bool) -> set[str]:
    return S.kok_ozellikleri().get(mastar(kok) if eylem else kok, (set(), set()))[1]


def kisa_baglanir(kok: str, ek: str) -> bool:
    """Bağlayıcı ünlüyü almayan taban: çıkar-t, inan-ç, beklen-ti, belir-ti."""
    cok_heceli = S.hece(kok) > 1
    return (ek == "t" and cok_heceli and kok[-1] in "lr") or (ek == "(I)nç" and kok[-1] == "n") or (ek == "(I)ntI" and cok_heceli and kok[-1] in "nlr")


@lru_cache(maxsize=None)
def ek_dizini() -> dict[str, dict[str, str]]:
    return {r["id"]: r for r in S.tablo("ekler.csv")}


def edilgen(kok: str) -> str:
    """`oku` → `okun`, `böl` → `bölün`, `ayır` → `ayrıl`."""
    return ekle(kok, "çatı-(I)n" if kok[-1] in S.UNLULER + "l" else "çatı-(I)l", True)


def ettirgen(kok: str) -> str:
    """`dön` → `döndür`, `yakınsa` → `yakınsat`, `uç` → `uçur`: önce ağdaki biçim, yoksa kurallı olanı.

    Çok heceli ve ünlüyle, `l` ya da `r` ile biten eyleme `-t`, ötekilere `-DIr` gelir."""
    if kok in OZEL_ETTIRGEN:
        return OZEL_ETTIRGEN[kok]
    m = mastar(kok)
    if var := [r for r in cocuklar().get(m, ()) if r["ek"] in ETTIRGENLER and r["taban"] == m]:
        return govde(max(var, key=lambda r: int(r["sayi"] or 0))["sozcuk"])
    return ekle(kok, "t" if S.hece(kok) > 1 and kok[-1] in S.UNLULER + "lr" else "DIr", True)


def ekle(kok: str, ek: str, eylem: bool, sifat: bool = False) -> str:
    """Yapım ekli gövde: `ekle('çöz', '(y)IcI', True)` → `çözücü`, `ekle('sözdizimi', 'sAl', False)` → `sözdizimsel`.

    Eylemde kök gövdedir (`çöz`). Çıktı da eylemse gövde döner (`sayısallaştır`). `çatı` tabanın edilgeni, `ettirgen` ettirgenidir."""
    if ek in ("çatı", "ettirgen"):
        return edilgen(kok) if ek == "çatı" else ettirgen(kok)
    r = ek_dizini()[ek]
    arketip, dusurur = r["arketip"], r["govde"] == "düşürür"
    oz = ozellikler(kok, eylem)
    if not eylem and ek in IYELIK_DUSUREN and "birleşik iyelik" in oz and not kok.endswith("başı"):  # zeytinyağlı ama yüzbaşılık
        kok = S.iyeliksiz(kok)
        oz = ozellikler(kok, eylem)
    unluyle = kok[-1] in S.UNLULER
    if arketip == "(X)r":
        son = "r" if unluyle else "Ar" if (S.hece(kok) == 1 and kok not in IR_ALAN) or "geniş zaman -Ar" in oz else "Ir"
    elif m := re.match(r"\((\w)\)(.*)", arketip):
        bag, son = m.groups()
        if bag in "IA":
            kisa = kisa_baglanir(kok, ek)
            son = ("" if unluyle or kisa else bag) + son
            if kisa and ek in ("(I)nç", "(I)ntI"):
                son = son[1:]
        else:
            son = (bag if unluyle else "") + son
    else:
        son = arketip[1:] if unluyle and arketip == "Am" else arketip
    yeni = kok
    if not eylem and sifat and kok.endswith("k") and S.hece(kok) > 1 and ek in ("CIk", "eylem-(A)l"):  # küçük → küçücük, yüksek → yüksel-
        yeni, son = kok[:-1], "l" if ek == "eylem-(A)l" else son
    elif son and son[0] in "AI" and not unluyle:
        if not eylem:
            yeni = S.unlu_onu_govde(kok)
        else:
            if "yumuşama" in oz and yeni.endswith("t"):  # git- → gidiş
                yeni = yeni[:-1] + "d"
            if dusurur and "ünlü düşmesi" in oz:  # ayır- → ayrım ama ayırıcı
                yeni = yeni[:-2] + yeni[-1]
    ince, yuvarlak = son_unlu(kok) not in S.KALIN or "ince ek" in oz, son_unlu(kok) in S.YUVARLAK
    out = yeni
    for c in son:
        if c == "A":
            c = "e" if ince else "a"
            ince, yuvarlak = c == "e", False
        elif c == "I":
            c = ("ü" if yuvarlak else "i") if ince else ("u" if yuvarlak else "ı")
        elif c in "DCG":
            c = {"D": "dt", "C": "cç", "G": "gk"}[c][out[-1] in S.SERT]
        elif c in S.UNLULER:
            ince, yuvarlak = c not in S.KALIN, c in S.YUVARLAK
        out += c
    return out


# --------------------------------------------------------------------------- #
# Sözcük ağı
# --------------------------------------------------------------------------- #

@lru_cache(maxsize=None)
def ag() -> dict[str, list[dict[str, str]]]:
    found: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in S.tablo("turetim.tsv.gz"):
        found[r["sozcuk"]].append(r)
    return found


@lru_cache(maxsize=None)
def cocuklar() -> dict[str, list[dict[str, str]]]:
    found: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in S.tablo("turetim.tsv.gz"):
        found[r["taban"]].append(r)
        if r["ikinci"] and r["ikinci"] != r["taban"]:
            found[r["ikinci"]].append(r)
    return found


def bilinen(sozcuk: str) -> bool:
    return bool(sozcuk in ag() or sozcuk in S.kok_ozellikleri() or sozcuk in S.dizin_madde())


def sayi(sozcuk: str) -> int:
    from kullanim import toplam
    return toplam(sozcuk)


def madde_bul(sozcuk: str) -> str:
    """Aranan biçimin ağdaki ya da sözlükteki maddesi: `sürdürülebilirliğin` → `sürdürülebilirlik`."""
    low = S.tr_lower(sozcuk.strip())
    if bilinen(low):
        return low
    if low.endswith("-") and bilinen(mastar(low[:-1])):
        return mastar(low[:-1])
    if re.fullmatch(r"\w+", low) and bilinen(mastar(low)):
        return mastar(low)
    adaylar = [m for m, ek in S.cozumle(low) if ek or m == low]
    # ağda duran daha uzun gövde (kararlılığın → kararlılık) çözümlemenin kısa kökünden önce gelir
    for i in range(len(low), 3, -1):
        for g in {low[:i], low[: i - 1] + SERTLES.get(low[i - 1], low[i - 1])}:
            if g in ag() and len(g) >= 4 and S.AD_RE.fullmatch(low[i:]) and any(r["tur"] != "eylem" for r in ag()[g]):
                return g
    return adaylar[0] if adaylar else low


def yapi(sozcuk: str, derinlik: int = 9) -> list[dict[str, str]]:
    """Dıştan içe türetme adımları; ilk öge sözcüğün kendisidir."""
    zincir, gorulen, cur = [], set(), madde_bul(sozcuk)
    while cur in ag() and cur not in gorulen and len(zincir) < derinlik:
        gorulen.add(cur)
        r = max(ag()[cur], key=lambda x: (x["ek"] != "+", x["dayanak"] == "köken"))
        zincir.append(r)
        cur = r["taban"]
    return zincir


def ac(sozcuk: str, derinlik: int = 3) -> list[tuple[str, str]]:
    """Sözlükte olmayan sözcüğün bilinen tabana dek çözümü: `yönelimsellik` → [(yönelimsel, -lIk), (yönelim, -sAl)]."""
    for ek in ("lIk", "sAl", "lI", "sIz", "CI", "(y)IcI", "(y)AbIlIr", "mA", "(y)Iş", "(I)m", "lAştIr", "lAş", "lAn", "lA"):
        eylem = "eylem" in ek_dizini()[ek]["taban"].split("; ")
        for j in range(len(sozcuk) - 1, 1, -1):
            for b in {sozcuk[:j], sozcuk[: j - 1] + SERTLES.get(sozcuk[j - 1], sozcuk[j - 1])}:
                if not S.hece(b) or ekle(b, ek, eylem) != sozcuk:
                    continue
                if bilinen(mastar(b) if eylem else b):
                    return [(mastar(b) if eylem else b, ek)]
                if derinlik > 1 and (alt := ac(b, derinlik - 1)):
                    return [(mastar(b) if eylem else b, ek), *alt]
    return []


def yeni_yapi(sozcuk: str) -> str:
    """`denetle` için kısa açıklama: hangi tabandan, hangi eklerle kurulmuş."""
    z = ac(sozcuk)
    return " + ".join([z[-1][0], *(gosterim(ek) for _b, ek in reversed(z))]) + ": derlemde tanığı yok" if z else ""


def kok_bul(sozcuk: str) -> str:
    z = yapi(sozcuk)
    while z and z[-1]["ek"] == "+":  # birleşik sözcüğün ailesi birleşiğin kendisinden başlar
        z.pop()
    return z[-1]["taban"] if z else madde_bul(sozcuk)


def aile(sozcuk: str, sinir: int = 400) -> tuple[str, list[tuple[int, dict[str, str]]], list[dict[str, str]]]:
    """(kök, [(derinlik, kayıt)], birleşikler): aynı kökten türeyenler ağaç sırasında, kökü taşıyan birleşikler ayrı."""
    kok = kok_bul(sozcuk)
    out: list[tuple[int, dict[str, str]]] = []
    birlesik: list[dict[str, str]] = []
    gorulen = {kok}

    def gez(m: str, d: int) -> None:
        for r in sorted(cocuklar().get(m, ()), key=lambda r: (-int(r["sayi"] or 0), r["sozcuk"])):
            if r["sozcuk"] in gorulen or len(out) >= sinir or d > 8:
                continue
            gorulen.add(r["sozcuk"])
            if r["ek"] == "+":
                birlesik.append(r)
                continue
            out.append((d, r))
            gez(r["sozcuk"], d + 1)

    gez(kok, 1)
    return kok, out, birlesik


# --------------------------------------------------------------------------- #
# Yerleşik terim
# --------------------------------------------------------------------------- #

DURAK = frozenset("a an the of and in on for to with by from as at or".split())


EN_KATLA = str.maketrans({"ı": "i", "ø": "o", "ł": "l", "đ": "d", "ß": "ss", "æ": "ae", "œ": "oe"})


def en_anahtar(text: str) -> str:
    """`Behçet's disease` → `behcet s disease`: şapka ve çengel düşer, harf düşmez."""
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower().translate(EN_KATLA)
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def tekil(w: str) -> str:
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and re.search(r"(?:ss|sh|ch|x|z|cus)es$", w):
        return w[:-2]
    return w[:-1] if len(w) > 3 and w.endswith("s") and not re.search(r"(?:ss|us|is|ics)$", w) else w


def en_kok(text: str) -> str:
    return " ".join(tekil(w) for w in en_anahtar(text).split())


@lru_cache(maxsize=None)
def terim_dizini() -> tuple[dict[str, list[dict[str, str]]], dict[str, list[dict[str, str]]], dict[str, list[dict[str, str]]]]:
    """İngilizce anahtar, Türkçe anahtar ve İngilizce baş sözcük dizinleri."""
    en: dict[str, list[dict[str, str]]] = defaultdict(list)
    tr: dict[str, list[dict[str, str]]] = defaultdict(list)
    bas: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in [*S.yerel_terimler(), *S.tablo("terimler.tsv.gz")]:
        k = en_kok(r["en"])
        en[k].append(r)
        tr[S.tr_lower(r["tr"])].append(r)
        if " " in k:
            bas[k.split()[-1]].append(r)
    return en, tr, bas


def derlem_tanigi(r: dict[str, str]) -> int:
    """Uzay ve havacılık terimlerinde Türkçe biçimin derlemdeki sayısı (`m43`). İngilizcesiyle eşlenmemiş tanıktır."""
    m = re.search(r"m(\d+)$", r["kaynak"]) if not r["kaynak"].startswith("yerel") else None
    return int(m[1]) if m else 0


def kanit(r: dict[str, str]) -> tuple[int, int]:
    """Sıralama ölçüsü: iki dilli anahtar sözcükte ve koşut tez cümlelerinde görülme sayısı. Kullanıcının kendi listesi hepsinden önce gelir."""
    m, t = int(r["makale"] or 0), int(r["tez"] or 0)
    return 3 * m + t + derlem_tanigi(r) // 2 + (1_000_000 if r["kaynak"].startswith("yerel") else 0), -len(r["tr"])


@lru_cache(maxsize=None)
def bitisik() -> dict[str, str]:
    """Boşluksuz yazımdan dizindeki yazıma. `take-off`, `take off` ve `takeoff` aynı terimdir, kanıtı çok olan yazım kalır."""
    en = terim_dizini()[0]
    guc = {k: max(kanit(r)[0] for r in rows) for k, rows in en.items()}
    out: dict[str, str] = {}
    for k in en:
        b = k.replace(" ", "")
        if b not in out or guc[k] > guc[out[b]] or guc[k] == guc[out[b]] and k < out[b]:
            out[b] = k
    return out


def dizin_yazimi(key: str) -> str:
    return key if key in terim_dizini()[0] else bitisik().get(key.replace(" ", ""), key)


def alan_oku(kod: str) -> list[tuple[str, int]]:
    return [(ALANLAR[x[0]], int(x[1:])) for x in kod.split()]


def terim(ifade: str) -> dict[str, object]:
    en, tr, bas = terim_dizini()
    key, low = dizin_yazimi(en_kok(ifade)), S.tr_lower(ifade.strip())
    tam = sorted(en.get(key, []), key=kanit, reverse=True)
    turkceden = sorted(tr.get(low, []), key=kanit, reverse=True)
    if tam and turkceden and not set(low) <= set("abcdefghijklmnopqrstuvwxyz -"):  # Türkçe harfli arama Türkçedir
        tam = []
    out: dict[str, object] = {"aranan": ifade, "tam": tam, "turkceden": turkceden, "kavramdaslar": [], "ornekseme": [], "ogeler": {}, "tamlamalar": [], "yabanci_oge": []}
    if turkceden and not tam:  # aynı İngilizce terimin öteki Türkçe karşılıkları
        for r in turkceden[:3]:
            out["kavramdaslar"].append((r["en"], sorted(en[en_kok(r["en"])], key=kanit, reverse=True)[:6]))  # type: ignore[attr-defined]
        return out
    words = key.split()
    if len(words) > 1:
        out["ornekseme"] = sorted((r for r in bas.get(words[-1], []) if r not in tam), key=kanit, reverse=True)[:12]
        if not tam or kanit(tam[0])[0] < 3:  # tanığı bir iki cümleyse parçalardan kurulanlar da gösterilir
            out["ogeler"] = {w: list({r["tr"]: r for r in reversed(sorted(en.get(w, []), key=kanit, reverse=True))}.values())[::-1][:4] for w in words if w not in DURAK}
            out["tamlamalar"] = tamla(ifade, key if tam else "")
    elif words:
        out["ornekseme"] = sorted(bas.get(words[0], []), key=kanit, reverse=True)[:8]
        out["yabanci_oge"] = oge_bul(words[0])[:2]
    return out


# Ön ek ancak kalan parça da İngilizce bir sözcükse ön ektir: `disorder` evet, `definition` hayır. Kalanı rastlantıyla sözcük olanlar elle elenir: `de-termination`.
SERBEST_ON = ("anti-", "bi-", "cross-", "de-", "ex-", "hyper-", "sub-", "in-", "inter-", "mal-", "multi-", "post-", "pre-", "semi-")
ON_EK_DEGIL = frozenset("""
    determination determine determining design insect insecticide understand understanding undertake undergo underneath disease disaster discourse discount display dispose
    distress device devote dilute income indent instance install instant transport transform transformation transformer transformational transaction transparent transparency
    transplant transplantation transmission transcript overall overcome mistake multiply counterpart bishop postman despite detail deposit superpose antique discipline
    discover discovery discuss discussion disposition deposition demand decline define delight deliver department depart depend deport derive describe despair detach detain
    dismiss dispatch disport distant distill
""".split())


@lru_cache(maxsize=None)
def en_sozcukler() -> frozenset[str]:
    return frozenset(w for k in terim_dizini()[0] for w in k.split())


def on_ekli(r: dict[str, str], low: str, m: re.Match[str]) -> bool:
    if r["konum"] != "ön" or not r["id"].startswith(SERBEST_ON):
        return True
    ekler_ = [x.strip(" -") for x in r["id"].split(",")]
    on = m.group(1) if m.lastindex and m.group(1) in ekler_ else max((x for x in ekler_ if low.startswith(x)), key=len, default="")
    kalan = low[len(on):].strip("-")
    if tekil(low) not in en_sozcukler():  # tabloda bulunmayan sözcükte ön ek ipucu olarak kalır: `detumbling`
        return bool(on)
    return bool(on) and tekil(low) not in ON_EK_DEGIL and tekil(kalan) in en_sozcukler()


def oge_bul(ifade: str) -> list[dict[str, str]]:
    """Yabancı öge adıyla (`-able`, `inter-`) ya da ögeyi taşıyan sözcükle (`interoperability`) kayıt bulur."""
    low = ifade.strip().lower()
    rows = S.tablo("ogeler.csv")
    cekirdek = low.strip("-")
    dogrudan = [r for r in rows if cekirdek and cekirdek in {x.strip().strip("-") for x in r["id"].split(",")} and ("-" not in low or low.startswith("-") == (r["konum"] == "son"))]
    if dogrudan or low.startswith("-") or low.endswith("-"):
        return dogrudan
    hit = [(m, r) for r in rows if (m := re.search(r["rx"], low)) and on_ekli(r, low, m)]
    return [r for _m, r in sorted(hit, key=lambda x: -len(x[0].group(0)))]  # en uzun eşleşme önce: interoperability → -ability, inter-


# --------------------------------------------------------------------------- #
# Tamlama: bütünü tanıksız çok sözcüklü terim, parçalarının yerleşik karşılıklarından kurulur
# --------------------------------------------------------------------------- #

EN_SONEKLER = ("ive", "ic", "al", "ous", "ar", "ary", "ed", "ing", "able", "ible", "less", "ant", "ent", "ate", "tion", "ity", "ness")


def en_sonek(w: str) -> str:
    return next((x for x in EN_SONEKLER if w.endswith(x) and len(w) > len(x) + 2), "-")


@lru_cache(maxsize=None)
def niteleyen() -> tuple[dict[str, list[int]], dict[tuple[str, str, str], int]]:
    """Eşdizim tablosundan: sözcük önündeki ada sıfat olarak mı, tamlayan olarak mı geliyor ve hangi başla kaç kez."""
    from kullanim import ciftler
    pay: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    cift: dict[tuple[str, str, str], int] = {}
    for a, rows in ciftler()[0].items():
        for r in rows:
            if r["iliski"] in ("sıfat", "tamlama"):
                pay[a][r["iliski"] == "tamlama"] += int(r["sayi"])
                cift[a, r["b"], r["iliski"]] = int(r["sayi"])
    return pay, cift


def niteleme_turu(sozcuk: str) -> str:
    """`S` sıfat, `A` ad, `B` ikisi de; derlemde az geçen sözcükte sözlükteki türe göre `s` ya da `a`."""
    s, t = niteleyen()[0].get(sozcuk, (0, 0))
    if s + t >= 20:
        return "S" if s >= 4 * t else "A" if t >= 4 * s else "B"
    return "s" if not re.search(r"m[ae]k$", sozcuk) and taban_turu(sozcuk, taban_coz(sozcuk)[2]) == "sıfat" else "a"


@lru_cache(maxsize=None)
def iyelik_sayimi() -> dict[tuple[str, str, str], tuple[int, int]]:
    return {(r["tur"], r["en_sonek"], r["bas"]): (int(r["iyelik"]), int(r["yalin"])) for r in S.tablo("tamlama.csv")}


def iyelik_payi(tamlayan: str, en: str, bas: str) -> float:
    """Baş sözcük iyelik eki alır mı? `kontrol grubu` ama `ağır metal`, `veri toplama`. Pay 34 bin iki sözcüklü terimden sayıldı."""
    C, tur, eylemlik = iyelik_sayimi(), niteleme_turu(tamlayan), "mA" if re.search(r"m[ae]$", bas) and bas in ag() else "-"
    p = 0.5
    for anahtar, agirlik in (((tur, "*", "*"), 2), ((tur, "*", eylemlik), 8), ((tur, en_sonek(en), eylemlik), 8)):
        var, yok = C.get(anahtar, (0, 0))
        p = (var + agirlik * p) / (var + yok + agirlik)
    return p


@lru_cache(maxsize=None)
def iyelikli(bas: str) -> str:
    return S.ekle(bas, "(s)I")


@lru_cache(maxsize=None)
def tamlanan_mi(sozcuk: str) -> bool:
    """Tamlamanın iyelik eki almış başı mı? `ağı`, `yöntemi`, `tayini` evet, `mantık` hayır."""
    return any(m != sozcuk and iyelikli(m) == sozcuk for m, _ek in S.cozumle(sozcuk, 6))


@lru_cache(maxsize=None)
def yalin_bas(sozcuk: str) -> str:
    """İyelik ekli başın yalını: `kontrolü` → `kontrol`. Ekli değilse boş döner."""
    return next((m for m, _ek in S.cozumle(sozcuk, 6) if m != sozcuk and iyelikli(m) == sozcuk), "")


def ic_payi(bas: str) -> float:
    """Tamlama başka bir adın önüne gelince kendi iyelik eki kalır mı? `tedarik zinciri yönetimi` ama `kalite kontrol sistemi`. Karar başın sözcüğüne bağlıdır."""
    C = iyelik_sayimi()
    var, yok = C.get(("Z", "*", "*"), (1, 1))
    p = var / (var + yok)
    var, yok = C.get(("Z", "*", bas), (0, 0))
    return (var + 3 * p) / (var + yok + 3)


def eylem_kokleri(w: str) -> list[str]:
    """`keeping` → keep, `sensing` → sense, `planning` → plan: tabloda bulunmayan `-ing`li başın eylemi."""
    g = w[:-3] if w.endswith("ing") and len(w) > 5 else ""
    return [x for x in (g, g + "e", g[:-1] if g[-2:-1] == g[-1:] else "") if x] if g else []


def karsiliklar(key: str, gizli: str = "") -> list[tuple[str, float, dict[str, int], bool]]:
    """(karşılık, payının logaritması, alanları, son sözcüğü iyelikli mi). `gizli` sınamada saklanan terimdir."""
    en, key = terim_dizini()[0], dizin_yazimi(key)
    if key == gizli:
        return []
    adaylar = [(r["tr"], kanit(r)[0], r) for r in en.get(key, ()) if not re.search(r"m[ae]k$", r["tr"]) and "." not in r["tr"]]
    if not adaylar:  # station keeping: `keep` → tutmak → tutma
        adaylar = [(ekle(govde(r["tr"]), "mA", True), kanit(r)[0], r) for e in eylem_kokleri(key) for r in en.get(e, ()) if re.fullmatch(r"\w+m[ae]k", r["tr"])]
    adaylar = sorted(adaylar, key=lambda x: (-x[1], len(x[0])))[:6]
    toplam = sum(k + 0.5 for _s, k, _r in adaylar)
    return [(s, math.log((k + 0.5) / toplam), {a[0]: int(a[1:]) for a in r["alan"].split()}, " " in s and tamlanan_mi(s.split()[-1])) for s, k, r in adaylar]


def alan_uyumu(a: dict[str, int], b: dict[str, int]) -> float:
    """İki parçanın ağır bastığı alanlar örtüşüyor mu? `low thrust`ta `itki` (mühendislik) `bindirme`den (yer bilimleri) öne geçer."""
    if not a or not b:
        return 0.0
    ortak = sum(min(a[k], b[k]) for k in a.keys() & b.keys())
    return 0.4 if ortak >= 15 else 0.0 if ortak else -0.4


class Parca(NamedTuple):
    bicim: str
    yalin: str  # iyelik eki sayılmadan: `vekil modeli` ile `vekil model` aynı adaydır
    puan: float
    sayi: int
    alan: dict[str, int]
    iyelikli: bool
    tanikli: bool
    nite: bool = False  # `zamana bağlı`, `çevre dostu`: ardındaki ad iyelik eki almaz


# Başka bir adın önünde de sıfat olan niteleyiciler: `free energy`, `specific heat`. Ardındakiyle terim kuruyorsa sola bağlanmaz.
IKI_YANLI = frozenset("free independent specific controlled intensive limited loaded filled added modified integrated averaged neutral like rich poor linked derived associated".split())
YALIN_NITELEYEN = 1.5  # `metisilin dirençli`: aynı sıfatın hâl ekli kuruluşu varken yalın olanı geriden gelir
# `low thrust trajectory`: ölçü ya da sayı bildiren sıfat + ad ikilisi ardındaki adı niteliyorsa Türkçede ada -lI gelebilir: `düşük itkili yörünge`
OLCU = frozenset("low high medium long short large small wide narrow thin thick two three four multi variable".split())
LI_PUANI = -0.5
SIFATSI = re.compile(r"\w(?:l[ıiuü]|s[ıiuü]z)$")


@lru_cache(maxsize=None)
def niteleyiciler() -> dict[str, list[dict[str, str]]]:
    """`X-based`, `X-free`: İngilizce ardıl niteleyicinin Türkçe kuruluşları, terim tablosundaki sayılarıyla."""
    out: dict[str, list[dict[str, str]]] = {}
    for r in S.tablo("niteleyici.csv"):
        for en in r["en"].split(", "):
            out.setdefault(en, []).append(r)
    return out


@lru_cache(maxsize=None)
def sifat_ekleri() -> dict[str, str]:
    """Tümlecine hâl eki isteyen sıfatlar: `dayanıklı` → (y)A, `bağımsız` → DAn, `ilgili` → (y)lA. Tümleçsiz de sık geçenler (`açık`, `etkili`) alınmaz."""
    ek = {"yonelme": "(y)A", "cikma": "DAn", "vasita": "(y)lA"}
    return {r["sozcuk"]: ek[r["hal"]] for r in S.tablo("sifat-istem.csv") if r["tur"] == "sıfat" and r["hal"] in ek and 5 * int(r["sayi"]) >= int(r["toplam"])}


def tumlecli(bicim: str, ek: str, iyelikli_: bool) -> str:
    """Tamlamanın hâl ekli biçimi: `sinir ağı` + (y)A → `sinir ağına`, `kurşun` + sIz → `kurşunsuz`. `HIV` türünden yazılanda vasıta `ile` olur."""
    on, _, son = bicim.rpartition(" ")
    if ek == "(y)lA" and son in ozel_yazilis():
        return bicim + " ile"
    if ek == "sIz":
        return f"{on} {ekle(yalin_bas(son) if iyelikli_ else son, ek, False)}".strip()
    if ek == "CA":  # `oksijence zengin`, `trombositçe zengin`
        return bicim + ("n" if iyelikli_ else "") + ("ç" if bicim[-1] in S.SERT else "c") + S.ekle(bicim, "DA")[-1]
    return S.iyelikten_sonra(bicim, ek, "(s)I") if iyelikli_ else S.ekle(bicim, ek)


def nitele(m: Parca, en: str) -> list[Parca]:
    """`X-based` öbeği: soldaki parça niteleyicinin istediği eki alır. `zaman` + dependent → `zamana bağlı`."""
    rows = niteleyiciler()[en]
    toplam, halli = sum(int(r["terim"]) + 0.5 for r in rows), {r["tr"] for r in rows if r["ek"]}
    return [Parca(bicim, bicim, round(m.puan + math.log((int(r["terim"]) + 0.5) / toplam) - YALIN_NITELEYEN * (not r["ek"] and r["tr"] in halli) - (not m.tanikli), 6), 0, m.alan, False, False, True)
            for r in rows for bicim in [f"{tumlecli(m.bicim, r['ek'], m.iyelikli) if r['ek'] else m.bicim} {r['tr']}".strip()]]


def bolunmez(sol: list[str], sag: list[str]) -> bool:
    """`neural network based controller`: `based` solundaki tamlamanın bütününe bağlıdır; ne ondan önce ne de tamlamanın içinden bölünür. `oxygen free radical`da `free radical` terimdir, bölünür."""
    en = terim_dizini()[0]
    terim_mi = lambda x: any(kanit(r)[0] >= 5 for r in en.get(x, ()))  # noqa: E731
    i = next((i for i, w in enumerate(sag) if w in niteleyiciler()), -1)
    if len(sag) > 1 and i == 0 and sag[0] in IKI_YANLI and terim_mi(" ".join(sag)):
        return False
    return len(sag) > 1 and (i == 0 or i == len(sag) - 1 or i > 0 and terim_mi(f"{sol[-1]} {sag[0]}"))


def onde_bicimi(m: Parca, sol: str = "") -> list[tuple[str, str, float]]:
    """Parça tamlayan olunca alabileceği biçimler: (biçim, yalın son sözcüğü, puan). `yönelim kontrolü` → `yönelim kontrol (sistemi)`, `yönelim kontrolü (sistemi)`."""
    bas = m.bicim.split()[-1]
    kok = yalin_bas(bas) if m.iyelikli else ""
    if not kok:
        nite = len(sol.split()) == 2 and sol.split()[0] in OLCU and " " in m.bicim and re.search(r"-|(?:l[ıiuü]|s[ıiuü]z|m[ae])$", bas) is None
        return [(m.bicim, bas, 0.0)] + [(S.ekle(m.bicim, "lI"), S.ekle(bas, "lI"), LI_PUANI)] * nite
    p, on = ic_payi(kok), m.bicim[: len(m.bicim) - len(bas)]
    return [(m.bicim, kok, math.log(p)), (on + kok, kok, math.log(1 - p))]


def tamla(ifade: str, gizli: str = "", esdizimle: bool = True, sinir: int = 24) -> list[dict[str, object]]:
    """Parçalardan kurulan tamlamalar, en olasıdan başlayarak: `orbit determination` → `yörünge tespiti`, `yörünge tayini`.

    İngilizcede baş sondadır, `of` varsa öndedir. Uzun terim önce tanıklı ikililere bölünür."""
    cift = niteleyen()[1] if esdizimle else {}
    bellek: dict[str, list[Parca]] = {}

    def kur(key: str) -> list[Parca]:
        if key in bellek:
            return bellek[key]
        words = key.split()
        nite = len(words) > 1 and " of " not in key and words[-1] in niteleyiciler()
        if var := karsiliklar(key, gizli):
            sifatlar = {r["tr"] for r in niteleyiciler()[words[-1]]} if nite else set()  # `çevre dostu` niteler, `katma değer` addır
            out = {s: Parca(s, s, p, 0, al, iy and s.split()[-1] not in sifatlar, True, s.split()[-1] in sifatlar) for s, p, al, iy in var}
            if nite:  # tabloda yalnız `ilaç dirençli` varsa `ilaca dirençli` de adaydır
                for yeni in (y._replace(puan=y.puan - 2) for m in kur(" ".join(words[:-1]))[:3] for y in nitele(m, words[-1])):
                    out.setdefault(yeni.bicim, yeni)
            bellek[key] = sorted(out.values(), key=lambda x: -x.puan)
            return bellek[key]
        if " of " in key:
            bas, _of, tamlayan = key.partition(" of ")
            bolumler = [(re.sub(r"^(?:the|a|an) ", "", tamlayan), bas)]
        else:
            bolumler = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
        out = {}
        for sol, sag in bolumler:
            if " of " not in key and bolunmez(sol.split(), sag.split()) or sol.endswith((" and", " or")) or sag.startswith(("and ", "or ")):
                if (bag := re.fullmatch(r"(and|or) (.+)", sag)) and not re.search(r"\b(?:and|or)\b", f"{sol} {bag[2]}"):  # `fresh and hardened` → `taze ve sertleşmiş`
                    for m, h in ((m, h) for m in kur(sol)[:5] for h in kur(bag[2])[:5]):
                        b = f"{m.bicim} {'ve' if bag[1] == 'and' else 'ya da'} {h.bicim}"
                        out.setdefault(b, Parca(b, b, round(m.puan + h.puan, 6), 0, m.alan or h.alan, False, False))
                continue
            if " of " not in key and sag in niteleyiciler():
                for yeni in (y for m in kur(sol)[:6] for y in nitele(m, sag)):
                    if yeni.bicim not in out or yeni.puan > out[yeni.bicim].puan:
                        out[yeni.bicim] = yeni
                if sag != "proof":  # `detailed proof` → `ayrıntılı ispat`
                    continue
            for m, onde, son, ic in [(m, *x) for m in kur(sol)[:6] for x in onde_bicimi(m, sol)]:
                for h in kur(sag)[:6]:
                    bas = h.bicim.split()[-1]
                    istem = sifat_ekleri().get(h.bicim, "")
                    sifatsi = bool(istem) or SIFATSI.search(bas) is not None and "sıfat" in taban_coz(bas)[2]
                    if sifatsi and onde != m.bicim or istem and m.nite:  # `sinir ağı tabanlı`: sıfatın önünde iyelik eki hep durur; sıfat hâl eki almaz
                        continue
                    sol_bicim = tumlecli(m.bicim, istem, m.iyelikli) if istem else onde  # `snow covered` → `karla kaplı`
                    puan = m.puan + (0.0 if sifatsi else ic) + h.puan + alan_uyumu(m.alan, h.alan) - (not m.tanikli) - (not h.tanikli)
                    if " " not in h.bicim and niteleme_turu(bas) in "Ss":  # baş sözcük addır: `tekerlekli` değil `tekerlek`
                        puan -= 2
                    if h.iyelikli or sifatsi:  # `derin sinir ağı`, `ağ tabanlı`: başa iyelik eki gelmez
                        secenek = [(h.bicim, 0.0, 0, h.iyelikli)]
                    else:
                        p = 0.02 if m.nite or SIFATSI.search(son) else iyelik_payi(son, sol.split()[-1], bas)  # `düşük itkili yörünge`: -lı sıfatından sonra iyelik eki gelmez
                        n1, n0 = (0, 0) if " " in h.bicim else (cift.get((son, bas, "tamlama"), 0), cift.get((son, bas, "sıfat"), 0))
                        secenek = [(h.bicim[: len(h.bicim) - len(bas)] + iyelikli(bas), math.log(p + 1e-3), n1, True), (h.bicim, math.log(1 - p + 1e-3), n0, False)]
                    for b, ek_puan, n, iy in secenek:
                        yeni = Parca(f"{sol_bicim} {b}", f"{sol_bicim} {h.yalin}", round(puan + ek_puan + math.log(1 + n) / 2, 6), n, m.alan or h.alan, iy, False, bool(istem))
                        if yeni.bicim not in out or yeni.puan > out[yeni.bicim].puan:
                            out[yeni.bicim] = yeni
        bellek[key] = sorted(out.values(), key=lambda x: (-x.puan, x.bicim))[:sinir]
        return bellek[key]

    key = " of ".join(en_kok(x) for x in en_anahtar(ifade).split(" of ", 1))
    if " " not in key or karsiliklar(key.replace(" of ", " of "), gizli):
        return []
    out, en_iyi = [], {}
    for x in kur(key):  # yalın ve iyelikli biçim ancak ikisi de olası ise birlikte kalır: `vekil modeli`, `vekil model`
        if x.puan >= en_iyi.setdefault(x.yalin, x.puan) - 2.0:
            out.append({"bicim": x.bicim, "puan": x.puan, "sayi": x.sayi})
    return out


# --------------------------------------------------------------------------- #
# Terim adayı
# --------------------------------------------------------------------------- #

def islek(ek: str) -> str:
    return "açık" if ek in ("çatı", "ettirgen") else ek_dizini()[ek]["isleklik"]


GEREKLILIK = "eylemin gereklilik kipiyle (`-mAlI`) eş yazımlı"


def cakisma(bicim: str, taban: str) -> str:
    """Aday, başka kökten sık bir sözcüğün çekimli biçimiyle eş yazımlı mı?"""
    kok = kok_bul(taban)
    for madde, ek in S.cozumle(bicim, 8):
        if madde in (bicim, mastar(bicim)) or madde == kok or kok_bul(madde) == kok:
            continue
        if ek and len(ek) <= 6 and S.frekans(madde) >= 3.5:
            return f"`{madde}` sözcüğünün çekimli biçimiyle eş yazımlı"
    return ""


def taban_coz(ifade: str) -> tuple[list[str], str, frozenset[str]]:
    """(önündeki sözcükler, taban gövdesi, tür kümesi). Ad da sıfat da olan taban iki türün eklerini alır: `ölçek`."""
    words = S.tr_lower(ifade.strip()).split()
    son, on = words[-1], words[:-1]
    if len(son) > 1 and son.endswith("-") or (re.search(r"\wm[ae]k$", son) and "eylem" in S.kok_ozellikleri().get(son, ({"eylem"}, set()))[0]):
        return on, govde(son), frozenset({"eylem"})
    turler = S.kok_ozellikleri().get(son, (set(), set()))[0] | {r["tur"] for r in S.dizin_madde().get(son, ())} | {r["tur"] for r in ag().get(son, ())}
    return on, son, frozenset(turler & {"ad", "sıfat"} or {"ad"})


def son_ek(sozcuk: str) -> str:
    z = yapi(sozcuk)
    return z[0]["ek"] if z else ""


def norm(ek: str) -> str:
    return "ettirgen" if ek in ETTIRGENLER else "çatı" if ek in EDILGENLER else ek


def gecislilik(eylem: str) -> str:
    """`geçişli`, `geçişsiz` ya da bilinmiyorsa boş. Ölçü derlemdeki belirtme hâli payı, yoksa eylemin son ekidir."""
    from kullanim import istemler
    r, ek = istemler().get(eylem), son_ek(eylem)
    if ek in ETTIRGENLER | {"lAştIr"}:
        return "geçişli"
    if r and int(r["sayi"]) >= 40:
        return "geçişli" if float(r["belirtme"] or 0) >= 0.08 else "geçişsiz"
    if ek == "lA":
        return "geçişli"
    return "geçişsiz" if ek in EDILGENLER | {"lAş", "lAn", "(I)ş", "sA", "eylem-(A)l", "(A)r"} else ""


def taban_turu(sozcuk: str, turler: frozenset[str]) -> str:
    """Kalıbın geldiği taban türü. Hem ad hem sıfat olan sözcükte ad ekleriyle ne kadar kullanıldığına bakılır: `ölçek` ad, `yüksek` sıfat."""
    if "eylem" in turler:
        return gecislilik(sozcuk)
    if "ad" in turler and "sıfat" in turler:
        ad_ekli = sum(int(r["sayi"] or 0) for r in cocuklar().get(sozcuk, ()) if r["ek"] in ("lI", "sIz", "sAl", "CI", "CIk", "sI", "gil") and r["taban"] == sozcuk)
        return "ad" if ad_ekli >= 0.004 * max(sayi(sozcuk), 1) else "sıfat"
    return "sıfat" if "sıfat" in turler else "ad"


@lru_cache(maxsize=None)
def kaliplar() -> dict[str, list[tuple[tuple[str, ...], tuple[str, ...], float]]]:
    """Taban türü → [(ek zinciri, kavramlar, puan)]. Puan bu zincirle kurulmuş terim sayısından gelir (sozluk/derleme/tablo_kalip.py).

    Geçişliliği bilinmeyen eylem iki listenin birleşimini alır."""
    found: dict[str, dict[tuple[str, ...], tuple[tuple[str, ...], float]]] = defaultdict(dict)
    for r in S.tablo("kaliplar.csv"):
        zincir, kv, puan = tuple(r["kalip"].split(" ")), tuple(r["kavram"].split("; ")), float(r["puan"])
        for tur in (r["taban"], "") if r["taban"].startswith("geçiş") else (r["taban"],):
            if zincir not in found[tur] or puan > found[tur][zincir][1]:
                found[tur][zincir] = (kv, puan)
    return {tur: [(k, kv, puan) for k, (kv, puan) in x.items()] for tur, x in found.items()}


@lru_cache(maxsize=None)
def ek_gecisi() -> tuple[dict[tuple[str, str], int], dict[str, int], dict[tuple[bool, str], float]]:
    """Sözcük ağında hangi ekten sonra hangi ek geliyor: (son ek, ek) sayımı, son ek toplamı, ekin genel payı."""
    son: dict[str, str] = {}
    rows = [r for r in S.tablo("turetim.tsv.gz") if r["ek"] != "+"]
    for r in rows:
        son.setdefault(r["sozcuk"], r["ek"])
    cift: dict[tuple[str, str], int] = defaultdict(int)
    top: dict[str, int] = defaultdict(int)
    genel: dict[tuple[bool, str], int] = defaultdict(int)
    grup = {True: 0, False: 0}
    for r in rows:
        once, ek, eylem = son.get(r["taban"], ""), norm(r["ek"]), "eylem" in ek_dizini()[r["ek"]]["taban"].split("; ")
        cift[once, ek] += 1
        top[once] += 1
        genel[eylem, ek] += 1
        grup[eylem] += 1
    return cift, top, {k: (n + 0.5) / (grup[k[0]] + 30) for k, n in genel.items()}


def cekim(once: str, ek: str, eylem: bool) -> float:
    """Tabanın son eki bu eki ne kadar çekiyor? `-lI`den sonra `-lIk` çok, `-lA` hiç gelmez. Doğal logaritma, eksiz tabanda 0."""
    if not once:
        return 0.0
    cift, top, genel = ek_gecisi()
    pay = genel.get((eylem, ek), 0.0005)
    return math.log(max((cift.get((once, ek), 0) + 12 * pay) / (top.get(once, 0) + 12) / pay, 1e-3))


def kaba(sozcuk: str) -> bool:
    return any("(vulgar" in r["anlam_en"] for r in S.dizin_madde().get(sozcuk, ()))


def bagli(sozcuk: str, taban: str) -> bool:
    """Bilinen sözcük bu tabandan mı geliyor? `ağlamak` `ağ`dan, `verici` `veri`den gelmez: biçimleri başka sözcükte doludur.

    Ad ve sıfat tabanı sözcüğün zincirinde durmalıdır. Eylemde aynı köke çıkmak yeter: `bağlantı` hem `bağla-` hem `bağlan-` ile çözülür."""
    if rows := ag().get(sozcuk):
        if taban in {r["taban"] for r in rows} | {r["taban"] for r in yapi(sozcuk)}:
            return True
        eylem = "eylem" in S.kok_ozellikleri().get(taban, (set(), set()))[0] or any(r["tur"] == "eylem" for r in ag().get(taban, ()))
        return eylem and any(kok_bul(r["taban"]) == kok_bul(taban) for r in rows)
    kisa, uzun = (S.hece(re.sub(r"m[ae]k$", "", x)) for x in (taban, sozcuk))
    return not bilinen(sozcuk) or uzun > kisa + 1 or re.search(r"m[ae]$", sozcuk) is not None


# Sözcüğün türü bilindiğinde ekin birkaç işlevinden hangisinin gösterileceği.
SIFAT_KAVRAMI = ("nitelik", "yatkın", "yoksun", "ilgi", "benzer")


def kavram_sec(kavramlar: tuple[str, ...], sozcuk: str) -> str:
    turler = {r["tur"] for r in ag().get(sozcuk, ())}
    if turler and ("sıfat" in turler) != (kavramlar[0] in SIFAT_KAVRAMI):
        uyan = [k for k in kavramlar if (k in SIFAT_KAVRAMI) == ("sıfat" in turler)]
        return uyan[0] if uyan else kavramlar[0]
    return kavramlar[0]


def zorlanir(kok: str, ek: str, once: str) -> bool:
    """Türkçenin bugün kurmadığı ek sırası ya da ses dizisi: `damıt-ıl-t-`, `damıt-tır-t-`, `yakınsa-gı`. `sınıf-la-n-dır-` kurulur."""
    if ek in ("çatı", "ettirgen"):
        return ek == "ettirgen" and (once == "ettirgen" or once == "çatı" and not kok.endswith(("lan", "len")))
    arketip = ek_dizini()[ek]["arketip"]
    return kok[-1] in S.UNLULER and arketip[0] in "AIG" and arketip != "Am"


def turet(ifade: str, kavram: str = "") -> dict[str, object]:
    """Taban ve kavram türünden sıralı aday listesi. Aday öneridir, yerleşik olduğunu yalnız tanıklık gösterir."""
    on, kok, turler = taban_coz(ifade)
    eylem = "eylem" in turler
    taban = mastar(kok) if eylem else kok
    tur, once = taban_turu(taban, turler), son_ek(taban)
    _en, tr, _bas = terim_dizini()
    cift, top, _genel = ek_gecisi()
    adaylar: dict[str, dict[str, object]] = {}
    dolu: list[str] = []
    for zincir, kavramlar, agirlik in kaliplar().get(tur, ()):
        if kavram and kavram not in kavramlar:
            continue
        b, ey, sf, yazim, engel, eylemi, zor, onceki = kok, eylem, tur == "sıfat", taban, "", "", False, ""
        for ek in zincir:
            eylemi = yazim if ey and bilinen(yazim) else ""
            zor, onceki = zor or zorlanir(b, ek, onceki), ek
            b = ekle(b, ek, ey, sf)
            sonuc = "eylem" if ek in ("çatı", "ettirgen") else ek_dizini()[ek]["sonuc"].split("; ")[0]
            ey, sf, yazim = sonuc == "eylem", sonuc == "sıfat", mastar(b) if sonuc == "eylem" else b
            if not bagli(yazim, taban):
                engel = engel or yazim
        if kaba(yazim) or engel and kaba(engel):
            continue
        acik = all(islek(ek) == "açık" for ek in zincir)
        if engel:
            if acik and engel not in dolu:
                dolu.append(engel)
            continue
        tam = " ".join([*on, yazim])
        adet, tanik = sayi(yazim) if not on else 0, tr.get(tam, [])
        # `-mA` her eyleme gelir, derlem de onu eyleminin altında sayar: `iyonlanmak` yaşıyorsa `iyonlanma` da yaşar
        durum = "yerleşik" if tanik or not on and (bilinen(yazim) or zincir[-1] == "mA" and eylemi) else "tanıklı" if adet >= 5 else "yeni"
        # ağın hiç göstermediği ek sırası ve aynı ekin yinelenmesi yeni sözcükte denenmez: `kararlı-la-`, `kararlı-lık-lı`
        if durum == "yeni" and (zor or once and (norm(once) in zincir or top.get(once, 0) >= 30 and not cift.get((once, zincir[0])))):
            continue
        # eylemi zaten yaşayan aday öne geçer: `bulanıklaştırmak` varsa `bulanıklaştırma`
        puan = round(agirlik + cekim(once, zincir[0], eylem) + (2 if eylemi and eylemi != taban else 0) - (zincir[-2:] == ("mA", "lI")), 6)
        if tam not in adaylar or puan > adaylar[tam]["puan"]:  # type: ignore[operator]
            adaylar[tam] = {"bicim": tam, "sozcuk": yazim, "kavram": kavram or kavram_sec(kavramlar, yazim), "kalip": [gosterim(ek) for ek in zincir], "durum": durum, "sayi": adet,
                            "isleklik": "açık" if acik else "kapalı", "terim": [r["en"] for r in sorted(tanik, key=kanit, reverse=True)[:3]],
                            "cakisma": "" if durum == "yerleşik" else GEREKLILIK if zincir[-2:] == ("mA", "lI") else cakisma(yazim, taban), "eylemi": eylemi if eylemi != taban and not adet and not tanik else "", "puan": puan}
    if tur == "ad" and not on and kavram in ("", "araç") and once not in ("mA", "CI", "(y)IcI", "mAn", "DAş", "CIk"):  # ısıölçer, basınçölçer
        b = kok + "ölçer"
        adet, tanik = sayi(b), tr.get(b, [])
        adaylar[b] = {"bicim": b, "sozcuk": b, "kavram": "araç", "kalip": ["+ ölçer"], "durum": "yerleşik" if bilinen(b) or tanik else "tanıklı" if adet >= 5 else "yeni", "sayi": adet, "isleklik": "açık",
                      "terim": [r["en"] for r in sorted(tanik, key=kanit, reverse=True)[:3]], "cakisma": "", "eylemi": "", "puan": 0.0}
    sira = {"yerleşik": 0, "tanıklı": 1, "yeni": 2}
    rows = sorted(adaylar.values(), key=lambda r: (sira[r["durum"]], -max(r["sayi"], sayi(r["eylemi"]) // 4) if r["durum"] != "yeni" else 0, -r["puan"], r["bicim"]))  # type: ignore[operator,index]
    return {"taban": " ".join([*on, taban]), "tur": f"{tur} eylem".strip() if eylem else tur, "adaylar": rows, "dolu": dolu}


# --------------------------------------------------------------------------- #
# Çıktı
# --------------------------------------------------------------------------- #

def gosterim(ek: str) -> str:
    return "edilgen" if ek == "çatı" else ek if ek == "ettirgen" else ek_dizini()[ek]["gosterim"].split(" (")[0]


def bas_harf(s: str) -> str:
    """Türkçe büyük harfle başlatır: `ilgi` → `İlgi`."""
    return ("İ" if s[:1] == "i" else s[:1].upper()) + s[1:]


def binlik(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def yapi_yazdir(sozcuk: str) -> None:
    z = yapi(sozcuk)
    if not z:
        m = madde_bul(sozcuk)
        print(f"{m}: ağda çözümü yok. " + ("Yalın sözcük ya da alıntı olabilir; kökeni için `bak`." if bilinen(m) else "Sözlükte ve derlemde de bulunmadı."))
        return
    for r in reversed(z):
        if r["ek"] == "+":
            print(f"  {r['taban']} + {r['ikinci']} → {r['sozcuk']}  (birleşik, {r['dayanak']})")
        else:
            e = ek_dizini()[r["ek"]]
            print(f"  {r['taban']} + {e['gosterim']} → {r['sozcuk']}  ({e['islev']}; dayanak: {r['dayanak']})")


def aile_yazdir(sozcuk: str, tam: bool) -> None:
    kok, rows, birlesik = aile(sozcuk)
    print(f"{kok} · derlemde {binlik(sayi(kok))}")
    for d, r in rows[: None if tam else 45]:
        n = int(r["sayi"] or 0)
        print(f"{'  ' * d}{r['sozcuk']}  {gosterim(r['ek'])}" + (f" · {binlik(n)}" if n else ""))
    if birlesik:
        print("Birleşikler: " + ", ".join(r["sozcuk"] for r in birlesik[: None if tam else 24]))
    if not tam and len(rows) > 45:
        print(f"  … {len(rows) - 45} sözcük daha (--tam)")


def ekler(kavram: str = "", ifade: str = "") -> list[dict[str, str]]:
    """Ek dizini: kavram türüne göre ya da ekin kendisiyle (`-sAl`, `-sel`, `lık`)."""
    rows = [r for r in S.tablo("ekler.csv") if not kavram or kavram in r["kavram"].split("; ")]
    aranan = ifade.strip().strip("-")
    if not aranan:
        return rows
    if ayni := [r for r in rows if aranan in (r["arketip"], r["gosterim"].strip("-"), r["id"])]:
        return ayni

    def desen(arketip: str) -> str:
        return re.sub(r"\((.)\)", r"\1?", arketip).translate(str.maketrans({"A": "[ae]", "I": "[ıiuü]", "D": "[dt]", "C": "[cç]", "G": "[gğk]", "X": "[aeıiuü]", "k": "[kğ]"}))

    return [r for r in rows if re.fullmatch(desen(r["arketip"]), S.tr_lower(aranan))]


def ekler_yazdir(kavram: str, tam: bool, ifade: str = "") -> None:
    rows = ekler(kavram, ifade)
    if ifade:
        if not rows:
            print(f"{ifade}: yapım eki dizininde yok. Çekim eki için `ek`, yabancı öge için `oge`.")
        for r in rows:
            uye = sorted((x for x in S.tablo("turetim.tsv.gz") if x["ek"] == r["id"]), key=lambda x: -int(x["sayi"] or 0))
            print(f"{r['gosterim']}  {r['taban']} → {r['sonuc']} · {r['isleklik']} · {r['kavram']}\n  {r['islev']}. {bas_harf(r['terimde'])}." + (f"\n  sınır: {r['kisit']}." if r["kisit"] else ""))
            print(f"  derlemde {binlik(int(r['derlem_tur'] or 0))} ayrı sözcükte, {binlik(int(r['yeni_tur'] or 0))} tanesi hiçbir sözlükte yok")
            if uye:
                print("  en sık: " + ", ".join(f"{x['sozcuk']} {binlik(int(x['sayi']))}" for x in uye[: 40 if tam else 12] if x["sayi"]))
            if len(uye) > 12 and (seyrek := [x["sozcuk"] for x in uye if x["dayanak"] == "derlem"][12: 60 if tam else 26]):
                print("  sözlüğün köken kaydında olmayanlardan: " + ", ".join(seyrek))
        return
    if not rows:
        print("Kavram türleri: " + ", ".join(f"{k} ({v})" for k, v in KAVRAMLAR.items()))
        return
    rows = sorted(rows, key=lambda r: (-ISLEKLIK.index(r["isleklik"]), -int(r["derlem_tur"] or 0)))
    for r in rows:
        print(f"{r['gosterim']:<16}{r['taban']} → {r['sonuc']} · {r['isleklik']} (sözlüklerde olmayan {r['yeni_tur']} sözcük) · {r['ornek']}")
        print(f"    {r['islev']}. {bas_harf(r['terimde'])}. " + (f"Sınır: {r['kisit']}." if r["kisit"] else ""))
    if not kavram and not tam:
        print("İşleve göre süzmek için --kavram: " + ", ".join(KAVRAMLAR))


def niteleyici_satiri(r: dict[str, str]) -> str:
    kalip = {"": "X", "(y)A": "X'e", "DAn": "X'ten", "(y)lA": "X ile", "sIz": "X'siz", "CA": "X'ce"}[r["ek"]]
    kanit_ = f"{r['terim']} terimde" if int(r["terim"]) else f"terim tablosunda tanığı yok, derlemde {r['derlem']}"
    return f"  {(kalip + ' ' + r['tr']).strip():<22}{r['ornek_en']} → {r['ornek_tr']} ({kanit_})"


def oge_yazdir(ifade: str) -> None:
    ardil = re.sub(r"^(?:x|-)[- ]*", "", S.tr_lower(ifade).replace("ı", "i"))
    if ardil in niteleyiciler():
        print(f"X-{ardil}: sola bağlanan niteleyici")
        for r in niteleyiciler()[ardil]:
            print(niteleyici_satiri(r))
        print("Sıfat hâl eki istiyorsa ek yazılır: `sıcaklığa bağlı`. Ardındaki ad iyelik eki almaz: `sıcaklığa bağlı değişim`.")
        return
    rows = oge_bul(ifade)
    if not rows:
        print("Dizinde yok. Kayıtlı ögeler: " + "; ".join(r["id"] for r in S.tablo("ogeler.csv")))
    for r in rows:
        pay = f"{r['sayi']} terimin %{r['turkce_pay']}'{ek_payi(r['turkce_pay'])} Türkçe kurulmuş" if r["sayi"] else "derlemde ölçülmedi"
        print(f"{r['id']}  ({r['anlam']})\n  yol: {r['yollar']}\n  dikkat: {r['uyari']}\n  ölçüm: {pay}")
        for ad, alan in (("Türkçe kurulan", "ornek_tr"), ("alıntı kalan", "ornek_alinti")):
            if r[alan]:
                print(f"  {ad}: {r[alan]}")


def ek_payi(sayi_: str) -> str:
    """`%83'ü`, `%6'sı`: rakamdan sonraki iyelik eki."""
    okunus = S.sayi_okunusu(sayi_)
    return S.ekle(okunus, "(s)I")[len(okunus):] if okunus != "dört" else "ü"


def terim_satiri(r: dict[str, str], genis: int = 30) -> str:
    par = []
    if int(r["makale"] or 0):
        par.append(f"{binlik(int(r['makale']))} makale")
    if int(r["tez"] or 0):
        par.append(f"{binlik(int(r['tez']))} tez cümlesi" + ("" if not r["pay"] else " (%1'den az)" if r["pay"] == "0" else f" (%{r['pay']})"))
    if r["alan"]:
        par.append(", ".join(f"{a} %{p}" for a, p in alan_oku(r["alan"])[:2]))
    if r["kaynak"].startswith("yerel"):
        par.append(f"kendi listen: {r['kaynak'][6:]}")
    else:
        if n := derlem_tanigi(r):
            par.append(f"Türkçesi derlemde {binlik(n)}")
        if liste := [{"v": "Vikisözlük", "d": "D2L-TR", "p": "PhET", "e": "elle eklendi, derlemde tanığı yok"}[k] for k in r["kaynak"] if k in "vdpe"]:
            par.append(", ".join(liste))
    return f"  {r.get('yazilis') or r['tr']:<{genis}} {' · '.join(par)}"


@lru_cache(maxsize=None)
def ozel_yazilis() -> dict[str, str]:
    """Kendi başına terim olan özel ad ve kısaltmaların yazılışı: `avrupa` → `Avrupa`, `dna` → `DNA`."""
    return {r["tr"]: r["yazilis"] for r in S.tablo("terimler.tsv.gz") if r["yazilis"] and " " not in r["tr"]}


def yazilisi(bicim: str) -> str:
    return " ".join(ozel_yazilis().get(w, w) for w in bicim.split(" "))


def yalin_tumlec(bicim: str) -> str:
    """Tümleci yalın bırakılmış sıfatın hâl ekli biçimi: `ilaç dirençli` → `ilaca dirençli`, `platform bağımsız` → `platformdan bağımsız`. `Altın kaplı` türünden -lA isteyenler yalın da kurulur."""
    on, _, sifat = bicim.rpartition(" ")
    ek, son = sifat_ekleri().get(sifat, ""), on.split(" ")[-1]
    if ek not in ("(y)A", "DAn") or son not in S.dizin_madde() or "ad" not in S.turleri(son):  # `sıcaklığa bağlı` ekini almıştır, `tam bağımlı`da belirteç vardır
        return ""
    return f"{tumlecli(on, ek, ' ' in on and tamlanan_mi(son))} {sifat}"


def terim_yazdir(ifade: str, tam: bool) -> None:
    r = terim(ifade)
    if r["tam"]:
        rows: list[dict[str, str]] = r["tam"]  # type: ignore[assignment]
        print(f"{rows[0]['en']} için yazılanlar")
        for x in rows[: None if tam else 9]:
            print(terim_satiri(x))
    for en, rows in r["kavramdaslar"]:  # type: ignore[attr-defined]
        print(f"{en}")
        for x in rows:
            print(terim_satiri(x))
    if not r["tam"] and not r["turkceden"]:
        print(f"“{ifade}” için tanıklı karşılık yok.")
        for w, rows in r["ogeler"].items():  # type: ignore[attr-defined]
            if rows:
                print(f"  {w}: " + ", ".join((x.get("yazilis") or x["tr"]) + (f" ({alan_oku(x['alan'])[0][0]})" if x["alan"] else "") for x in rows))
    if r["tamlamalar"]:
        # Üç ve daha çok sözcüklü adayda sayı bütününün değil, son iki sözcüğünündür: `yönelim kontrol sistemi` için `kontrol sistemi`.
        print("Parçalardan kurulan adaylar: " + ", ".join(yazilisi(x["bicim"]) + (f" ({'son iki sözcüğü ' if x['bicim'].count(' ') > 1 else ''}derlemde {binlik(x['sayi'])})" if x["sayi"] else "") for x in r["tamlamalar"][: None if tam else 6]))  # type: ignore[index,attr-defined]
        print("  Aday yerleşik terim değildir. Parçanın alanı seninkiyle aynı mı, bak. Öndeki sözcük sıfat gibi niteliyorsa iyelik eki düşer: `vekil model`.")
    if r["ornekseme"]:
        print("Aynı baş sözcükle kurulanlar: " + "; ".join(f"{x['en']} → {x.get('yazilis') or x['tr']}" for x in r["ornekseme"][: None if tam else 6]))  # type: ignore[index]
    for o in r["yabanci_oge"]:  # type: ignore[attr-defined]
        if not r["tam"] or tam:
            print(f"Öge {o['id']}: {o['yollar']}")
    gorunen = [x["tr"] for x in [*r["tam"][: None if tam else 9], *(x for _e, rows in r["kavramdaslar"] for x in rows)]] + ([x["bicim"] for x in r["tamlamalar"][:3]] if not r["tam"] else [])  # type: ignore[index,misc,attr-defined]
    if hal := [f"`{y}`" for x in gorunen if (y := yalin_tumlec(x))]:
        print("Hâl eki: sıfat tümlecini ekiyle ister, " + ", ".join(hal[:3]) + " yazılır.")
    if notlar := S.yazim_notlari(gorunen):
        print("TDK yazımı: " + "; ".join(notlar))
    print("Sayılar kullanımı gösterir. Alanın kurumu ya da sözlüğü bir terim belirlediyse o geçerlidir; belgede tek karşılık kullanılır.")


def ingilizce_mi(ifade: str) -> bool:
    """`turet` Türkçe taban bekler. Sözcüklerinden biri Türkçede bilinmiyor, terim dizininde ise duruyorsa ifade İngilizcedir."""
    words = en_kok(ifade).split() if re.fullmatch(r"[A-Za-z' -]+", ifade) else []
    return any(w in terim_dizini()[0] and not bilinen(S.tr_lower(w)) and not S.cozumle(S.tr_lower(w), 1) for w in words)


def turet_yazdir(ifade: str, kavram: str, tam: bool) -> None:
    if kavram and kavram not in KAVRAMLAR:
        print("Kavram türleri: " + ", ".join(f"{k} ({v})" for k, v in KAVRAMLAR.items()))
        return
    if ingilizce_mi(ifade):  # İngilizce terim: tek sözcükse `terim`, çok sözcüklüyse tamlama
        terim_yazdir(ifade, tam)
        return
    r = turet(ifade, kavram)
    print(f"{r['taban']} ({r['tur']})" + (f" → {kavram}: {KAVRAMLAR[kavram]}" if kavram else ""))
    rows: list[dict[str, object]] = r["adaylar"]  # type: ignore[assignment]
    var, yeni = [x for x in rows if x["durum"] != "yeni"], [x for x in rows if x["durum"] == "yeni" and (tam or x["isleklik"] != "kapalı")]
    if yeni and not tam:  # en olası adayın çok gerisinde kalan gösterilmez
        yeni = [x for x in yeni if x["puan"] >= max(y["puan"] for y in yeni) - (2.5 if kavram else 4)]  # type: ignore[operator,type-var]
    for x in [*var[: None if tam else 14], *yeni[: None if tam else 8]]:
        ayrinti = [str(x["durum"])] + ([f"derlemde {binlik(x['sayi'])}"] if x["sayi"] else []) + (["ek bugün yeni sözcük kurmuyor"] if x["durum"] == "yeni" and x["isleklik"] == "kapalı" else [])  # type: ignore[arg-type]
        ayrinti += [f"= {', '.join(x['terim'])}"] if x["terim"] else []  # type: ignore[arg-type]
        ayrinti += [f"eylemi {x['eylemi']}"] if x["eylemi"] else []
        ayrinti += [str(x["cakisma"])] if x["cakisma"] else []
        print(f"  {x['bicim']:<26}{x['kavram']:<10}{' '.join(x['kalip']):<30} {' · '.join(ayrinti)}")  # type: ignore[arg-type]
    if not var and not yeni:
        print("  Bu kavram için işlek ek yok. Birleştirme yolunu dene: `terim` ile baş sözcüğün tamlamalarına bak.")
    if r["dolu"]:
        print("Kullanılmaz, biçim başka bir sözcükte dolu: " + ", ".join(r["dolu"][: None if tam else 5]))  # type: ignore[index]
    print("`yeni` adaydır, terim değildir. Önce `terim` ile yerleşik karşılığı ara; öneri metne tanımıyla ve özgün terimle girer (references/terim-turetme.md).")


def self_test() -> None:
    for (kok, ek, eylem), dogru in {
        ("çöz", "(y)IcI", True): "çözücü", ("algıla", "(y)IcI", True): "algılayıcı", ("ilet", "GAn", True): "iletken", ("geçir", "GAn", True): "geçirgen", ("ölç", "(I)m", True): "ölçüm",
        ("ayır", "(I)m", True): "ayrım", ("ayır", "(y)IcI", True): "ayırıcı", ("böl", "çatı", True): "bölün", ("oku", "çatı", True): "okun", ("çevir", "çatı", True): "çevril",
        ("sözdizimi", "sAl", False): "sözdizimsel", ("zeytinyağı", "lI", False): "zeytinyağlı", ("sayısal", "lAştIr", False): "sayısallaştır", ("renk", "sIz", False): "renksiz",
        ("basınç", "lI", False): "basınçlı", ("parça", "CIk", False): "parçacık", ("dağıt", "(I)k", True): "dağıtık", ("yakınsa", "(I)k", True): "yakınsak", ("istatistik", "sAl", False): "istatistiksel",
    }.items():
        assert ekle(kok, ek, eylem) == dogru, (kok, ek, ekle(kok, ek, eylem), dogru)
    assert [r["ek"] for r in yapi("sürdürülebilirlik")] == ["lIk", "(y)AbIlIr", "çatı-(I)l", "DIr"], yapi("sürdürülebilirlik")
    assert yapi("sürdürülebilirlik")[-1]["taban"] == "sürmek"
    kok, turevler, _birlesik = aile("ölçüm")
    assert kok == "ölçmek" and {"ölçü", "ölçüm", "ölçek", "ölçüt"} <= {r["sozcuk"] for _d, r in turevler}
    assert yeni_yapi("yönelimsellik").startswith("yönelimsel + -lIk"), yeni_yapi("yönelimsellik")
    assert terim("remote sensing")["tam"][0]["tr"] == "uzaktan algılama"  # type: ignore[index]
    assert {"kararlılık", "istikrar"} <= {r["tr"] for r in terim("stability")["tam"]}  # type: ignore[attr-defined]
    assert terim("finite element methods")["tam"], "çoğul arama tekil terimi bulur"
    assert terim("take-off")["tam"][0]["tr"] == "kalkış" and terim("wave length")["tam"] == terim("wavelength")["tam"], "tireli ve ayrı yazım aynı terimi bulur"  # type: ignore[index]
    assert terim("european union")["tam"][0]["yazilis"] == "Avrupa Birliği" and terim("monte carlo simulation")["tam"][0]["yazilis"] == "Monte Carlo simülasyonu", "özel ad metindeki yazımıyla durur"  # type: ignore[index]
    assert str(tamla("neural network based controller")[0]["bicim"]).rsplit(" ", 1)[0] == "sinir ağı tabanlı", "`based` solundaki tamlamanın bütününe bağlanır"
    assert {"düşük frekans gürültüsü", "düşük frekanslı gürültü"} <= {x["bicim"] for x in tamla("low frequency noise")}, "ölçü sıfatlı ikili -lI ile de niteler"  # type: ignore[operator]
    kotu = sorted({r["tr"] for r in S.tablo("terimler.tsv.gz") if any(S.yazimlar().get(w, {}).get("karar") == "tek" for w in r["tr"].split())})
    assert not kotu, f"terim dizininde TDK yazımına getirilmemiş karşılık: {kotu[:8]}"
    tek: dict[str, set[str]] = defaultdict(set)
    for r in S.tablo("terimler.tsv.gz"):
        tek[r["en"]].add(r["tr"])
    ters = [(e, t) for e, trs in tek.items() for b in [re.sub(r"^non-?", "", e)] if b != e and " " not in e for t in trs & tek.get(b, set())]
    assert not ters, f"olumsuzluğu düşmüş karşılık: {ters[:8]}"  # `nonlinear` → `doğrusal`
    for en, dogru, yanlis in (("inappropriate", "uygun olmayan", "uygun"), ("inequality", "eşitsizlik", "eşit"), ("employee", "çalışan", "çalışmak"), ("ductility", "süneklik", "sünek"), ("leptin", "leptin", "lep"),
                              ("vascular", "vasküler", "vas"), ("largest", "en büyük", "büyük"), ("land use", "arazi kullanımı", "arazi kullanım"), ("color removal", "renk giderimi", "renk gider")):
        assert dogru in tek[en] and yanlis not in tek[en], (en, tek[en])
    assert terim("Behçet's disease")["tam"][0]["yazilis"] == "Behçet hastalığı" and terim("Möbius strip")["tam"], "şapkalı İngilizce yazım aranır"  # type: ignore[index]
    assert terim("dawn")["tam"][0]["tr"] == "şafak" and not terim("dawn")["tam"][0]["yazilis"], "sıradan sözcük büyük harfle yazılmaz"  # type: ignore[index]
    assert all(x["bicim"] != "web tabanlıdan uzak" for x in tamla("web based distance")), "sıfat hâl eki almaz"
    assert "kayan kipli kontrol" in {r["tr"] for r in terim("sliding mode control")["tam"]}, "karşılığı dağınık terim tabloda durur"  # type: ignore[attr-defined]
    assert "convergence" in {r["en"] for r in terim("yakınsama")["turkceden"]}  # type: ignore[attr-defined]
    assert [r["id"] for r in oge_bul("interoperability")][0].startswith("-ability") and oge_bul("-ization") and not oge_bul("-zzz")
    r = {x["bicim"]: x for x in turet("yakınsamak")["adaylar"]}  # type: ignore[attr-defined]
    assert r["yakınsaklık"]["durum"] == "yerleşik" and r["yakınsayıcı"]["durum"] == "yeni"
    assert "yakınsatmak" in r and "yakınsadırmak" not in r, "çok heceli ve ünlüyle biten eylem ettirgende -t alır"
    assert [ettirgen(x) for x in ("dön", "uç", "başla", "öğren", "kalk", "ısıt")] == ["döndür", "uçur", "başlat", "öğret", "kaldır", "ısıttır"]
    ag_, veri = turet("ağ"), turet("veri")
    assert "ağlamak" in ag_["dolu"] and "verici" in veri["dolu"], "başka kökten eş yazımlı sözcük aday olmaz"  # type: ignore[operator]
    assert {"hızlandırma", "hızlandırıcı"} <= {x["bicim"] for x in turet("hız")["adaylar"]}  # type: ignore[attr-defined]
    assert "yükseksiz" not in {x["bicim"] for x in turet("yüksek")["adaylar"]} and "ölçekli" in {x["bicim"] for x in turet("ölçek")["adaylar"]}  # type: ignore[attr-defined]
    assert next(x for x in turet("iyon")["adaylar"] if x["bicim"] == "iyonlanma")["durum"] == "yerleşik"  # type: ignore[attr-defined]
    assert not {"damıtıltıcı", "damıttırtıcı"} & {x["bicim"] for x in turet("damıtmak")["adaylar"]} and "yakınsagı" not in r  # type: ignore[attr-defined]
    assert "ölçeklendirme" in {x["bicim"] for x in turet("ölçeklemek")["adaylar"]}, "-lAn-DIr- kurulur"  # type: ignore[attr-defined]
    for terim_, beklenen in {"orbit determination": "yörünge tayini", "station keeping": "istasyon tutma", "surrogate model": "vekil modeli", "trajectory optimization problem": "yörünge optimizasyon problemi"}.items():
        assert beklenen in [x["bicim"] for x in tamla(terim_, en_kok(terim_))][:4], (terim_, tamla(terim_, en_kok(terim_))[:4])
    assert not tamla("remote sensing"), "tanıklı terim parçalardan kurulmaz"
    for terim_, beklenen in {"heat resistant steel": "ısıya dayanıklı çelik", "patient specific implant": "hastaya özgü implant", "lead free solder": "kurşunsuz lehim", "risk averse investor": "riskten kaçınan yatırımcı", "snow covered area": "karla kaplı alan",
                             "neural network driven design": "sinir ağı güdümlü tasarım", "surface free energy": "yüzey serbest enerjisi", "hydrogen rich gas": "hidrojence zengin gaz", "hard and soft tissue": "sert ve yumuşak doku", "virus infected cell": "virüsle enfekte hücre"}.items():
        assert beklenen == tamla(terim_, en_kok(terim_))[0]["bicim"], (terim_, tamla(terim_, en_kok(terim_))[:3])
    assert "sinir ağına dayalı kontrolör" in {x["bicim"] for x in tamla("neural network based controller")} and not {"ısı dayanıklı çelik", "sinir ağı dayalı kontrolör"} & {x["bicim"] for t in ("heat resistant steel", "neural network based controller") for x in tamla(t)}
    assert yalin_tumlec("ilaç dirençli") == "ilaca dirençli" and not yalin_tumlec("altın kaplı") and not yalin_tumlec("sıcaklığa bağlı"), "hâl eki uyarısı"
    for r in S.tablo("niteleyici.csv"):
        assert r["ek"] in ("", "(y)A", "DAn", "(y)lA", "sIz", "CA") and r["ornek_en"] and r["ornek_tr"] and (int(r["terim"]) or r["derlem"]), r
    assert "istasyon tutma" in [x["bicim"] for x in terim("station keeping")["tamlamalar"]][:6], "tanığı zayıf terimde aday da gösterilir"  # type: ignore[attr-defined]
    assert {"arıza", "yetmezlik"} <= {r["tr"] for r in terim("failure")["tam"]} and "akma" in {r["tr"] for r in terim("yield")["tam"]}, "alana özgü anlam tabloda durur"  # type: ignore[attr-defined]
    assert ingilizce_mi("surrogate model") and not ingilizce_mi("vekil model") and not ingilizce_mi("model")
    assert {x["kavram"] for x in turet("çözmek", "araç")["adaylar"]} == {"araç"}  # type: ignore[attr-defined]
    for r in S.tablo("ekler.csv"):
        assert r["isleklik"] in ISLEKLIK and set(r["kavram"].split("; ")) - {""} <= {*KAVRAMLAR, "çatı"}, r["id"]
    assert all(set(a for a in (r["alan"] or "").split()) == set() or all(a[0] in ALANLAR for a in r["alan"].split()) for r in S.tablo("terimler.tsv.gz"))
