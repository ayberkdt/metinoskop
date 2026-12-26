#!/usr/bin/env python3
"""Özel ad ve kısaltma çekimi: `TDK'nin`, `Google'ın`, `Boğaziçi'nde`, `Türk Dil Kurumunun`.

Ek yazıma değil okunuşa uyar. Okunuşu yazıdan çıkmayan adın ek sınıfı `sozluk/veri/ozel-ad.tsv.gz`de durur: insan metinlerinde kesme
işaretinden sonra gelen ekler sayıldı. Tabloda olmayan ad kuralla çekilir: kısaltma harf harf ya da sözcük gibi, ad yazıldığı gibi okunur.

Sınıf iki harftir. İlki son ünlünün uyumu: `ı` (Ankara), `u` (NATO), `i` (Türkiye), `ü` (İTÜ). İkincisi son ses: `v` ünlü, `y` yumuşak ünsüz,
`s` sert ünsüz, `n` üçüncü kişi iyeliği (Boğaziçi). Komut satırı `sozluk.py` üzerindendir."""
from __future__ import annotations

import re
from functools import lru_cache

import sozluk as S

GENIS = {"ı": "a", "u": "a", "i": "e", "ü": "e"}
CEKIM = ("belirtme", "yönelme", "bulunma", "ayrılma", "ilgi", "vasıta")
HECELI = re.compile(r"(?:[bcçdfgğhjklmnprsştvyz]?[aeıioöuü](?:[bcçdfgğhjklmnprsştvyz](?![aeıioöuü]))?)+(?:(?<=[nrlşsf])[tkpçs])?")
# Kurum, kuruluş ve kurul adına gelen ek kesmeyle ayrılmaz (TDK): `Türk Dil Kurumunun`, `Boğaziçi Üniversitesine`
KURUM = frozenset("""kurumu kurulu kurultayı bakanlığı üniversitesi fakültesi enstitüsü müdürlüğü başkanlığı derneği vakfı birliği meclisi mahkemesi komisyonu merkezi odası partisi şirketi lisesi okulu hastanesi müzesi
 kütüphanesi belediyesi valiliği kaymakamlığı komutanlığı rektörlüğü dekanlığı bankası borsası ajansı konseyi federasyonu konfederasyonu sendikası kooperatifi tiyatrosu orkestrası kulübü örgütü teşkilatı dairesi savcılığı
 konsolosluğu büyükelçiliği holding laboratuvarı akademisi gazetesi yayınevi yayınları""".split())


@lru_cache(maxsize=None)
def ekler(sinif: str) -> dict[str, str]:
    """Sınıfın ekleri: `iv` → {belirtme: yi, yönelme: ye, …}. Çekim dışındaki anahtarlar denetimde kullanılır."""
    i, son = sinif
    a, y, n, d = GENIS[i], "y" * (son == "v"), {"v": "n", "n": "n"}.get(son, ""), {"s": "t", "n": "nd"}.get(son, "d")
    out = {"belirtme": ("n" if son == "n" else y) + i, "yönelme": ("n" if son == "n" else y) + a, "bulunma": d + a, "ayrılma": d + a + "n", "ilgi": n + i + "n",
           "vasıta": ("y" if son in "vn" else "") + "l" + a, "çoğul": "l" + a + "r", "iyelik": ("s" if son == "v" else "") + i, "ki": d + a + "ki",
           "bildirme": ("t" if son == "s" else "d") + i + "r", "geçmiş": ("y" if son in "vn" else "") + ("t" if son == "s" else "d") + i, "sıfat": "l" + i}
    ince = GENIS[i] == "e"
    return out | {"çoğul " + k: "l" + a + "r" + v for k, v in {"belirtme": "i" if ince else "ı", "yönelme": a, "bulunma": "d" + a, "ayrılma": "d" + a + "n", "ilgi": "in" if ince else "ın"}.items()}


SINIFLAR = tuple(i + son for i in "ıuiü" for son in "vysn")


def kisaltma(ad: str) -> bool:
    return len(ad) > 1 and ad.isalpha() and ad.upper() == ad


def uyum(harf: str) -> str:
    return ("u" if harf in S.YUVARLAK else "ı") if harf in S.KALIN else ("ü" if harf in S.YUVARLAK else "i")


def yazidan(ad: str) -> str:
    """Yazıldığı gibi okunan adın sınıfı: `Ankara` → ıv, `Zonguldak` → ıs, `COVID-19` → uy (on dokuz), `Chomsky` → iv, `Netflix` → is."""
    if m := re.search(r"\d+$", ad):
        return yazidan(S.sayi_okunusu(m[0]).split()[-1])
    w = "".join(c for c in S.tr_lower(ad) if c.isalpha())
    if re.search(r"[^aeıioöuü]y$", w):  # Kelly, City; Spotify, Shopify
        return "ıy" if w.endswith("fy") else "iv"
    unlu = [c for c in w if c in S.UNLULER]
    if not unlu:
        return "iv"
    return uyum(unlu[-1]) + ("v" if w[-1] in S.UNLULER else "s" if w[-1] in S.SERT + "xqc" else "y")


def harften(ad: str) -> str:
    """Harf harf okunan kısaltmanın sınıfı son harfin adındandır: `TDK` (ke) → iv, `DNA` (a) → ıv."""
    harf = S.tr_lower(ad)[-1]
    return (uyum(harf) if harf in S.UNLULER else "i") + "v"


def sozcuk_gibi(ad: str) -> bool:
    """`TÜBİTAK`, `NATO`, `YÖK` sözcük gibi okunur, `ABD`, `TRT`, `AB` harf harf."""
    w = S.tr_lower(ad)
    return bool(HECELI.fullmatch(w)) and (len(w) > 3 or bool(re.fullmatch(r"[^aeıioöuü][aeıioöuü][^aeıioöuü]|[aeıioöuü][^aeıioöuü][aeıioöuü]", w)))


def tahmin(ad: str) -> str:
    if m := re.search(r"[a-zçğıöşü]([A-ZÇĞİÖŞÜ]{2,})$", ad):  # MongoDB, PostgreSQL: sonu kısaltmadır
        return tablo().get(m[1], (tahmin(m[1]),))[0]
    return harften(ad) if kisaltma(ad) and not sozcuk_gibi(ad) else yazidan(ad)


# --------------------------------------------------------------------------- #
# Tablo ve çekim
# --------------------------------------------------------------------------- #

TUREMIS = re.compile(r"(?:l[ıiuü](?:l[ae]r)?|[cç][ae]|l[ae]r|l[ıiuü]k|[cç][ıiuü](?:l[ıiuü]k)?)$")


@lru_cache(maxsize=None)
def tablo() -> dict[str, tuple[str, int, int]]:
    """ad → (sınıf, gözlem, sınıfa uyan pay). Sayım 30 Kasım 2022'den önce yazılmış insan metinlerindendir."""
    return {r["ad"]: (r["sinif"], int(r["sayi"]), int(r["uyum"] or 0)) for r in S.tablo("ozel-ad.tsv.gz")}


@lru_cache(maxsize=None)
def kucukten() -> dict[str, str]:
    """`github` → `GitHub`: küçük harfle sorulan adın en sık yazılışı."""
    out: dict[str, str] = {}
    karma = lambda ad: any(c.isupper() for c in ad[1:]) and ad.upper() != ad  # noqa: E731 — `GitHub`, `Github`dan önce gelir
    for ad, (_s, n, _u) in sorted(tablo().items(), key=lambda x: (karma(x[0]), x[1][1])):
        out[S.tr_lower(ad)] = ad
    return out


def turemis(ad: str) -> bool:
    """`Türkçe`, `Avrupalı`, `Türkler`: yapım ya da çoğul eki almış özel adda sonraki ek kesmeyle ayrılmaz."""
    m = TUREMIS.search(ad)
    return bool(m) and not kisaltma(ad) and m.start() >= 3 and ad not in tablo() and (ad[: m.start()] in tablo() or S.tr_lower(ad) in S.dizin_madde())


def sinif(ad: str) -> tuple[str, int, int]:
    """(sınıf, gözlem, uyum). Tabloda olmayan adda gözlem 0'dır, sınıf yazıdan kestirilir."""
    son = ad.split()[-1]
    if r := tablo().get(ad) or tablo().get(son):
        return r
    if S.tamlanan(S.tr_lower(son)) and " " in ad:  # `Van Gölü`, `Atatürk Bulvarı`
        return yazidan(son)[0] + "n", 0, 0
    return tahmin(son), 0, 0


def kesme(ad: str) -> str:
    """Eki ayıran işaret. Kurum adında ve türemiş adda yoktur: `Türk Dil Kurumunun`, `Türkçenin`."""
    return "" if turemis(ad) or " " in ad and S.tr_lower(ad.split()[-1]) in KURUM else "'"


def cek(ad: str) -> list[tuple[str, str]]:
    if turemis(ad):
        k = S.tr_lower(ad)
        return [(h, ad + b[len(k):]) for h, b in S.cekim_tablosu(k) if h in CEKIM and b.startswith(k)]
    e, k = ekler(sinif(ad)[0]), kesme(ad)
    return [(h, f"{ad}{k}{e[h]}") for h in CEKIM + ("çoğul",) * kisaltma(ad)]  # çoğul eki kısaltmada kesmeyle ayrılır (`GPU'lar`), adda ayrılmaz (`Ahmetler`)


def ozel_mi(ifade: str) -> str:
    """Girdi özel ad ya da kısaltmaysa yazılışı, değilse boş. Küçük harfle yazılmış ad sözlükte ayrıca madde değilse tanınır: `github` → `GitHub`, `tdk` → `TDK`."""
    ad = " ".join(ifade.split())
    if any(c.isupper() for c in ad):
        return ad
    if ad in S.dizin_madde() or ad in S.kok_ozellikleri():
        return ""
    return kucukten().get(ad) or (ad.upper() if re.fullmatch(r"[bcçdfgğhjklmnprsştvyzqwx]{3,5}", ad) else "")


KUCUK_YAZILAN = frozenset("pet gap dos add mak led ras gib bab".split())  # küçük harfle yazılan sözcükle eş biçimli
EK_KODU = {"": "", "(y)I": "belirtme", "(y)A": "yönelme", "DA": "bulunma", "DAn": "ayrılma", "(y)lA": "vasıta", "(s)I": "iyelik"}


@lru_cache(maxsize=None)
def kisaltma_yazilisi(low: str) -> str:
    """Tablolarda küçük harfle duran kısaltmanın yazılışı: `aihm` → `AİHM`. Kısaltma değilse boş."""
    ad = kucukten().get(low, "")
    return ad if len(ad) > 2 and kisaltma(ad) and low not in KUCUK_YAZILAN and low not in S.dizin_madde() else ""


def ekli(ad: str, arketip: str) -> str:
    return ad + ("'" + ekler(sinif(ad)[0])[EK_KODU[arketip]] if arketip else "")


@lru_cache(maxsize=None)
def ek_adlari() -> dict[str, frozenset[str]]:
    out: dict[str, set[str]] = {}
    for s in SINIFLAR:
        for ad, e in ekler(s).items():
            out.setdefault(e, set()).add(ad)
    return {k: frozenset(v) for k, v in out.items()}


# Harfin yabancı ya da yaygın adıyla da okunan kısaltmalar: `SQL` (el), `PCR` (ar), `PKK` (ka). Denetim iki okunuşu da kabul eder.
HARF_OKUNUSU = {**{h: ("iy", "is") for h in "LMNFSXZ"}, "R": ("ıy",), "K": ("ıv",), "H": ("ıv", "ıs"), "Q": ("uv", "üv"), "W": ("uv",), "Y": ("ıy",)}


def okunuslar(ad: str) -> tuple[str, ...]:
    """Adın denetimde kabul edilen sınıfları, ilki önerilendir. Karar verilemiyorsa boş.

    Ad tabloda en az 20 gözlem ve %90 uyumla durmalıdır. Tabloda olmayan ünlüsüz kısaltma harf harf okunur."""
    harfler = ("iv", *HARF_OKUNUSU.get(ad[-1], ())) if kisaltma(ad) and S.tr_lower(ad)[-1] not in S.UNLULER else ()
    if (r := tablo().get(ad)) and r[1]:
        if r[1] < 20 or r[2] < 90 or len(ad) < 3 and (r[1] < 50 or not kisaltma(ad)):
            return ()
        return (r[0], *(harfler if r[0][1] == "v" else ()))
    return harfler if 2 < len(ad) < 6 and not re.search(r"[aeıioöuü]", S.tr_lower(ad)) else ()


def dogru_ek(ad: str, ek: str) -> str:
    """Kesmeden sonraki ek adın okunuşuna uymuyorsa doğrusu, uyuyorsa ya da karar verilemiyorsa boş: `TDK`, `nun` → `nin`."""
    siniflar = okunuslar(ad)
    if not siniflar or ek not in ek_adlari() or any(ek in ekler(s).values() for s in siniflar):
        return ""
    return next((b for a, b in ekler(siniflar[0]).items() if a in ek_adlari()[ek]), "")


KESMELI_RE = re.compile(r"(?<![\w'’.@/-])((?:[A-ZÇĞİÖŞÜÂÎÛ]|[a-z]{1,3}(?=[A-Z]))[\wâîûÂÎÛ]*(?:[-.&+][\wâîûÂÎÛ]+)*)(['’])([a-zçğıöşüâîû]{1,9})(?!\w)")


KESMESIZ_RE = re.compile(r"(?<![\w'’.@/#-])([A-ZÇĞİÖŞÜ][\wâîû]{4,})(?![\w'’])")


def kesmesiz(ad: str) -> str:
    """Kesmesi unutulmuş özel ad: `Ankaradan` → `Ankara'dan`. Başka bir ada ya da sözcüğe benzeyen (`Almanya`, `Denizde`) ve tek harfli ek alan biçim geçilir."""
    low = S.tr_lower(ad)
    if not ad[-2:].islower() or ad in tablo() or turemis(ad) or low in S.dizin_madde() or S.cozumle(low):
        return ""
    for i in range(len(ad) - 2, 2, -1):
        r = tablo().get(ad[:i])
        if r and r[1] >= 20 and r[2] >= 90 and r[0][1] != "n" and low[i:] in {v for k, v in ekler(r[0]).items() if k in ("bulunma", "ayrılma", "ilgi", "ki")} and low[:i] not in S.dizin_madde():
            return f"{ad[:i]}'{low[i:]}"
    return ""


def denetle(masked: str) -> list[tuple[str, str, int]]:
    """(biçim, doğrusu, konum): `TDK'nun` → `TDK'nin`, `Google'nin` → `Google'ın`."""
    out = [(m.group(0), m[1] + m[2] + d, m.start()) for m in KESMELI_RE.finditer(masked) if (d := dogru_ek(m[1], m[3]))]
    return out + [(m[1], d, m.start()) for m in KESMESIZ_RE.finditer(masked) if (d := kesmesiz(m[1]))]


def yazdir(ad: str) -> None:
    s, n, u = sinif(ad)
    for h, b in cek(ad):
        print(f"{h:<16}{b}")
    if turemis(ad):
        print("Türemiş ad: sonraki ek kesmeyle ayrılmaz.")
        return
    if not kesme(ad):
        print("Kurum adı: ek kesmeyle ayrılmaz (TDK).")
    if n and " " not in ad:
        print(f"Derlemde kesmeden sonraki {n} ekin %{u} kadarı bu okunuşa uyuyor.")
    elif ad in tablo():
        print("Derlemde yeterli tanığı yok, okunuşu elle yazıldı.")
    elif kisaltma(ad):
        print("Tabloda yok, " + ("sözcük gibi" if sozcuk_gibi(ad) else "harf harf") + " okunduğu varsayıldı.")
    elif " " not in ad and re.search(r"[^aeıioöuü]e$", S.tr_lower(ad)) and not re.search(r"\d$", ad) and S.tr_lower(ad) not in S.kok_ozellikleri():
        e = ekler(yazidan(ad[:-1]))
        print("Tabloda yok. Yabancı adda ek okunuşa uyar, son `e` okunmuyorsa: " + ", ".join(f"{ad}'{e[h]}" for h in CEKIM[:5]))
    elif re.search(r"[qwx]|(\w)\1$", S.tr_lower(ad)):
        print("Tabloda yok, yazıldığı gibi okunduğu varsayıldı. Yabancı adda ek okunuşa uyar: `Shakespeare'in`, `Google'ın`.")


def self_test() -> None:
    for ad, beklenen in {"TÜBİTAK": "TÜBİTAK'a TÜBİTAK'ta TÜBİTAK'ın", "TDK": "TDK'ye TDK'de TDK'nin", "NATO": "NATO'ya NATO'da NATO'nun", "Zonguldak": "Zonguldak'a Zonguldak'ta Zonguldak'ın", "Google": "Google'a Google'da Google'ın",
                         "Boğaziçi": "Boğaziçi'ne Boğaziçi'nde Boğaziçi'nin", "Van Gölü": "Van Gölü'ne Van Gölü'nde Van Gölü'nün", "Türk Dil Kurumu": "Türk Dil Kurumuna Türk Dil Kurumunda Türk Dil Kurumunun", "Türkçe": "Türkçeye Türkçede Türkçenin",
                         "COVID-19": "COVID-19'a COVID-19'da COVID-19'un", "GPT-4": "GPT-4'e GPT-4'te GPT-4'ün", "Shakespeare": "Shakespeare'e Shakespeare'de Shakespeare'in", "MongoDB": "MongoDB'ye MongoDB'de MongoDB'nin"}.items():
        f = dict(cek(ad))
        assert f"{f['yönelme']} {f['bulunma']} {f['ilgi']}" == beklenen, (ad, f)
    assert ekli(kisaltma_yazilisi("aihm"), "(y)A") == "AİHM'e" and not kisaltma_yazilisi("pet")
    assert ozel_mi("github") == "GitHub" and ozel_mi("masa") == "" and ozel_mi("tdk") == "TDK"
    metin = "TDK'nun kararı, Google'nin geliri, ABD'ne gitti. Türkiyenin nüfusu. PKK'nin, PKK'nın, SQL'in, LDL'e, LDL'ye, Facebook’da, Boğaziçi'de. Denizde yüzdü, Almanya büyük, Türkçenin eki, Avrupalılar, Selime geldi, RumeliDE dergisi."
    assert [(b, d) for b, d, _i in denetle(metin)] == [("TDK'nun", "TDK'nin"), ("Google'nin", "Google'ın"), ("ABD'ne", "ABD'ye"), ("Facebook’da", "Facebook’ta"), ("Boğaziçi'de", "Boğaziçi'nde"), ("Türkiyenin", "Türkiye'nin")], denetle(metin)
    for ad, (s, n, u) in tablo().items():
        assert s in SINIFLAR and (n >= 5 and 0 < u <= 100 or n == u == 0), (ad, s, n, u)
