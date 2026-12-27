#!/usr/bin/env python3
"""Metinoskop sözlüğü: anlam, köken, kullanım, eşdizim, sözcük ailesi, terim ve ek davranışı.

Usage:
    python scripts/sozluk.py bak kitabımızdan          # ekli biçim de aranır
    python scripts/sozluk.py bak ağaç --tam            # bütün anlamlar, 32 Türk dili
    python scripts/sozluk.py dlt ütük                  # Dîvânu Lugâti't-Türk maddesi
    python scripts/sozluk.py dlt --alan bitki          # alan dizini
    python scripts/sozluk.py ara "bıçak"               # ters arama: anlamdan maddeye
    python scripts/sozluk.py yakin mutluluk            # yakın anlam adayları, köken katmanıyla
    python scripts/sozluk.py kullanim yalnızca         # türlere göre sıklık, yapay metindeki kat
    python scripts/sozluk.py esdizim karar --tur haber # insan metninde birlikte geçtiği sözcükler
    python scripts/sozluk.py esdizim karar yapmak      # bu ikisi birlikte kullanılıyor mu, yerine ne deniyor
    python scripts/sozluk.py istem değinmek            # eylemin istediği hâl eki, oranıyla
    python scripts/sozluk.py fark neden sebep          # yakın iki sözcük nerede ayrılıyor
    python scripts/sozluk.py terim "remote sensing"    # Türk araştırmacıların yazdığı karşılık, sayısıyla
    python scripts/sozluk.py aile ölçmek               # aynı kökten türeyenler
    python scripts/sozluk.py yapi sürdürülebilirlik    # taban ve ek zinciri
    python scripts/sozluk.py ekler --kavram araç       # yapım ekleri, işlevi ve işlekliği (tek ek: ekler -sAl)
    python scripts/sozluk.py oge -ization              # yabancı ögenin Türkçedeki yolu
    python scripts/sozluk.py turet ölçek --kavram araç # terim adayları (yerleşik olanı işaretler)
    python scripts/sozluk.py koken gönül               # köken zaman çizgisi
    python scripts/sozluk.py ek hat                    # hattı, hatta, hattan ...
    python scripts/sozluk.py desen "k?l?ç"             # joker arama (? tek harf, * herhangi)
    python scripts/sozluk.py denetle metin.md          # ek uyumu, eskimiş sözcük, sözlükte olmayan biçim, sözcük paleti
    python scripts/sozluk.py web                       # tarayıcıda çalışan tek dosya üret
    python scripts/sozluk.py kaynaklar
    python scripts/sozluk.py web --yerel               # kurduğunuz kaynakları da sayfaya kat (kişisel kullanım)
    python scripts/sozluk.py kur vikisozluk            # Türkçe tanımlar: 88 bin madde, yalnız bu bilgisayara iner
    python scripts/sozluk.py kur kenet                 # KeNet Türkçe WordNet
    python scripts/sozluk.py ekle --ad benim-dlt --dosya words.json   # kendi kaynağınız, yalnız bu bilgisayarda
    python scripts/sozluk.py --self-test

The dictionary supplies evidence, not edits: a record never by itself justifies replacing a word in a
text (references/sozluk.md). Data lives in ``sozluk/veri/``; licences and provenance are listed in
``sozluk/kaynaklar.csv``. Sources you add or install go to ``~/.local/share/metinoskop`` (or
``$METINOSKOP_SOZLUK``) and never enter the repository. Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import csv
import difflib
import fnmatch
import gzip
import hashlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from collections import defaultdict
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERI = ROOT / "sozluk" / "veri"
KAYNAKLAR = ROOT / "sozluk" / "kaynaklar.csv"
YEREL = Path(os.environ.get("METINOSKOP_SOZLUK") or Path.home() / ".local" / "share" / "metinoskop")

UNLULER = "aeıioöuüâîû"
KALIN = "aıouâû"
YUVARLAK = "oöuüû"
SERT = "fstkçşhp"
DONEMLER = {  # sıra zaman çizgisinin sırasıdır
    "trk-pro": "Ana Türkçe", "trk-cmn-pro": "Ana Ortak Türkçe", "trk-ogz-pro": "Ana Oğuzca", "otk": "Eski Türkçe", "oui": "Eski Uygurca",
    "xqa": "Karahanlı Türkçesi", "kpc": "Kıpçakça", "chg": "Çağatayca", "oat": "Eski Anadolu Türkçesi", "ota": "Osmanlı Türkçesi",
}
ESKIMIS_RE = re.compile(r"^\((?:[^)]*\b)?(?:archaic|obsolete|dated|hist\.|now hist\.|dialectal|regional|rare)\b", re.I)


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def tr_lower(text: str) -> str:
    return text.replace("I", "ı").replace("İ", "i").lower()


# Çeviriyazı harfleri ve Türkçe harfler tek arama anahtarına iner: `ḳılıç`, `kılıç`, `kilic` aynı yere düşer.
KATLA = str.maketrans({
    "ı": "i", "ï": "i", "î": "i", "ş": "s", "š": "s", "ç": "c", "č": "c", "ğ": "g", "ġ": "g", "ɣ": "g", "γ": "g", "ö": "o", "ȫ": "o",
    "ü": "u", "ǖ": "u", "û": "u", "ū": "u", "â": "a", "ā": "a", "ä": "e", "ė": "e", "ẹ": "e", "ē": "e", "é": "e", "ō": "o", "ī": "i",
    "ḳ": "k", "q": "k", "ŋ": "n", "ñ": "n", "ń": "n", "ẕ": "d", "ḍ": "d", "δ": "d", "ḏ": "d", "ḫ": "h", "x": "h", "ḥ": "h", "ǯ": "c", "ǰ": "c",
    "ž": "j", "ŕ": "r", "ĺ": "l", "w": "v", "ṭ": "t", "ṣ": "s", "ż": "z", "ẓ": "z",
})


def anahtar(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", tr_lower(text).translate(KATLA)).strip()


@lru_cache(maxsize=None)
def tablo(name: str) -> list[dict[str, str]]:
    path = VERI / name
    opener = gzip.open if name.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:  # type: ignore[operator]
        if name.endswith(".csv"):
            return list(csv.DictReader(handle))
        lines = handle.read().replace("\r\n", "\n").split("\n")  # Windows'ta git satır sonunu çevirebilir
    header = lines[0].split("\t")
    return [dict(zip(header, line.split("\t"))) for line in lines[1:] if line]


@lru_cache(maxsize=None)
def yazimlar() -> dict[str, dict[str, str]]:
    """İkinci yazım → TDK yazımı: `metod` → `metot`, `hammadde` → `ham madde`. `karar` sütunu `not` ise terim dizini yaygın biçimi gösterir: `tiroid`."""
    return {r["bicim"]: r for r in tablo("yazim.csv")}


# Yazımı ayrılan gövdenin alabileceği çekim ekleri. Yumuşayan son ünsüzden sonra ünlüyle başlayan ek iki yazımda aynıdır: `metodu` doğrudur.
YAZIM_EKI = (r"(?:l[ae]r)?(?:[ıiuü]m[ıiuü]z|[ıiuü]n[ıiuü]z|[ıiuü]m|[ıiuü]n|s[ıiuü]|[ıiuü])?(?:n?[ıiuü]n|y?[ıiuü]|n[ıiuü]|y?[ae]|n[ae]|n?d[ae]n?|t[ae]n?|yl[ae]|l[ae]|[cç][ae])?"
             r"(?:l[ıiuü]k?|s[ıiuü]z)?(?:d[ıiuü]r|t[ıiuü]r|ki)?")


def uydur(govde: str, ek: str) -> str:
    """Eki yeni gövdenin son ünlüsüne ve ünsüzüne uydurur: `makine` + `yı` → `makineyi`, `metot` + `da` → `metotta`."""
    out = govde
    for i, c in enumerate(ek):
        son = next((x for x in reversed(out) if x in UNLULER), "e")
        if c in "ae":
            c = "a" if son in KALIN else "e"
        elif c in "ıiuü":
            c = ("u" if son in YUVARLAK else "ı") if son in KALIN else ("ü" if son in YUVARLAK else "i")
        elif not i and c in "dtcç":
            c = {"d": "t", "c": "ç"}.get(c, c) if out[-1] in SERT else {"t": "d", "ç": "c"}.get(c, c)
        out += c
    return out


def yazim_coz(sozcuk: str) -> tuple[dict[str, str], str]:
    """İkinci yazımın satırı ve metinde duracak doğrusu: `laboratuarda` → `laboratuvarda`, `yeralan` → `yer alan`. Yazım doğruysa boş döner."""
    y, bilinen = yazimlar(), (kok_ozellikleri(), dizin_madde())
    if sozcuk in y or sozcuk in bilinen[0]:
        return (y[sozcuk], y[sozcuk]["dogru"]) if sozcuk in y else ({}, "")
    if r := y.get(sozcuk + "mak") or y.get(sozcuk + "mek"):  # `sağol`, `terket`
        return r, r["dogru"][:-3]
    son = lambda s: next((c for c in reversed(s) if c in UNLULER), "")  # noqa: E731
    for i in range(len(sozcuk) - 1, 3, -1):
        govde, ek = sozcuk[:i], sozcuk[i:]
        if (r := y.get(govde)) and not ((govde[-1] in "dbcğ" or govde == "ritm") and ek[0] in UNLULER) and re.fullmatch(YAZIM_EKI, ek):
            ayni = son(govde) == son(r["dogru"])  # `orjinali`: ünlü değişmediyse ek yazarın yazdığı gibi kalır
            return r, uydur(r["dogru"], ek[0]) + ek[1:] if ayni and ek[0] in "dtcç" else r["dogru"] + ek if ayni else uydur(r["dogru"], ek)
        if ek[0] in UNLULER and govde[-1] in "ğcbd" and (r := y.get(govde[:-1] + dict(zip("ğcbd", "kçpt"))[govde[-1]])) and r["bicim"][-1] == r["dogru"][-1] and re.fullmatch(YAZIM_EKI, ek):  # `bir çoğu` → `birçoğu`
            return r, r["dogru"][:-1] + govde[-1] + ek
        if govde.endswith(("et", "ed")) and (r := y.get(govde[:-1] + "tmek")):
            return r, r["dogru"][:-4] + govde[-1] + ek
        if govde in bilinen[0] or govde in bilinen[1]:  # `varoluşsal`: `varolmak` değil `varoluş`
            return {}, ""
        if (r := y.get(govde + "mak") or y.get(govde + "mek")) and EYLEM_RE.fullmatch(ek):  # `yeralan`, `yokoldu`
            return r, r["dogru"][:-3] + ek
        if re.match(r"l[ae]r[ıi]", ek) and (r := next((y[govde + c] for c in "ıiuü" if govde + c in y), None)) and not r["dogru"].endswith(" ki"):  # `işyeri` → `işyerleri`
            return r, r["dogru"][:-1] + ek
    return {}, ""


def yazim_bul(sozcuk: str) -> dict[str, str]:
    """Metindeki sözcük ikinci yazımın çekimli biçimi mi: `laboratuarda` → `laboratuvar`, `haketti` → `hak etmek`. Değilse boş sözlük."""
    return yazim_coz(sozcuk)[0]


SORU_RE = re.compile(r"(.*[^\Waeıioöuüâîû\d_])(m[ıiuü](?:s[ıiuü]n(?:[ıiuü]z)?|y[ıiuü][mz]|yd[ıiuü]\w*|ym[ıiuü]ş\w*|d[ıiuü]r)?)")
SORU_ACIK_RE = re.compile(r"(bu|şu|böyle|öyle|şöyle|.+[dt][ıiuü](?:[nk]|n[ıiuü]z|l[ae]r)?)(m[ıiuü])")
KOSUL_DE_RE = re.compile(r"(.+s[ae])(d[ae])")
KIP_RE = re.compile(r"(?:yor|[aeıiuü]r|r|m[ae]z|[dt][ıiuü]|m[ıiuü]ş|[ae]c[ae]k|m[ae]l[ıi]|s[ae])(?:l[ae]r|[mnk]|[ıiuü]m|[ıiuü]z|s[ıiuü]n(?:[ıiuü]z)?|n[ıiuü]z)?$")
BOZUK_GECMIS_RE = re.compile(r"[^fstkçşhp]t[ıiuü](?:[mnk]|l[ae]r|n[ıiuü]z)?$")  # `fırlatımı` bir addır, `fırlatı mı` değil
SORU_KISA = frozenset("bu şu böyle öyle şöyle var yok çok hiç zor boş geç tek kim".split())


def ayrik_ek(low: str) -> str:
    """Bitişik yazılmış soru eki ya da bağlaç: `olurmu` → `olur mu`, `olsada` → `olsa da`. `Evimi`, `filmi`, `masada` bu değildir; onlarda boş döner."""
    def uyar(sol: str, sag: str) -> bool:
        son, ilk = (next((c for c in s if c in UNLULER), "") for s in (reversed(sol), sag))
        return ilk == ({"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}.get(son) if sag[0] == "m" else "a" if son in KALIN else "e")

    cozum = cozumle(low, 12)
    if cozum:  # ünsüzden sonra gelen `mı` iyelik eki olamaz: `evimi` ama `evmi`
        madde, ek = cozum[0]
        m = SORU_RE.fullmatch(low) or (SORU_ACIK_RE.fullmatch(low) if madde in SORU_KISA else None)
        if not m or not uyar(m[1], m[2]) or any(len(e) < len(m[2]) for _madde, e in cozum):
            return ""
        if madde.endswith(("mak", "mek")):  # soru eki yalın gövdeye gelmez: `gelirmi` olur, `gelmi` olmaz
            return f"{m[1]} {m[2]}" if KIP_RE.search(ek[: len(ek) - len(m[2])]) else ""
        return f"{m[1]} {m[2]}" if m[1] in SORU_KISA or len(m[1]) > 3 and (m[1] in kok_ozellikleri() or m[1] in dizin_madde()) else ""
    m = SORU_RE.fullmatch(low) or SORU_ACIK_RE.fullmatch(low) or KOSUL_DE_RE.fullmatch(low)
    if not m or not uyar(m[1], m[2]) or not (ic := cozumle(m[1])) or not ic[0][0].endswith(("mak", "mek")) or not KIP_RE.search(ic[0][1]) or BOZUK_GECMIS_RE.search(m[1]):
        return ""
    return f"{m[1]} {m[2]}"


def eylem_gibi(bicim: str) -> bool:
    """Cümle başındaki `Olurmu` soru ekidir, `Selmi` özel ad olabilir."""
    return bicim in ("var", "yok", "değil") or any(madde.endswith(("mak", "mek")) and ek for madde, ek in cozumle(bicim)[:3])


def ayri_yazilmis(once: str, low: str, sonra: str) -> str:
    """Bitişik yazılması gereken öbek: `bir çoğu` → `birçoğu`. `Bir çok güzel ev` ile `hiç bir araya gelmedik` bu değildir, onlarda boş döner."""
    if once not in {b.split()[0] for b in yazimlar() if " " in b}:
        return ""
    r, dogru = yazim_coz(f"{once} {low}")
    cozum = cozumle(low)
    if r and cozum and not cozum[0][0].endswith(("mak", "mek")) and (r["bicim"].endswith(("mak", "mek")) or len(cozum[0][0]) > len(r["bicim"].split()[-1]) + 1):  # `ön görüşme`, `bir çoğunluk` başka sözcüktür
        return ""
    if not r or " " not in r["bicim"] or r["bicim"] == "bir çok" and katman("kullanim").profiller().get(sonra, {}).get("tur") == "sıfat" or r["bicim"] == "hiç bir" and sonra.startswith("ara"):
        return ""
    return dogru


def yazim_notlari(bicimler: Iterable[str]) -> list[str]:
    """Gösterilen biçimlerin yazımı ikiliyse TDK yazımı ile derlemdeki pay: `ham madde` (TDK), `hammadde` %91."""
    out = []
    for r in yazimlar().values():
        aranan, n, m = r["bicim"] if r["karar"] == "not" else r["dogru"], int(r["bicim_sayi"]), int(r["dogru_sayi"])
        if n > m and n >= 20 and any(f" {aranan}" in f" {tr_lower(b)}" for b in bicimler):
            out.append(f"{r['dogru']} (metinlerin %{100 * n // (n + m)} kadarı {r['bicim']} yazıyor)")
    return out


@lru_cache(maxsize=None)
def dizin_madde() -> dict[str, list[dict[str, str]]]:
    """Türkçe harfleriyle tam madde → çağdaş kayıtlar."""
    found: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tablo("turkce.tsv.gz"):
        found[tr_lower(row["madde"])].append(row)
    return found


def katman(ad: str):
    """`turetim` ya da `kullanim` modülü. Bu dosya doğrudan çalışırken ikinci bir kopyası yüklenmez."""
    sys.modules.setdefault("sozluk", sys.modules[__name__])
    if str(ROOT / "scripts") not in sys.path:
        sys.path.insert(0, str(ROOT / "scripts"))
    return importlib.import_module(ad)


@lru_cache(maxsize=None)
def dizin(name: str, *alanlar: str) -> dict[str, list[dict[str, str]]]:
    found: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in tablo(name):
        for alan in alanlar:
            key = anahtar(row[alan])
            if key and row not in found[key]:
                found[key].append(row)
    return found


# --------------------------------------------------------------------------- #
# Ek davranışı: ünlü uyumu, benzeşme ve köke bağlı istisnalar.
# --------------------------------------------------------------------------- #

DUZELT = str.maketrans("âîû", "aiu")
SERTLESEN = {"b": "p", "c": "ç", "d": "t", "ğ": "k"}
# Kuralın dışında kalan yazımlar (TDK Yazım Kılavuzu ve Güncel Türkçe Sözlük).
YAZIM_ISTISNASI = {**{w: w for w in ("hâlâ", "âlâ", "pekâlâ", "millî", "daimî", "rahîm")}, "tâbi": "tabi", "tâbiiyet": "tabiiyet", "hâdise": "hadise", "hâdisat": "hadisat", "hâsıla": "hasıla", "hâsılat": "hasılat"}


@lru_cache(maxsize=None)
def _ad_kokleri() -> dict[str, set[str]]:
    """Düzeltme işareti atılmış ad kökü → ses özellikleri."""
    found: dict[str, set[str]] = {}
    for row in tablo("kokler.tsv.gz"):
        if row["tur"] == "ad":
            found.setdefault(row["kok"].translate(DUZELT), set()).update(row["ozellik"].split("; "))
    return found


def nispeti_karisir(govde: str) -> bool:
    """Nispet eki `-î`, adın `-i` almış biçimiyle eş yazımlı olur mu? `asker`: askeri ile karışır; `hukuk`: hukuku ile karışmaz."""
    g, adlar = govde.translate(DUZELT), _ad_kokleri()
    if not g or g[-1] in UNLULER:
        return False
    sertler = [""] + ([SERTLESEN[g[-1]]] if g[-1] in SERTLESEN else [])
    adaylar = [(g[:-1] + s if s else g, "") for s in sertler]
    if len(g) > 2 and g[-1] == g[-2]:  # hiss- → his
        adaylar += [(g[:-2] + (s or g[-1]), "ikizleşme") for s in sertler]
    elif len(g) > 2 and g[-2] not in UNLULER:  # resm- → resim
        adaylar += [(g[:-1] + u + (s or g[-1]), "ünlü düşmesi") for u in "iıeuü" for s in sertler]
    for aday, kosul in adaylar:
        oz = adlar.get(aday)
        if oz is None or (kosul and kosul not in oz) or (aday == g and g[-1] == "k" and hece(g) > 1 and "yumuşamaz" not in oz):  # meslek → mesleği
            continue
        son = next(c for c in reversed(aday) if c in UNLULER)
        if son in "ei" or (son in "aı" and "ince ek" in oz):
            return True
    return False


@lru_cache(maxsize=None)
def guncel_yazim(kok: str) -> str:
    """Düzeltme işaretinin bugünkü yazımı: `silâh` → `silah`, `hukukî` → `hukuki`; `kâğıt`, `âşık`, `askerî` olduğu gibi kalır.

    Kural TDK Yazım Kılavuzu'nundur: ince l'den sonra cins adda işaret konmaz, nispet eki ancak ad çekimiyle karışacaksa işaret alır."""
    if kok in YAZIM_ISTISNASI or not re.search("[âîû]", kok):
        return YAZIM_ISTISNASI.get(kok, kok)
    out = ""
    for i, c in enumerate(kok):
        if c in "âû" and out.endswith("l") and not kok.startswith(("hâlâ", "pekâlâ")):
            c = c.translate(DUZELT)
        elif c == "î" and not re.search(r"(?:mill|resm)$", kok[:i]) and not (i == len(kok) - 1 and nispeti_karisir(kok[:i])):
            c = "i"
        out += c
    return out


# Eş yazımlı iki kök ayrı çekimlenir; sık olanın özelliği geçerlidir, ötekinin biçimi `bak` çıktısında yazar.
ES_YAZIMLI: dict[str, tuple[tuple[str, ...], str]] = {
    "set": ((), "seddi (engel, Çin Seddi)"), "hal": (("ince ek",), "halli (çözme)"), "koyun": ((), "koynu (kucak)"), "bol": ((), "bolü (içki)"), "sin": ((), "sinni (yaş)"),
    "katil": ((), "katli (öldürme)"), "uğur": ((), "uğru (uğruna)"), "kayın": ((), "kaynı (kayınbirader)"), "şık": (("ikizleşme",), "şıkı (zarif)"), "sır": (("ikizleşme",), "sırı (kaplama)"),
}


@lru_cache(maxsize=None)
def kok_ozellikleri() -> dict[str, tuple[set[str], set[str]]]:
    """kök → (türler, ses özellikleri). Eski yazımlı kök (`silâh`) güncel yazımıyla da (`silah`) bulunur."""
    found: dict[str, tuple[set[str], set[str]]] = {}
    for row in tablo("kokler.tsv.gz"):
        for kok in {row["kok"], guncel_yazim(row["kok"])}:
            turler, ozellik = found.setdefault(kok, (set(), set()))
            turler.add(row["tur"])
            ozellik.update(x for x in row["ozellik"].split("; ") if x)
    for kok, (ozellik_, _oteki) in ES_YAZIMLI.items():
        found[kok] = (found[kok][0], set(ozellik_))
    # Vikisözlük'ün belirtme biçimi (`-ni`) gizli iyeliği gösterir: sözdizimi → sözdizimini
    for row in tablo("turkce.tsv.gz"):
        madde = row["madde"]
        if row["cekim"][:3] in ("-nı", "-ni", "-nu", "-nü") and " " not in madde and madde[-1] in "ıiuü" and madde == tr_lower(madde) and madde not in ("çini", "tecelli"):
            turler, ozellik = found.setdefault(madde, (set(), set()))
            turler.add(row["tur"])
            ozellik.add("birleşik iyelik")
    for madde in ("birbiri", "biri", "birisi", "hepsi", "hiçbiri", "kimi", "kimisi", "çoğu", "birçoğu"):  # birbirini, hepsinde
        found.setdefault(madde, ({"adıl"}, set()))[1].add("birleşik iyelik")
    for r in tablo("cekim.csv"):  # derlemin ve Vikisözlük'ün düzelttiği kök özellikleri
        turler, ozellik = found.setdefault(r["madde"], (set(), set()))
        turler.update(() if turler else {"eylem"} if re.search(r"m[ae]k$", r["madde"]) else {"ad"})
        if r["islem"] == "ekle":
            ozellik.add(r["ozellik"])
            ozellik.discard({"yumuşama": "yumuşamaz", "yumuşamaz": "yumuşama"}.get(r["ozellik"], ""))
        elif r["islem"] == "çıkar":
            ozellik.discard(r["ozellik"])
    return found


@lru_cache(maxsize=None)
def iyeliksiz(kok: str) -> str:
    """Birleşik adın iyeliksiz gövdesi: `zeytinyağı` → `zeytinyağ`, `ayçiçeği` → `ayçiçek`, `denizanası` → `denizana`."""
    if kok in IYELIKSIZ:
        return IYELIKSIZ[kok]
    govde = kok[:-1] if re.search(r"[^aeıioöuüâîû]s[ıiuü]$", kok) else re.sub(r"s?[ıiuü]$", "", kok)
    sert = SERTLESEN.get(govde[-1])
    if not sert:
        return govde

    def bilinen_son(s: str) -> int:
        return next((len(s) - i for i in range(1, len(s) - 1) if kok_ozellikleri().get(s[i:], ({"eylem"},))[0] != {"eylem"}), 0)

    yumusak, sertli = bilinen_son(govde), bilinen_son(govde[:-1] + sert)
    return govde if yumusak and yumusak >= sertli else govde[:-1] + sert


IYELIKSIZ = {"soyadı": "soyad", "kafatası": "kafatas", "hepsi": "hep", "birisi": "biri", "kimisi": "kimi"}


def hece(text: str) -> int:
    return sum(c in UNLULER for c in text)


def yumusar(kok: str, turler: set[str], ozellik: set[str]) -> bool:
    if "yumuşama" in ozellik:
        return True
    if "yumuşamaz" in ozellik or "ince ek" in ozellik or "eylem" in turler and len(turler) == 1:
        return False
    return kok.endswith("nk") or (hece(kok) > 1 and kok[-1] in "pçtk") or (hece(kok) > 1 and kok.endswith("og"))


def unlu_onu_govde(kok: str) -> str:
    """Ünlüyle başlayan ek önündeki gövde: `kitab`, `hakk`, `gönl`, `reng`."""
    turler, ozellik = kok_ozellikleri().get(kok, (set(), set()))
    govde = kok
    if "ünlü düşmesi" in ozellik and hece(kok) > 1:
        i = max(i for i, c in enumerate(kok) if c in UNLULER)
        govde = kok[:i] + kok[i + 1:]
    if yumusar(kok, turler, ozellik):
        son = {"p": "b", "ç": "c", "t": "d", "k": "g" if govde.endswith("nk") else "ğ", "g": "ğ"}.get(govde[-1])
        govde = govde[:-1] + son if son else govde
    if "ikizleşme" in ozellik:
        govde += govde[-1]
    return govde


# Kök listesinde başka bir sözcük olarak da duran iyelikli biçimler: `bilim adamı`, `doğum günü`, `su altı`
AYRI_IYELIK = {"adamı": "adam", "günü": "gün", "yağı": "yağ", "bağı": "bağ", "altı": "alt", "eti": "et", "suyu": "su", "oğlu": "oğul", "rengi": "renk", "kırıklığı": "kırıklık"}


@lru_cache(maxsize=None)
def tamlanan(sozcuk: str) -> str:
    """Ayrı yazılan tamlamanın ikinci sözcüğü iyelik eki almışsa yalın gövdesi: `(iş) birliği` → `birlik`, `(veri) tabanı` → `taban`. `(ön) yargı` almamıştır."""
    if sozcuk in AYRI_IYELIK:
        return AYRI_IYELIK[sozcuk]
    if m := re.fullmatch(r"(\w+)l[ae]r[ıi]", sozcuk):
        return m.group(1)
    if sozcuk[-1:] not in "ıiuü" or len(sozcuk) < 3 or sozcuk in kok_ozellikleri():
        return ""
    govde = sozcuk[:-2] if re.search(r"[aeıioöuüâîû]s[ıiuü]$", sozcuk) else sozcuk[:-1]
    bilir = lambda g: kok_ozellikleri().get(g, ({"eylem"},))[0] != {"eylem"} or g in dizin_madde() and not g.endswith(("mak", "mek"))  # noqa: E731
    yedek = sozcuk[:-2] + "k" if re.search(r"\w\wğ[ıiuü]$", sozcuk) else ""  # (kan) pulcuğu: tabanı sözlükte yoksa da -ğI iyeliktir
    return next((g for g in (govde, govde[:-1] + SERTLESEN.get(govde[-1:], "?")) if len(g) > 1 and bilir(g) and cek(g, "(s)I") == sozcuk), yedek)


# Kuralla çekilmeyen adıllar, CEKIM sırasıyla. `-`: o hâl kullanılmaz. Tarayıcı bu tabloyu sayfanın verisinden okur.
DUZENSIZ = {
    "ben": "beni bana bende benden benim benimle - -", "sen": "seni sana sende senden senin seninle - -", "o": "onu ona onda ondan onun onunla onlar -",
    "biz": "bizi bize bizde bizden bizim bizimle bizler -", "siz": "sizi size sizde sizden sizin sizinle sizler -",
    "bu": "bunu buna bunda bundan bunun bununla bunlar -", "şu": "şunu şuna şunda şundan şunun şununla şunlar -",
    "kendi": "kendini kendine kendinde kendinden kendinin kendiyle kendileri kendisi", "kim": "kimi kime kimde kimden kimin kiminle kimler kimi",
    "ne": "neyi neye nede neden neyin neyle neler nesi", "herkes": "herkesi herkese herkeste herkesten herkesin herkesle - -",
    "biri": "birini birine birinde birinden birinin biriyle birileri birisi", "birisi": "birisini birisine birisinde birisinden birisinin birisiyle birileri -",
    "kimi": "kimini kimine kiminde kiminden kiminin kimiyle kimileri kimisi", "kimisi": "kimisini kimisine kimisinde kimisinden kimisinin kimisiyle kimileri -",
    "hepsi": "hepsini hepsine hepsinde hepsinden hepsinin hepsiyle - -", "hiçbiri": "hiçbirini hiçbirine hiçbirinde hiçbirinden hiçbirinin hiçbiriyle - -",
    "tümü": "tümünü tümüne tümünde tümünden tümünün tümüyle - -", "birkaçı": "birkaçını birkaçına birkaçında birkaçından birkaçının birkaçıyla - -",
    "birbiri": "birbirini birbirine birbirinde birbirinden birbirinin birbiriyle birbirleri -", "hangisi": "hangisini hangisine hangisinde hangisinden hangisinin hangisiyle hangileri -",
    "bazısı": "bazısını bazısına bazısında bazısından bazısının bazısıyla bazıları -", "ertesi": "- ertesine ertesinde ertesinden - - - -",
    "hep": "- - - - - - - hepsi", "bazı": "- - - - - - bazıları bazısı", "hangi": "- - - - - - hangileri hangisi", "gibi": "- - - - - - gibiler gibisi",
    "birçok": "- - - - - - - birçoğu", "birkaç": "- - - - - - - birkaçı", "gözaltı": "gözaltını gözaltına gözaltında gözaltından gözaltının gözaltıyla gözaltılar -",
}
ADIL_GOVDESI = {"o": "on", "bu": "bun", "şu": "şun"}  # onca, bunsuz


def zamir_n(kok: str) -> bool:
    """İlgi eki `-ki` ile biten adıl hâl ekinden önce n alır: `ötekini`, `sonrakine`, `benimkinde`."""
    return kok in ("öteki", "beriki", "öbürkü", "deminki") or len(kok) > 4 and kok.endswith(("ki", "kü")) and kok not in kok_ozellikleri()


def ekle(kok: str, arketip: str) -> str:
    """Arketipten çekimli biçim: `ekle('hak', '(y)I')` → `hakkı`. A = a/e, I = ı/i/u/ü, D = d/t. Çok sözcüklü adda son sözcük çekilir."""
    kok = tr_lower(kok)
    if " " in kok and kok not in kok_ozellikleri():
        on, _bosluk, son = kok.rpartition(" ")
        return f"{on} {cek(son, arketip, '' if son == 'altı' and on.split()[-1] in ONLAR[1:] else tamlanan(son))}"
    return cek(kok, arketip)


def cek(kok: str, arketip: str, govde_: str = "") -> str:
    if kok in DUZENSIZ and not govde_:
        bicim = dict(zip((a for _ad, a in CEKIM[1:]), DUZENSIZ[kok].split())).get(arketip, "-")
        if bicim != "-":
            return bicim
        if kok in ADIL_GOVDESI and arketip in ("CA", "sIz"):
            return cek(ADIL_GOVDESI[kok], arketip)
    _turler, ozellik = kok_ozellikleri().get(kok, (set(), set()))
    iyelikli = bool(govde_) or "birleşik iyelik" in ozellik  # zeytinyağı: zeytinyağını, zeytinyağında
    yalin = govde_ or (iyeliksiz(kok) if iyelikli else "")
    if iyelikli and arketip == "(s)I":
        return kok
    if iyelikli and arketip in ("lAr", "lArI"):  # zeytinyağları, ayçiçekleri
        return kok if re.search(r"\wl[ae]r[ıi]$", kok) else ekle(ekle(yalin, "lAr"), "(s)I")
    kisi = iyelikli and arketip.startswith("(I)")  # gözaltım, ayçiçeğimiz ama denizanam
    if kisi and (kok in IYELIKSIZ or yalin[-1] in UNLULER):
        return ekle(yalin, arketip)
    if kisi:
        arketip = arketip[3:]
    unluyle_biter = kok[-1] in UNLULER
    m = re.match(r"\((\w)\)(.*)", arketip)
    tampon, ek = (m.group(1), m.group(2)) if m else ("", arketip)
    govde = kok
    if unluyle_biter:
        if iyelikli and not kisi or arketip in ("(y)I", "(y)A", "DA", "DAn", "(n)In") and zamir_n(kok):
            tampon = "n"
        elif kok in ("su", "ne") and tampon:  # suyu, suyum, suyumuz
            tampon, ek = "y", "I" * (tampon == "I") + ek
    elif tampon in ("y", "n", "s", "I") or arketip[0] in "AI":
        if tampon != "I":
            tampon = ""
        if (tampon == "I" or ek[0] in "AI") and not arketip.startswith(("(y)lA", "(y)DI", "(y)mIş")):
            govde = unlu_onu_govde(kok)
    if tampon == "I" and unluyle_biter:
        tampon = ""
    if unluyle_biter and iyelikli and arketip.startswith("(y)lA"):
        tampon = "y"
    son_unlu = next((c for c in reversed(kok) if c in UNLULER), "e")
    ince = son_unlu not in KALIN or "ince ek" in ozellik
    yuvarlak = son_unlu in YUVARLAK
    out = govde
    for c in tampon + ek:
        if c == "A":
            c = "e" if ince else "a"
            ince, yuvarlak = c == "e", False
        elif c == "I":
            c = ("ü" if yuvarlak else "i") if ince else ("u" if yuvarlak else "ı")
        elif c == "D":
            c = "t" if out[-1] in SERT else "d"
        out += c
    return out


CEKIM = (("yalın", ""), ("belirtme", "(y)I"), ("yönelme", "(y)A"), ("bulunma", "DA"), ("ayrılma", "DAn"), ("ilgi", "(n)In"),
         ("vasıta", "(y)lA"), ("çoğul", "lAr"), ("iyelik (onun)", "(s)I"))


# Eylem çekimi. `(X)r` geniş zamanın sözlükten gelen ünlüsüdür (`gelir`, `keser`), `Iyor` önceki ünlüyü daraltır (`başlıyor`).
EYLEM_CEKIMI = (("şimdiki zaman", "Iyor"), ("geniş zaman", "(X)r"), ("olumsuzu", "mAz"), ("geçmiş zaman", "DI"), ("duyulan geçmiş", "mIş"), ("gelecek zaman", "(y)AcAk"),
                ("gereklilik", "mAlI"), ("koşul", "sA"), ("ortaç", "(y)An"), ("ortaç", "DIğI"), ("ortaç", "(y)AcAğI"), ("ulaç", "(y)Ip"), ("ulaç", "(y)ArAk"), ("ulaç", "(y)IncA"),
                ("ad-fiil", "mA"), ("ad-fiil", "(y)Iş"), ("mastar", "mAyI"), ("mastar", "mAyA"), ("mastar", "mAktA"), ("mastar", "mAktAn"))
IR_ALAN = frozenset("al bil bul dur gel gör kal ol öl san var ver vur".split())  # tek heceli, geniş zamanı -Ir


def eylem_cek(mastar: str, arketip: str) -> str:
    """Eylemin çekimli biçimi: `gitmek`, `(y)AcAk` → `gidecek`; `demek`, `Iyor` → `diyor`."""
    if " " in mastar:  # `var olmak` → `var oluyor`
        on, _bosluk, son_ = mastar.rpartition(" ")
        return f"{on} {eylem_cek(son_, arketip)}"
    kok, ozellik = mastar[:-3], kok_ozellikleri().get(mastar, (set(), set()))[1]
    unluyle, govde = kok[-1] in UNLULER, kok
    if arketip == "(X)r":
        ek = "r" if unluyle else "Ar" if hece(kok) == 1 and kok not in IR_ALAN or "geniş zaman -Ar" in ozellik else "Ir"
    elif arketip == "Iyor":
        ek = "yor" if unluyle and kok[-1] not in "ae" else "Iyor"
        govde = kok[:-1] if unluyle and kok[-1] in "ae" else kok
    else:
        ek = arketip.replace("(y)", "y" if unluyle else "")
    if ek[0] in "AI" and "yumuşama" in ozellik and govde.endswith("t"):  # gidiyor, eder
        govde = govde[:-1] + "d"
    if kok in ("de", "ye") and ek[0] == "y" and (kok == "ye" or arketip not in ("(y)Ip", "(y)IncA", "(y)Iş")):  # diyecek, yiyip ama deyip
        govde = kok[0] + "i"
    son = next((c for c in reversed(govde) if c in UNLULER), kok[-1])
    ince, yuvarlak = son not in KALIN or "ince ek" in ozellik, son in YUVARLAK
    out = govde
    for c in ek:
        if c == "A":
            c = "e" if ince else "a"
            ince, yuvarlak = c == "e", False
        elif c == "I":
            c = ("ü" if yuvarlak else "i") if ince else ("u" if yuvarlak else "ı")
        elif c == "D":
            c = "t" if out[-1] in SERT else "d"
        elif c == "o":
            ince, yuvarlak = False, True
        out += c
    return out


CEKILIR = {"ad", "sıfat", "adıl", "sayı", "ikileme"}
CEKILMEZ = frozenset("ve ya de da ki mi mı mu mü ha değil her".split())  # ad ya da sıfat sayılsa da ek almaz


def cekim_tablosu(kok: str) -> list[tuple[str, str]]:
    """Adın hâl, eylemin zaman ve fiilimsi biçimleri. Kullanılmayan adıl biçimi tabloya girmez."""
    kok = tr_lower(kok)
    if eylem_mi(kok):
        return [("mastar", kok)] + [(ad, eylem_cek(kok, a)) for ad, a in EYLEM_CEKIMI]
    yok = [b == "-" for b in DUZENSIZ[kok].split()] if kok in DUZENSIZ else [False] * 8
    return [("yalın", kok)] + [(ad, ekle(kok, a)) for (ad, a), y in zip(CEKIM[1:], yok) if not y]


def turleri(madde: str) -> set[str]:
    return kok_ozellikleri().get(madde, (set(), set()))[0] | {r["tur"] for r in dizin_madde().get(madde, [])}


def eylem_mi(madde: str) -> bool:
    if not re.search(r"[^\W\d_]m[ae]k$", madde):
        return False
    tur, son = turleri(madde), turleri(madde.rpartition(" ")[2])
    return "eylem" in tur or " " in madde and not tur and "eylem" in son and "ad" not in son  # `sarf etmek` sözlükte yoksa `etmek` gibi çekilir


def cekilir(madde: str) -> bool:
    """Ad, sıfat, adıl, sayı ve eylem çekilir. Bağlaç, ilgeç, ünlem ve yalnız belirteç olan sözcük çekilmez (`için`, `çünkü`, `hızlıca`)."""
    return madde not in CEKILMEZ and (madde in DUZENSIZ or eylem_mi(madde) or bool(turleri(madde) & CEKILIR))


BIRLER = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
ONLAR = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
HARF_ADI = {**{c: c.lower() + "e" for c in "BCÇDFGHJKLMNPRSŞTVYZ"}, **{c: tr_lower(c) for c in "AEIİOÖUÜ"}}


def sayi_okunusu(sayi: str) -> str:
    """Rakamın son okunan sözcüğü: `2024` → `dört`, `1.200` → `yüz`, `3,5` → `beş`, `14.30` → `otuz`, `07.00` → `yedi`."""
    text = re.sub(r"^((?:[01]?\d|2[0-4]))[.:]00$", r"\1", sayi.lstrip("%‰").strip())
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", text):
        text = text.replace(".", "")
    text = re.split(r"[.,:/]", text)[-1]
    n = int(text)
    if n == 0:
        return "sıfır"
    for taban, kume in ((10, BIRLER), (100, ONLAR)):
        if n % taban:
            return kume[n % taban // (taban // 10)]
    return next(ad for esik, ad in ((1000, "yüz"), (10**6, "bin"), (10**9, "milyon"), (10**12, "milyar"), (10**30, "trilyon")) if n % esik)


def okunuslar(sayi: str) -> list[str]:
    """Birden çok okunuşu olan sayılar: `07.00` → yedi ya da sıfır sıfır, `3,00` → üç ya da üç virgül sıfır sıfır."""
    found = [sayi_okunusu(sayi)] + (["sıfır"] if re.fullmatch(r"(?:[01]?\d|2[0-4])[.:]00", sayi) else [])
    kesirsiz = re.fullmatch(r"%?(\d+),0+", sayi)
    return found + ([sayi_okunusu(kesirsiz.group(1))] if kesirsiz else [])


def ek_uyar(okunus: str, ek: str) -> bool:
    """Kesmeden sonraki ek, okunuşun ünlü uyumuna, tamponuna ve benzeşmesine uyuyor mu?"""
    ek = tr_lower(ek)
    unlu = next((c for c in ek if c in UNLULER), "")
    if not unlu:
        return True
    son_unlu = next(c for c in reversed(okunus) if c in UNLULER)
    kalin, yuvarlak = son_unlu in KALIN, son_unlu in YUVARLAK
    if (unlu in KALIN) != kalin:
        return False
    if unlu in "ıiuü" and (unlu in "uü") != yuvarlak:
        return False
    if ek[0] in "dt" and re.match(r"[dt][ae]", ek):
        return (ek[0] == "t") == (okunus[-1] in SERT)
    unluyle_biter = okunus[-1] in UNLULER
    if ek[0] in UNLULER:
        return not unluyle_biter
    if re.match(r"[yns][ıiuüae]|nc[ıiuü]", ek):  # 6'yı, 2'nin, 2'nci
        return unluyle_biter
    return True


# --------------------------------------------------------------------------- #
# Çözümleme: ekli biçimden maddeye. Ek zinciri gevşek sınanır; kararı kök dizini verir.
# --------------------------------------------------------------------------- #

A, I = "[ae]", "[ıiuü]"
HAL = rf"(?:y?{I}|n{I}|[yn]?{A}|n?[dt]{A}(?:n|ki)?|n?{I}n|y?l{A}|nc{A}|c{A}|ç{A})"
IYELIK = rf"(?:{I}?m(?:{I}z)?|{I}?n(?:{I}z)?|s?{I}|l{A}r{I})"
BILDIRME = rf"(?:[dt]{I}r(?:l{A}r)?|y?[dt]{I}(?:m|n|k|l{A}r|n{I}z)?|y?m{I}ş(?:t{I}r)?|y?s{A}(?:m|n|k|l{A}r|n{I}z)?|y?ken|y?{I}m|s{I}n(?:{I}z)?|y?{I}z)"
AD_SONU = rf"(?:l{A}r)?{IYELIK}?{HAL}?(?:k[iü](?:l{A}r)?{IYELIK}?{HAL}?)?{BILDIRME}?"
AD_TURETME = rf"(?:(?:l{I}|s{I}z|l{I}[kğ]|c{I}|ç{I}|s{A}l|c{A}s{I}na|{I}nc{I}|c{I}[kğ]|c{A}|ç{A}))*"
ZAMAN = (rf"(?:[dt]{I}|m{I}ş|{I}?yor|y?{A}c{A}[kğ]|{A}r|{I}r|r|(?:y?{A})?m{A}z|(?:y?{A})?m{I}yor|m{A}l{I}|m{A}kt{A}|s{A}|y?{A}|s{I}n|(?:y?{A})?m{A}m|(?:y?{A})?m{A}y{I}z"
         rf"|y?{I}n(?:{I}z)?|y?{A}y{I}m|s{A}n{A}|s{A}n{I}z{A})"
         rf"(?:y?[dt]{I}|y?m{I}ş|y?s{A}|y?ken|[dt]{I}r)?(?:l{A}r|m|n|k|{I}m|{I}z|s{I}n(?:{I}z)?|n{I}z|l{I}m|c{A}s{I}na)?(?:[dt]{I}r|[dt]{I}|s{A})?")
FIILIMSI = rf"(?:y?{A}n|[dt]{I}[kğ]|y?{A}c{A}[kğ]|m{I}ş|m{A}|m{A}k|y?{I}ş|(?:y?{A})?m{A}z|{A}r|{I}r|r|y?{I}c{I})"
ULAC = rf"(?:y?{I}p|y?{A}r{A}k|y?{I}nc{A}|m{A}d{A}n|[dt]{I}kç{A}|y?{A}l{I}|m{A}ks{I}z{I}n|c{A}s{I}na)"
CATI = rf"(?:(?:{I}?l|{I}?n|{I}?ş|[dt]{I}r|t|{I}t|{I}r|{A}r)*(?:y?{A}?m{A}|y?{A}bil|y?{I}ver|m{I})?(?:y?{A}bil)?)"
AD_RE = re.compile(rf"{AD_TURETME}{AD_SONU}$")
EYLEM = rf"{CATI}(?:{ZAMAN}|{FIILIMSI}{AD_TURETME}{AD_SONU}|{ULAC})?"
EYLEM_RE = re.compile(rf"{EYLEM}$")
ADDAN_EYLEM_RE = re.compile(rf"(?:l{A}(?:ş|n)?|s{I}zl{A}(?:ş|n))(?:t{I}r)?{EYLEM}$")  # modernleşme, duyarsızlaşıyor


@lru_cache(maxsize=None)
def govdeler() -> dict[str, list[tuple[str, bool, str]]]:
    """yüzey gövdesi → [(madde, eylem mi, ekin başlaması gereken biçim)]."""
    found: dict[str, list[tuple[str, bool, str]]] = defaultdict(list)

    def koy(yuzey: str, madde: str, eylem: bool, kosul: str = "") -> None:
        kayit = (guncel_yazim(madde), eylem, kosul)
        if kayit not in found[yuzey]:
            found[yuzey].append(kayit)

    maddeler = {k: t for k, (t, _o) in kok_ozellikleri().items()}
    for row in tablo("turkce.tsv.gz"):
        madde = row["madde"]
        if " " not in madde and madde == tr_lower(madde):
            maddeler.setdefault(madde, set()).add(row["tur"])
    for madde, turler in maddeler.items():
        if "eylem" in turler and re.search(r"m[ae]k$", madde):
            govde = madde[:-3]
            koy(govde, madde, True)
            if govde and govde[-1] in "ae":  # başla- → başlıyor, de- → diyor
                for i in "ıiuü":
                    koy(govde[:-1] + i, madde, True, "yor")
            if "yumuşama" in kok_ozellikleri().get(madde, (set(), set()))[1] and govde.endswith("t"):
                koy(govde[:-1] + "d", madde, True)
            if "ünlü düşmesi" in kok_ozellikleri().get(madde, (set(), set()))[1] and len(govde) > 3:
                koy(govde[:-2] + govde[-1], madde, True)
        if turler - {"eylem"} or not re.search(r"m[ae]k$", madde):
            koy(madde, madde, False)
            if (onu := unlu_onu_govde(madde)) != madde:
                koy(onu, madde, False, "[aeıioöuü]")
                if onu != onu.translate(DUZELT):  # kâğıd-: kağıda
                    koy(onu.translate(DUZELT), madde, False, "[aeıioöuü]")
                if "ünlü düşmesi" in kok_ozellikleri().get(madde, (set(), set()))[1]:  # avuç: avcu ve avucu
                    koy(madde[:-1] + {"ç": "c", "p": "b", "t": "d", "k": "ğ"}.get(madde[-1], madde[-1]), madde, False, "[aeıioöuü]")
            if "birleşik iyelik" in kok_ozellikleri().get(madde, (set(), set()))[1]:  # milletvekili → milletvekilleri
                koy(re.sub(r"s?[ıiuü]$", "", madde), madde, False, "(?:l[ae]r|[ıiuü]?[mn])")
            if re.search(r"[âîû]", madde):
                koy(madde.translate(DUZELT), madde, False)
    for govde, madde, kosul in (("diy", "demek", ""), ("yiy", "yemek", ""), ("ban", "ben", "a$"), ("san", "sen", "a$"), ("ben", "ben", ""), ("sen", "sen", ""),
                                ("bun", "bu", ADIL_EKI), ("şun", "şu", ADIL_EKI), ("on", "o", ADIL_EKI), ("suy", "su", ""), ("birbir", "birbiri", "")):
        koy(govde, madde, madde in ("demek", "yemek"), kosul)
    for govde, madde in es_govdeler():
        koy(govde, madde, False, "[aeıioöuü]")
    return found


def es_govdeler() -> list[tuple[str, str]]:
    """Eş yazımlı ikinci kökün ünlü önündeki gövdesi: `sedd` → set, `koyn` → koyun."""
    return [(oteki.split()[0][:-1], kok) for kok, (_oz, oteki) in ES_YAZIMLI.items()]


ADIL_EKI = r"(?:u|a|un|da|dan|unla|lar\w*|ca|suz|daki\w*)$"


@lru_cache(maxsize=200_000)
def cozumle(sozcuk: str, sinir: int = 6) -> tuple[tuple[str, str], ...]:
    """Ekli biçimin olası maddeleri, en olası önce: `evlerimizden` → (('ev', 'lerimizden'), ...).

    Sıralama gövde uzunluğu ile madde sıklığını birlikte tartar; ağırlık UD eğitim bölümlerinde seçildi."""
    low = tr_lower(re.split(r"['’]", sozcuk)[0])
    adaylar: dict[str, tuple[float, str]] = {}
    index = govdeler()
    for i in range(len(low), 0, -1):
        govde, ek = low[:i], low[i:]
        if ek and i < 2 and govde != "o":
            continue
        for madde, eylem, kosul in index.get(govde, ()):
            if not ek:
                if not eylem and madde != low and anahtar(madde) != anahtar(low) or kosul:
                    continue
                puan = 2.0 if not eylem else 0.0
            elif kosul and not re.match(kosul, ek):
                continue
            elif (EYLEM_RE if eylem else AD_RE).fullmatch(ek):
                puan = 0.0
            elif not eylem and i > 2 and ADDAN_EYLEM_RE.fullmatch(ek):
                puan = -2.0
            else:
                continue
            puan += AGIRLIK * i + max(frekans(madde), 1.0)
            if madde not in adaylar or puan > adaylar[madde][0]:
                adaylar[madde] = (puan, ek)
    order = sorted(adaylar.items(), key=lambda x: (-x[1][0], x[0]))
    return tuple((madde, ek) for madde, (_p, ek) in order[:sinir])


AGIRLIK = 0.9


@lru_cache(maxsize=None)
def frekanslar() -> dict[str, float]:
    return {r["madde"]: float(r["zipf"]) for r in tablo("turkce.tsv.gz") if r["zipf"]}


def frekans(madde: str) -> float:
    return frekanslar().get(madde, 0.0)


# --------------------------------------------------------------------------- #
# Sorgular
# --------------------------------------------------------------------------- #

def yerel_kaynaklar() -> dict[str, list[dict[str, str]]]:
    found = {}
    for path in sorted(YEREL.glob("*.tsv")) if YEREL.is_dir() else []:
        lines = path.read_text(encoding="utf-8").split("\n")
        header = lines[0].split("\t")
        found[path.stem] = [dict(zip(header, x.split("\t"))) for x in lines[1:] if x]
    return found


@lru_cache(maxsize=None)
def yerel_terimler() -> tuple[dict[str, str], ...]:
    """Kullanıcının `ekle` ile kattığı İngilizce–Türkçe terim listeleri, `terimler.tsv.gz` sütunlarıyla."""
    klasor, out = YEREL / "terimler", []
    for path in sorted(klasor.glob("*.tsv")) if klasor.is_dir() else []:
        for line in path.read_text(encoding="utf-8").split("\n")[1:]:
            if line:
                en, tr = line.split("\t")
                out.append({"en": en, "tr": tr, "makale": "", "tez": "", "pay": "", "alan": "", "kaynak": f"yerel:{path.stem}"})
    return tuple(out)


def yerel_ad(stem: str) -> str:
    """Yerel kaynağın okunur adı (`vikisozluk` → `Türkçe Vikisözlük`)."""
    path = YEREL / f"{stem}.json"
    return json.loads(path.read_text(encoding="utf-8")).get("ad", stem).split(" (")[0] if path.is_file() else stem


def tam_ya_da_katli(rows: list[dict[str, str]], alan: str, aranan: str) -> list[dict[str, str]]:
    """Türkçe harfleriyle tam eşleşen varsa yalnız onlar; yoksa aksansız eşleşenler."""
    tam = [r for r in rows if tr_lower(r[alan]) == tr_lower(aranan)]
    return tam or rows


DIL_ADLARI = {
    "Old Anatolian Turkish": "Eski Anadolu Türkçesi", "Ottoman Turkish": "Osmanlı Türkçesi", "Proto-Common Turkic": "Ana Ortak Türkçe", "Proto-Turkic": "Ana Türkçe",
    "Proto-Oghuz": "Ana Oğuzca", "Common Turkic": "Ortak Türkçe", "Old Turkic": "Eski Türkçe", "Old Uyghur": "Eski Uygurca", "Karakhanid": "Karahanlı Türkçesi",
    "Chagatai": "Çağatayca", "Kipchak": "Kıpçakça", "Classical Persian": "Farsça", "Middle Persian": "Orta Farsça", "Persian": "Farsça", "Arabic": "Arapça",
    "Ancient Greek": "Eski Yunanca", "Byzantine Greek": "Bizans Yunancası", "Greek": "Yunanca", "French": "Fransızca", "Italian": "İtalyanca", "Venetan": "Venedikçe",
    "Late Latin": "Geç Latince", "Medieval Latin": "Orta Çağ Latincesi", "New Latin": "Yeni Latince", "Latin": "Latince", "English": "İngilizce", "German": "Almanca",
    "Armenian": "Ermenice", "Russian": "Rusça", "Middle Mongol": "Orta Moğolca", "Mongolian": "Moğolca", "Mongol": "Moğolca", "Spanish": "İspanyolca", "Portuguese": "Portekizce",
    "Serbo-Croatian": "Sırp-Hırvatça", "Bulgarian": "Bulgarca", "Hungarian": "Macarca", "Romanian": "Rumence", "Japanese": "Japonca", "Middle Chinese": "Orta Çince", "Chinese": "Çince",
    "Sanskrit": "Sanskritçe", "Biblical Hebrew": "Tevrat İbranicesi", "Hebrew": "İbranice", "Northern Kurdish": "Kuzey Kürtçesi", "Kurdish": "Kürtçe", "Georgian": "Gürcüce", "Albanian": "Arnavutça",
    "Dutch": "Felemenkçe", "Classical Syriac": "Klasik Süryanice", "Syriac": "Süryanice", "Aramaic": "Aramice", "Akkadian": "Akadca", "Sogdian": "Soğdca", "Parthian": "Partça",
    "Proto-Indo-Iranian": "Ana Hint-İranca", "Proto-Iranian": "Ana İranca", "Proto-Indo-European": "Ana Hint-Avrupaca", "PIE": "Ana Hint-Avrupaca", "Proto-Semitic": "Ana Samice",
    "Azerbaijani": "Azerbaycanca", "Turkmen": "Türkmence", "Gagauz": "Gagavuzca", "Crimean Tatar": "Kırım Tatarcası", "Uzbek": "Özbekçe", "Kazakh": "Kazakça", "Kyrgyz": "Kırgızca",
    "Volga Tatar": "Tatarca", "Tatar": "Tatarca", "Bashkir": "Başkurtça", "Chuvash": "Çuvaşça", "Yakut": "Yakutça", "Uyghur": "Uygurca", "Tuvan": "Tuvaca", "Khakas": "Hakasça", "Khalaj": "Halaçça",
    "Southern Altai": "Güney Altayca", "Northern Altai": "Kuzey Altayca", "Altai": "Altayca", "Karachay-Balkar": "Karaçay-Balkarca", "Kumyk": "Kumukça", "Nogai": "Nogayca", "Karakalpak": "Karakalpakça",
    "Shor": "Şorca", "Salar": "Salarca", "Dolgan": "Dolganca", "Western Yugur": "Sarı Uygurca", "Karaim": "Karayca",
    "Turkish Language Association": "Türk Dil Kurumu", "Medieval Greek": "Orta Çağ Yunancası", "Medieval Byzantine Greek": "Bizans Yunancası", "Koine Greek": "Koine Yunancası", "Pontic Greek": "Pontus Yunancası", "Cypriot Greek": "Kıbrıs Yunancası",
    "Pre-Greek": "Yunanca öncesi dil", "Vulgar Latin": "Halk Latincesi", "Ecclesiastical Latin": "Kilise Latincesi", "Old French": "Eski Fransızca", "Middle French": "Orta Fransızca", "Old English": "Eski İngilizce", "Middle English": "Orta İngilizce",
    "Old High German": "Eski Yüksek Almanca", "Middle High German": "Orta Yüksek Almanca", "Old Norse": "Eski Norsça", "Frankish": "Frankça", "Old Irish": "Eski İrlandaca", "Scottish Gaelic": "İskoç Galcesi", "Old East Slavic": "Eski Doğu Slavcası",
    "Proto-Germanic": "Ana Germence", "Proto-West Germanic": "Ana Batı Germence", "Proto-Slavic": "Ana Slavca", "Proto-Italic": "Ana İtalik", "Proto-Hellenic": "Ana Helence", "Proto-Celtic": "Ana Keltçe", "Proto-Tungusic": "Ana Tunguzca", "Proto-Mongolic": "Ana Moğolca",
    "Proto-Dravidian": "Ana Dravidce", "Proto-Indo-Aryan": "Ana Hint-Aryaca", "Proto-West Semitic": "Ana Batı Samice", "Proto-Afroasiatic": "Ana Afro-Asyaca", "Early Old Oghuz": "Erken Eski Oğuzca", "Middle Turkic": "Orta Türkçe", "Khorezmian Turkic": "Harezm Türkçesi",
    "Old Persian": "Eski Farsça", "Old Armenian": "Eski Ermenice", "Middle Armenian": "Orta Ermenice", "Old Chinese": "Eski Çince", "Late Old Chinese": "Geç Eski Çince", "Mandarin": "Mandarin Çincesi", "Cantonese": "Kantonca", "Old Georgian": "Eski Gürcüce",
    "Central Kurdish": "Soranice", "Zazaki": "Zazaca", "Laz": "Lazca", "Mingrelian": "Megrelce", "West Circassian": "Adigece", "Ossetian": "Osetçe", "Lezgi": "Lezgice", "Tajik": "Tacikçe", "Urdu": "Urduca", "Hindi": "Hintçe", "Bengali": "Bengalce", "Romani": "Romanca",
    "Tamil": "Tamilce", "Malay": "Malayca", "Tibetan": "Tibetçe", "Korean": "Korece", "Manchu": "Mançuca", "Evenki": "Evenkice", "Buryat": "Buryatça", "Kalmyk": "Kalmukça", "Avestan": "Avestaca", "Khotanese": "Hotence", "Hittite": "Hititçe", "Sumerian": "Sümerce",
    "Ugaritic": "Ugaritçe", "Egyptian": "Mısırca", "Coptic": "Kıptice", "Amharic": "Amharca", "Ukrainian": "Ukraynaca", "Polish": "Lehçe", "Czech": "Çekçe", "Macedonian": "Makedonca", "Swedish": "İsveççe", "Norwegian": "Norveççe", "Danish": "Danca",
    "Finnish": "Fince", "Icelandic": "İzlandaca", "Irish": "İrlandaca", "Catalan": "Katalanca", "Ligurian": "Ligurca", "Neapolitan": "Napolice", "Sicilian": "Sicilyaca",
}
DIL_RE = re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, DIL_ADLARI), key=len, reverse=True)) + r")\b")
# Ek ve tür adı: `(“reciprocal suffix”)` → `(“işteşlik eki”)`
EK_ADLARI = {
    "third person singular possessive suffix": "üçüncü tekil kişi iyelik eki", "possessive suffix": "iyelik eki", "deverbal nominal suffix": "eylemden ad yapan ek", "deverbal nominal": "eylemden ad yapan ek", "deverbal noun suffix": "eylemden ad yapan ek", "deverbal suffix": "eylemden türeten ek",
    "denominal verb suffix": "addan eylem yapan ek", "denominal suffix": "addan türeten ek", "passive and reflexive suffix": "edilgenlik ve dönüşlülük eki", "reflexive and passive suffix": "dönüşlülük ve edilgenlik eki", "causative suffix": "ettirgenlik eki", "passive suffix": "edilgenlik eki",
    "reflexive suffix": "dönüşlülük eki", "reciprocal suffix": "işteşlik eki", "reciprocative suffix": "işteşlik eki", "nisba suffix": "nispet eki", "nisbah suffix": "nispet eki", "ezafe suffix": "izafet eki", "occupational suffix": "meslek adı yapan ek", "occupation suffix": "meslek adı yapan ek",
    "agent noun suffix": "eyleyici adı yapan ek", "diminutive suffix": "küçültme eki", "ablative suffix": "ayrılma hâli eki", "dative suffix": "yönelme hâli eki", "locative suffix": "bulunma hâli eki", "accusative suffix": "belirtme hâli eki", "genitive suffix": "ilgi hâli eki",
    "instrumental suffix": "vasıta hâli eki", "old instrumental suffix": "eski vasıta hâli eki", "plural suffix": "çoğul eki", "distributive suffix": "üleştirme eki", "ordinal number suffix": "sıra sayısı eki", "negative suffix": "olumsuzluk eki", "infinitive suffix": "mastar eki",
    "verbal noun suffix": "ad-fiil eki", "past participle suffix": "geçmiş zaman ortacı eki", "participle suffix": "ortaç eki", "past tense suffix": "geçmiş zaman eki", "future tense suffix": "gelecek zaman eki", "habitual suffix": "geniş zaman eki", "simple present aorist": "geniş zaman",
    "verbalizing suffix": "eylem yapan ek", "verbalizer suffix": "eylem yapan ek", "verb-forming suffix": "eylem yapan ek", "verb forming suffix": "eylem yapan ek", "suffix forming verbs": "eylem yapan ek", "noun-to-verb derivative suffix": "addan eylem yapan ek", "noun-forming suffix": "ad yapan ek",
    "noun forming suffix": "ad yapan ek", "nominalizing suffix": "ad yapan ek", "abstract noun suffix": "soyut ad yapan ek", "abstract nominal suffix": "soyut ad yapan ek", "adjective-forming suffix": "sıfat yapan ek", "adjective forming suffix": "sıfat yapan ek", "adjectival suffix": "sıfat yapan ek",
    "attributive suffix": "niteleme eki", "adverbial suffix": "belirteç yapan ek", "adverb-forming suffix": "belirteç yapan ek", "derivative suffix": "yapım eki", "auxiliary verb": "yardımcı eylem", "similative suffix": "benzerlik eki", "suffix used with compound nouns": "birleşik ada gelen ek",
}
EK_RE = re.compile("|".join(sorted(map(re.escape, EK_ADLARI), key=len, reverse=True)), re.I)
KOKEN_KALIPLARI = tuple((re.compile(a, re.I), b) for a, b in (
    (r"\bTurkish (?:writer, poet and literary critic|poet and literary critic|literary critic and poet) ", "yazar ve eleştirmen "), (r"\bTurkish linguist, author and politician ", "dil bilimci ve siyasetçi "), (r"\bTurkish software (?:developer|engineer) and linguist ", "yazılımcı ve dil bilimci "),
    (r"(\w+)-derived ", r"\1 kökenli "), (r"[.,;]? *\band was supposed to (?:displace|replace) ", "; yerini alması istenen: "),
    (r"\bTurkish (?:writer|author) ", "yazar "), (r"\bTurkish (?:software (?:developer|engineer)|programmer) ", "yazılımcı "), (r"\bTurkish linguist ", "dil bilimci "),
    (r"\bTurkish (?:statesman|founding father) ", "devlet adamı "), (r"\bTurkish sociologist ", "sosyolog "), (r"\bTurkish dermatologist ", "dermatolog "), (r"\bTurkish (?!(?:language|word|words|alphabet|dialects?|form|slang|art|police|origin|tribe|chef|actor|version|vowel|the|has|as|at|in|to|and|during|with|where|until)\b)", "Türkçe "),
    (r"\bTurkic (?!(?:borrowings?|languages?|cognates?|origin|word|roots?|equivalent|forms?|before|verb|or|loanword|peoples?|tribes?)\b)", "Türk dili "),
    (r"\b(?:ultimately |probably |possibly |perhaps |likely )?(?:inherited|derived) from (?=[A-Z*])", "< "), (r"\b(?:unadapted |learned |semi-learned )?borrow(?:ed|ing) from ", "← "),
    (r"\b(?:a )?(?:partial )?calque of ", "çeviri ödünçleme: "), (r"\bsemantic loan from ", "anlam ödünçlemesi: "), (r"\bby surface analysis,? ", "çözümleme: "), (r"\bfrom (?:the )?(?=[A-Z*])", "< "),
    (r"\bequivalent to ", "eşdeğeri: "), (r"\bcognates? (?:cognate )?(?:with|include|to|of)(?: the)?(?: verb| noun| adjective)?:? ", "soydaş: "), (r"\b(?:akin|related) to ", "akraba: "), (r"\b(?:also )?compare (?:also )?(?:to |with )?its cognates:? ", "soydaş: "), (r"\b(?:also )?compare also |\balso compare ", "ayrıca krş. "), (r"\bcompare (?:to |with )?", "krş. "), (r"\bliterally[:,]? ", "sözcüğü sözcüğüne: "), (r"\bcognates:? ", "soydaş: "),
    (r"\bsee the etymology of ", "bk. "), (r"\bonomatopoeic\b", "yansıma"), (r"\bpossessive suffix\b", "iyelik eki"), (r"\bof unknown origin\b|\buncertain\b|\bunknown\b", "kökeni bilinmiyor"),
    (r"\bfrom (?:the )?(?:verb |noun |adjective |stem |root )?", "< "), (r",? *< ", " < "), (r",? *← ", " ← "), (r"^\s*[<←] (?=\S+ (?:\([^)]*\) )?\+)", ""), (r"^\s*< (?=Osmanlı|Eski|Ana)", ""), (r"\bbk\. *$", ""), (r"\bdoublets? of ", "ikiz sözcük: "),
    # Arapça ve Fransızca türetme ilişkisi: `verbal noun of X` → `mastar; kökü X`
    (r"\b(?:the )?verbal noun of ", "mastar ← eylem "), (r"\b(?:the )?(?:broken )?plural of ", "çoğul ← tekil "), (r"\b(?:the )?feminine(?: form)? of ", "dişil ← eril "), (r"\b(?:the )?active participle of ", "etken ortaç ← eylem "), (r"\b(?:the )?passive participle of ", "edilgen ortaç ← eylem "),
    (r"\b(?:the )?past participle of ", "geçmiş zaman ortacı ← eylem "), (r"\b(?:the )?present participle of ", "şimdiki zaman ortacı ← eylem "), (r"\badverbial accusative(?: form)? of ", "belirteç olmuş belirtme hâli ← "), (r"\b(?:the )?nisba of ", "nispet sıfatı ← "),
    (r"\b(?:a |the )?diminutive of ", "küçültme ← "), (r"\b(?:the )?causative(?: form)? of ", "ettirgen ← "), (r"\b(?:the )?passive(?: form)? of ", "edilgen ← "), (r"\b(?:the )?reflexive(?: form)? of ", "dönüşlü ← "), (r"\b(?:the )?reciprocal(?: form)? of ", "işteş ← "),
    (r"\b(?:an? |the )?(?:alternative|dialectal|variant) (?:form|spelling|variant) of |\b(?:a )?variant of ", "başka biçimi ← "), (r"\b(?:a )?(?:clipping|shortening|abbreviation|contraction) of |\bshort for ", "kısaltma ← "), (r"\bshortened (?=<)", "kısalmış "),
    (r"\b(?:a )?synonymous compound of ", "yakın anlamlı birleşik: "), (r"\b(?:a )?compound of ", "birleşik: "), (r"\b(?:a )?univerbation of ", "bitişmiş öbek: "), (r"\b(?:a )?blend of ", "kaynaşma: "), (r"\b(?:a )?reduplication of ", "ikileme: "),
    (r"\b(?:a )?(?:phono-semantic|phonosemantic|semantic) matching of ", "ses ve anlam eşlemesi: "), (r"\ba derivation (?=<)", "türev "), (r"\ba (?:derivation|derivative) of ", "türev: "), (r"\ba development of ", "gelişme: "), (r"\bby analogy with ", "örnekseme: "), (r"\bcan be analy[sz]ed as ", "çözümleme: "),
    # türeten, tarih, gönderme
    (r"[.,;]? *\b(?:it was )?(?<!sense was )(?<!word was )(?<!\w was )coined by (?:the )?([^.,;()]+?) in (?:the )?(\d{4})\b(?! in)", r"; türeten: \1 (\2)"), (r"[.,;]? *\b(?:it was )?(?<!\w was )coined by (?:the )?([^.,;()]+?)(?= during|[.,;]|$)", r"; türeten: \1"), (r"[.,;]? *\b(?:it was )?(?<!\w was )coined in (?:the )?(\d{4})\b(?!s)", r"; türetildiği yıl: \1"),
    (r",? *(?<!was )\b(?:coined )?(?:during|as part of) (?:the )?(?:Turkish |Türkçe )?language reforms?\b(?= *(?:[.,;]|$|to replace|\())", ", dil devriminde"), (r"\bnamed after ", "ad kaynağı: "), (r"\baccording to ([A-ZÇĞİÖŞÜ][^\s,<]+(?: [A-ZÇĞİÖŞÜ][^\s,<]+)*),?(?= )", r"\1:"),
    (r"\bsee (?:it|there|that)(?: for more(?: information)?)?\b\.?", "ayrıntısı o maddede."), (r"\bsee (\S+) for more(?: information)?\b", r"bk. \1"), (r"\bsee also ", "ayrıca bk. "), (r"\bbk\. the corresponding lemma form", "bk. temel biçim"), (r"\bsee ", "bk. "),
    (r"[.,;]? *\b(?:to replace|(?:it )?replaced|replacing|(?:it )?displaced|as a replacement (?:for|of)) (?:the )?", "; yerini aldığı: "), (r"(?<=[a-zçğıöşü]) borrowings? (?=[a-zçğıöşüâîû])", " alıntı "), (r"\bwhence also ", "aynı kaynaktan: "), (r"\bfurther etymology is kökeni bilinmiyor", "daha öncesi bilinmiyor"), (r"\bas (?:a )?buffer consonant\b", "kaynaştırma ünsüzü"),
    (r"\bwith the suffix ", "şu ekle: "), (r"(?:< *)?\b(?:from )?(?:the )?same root (?:as|of) ", "ortak kök: "), (r"\bmorphologically,? ", "çözümleme: "), (r"\bunrelated to ", "ilgisiz: "), (r"\bitself (?=[<←])", "o da "), (r"\bfirst attested in ", "ilk tanık: "),
    (r"<(?: <)+", "<"), (r"([<←]) (?:the |an? )?(?:verb|noun|adjective|stem|root|word) (?=\S)", r"\1 "), (r"\ban? (?=[<←])", ""), (r"\b(?:maybe|may be|perhaps|possibly) ", "belki "), (r"\b(?:probably|likely|most likely) ", "olasılıkla "), (r"\bultimately (?=[<←])", "en eskisi "), (r"\bultimately ", "sonunda "),
    (r",? *\betc\b\.?", " vb."), (r"\bearlier (?=[A-ZÇĞİÖŞÜ])", "daha eski "), (r"\bmodern (?=[A-ZÇĞİÖŞÜ])", "çağdaş "), (r"\bdialectal (?=[A-ZÇĞİÖŞÜ])", "yerel "),
    (r"\b(?:the )?(?:origin is )?kökeni bilinmiyor(?: origin)?\b", "kökeni bilinmiyor"), (r"\bthis etymology is missing or incomplete\.? *(?:please add to it,? or discuss it at the etymology scriptorium\.?)?", "köken bilgisi eksik."), (r"\b(?:a word )?of yansıma origin\b", "yansıma"),
    (r"\b(?:an? )?(Türk dili|Turkic|Mongolic|Iranian|Ottoman) (?:borrowing|loan(?:word)?)\b", lambda m: {"T": "Türk dillerinden", "M": "Moğolcadan", "I": "İran dillerinden", "O": "Osmanlıcadan"}[m.group(1)[0].upper()] + " alıntı"), (r"\b(?:earlier|older) (?=[^\x00-\x7f])", "daha eski "),
    (r"\bmore at ", "bk. "), (r"\binfluenced by ", "etkileyen: "), (r"\banalogous to ", "benzeri: "), (r"\b(?:an? )?ellipsis of ", "eksiltme ← "), (r"\b(?:an? )?(?:alteration|corruption) of ", "bozulmuş biçimi ← "), (r"\b(?:the )?same etymon as |\bshares (?:a )?common origin with ", "ortak kök: "),
    (r"\bwhich is (?=en eskisi|olasılıkla|belki)", ""), (r"\ban? (?=(?:anlam|çeviri|ses ve|mastar|çoğul|küçültme|başka|türev|birleşik|kısaltma|yansıma|belki|olasılıkla|bozulmuş|eksiltme)\b)", ""), (r"\bfor (?:further|more|other) cognates\b", "(öteki soydaşlar orada)"), (r"\bbk\. (?:bk\. )+", "bk. "), (r"\bpartly; yerini aldığı", "kısmen yerini aldığı"), (r"<(?:\s+<)+", "<"), (r"^[;,] ", ""), (r" +([.,;])", r"\1"), (r"\.,(?= )", ","),
))
KOKEN_EN = re.compile(r"\b(?:the|of|in|to|by|is|was|as|with|from|which|this|that|but|not|it|for|on|at|has|have|been|word|used|same|form|sense|verb|noun)\b", re.I)


def koken_tr(text: str) -> str:
    """Köken metninin kalıplarını Türkçe köken yazımına çevirir: `<` gelişme, `←` alıntı. Tırnaktaki anlamlar İngilizce kalır."""
    tirnak: list[str] = []

    def sakla(m: re.Match[str]) -> str:
        ic = m.group(0)[1:-1].lower()
        tirnak.append(f"“{EK_ADLARI[ic]}”" if ic in EK_ADLARI else m.group(0))
        return f"\x01{len(tirnak) - 1}\x02"

    text = DIL_RE.sub(lambda m: DIL_ADLARI[m.group(0)], re.sub(r"“[^”]*”|\"[^\"]*\"", sakla, text))
    for pattern, yeni in KOKEN_KALIPLARI:
        text = pattern.sub(yeni, text)
    text = EK_RE.sub(lambda m: EK_ADLARI[m.group(0).lower()], text)
    text = re.sub(rf" (and|or) (?=(?:{'|'.join(sorted(set(DIL_ADLARI.values())))})\b)", lambda m: " ve " if m.group(1) == "and" else " ya da ", text)
    if not KOKEN_EN.search(text):  # geriye yalnız bağlaç kaldıysa onu da çevir, düz yazı notu olduğu gibi bırak
        text = re.sub(r"\b(?:and|or|also|both)\b", lambda m: {"and": "ve", "or": "ya da", "also": "ayrıca", "both": "ikisi de"}[m.group(0)], text)
    return re.sub(r"\s{2,}", " ", re.sub(r"\x01(\d+)\x02", lambda m: tirnak[int(m.group(1))], text)).strip()


def dlt_bul(aranan: str) -> list[dict[str, str]]:
    key = anahtar(aranan)
    found = list(dizin("dlt.csv", "madde", "guncel").get(key, []))
    for row in tablo("dlt.csv"):
        parcalar = {anahtar(x) for x in re.split(r"[,;(]", row["anlam"])}
        if key in parcalar and row not in found:
            found.append(row)
    return found


def metinoskop_notu(madde: str, sinir: int = 4) -> list[str]:
    """Maddenin kural dosyalarında örnek olarak geçtiği başlıklar."""
    pattern = re.compile(rf"`[^`\n]*(?<!\w){re.escape(tr_lower(madde))}(?!\w)[^`\n]*`")
    found = []
    for path in sorted((ROOT / "references").glob("*.md")):
        if path.name in ("turkce-dil-literaturu.md", "sozluk.md"):
            continue
        baslik = ""
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                baslik = line.lstrip("# ").strip()
            elif baslik != "İçindekiler" and pattern.search(tr_lower(line)):
                entry = f"{path.name} › {baslik}"
                if entry not in found:
                    found.append(entry)
    return found[:sinir]


def baglantilar(madde: str) -> dict[str, str]:
    q = urllib.parse.quote(madde)
    return {"TDK": f"https://sozluk.gov.tr/?ara={q}", "Kubbealtı": f"https://lugatim.com/s/{q}",
            "Nişanyan": f"https://www.nisanyansozluk.com/kelime/{q}", "Vikisözlük": f"https://tr.wiktionary.org/wiki/{q}"}


def bak(aranan: str) -> dict[str, object]:
    aranan = aranan.strip()
    yazim = yazimlar().get(tr_lower(aranan), {})
    if yazim and yazim["karar"] == "tek":
        aranan = yazim["dogru"]
    key = anahtar(aranan)
    cagdas = tam_ya_da_katli(dizin("turkce.tsv.gz", "madde").get(key, []), "madde", aranan)
    dlt = dlt_bul(aranan)
    cozum = cozumle(aranan) if " " not in aranan else []
    madde = aranan
    if not cagdas and not dlt and cozum:
        madde = cozum[0][0]
        cagdas = tam_ya_da_katli(dizin("turkce.tsv.gz", "madde").get(anahtar(madde), []), "madde", madde)
        dlt = dlt_bul(madde)
    elif cagdas:
        madde = cagdas[0]["madde"]
    mkey = anahtar(madde)
    kavramlar = {r["kavram_en"] for r in tablo("turk-dilleri.tsv.gz") if mkey in {anahtar(x) for x in r["turkce"].split(";")}
                 or (cagdas and cagdas[0]["tur"] == "eylem" and re.sub(r"m[ae]k$", "", madde) in [x.strip() for x in r["turkce"].split(";")] and "(v.)" in r["kavram_en"])}
    yerel = {ad: tam_ya_da_katli([r for r in rows if anahtar(r.get("madde", "")) == mkey], "madde", madde) for ad, rows in yerel_kaynaklar().items()}
    kullanim, turetim = katman("kullanim"), katman("turetim")
    profil = kullanim.profiller().get(tr_lower(madde), {})
    kok, ag_, birlesik = turetim.aile(madde) if " " not in madde else (madde, [], [])
    terimler = sorted((r for r in turetim.terim_dizini()[1].get(tr_lower(madde), []) if turetim.kanit(r)[0] >= 3), key=turetim.kanit, reverse=True)[:12]
    return {
        "aranan": aranan, "yazim": yazim, "madde": madde, "cozumleme": cozum, "cagdas": cagdas,
        "yerel": {k: v for k, v in yerel.items() if v},
        "tarihsel": sorted((r for r in tam_ya_da_katli(dizin("tarihsel.tsv.gz", "madde").get(mkey, []), "madde", madde)),
                           key=lambda r: list(DONEMLER).index(r["dil"])),
        "dlt": dlt,
        "osmanlica": [r for r in dizin("osmanlica.tsv.gz", "latin").get(mkey, [])] or [r for r in tablo("osmanlica.tsv.gz") if r["yazi"] == aranan],
        "turk_dilleri": [r for r in tablo("turk-dilleri.tsv.gz") if r["kavram_en"] in kavramlar],
        "macarca": [r for r in tablo("macarca.tsv") if anahtar(r["macarca"]) == key],
        "cekim": cekim_tablosu(madde) if cekilir(madde) and (madde in kok_ozellikleri() or eylem_mi(madde) or turetim.yapi(madde) or " " in madde and any(r["tur"] == "ad" for r in dizin_madde().get(madde, []))) else [],
        "kullanim": profil, "esdizim": kullanim.esdizim(madde) if cagdas or cozum or profil else {}, "istem": kullanim.istem(madde),
        "yapi": turetim.yapi(madde), "aile": {"kok": kok, "turevler": [r["sozcuk"] for _d, r in ag_], "birlesikler": [r["sozcuk"] for r in birlesik]},
        "terim": terimler, "metinoskop": metinoskop_notu(madde), "baglantilar": baglantilar(madde),
        "oneri": [] if cagdas or dlt or cozum or terimler else oneriler(aranan),
    }


def oneriler(aranan: str, sinir: int = 5) -> list[str]:
    key = anahtar(aranan)
    index = dizin("turkce.tsv.gz", "madde")
    yakin = difflib.get_close_matches(key, list(index), n=sinir * 3, cutoff=0.78)
    maddeler = [index[k][0]["madde"] for k in yakin]
    return sorted(maddeler, key=lambda m: (-round(difflib.SequenceMatcher(None, tr_lower(aranan), m).ratio(), 2), -frekans(m)))[:sinir]


def parcala(anlam: str) -> set[str]:
    """İngilizce anlam satırından karşılaştırılabilir kısa karşılıklar."""
    parts = set()
    for sense in anlam.split(" | "):
        sense = re.sub(r"\([^)]*\)", "", sense)
        for piece in re.split(r"[,;:.]", sense):
            piece = re.sub(r"^(?:to|a|an|the) ", "", piece.strip().lower())
            if piece and len(piece.split()) <= 3:
                parts.add(piece)
    return parts


def yakin(madde: str) -> list[dict[str, object]]:
    """Yakın anlam adayları, eş anlamlı listesi değil. Önce kullanımdan gelenler (koşut tez cümlelerinde aynı İngilizce sözcüğü
    karşılayan, benzer çevrede geçen), sonra sözlükte aynı İngilizce karşılığı paylaşanlar."""
    kullanim = katman("kullanim")
    sozlukten = {e["madde"]: e for e in _yakin_sozluk(madde)}
    out = []
    for r in kullanim.yakinlar().get(kullanim.madde(madde), ()):
        e = sozlukten.pop(r["b"], None) or {"madde": r["b"], "koken_dili": (dizin_madde().get(r["b"]) or [{"koken_dili": ""}])[0]["koken_dili"], "ortak": [], "zipf": frekans(r["b"]), "eskimis": False}
        out.append({**e, "kosut": int(r["kosut"] or 0), "baglam": int(r["baglam"] or 0) / 100, "ortak": r["en"].split("; ") if r["en"] else e["ortak"]})
    return out + [{**e, "kosut": 0, "baglam": 0.0} for e in sozlukten.values()]


def _yakin_sozluk(madde: str) -> list[dict[str, object]]:
    rows = tam_ya_da_katli(dizin("turkce.tsv.gz", "madde").get(anahtar(madde), []), "madde", madde)
    if not rows and (c := cozumle(madde)):
        rows = tam_ya_da_katli(dizin("turkce.tsv.gz", "madde").get(anahtar(c[0][0]), []), "madde", c[0][0])
    if not rows:
        return []
    out: dict[str, dict[str, object]] = {}
    for kaynak in rows:
        hedef = parcala(kaynak["anlam_en"])
        for row in tablo("turkce.tsv.gz"):
            if row["tur"] != kaynak["tur"] or row["madde"] == kaynak["madde"]:
                continue
            ortak = hedef & parcala(row["anlam_en"])
            if ortak:
                entry = {"madde": row["madde"], "koken_dili": row["koken_dili"], "ortak": sorted(ortak), "zipf": float(row["zipf"] or 0),
                         "eskimis": all(ESKIMIS_RE.match(s) for s in row["anlam_en"].split(" | "))}
                if row["madde"] not in out or len(ortak) > len(out[row["madde"]]["ortak"]):  # type: ignore[arg-type]
                    out[row["madde"]] = entry
    return sorted(out.values(), key=lambda e: (-len(e["ortak"]), -e["zipf"]))  # type: ignore[arg-type,operator]


def ara(ifade: str, sinir: int = 12) -> dict[str, list[tuple[int, dict[str, str]]]]:
    """Ters arama. DLT ve yerel kaynaklar Türkçe, öteki kaynaklar İngilizce anlamda aranır."""
    low = tr_lower(ifade.strip())
    words = low.split()

    def puan(text: str) -> int:
        text = tr_lower(text)
        if low in {p.strip() for p in re.split(r"[|,;]", re.sub(r"\([^)]*\)|\b(?:to|a|an|the) ", "", text))}:
            return 3
        if all(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", text) for w in words):
            return 2
        return 1 if len(low) > 3 and all(re.search(rf"(?<!\w){re.escape(w)}", text) for w in words) else 0

    found: dict[str, list[tuple[int, dict[str, str]]]] = {}
    kaynak = [("Dîvânu Lugâti't-Türk", tablo("dlt.csv"), "anlam"), ("Türkçe", tablo("turkce.tsv.gz"), "anlam_en"),
              ("Osmanlı Türkçesi", tablo("osmanlica.tsv.gz"), "anlam_en"), ("Ana Türkçe", tablo("ana-turkce.tsv"), "anlam_en"),
              ("Macarcadaki Batı Eski Türkçesi alıntısı", tablo("macarca.tsv"), "anlam_en")]
    kaynak += [(yerel_ad(ad), rows, "anlam") for ad, rows in yerel_kaynaklar().items()]
    for ad, rows, alan in kaynak:
        hits = [(p, r) for r in rows if (p := puan(r.get(alan, "")))]
        hits.sort(key=lambda x: (-x[0], -float(x[1].get("zipf") or 0), x[1].get("madde", "")))
        if hits:
            found[ad] = hits[:sinir]
    return found


# --------------------------------------------------------------------------- #
# Metin denetimi
# --------------------------------------------------------------------------- #

SOZCUK_RE = re.compile(r"%?\d+(?:[.,:]\d+)*['’][a-zçğıöşü]+|[^\W\d_]+(?:['’][a-zçğıöşü]+)?")
MASKE_RE = re.compile(r"```.*?```|`[^`]*`|\]\([^)\n]*\)|[^\s`]+\.(?:md|py|csv|txt|json|ya?ml|html)\b|https?://\S+|\S+@\S+|“[^”]*”|«[^»]*»|\"[^\"\n]*\"", re.S)
DENETIM_EKLERI = ("(y)I", "(y)A", "DA", "DAn", "(n)In", "lAr", "(s)I")


IYELIKLER = ("", "(I)m", "(I)n", "(s)I", "(I)mIz", "(I)nIz", "lArI")


def gecerli_bicim(yuzey: str) -> bool:
    """Bu yüzey, dizindeki bir kökün kurallı ad çekimi ya da çözümlenebilen bir eylem biçimi mi?"""
    for madde, ek in cozumle(yuzey, 20):
        if not ek or re.search(r"m[ae]k$", madde):
            return True
        duz = madde.translate(DUZELT)
        for iyelik in IYELIKLER:
            if len(madde) < 3 and iyelik.startswith("(I)"):
                continue  # `isimi` için `is` + `-im` + `-i` aranmaz
            govde = ekle(madde, iyelik) if iyelik else madde
            if govde.translate(DUZELT) == yuzey:
                return True
            for hal in ("(y)I", "(y)A", "DA", "DAn", "(n)In", "(y)lA", "lAr", "lI", "lIk", "CA"):
                bicim = ekle(madde, hal) if not iyelik else iyelikten_sonra(govde, hal, iyelik)
                if bicim.translate(DUZELT) == yuzey and duz[:2] == yuzey[:2]:
                    return True
    return False


def iyelikten_sonra(govde: str, hal: str, iyelik: str) -> str:
    """Üçüncü kişi iyeliğinden sonra zamir n'si: `izi` + belirtme → `izini`, `boyu` + bulunma → `boyunda`."""
    ince = next(c for c in reversed(govde) if c in UNLULER) not in KALIN
    yuvarlak = next(c for c in reversed(govde) if c in UNLULER) in YUVARLAK
    i = ("ü" if yuvarlak else "i") if ince else ("u" if yuvarlak else "ı")
    a = "e" if ince else "a"
    n = "n" if iyelik in ("(s)I", "lArI") else ""
    return govde + {"(y)I": n + i, "(y)A": n + a, "DA": n + "d" + a, "DAn": n + "d" + a + "n", "(n)In": (n or "") + i + "n", "(y)lA": ("y" if n else "") + "l" + a}.get(hal, "")


@lru_cache(maxsize=None)
def ikili_bicimler() -> dict[str, tuple[str, str, int, int]]:
    """Sözlük biçiminin yanında yaygın kullanılan ikinci biçim: `blok` → (`bloğu`, `bloku`, 816, 118). Sayılar ünlüyle başlayan üç hâl ekinin toplamıdır."""
    found = {}
    for r in tablo("cekim.csv"):
        if r["islem"] == "ikili":
            k, ozellik = r["madde"], set(kok_ozellikleri()[r["madde"]][1])
            var = yumusar(k, *kok_ozellikleri()[k]) if r["ozellik"] == "yumuşama" else r["ozellik"] in ozellik
            yeni = ozellik - {r["ozellik"], "yumuşamaz"} | ({"yumuşamaz"} if r["ozellik"] == "yumuşama" else set()) if var else ozellik - {"yumuşamaz"} | {r["ozellik"]}
            found[k] = (_ozelliksiz_ekle(k, "(y)I", yeni), ekle(k, "(y)I"), int(r["sayi"]), int(r["oteki"]))
    return found


@lru_cache(maxsize=None)
def yanlis_ekliler() -> dict[str, str]:
    """Köke bağlı istisnanın kuralla kurulmuş yanlış biçimi → doğrusu: `kontrolu` → `kontrolü`, `hakı` → `hakkı`.

    Eş yazımlı kökü olan ya da başka bir kökten geçerli biçimde türeyen yüzey listeye girmez (`koyunu`, `izini`, `hali`)."""
    satirlar: dict[str, list[set[str]]] = defaultdict(list)
    for row in tablo("kokler.tsv.gz"):
        if row["tur"] != "eylem":
            satirlar[row["kok"].translate(DUZELT)].append({x for x in row["ozellik"].split("; ") if x})
    found: dict[str, str] = {}
    for kok, (turler, ozellik) in kok_ozellikleri().items():
        if not turler <= {"ad", "sıfat"} or not ozellik & {"ince ek", "ikizleşme", "ünlü düşmesi"} or not kok.isalpha() or len(kok) < 3:
            continue
        if len(satirlar[kok.translate(DUZELT)]) > 1 or kok in TARTISMALI:
            continue
        for arketip in ("(y)I", "(y)A", "DA", "DAn", "(n)In", "lAr", "(s)I"):
            dogru = ekle(kok, arketip)
            for eksik in ("ince ek", "ikizleşme", "ünlü düşmesi"):
                if eksik in ozellik and (yanlis := _ozelliksiz_ekle(kok, arketip, ozellik - {eksik})) != dogru:
                    found.setdefault(yanlis, dogru)
    return {y: d for y, d in found.items() if len(y) > 3 and not gecerli_bicim(y)}


# Sözlüklerin ince ünlülü ek gösterdiği, yaygın kullanımın kalın eke kaydığı alıntılar: hata sayılmaz.
TARTISMALI = {"portal", "festival", "terminal", "sinyal", "kristal", "kanal", "karnaval", "final", "ideal"}


def _ozelliksiz_ekle(kok: str, arketip: str, ozellik: set[str]) -> str:
    index = kok_ozellikleri()
    turler, asil = index[kok]
    index[kok] = (turler, ozellik)
    try:
        return ekle(kok, arketip)
    finally:
        index[kok] = (turler, asil)


def denetle(text: str, oneri: bool = True) -> dict[str, list[dict[str, str]]]:
    masked = MASKE_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    found: dict[str, list[dict[str, str]]] = {"ek uyumu": [], "yazım": [], "eskimiş ya da yöresel": [], "sözlükte yok": []}
    seen: set[tuple[str, str]] = set()

    def ekle_bulgu(tur: str, biçim: str, oneri: str, start: int) -> None:
        if (tur, biçim) in seen:
            return
        seen.add((tur, biçim))
        found[tur].append({"biçim": biçim, "öneri": oneri, "satır": str(text.count("\n", 0, start) + 1)})

    for bicim, dogru, yer in katman("ozelad").denetle(masked):  # `TDK'nun` → `TDK'nin`, `Türkiyenin` → `Türkiye'nin`
        ekle_bulgu("ek uyumu" if "'" in bicim or "’" in bicim else "yazım", bicim, dogru, yer)
    wrong = yanlis_ekliler()
    for m in SOZCUK_RE.finditer(masked):
        token = m.group(0)
        low = tr_lower(token)
        if re.match(r"%?\d", token):
            sayi, ek = re.split(r"['’]", low, maxsplit=1)
            if not any(ek_uyar(okunus, ek) for okunus in okunuslar(sayi)):
                ekle_bulgu("ek uyumu", token, f"{sayi_okunusu(sayi)} okunur", m.start())
            continue
        if re.search(r"['’]|[A-ZÇĞİÖŞÜ]", token[1:]) or len(low) < 3:
            continue
        once = masked[max(0, m.start() - 12):m.start()]
        if token[0].isupper() and once.strip() and not re.search(r"[.!?:…\n#*>\-–—]\s*$", once):
            continue  # özel ad
        ikileme = re.search(r"([^\W\d_]+)\s+$", once)  # omuz omuza, ağızdan ağıza: ünlü düşmez
        if low in wrong and (token[0].islower() or once.strip()) and not (ikileme and tr_lower(ikileme.group(1))[:4] == low[:4]):
            ekle_bulgu("ek uyumu", token, wrong[low], m.start())
            continue
        komsu = re.search(r"([^\W\d_]+)[ \n]$", masked[max(0, m.start() - 16):m.start()])
        ileri = re.match(r"\s+([^\W\d_]+)", masked[m.end():m.end() + 24])
        if komsu and (dogru := ayri_yazilmis(tr_lower(komsu[1]), low, tr_lower(ileri[1]) if ileri else "")):
            ekle_bulgu("yazım", f"{komsu[1]} {token}", dogru, m.start())
            continue
        yazim, dogru = yazim_coz(low)
        if yazim and yazim["karar"] == "tek":
            ekle_bulgu("yazım", token, dogru, m.start())
            continue
        if (ayri := ayrik_ek(low)) and (not token[0].isupper() or eylem_gibi(ayri.partition(" ")[0])):
            ekle_bulgu("yazım", token, ayri, m.start())
            continue
        cozum = cozumle(low)
        if not cozum:
            if not token[0].isupper() and not katman("kullanim").taninir(low):
                ekle_bulgu("sözlükte yok", token, (katman("turetim").yeni_yapi(low) or ", ".join(oneriler(low, 3))) if oneri else "", m.start())
            continue
        madde = cozum[0][0]
        rows = tam_ya_da_katli(dizin("turkce.tsv.gz", "madde").get(anahtar(madde), []), "madde", madde)
        if rows and not token[0].isupper() and max(frekans(c) for c, _ek in cozum) < 3.5 and all(ESKIMIS_RE.match(s) for r in rows for s in r["anlam_en"].split(" | ")):
            ekle_bulgu("eskimiş ya da yöresel", token, rows[0]["anlam_en"].split(" | ")[0], m.start())
    return found


# --------------------------------------------------------------------------- #
# Kullanıcının kaynakları
# --------------------------------------------------------------------------- #

VIKI_SURUM = "07e15972902f974a621ea916c006f7ccb0c368f2"
KURULABILIR = {
    "vikisozluk": {"ad": "Türkçe Vikisözlük (Türkçe tanımlar)", "lisans": "CC BY-SA 4.0",
                   "url": f"https://raw.githubusercontent.com/jarechalde/VibeReader-dict-packs/{VIKI_SURUM}/packs/tr/",
                   "ozet": "5ebd675810bae92585b5716c1edeeb9a4fd3892dcf2c6587274260a686c1d1ce", "atif": "Vikisözlük katkıcıları, https://tr.wiktionary.org; Wiktextract ve kaikki.org çıkarımı; jarechalde/VibeReader-dict-packs derlemesi (20260831)"},
    "kenet": {"ad": "KeNet Türkçe WordNet (Türkçe tanım, eş anlamlı)", "lisans": "GPL-3.0",
              "url": "https://raw.githubusercontent.com/StarlangSoftware/TurkishWordNet-Py/master/WordNet/data/turkish_wordnet.xml"},
}


def yerel_yaz(ad: str, rows: list[tuple[str, str, str, str]], bilgi: dict[str, str]) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ad):
        raise SystemExit("Kaynak adı küçük harf, rakam ve tireden oluşmalı.")
    YEREL.mkdir(parents=True, exist_ok=True)
    clean = lambda s: re.sub(r"\s+", " ", s or "").strip()  # noqa: E731
    rows = [tuple(clean(c) for c in r) for r in rows if clean(r[0]) and clean(r[2])]  # type: ignore[misc]
    path = YEREL / f"{ad}.tsv"
    path.write_text("madde\ttur\tanlam\tesanlam\n" + "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
    (YEREL / f"{ad}.json").write_text(json.dumps({**bilgi, "kayit": len(rows)}, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def terim_yaz(ad: str, liste: list[tuple[str, str]], lisans: str, url: str) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ad):
        raise SystemExit("Kaynak adı küçük harf, rakam ve tireden oluşmalı.")
    path = YEREL / "terimler" / f"{ad}.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("en\ttr\n" + "".join(f"{en}\t{tr}\n" for en, tr in dict.fromkeys(liste)), encoding="utf-8")
    (YEREL / f"{ad}.json").write_text(json.dumps({"ad": f"{ad} (terim listesi)", "lisans": lisans, "url": url, "kayit": len(liste)}, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def kenet_oku(xml: str) -> list[tuple[str, str, str, str]]:
    tur = {"n": "ad", "v": "eylem", "a": "sıfat", "b": "belirteç", "i": "ünlem"}
    rows = []
    for block in re.findall(r"<SYNSET>(.*?)</SYNSET>", xml, re.S):
        literals = re.findall(r"<LITERAL>([^<]+)<", block)
        tanim = re.search(r"<DEF>(.*?)</DEF>", block, re.S)
        pos = re.search(r"<POS>(\w)</POS>", block)
        for lit in literals:
            if tanim and not lit.startswith("("):
                rows.append((lit, tur.get(pos.group(1), "") if pos else "", tanim.group(1), ", ".join(x for x in literals if x != lit)))
    return rows


def wiktextract_oku(lines, dil: str = "") -> list[tuple[str, str, str, str]]:
    """Kaikki.org'dan indirilen wiktextract JSONL dökümü (Türkçe Vikisözlük, Karahanlıca, Eski Türkçe ...)."""
    rows = []
    for line in lines:
        if not line.strip():
            continue
        d = json.loads(line)
        if dil and d.get("lang_code") != dil:
            continue
        latin = next((f["form"] for f in d.get("forms", []) if "romanization" in f.get("tags", [])), "")
        anlam = " | ".join(g for s in d.get("senses", []) for g in (s.get("glosses") or [])[-1:])
        yazi = d.get("word", "")
        rows.append((latin or yazi, d.get("pos_title") or d.get("pos", ""), (f"{yazi}: " if latin else "") + anlam, ", ".join(s.get("word", "") for s in d.get("synonyms", []))))
    return rows


VIKI_TUR = {"noun": "ad", "verb": "eylem", "adj": "sıfat", "adv": "belirteç", "phrase": "söz öbeği", "proverb": "atasözü", "abbrev": "kısaltma", "intj": "ünlem", "suffix": "ek", "prefix": "ön ek",
            "pron": "adıl", "particle": "edat", "conj": "bağlaç", "num": "sayı"}
CEKIM_TANIMI_RE = re.compile(r"(?:sözcüğünün|kelimesinin|fiilinin|eyleminin|adının|sıfatının|adılının) .*(?:çekimi|hâli|hali|biçimi|çoğulu|şekli|kipi|şahıs|zaman)|(?:tekil|çoğul) şahıs|kavramının yanlış kullanımı")


def paket_oku(parca: dict[str, object]) -> list[tuple[str, str, str, str]]:
    """Türkçe Vikisözlük paketinin bir parçası: {madde: [{p, d}] ya da {l: madde}}. Özel ad ve çekimli biçim alınmaz."""
    rows = []
    for madde, girdiler in parca.items():
        if isinstance(girdiler, list):
            rows += [(madde, VIKI_TUR.get(g.get("p", ""), ""), g["d"], "") for g in girdiler if g.get("p") != "name" and g.get("d") and not CEKIM_TANIMI_RE.search(g["d"])]
    return rows


def indir(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "metinoskop-sozluk (+https://github.com/ayberkdt/metinoskop)"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def paket_indir(bilgi: dict[str, str]) -> list[tuple[str, str, str, str]]:
    """Paketin 256 parçası; önce bildirgenin, sonra her parçanın SHA-256 özeti denetlenir."""
    ham = indir(bilgi["url"] + "manifest.json")
    if hashlib.sha256(ham).hexdigest() != bilgi["ozet"]:
        raise SystemExit("Bildirgenin özeti tutmuyor; indirme durduruldu.")
    ozetler = json.loads(ham)["sha256"]

    def parca(ad: str) -> list[tuple[str, str, str, str]]:
        data = indir(f"{bilgi['url']}shards/{ad}.json")
        if hashlib.sha256(data).hexdigest() != ozetler[ad]:
            raise SystemExit(f"{ad}.json özeti tutmuyor; indirme durduruldu.")
        return paket_oku(json.loads(data))

    with concurrent.futures.ThreadPoolExecutor(8) as havuz:
        rows = [r for group in havuz.map(parca, sorted(ozetler)) for r in group]
    return sorted(rows, key=lambda r: (anahtar(r[0]), r[0]))


def kur(ad: str) -> int:
    if ad not in KURULABILIR:
        raise SystemExit("Kurulabilir kaynaklar: " + ", ".join(f"{k} ({v['ad']}, {v['lisans']})" for k, v in KURULABILIR.items()))
    bilgi = KURULABILIR[ad]
    print(f"İndiriliyor: {bilgi['ad']} — {bilgi['lisans']}\n{bilgi['url']}")
    rows = paket_indir(bilgi) if "ozet" in bilgi else kenet_oku(indir(bilgi["url"]).decode("utf-8"))
    path = yerel_yaz(ad, rows, {k: bilgi[k] for k in ("ad", "lisans", "url", "atif") if k in bilgi})
    print(f"{len({r[0] for r in rows})} madde, {len(rows)} tanım → {path}")
    if ad == "vikisozluk":
        print("Bu kaynak yalnız bu bilgisayardadır. Bir bölüm tanım telifli sözlüklerinkiyle örtüşebilir, yeniden yayımlamadan önce denetleyin.")
    return 0


def satirlar(path: Path) -> list[dict[str, str]]:
    """JSON (nesne listesi ya da {madde: anlam}), CSV ya da TSV satırları."""
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix == ".json":
        data = json.loads(text)
        return [{"madde": k, "anlam": v} for k, v in data.items()] if isinstance(data, dict) else data
    delimiter = "\t" if path.suffix in (".tsv", ".txt") or "\t" in text.split("\n", 1)[0] else ","
    return list(csv.DictReader(io.StringIO(text), delimiter=delimiter))


def terim_listesi(items: list[dict[str, str]]) -> list[tuple[str, str]]:
    """`en` ve `tr` sütunlu dosya terim listesidir."""
    adlar = {"en": ("en", "ingilizce", "İngilizce", "english", "English"), "tr": ("tr", "turkce", "türkçe", "Türkçe", "turkish", "Turkish", "karşılık", "karsilik")}
    temiz = lambda d, k: re.sub(r"\s+", " ", str(next((d[a] for a in adlar[k] if d.get(a)), ""))).strip()  # noqa: E731
    return [(temiz(d, "en").lower(), tr_lower(temiz(d, "tr"))) for d in items if temiz(d, "en") and temiz(d, "tr")]


def dosyadan(path: Path, dil: str = "") -> list[tuple[str, str, str, str]]:
    """JSON, wiktextract JSONL, CSV ya da TSV okur; alan adları esnektir."""
    if path.name.endswith((".jsonl", ".jsonl.gz")):
        with (gzip.open if path.suffix == ".gz" else open)(path, "rt", encoding="utf-8") as handle:  # type: ignore[operator]
            return wiktextract_oku(handle, dil)
    items = satirlar(path)
    adlar = {"madde": ("madde", "w", "word", "kelime", "sozcuk", "sözcük", "headword"), "anlam": ("anlam", "m", "meaning", "definition", "tanim", "tanım", "gloss"),
             "tur": ("tur", "tür", "pos"), "esanlam": ("esanlam", "synonyms", "eş anlamlı")}
    pick = lambda d, k: str(next((d[a] for a in adlar[k] if d.get(a)), ""))  # noqa: E731
    rows = [(pick(d, "madde"), pick(d, "tur"), pick(d, "anlam"), pick(d, "esanlam")) for d in items]
    if not any(r[0] and r[2] for r in rows):
        raise SystemExit(f"{path.name}: madde ve anlam alanı bulunamadı (beklenen: {adlar['madde'][:3]}, {adlar['anlam'][:3]})")
    return rows


# --------------------------------------------------------------------------- #
# Tarayıcı sürümü
# --------------------------------------------------------------------------- #

def web_verisi(yerel: bool = False) -> dict[str, list[list[str]]]:
    satir = lambda name, *alanlar: [[r[a] for a in alanlar] for r in tablo(name)]  # noqa: E731
    turkce = satir("turkce.tsv.gz", "madde", "tur", "anlam_en", "esanlam", "zitanlam", "baska_yazim", "koken_dili", "koken", "zipf")
    for r in turkce:
        r[7] = koken_tr(r[7])
    return {
        "turkce": turkce, "tarihsel": satir("tarihsel.tsv.gz", "madde", "dil", "yazi", "ceviriyazi", "anlam_en"),
        "dlt": satir("dlt.csv", "madde", "anlam", "alan", "dlt_yeri", "yayin", "guncel", "bilimsel_ad", "dogrulama"),
        "osmanlica": satir("osmanlica.tsv.gz", "yazi", "latin", "tur", "anlam_en"), "anaturkce": satir("ana-turkce.tsv", "bicim", "tur", "anlam_en"),
        "macarca": satir("macarca.tsv", "macarca", "bati_eski_turkce", "anlam_en", "ilk_kayit"), "turkdilleri": satir("turk-dilleri.tsv.gz", "kavram_en", "turkce", "dil", "bicim", "kokdes"),
        "kokler": [[k, tur, "; ".join(sorted(o))] for k, (t, o) in sorted(kok_ozellikleri().items()) for tur in sorted(t)], "yanlis": sorted([y, d] for y, d in yanlis_ekliler().items()),
        "yazim": sorted([m, g] for m in {*kok_ozellikleri(), *(r[0] for r in turkce)} if (g := guncel_yazim(m)) != m), "esgovde": [list(x) for x in es_govdeler()], "duzensiz": [[k, v] for k, v in DUZENSIZ.items()],
        "yerel": [[r["madde"], r.get("tur", ""), r["anlam"], yerel_ad(ad)] for ad, rows in yerel_kaynaklar().items() for r in rows] if yerel else [],
    }


# Tarayıcıya sıkıştırılmış hâliyle gömülen büyük tablolar: sayfadaki ad → veri dosyası.
WEB_TABLO = {"kullanim": "kullanim.tsv.gz", "turetim": "turetim.tsv.gz", "yakinlar": "yakin.tsv.gz", "istem": "istem.tsv.gz", "ozelad": "ozel-ad.tsv.gz", "esdizim": "esdizim.tsv.gz", "terimler": "terimler.tsv.gz"}


def web_dizin() -> dict[str, list]:
    """Türetim ve kullanım katmanının küçük dizinleri. Düzenli ifadeler tarayıcı yazımına çevrilir (`\\w` Türkçe harfi tanımaz)."""
    K, T = katman("kullanim"), katman("turetim")
    js = lambda p: p.replace(r"\w", r"[\p{L}\p{N}_]")  # noqa: E731
    siradan, sisen = K.paletler()
    return {
        "yazimlar": [[r["bicim"], r["dogru"], int(r["bicim_sayi"]), int(r["dogru_sayi"]), r["karar"]] for r in tablo("yazim.csv")],
        "ikili": [[k, *v] for k, v in ikili_bicimler().items()], "ekler": tablo("ekler.csv"), "ogeler": tablo("ogeler.csv"), "kavramlar": [[k, ad] for k, ad in T.KAVRAMLAR.items()],
        "kaliplar": [[r["taban"], r["kalip"], r["kavram"], float(r["puan"])] for r in tablo("kaliplar.csv")], "tamlama": [[r["tur"], r["en_sonek"], r["bas"], int(r["iyelik"]), int(r["yalin"])] for r in tablo("tamlama.csv")], "niteleyici": tablo("niteleyici.csv"), "sifatistem": tablo("sifat-istem.csv"), "ozelkural": {"kurum": sorted(katman("ozelad").KURUM), "harf": [[k, list(v)] for k, v in katman("ozelad").HARF_OKUNUSU.items()]}, "alanlar": [[k, v] for k, v in T.ALANLAR.items()],
        "palet": [[w, "sıradan"] for w in siradan] + [[w, "şişen"] for w in sisen] + [[r["sozcuk"], "kalıp", rf"(?<![\p{{L}}\p{{N}}_]){js(K.kalip_deseni(r['sozcuk']))}(?![\p{{L}}\p{{N}}_])"] for r in tablo("palet.csv") if r["yon"] == "kalıp"],
        "paletgovde": [[js(d.pattern), m] for d, m in K.PALET_GOVDE], "paletinsan": [[k, *v] for k, v in K.palet_insan().items()],
    }


def katman_beklenen() -> dict[str, list]:
    """Tarayıcı çekirdeğinin türetim, terim ve kullanım kopyası için örnek sorgular ve bu depodaki cevapları."""
    K, T = katman("kullanim"), katman("turetim")
    ag, terimler, siklik = tablo("turetim.tsv.gz"), tablo("terimler.tsv.gz"), sorted(tablo("kullanim.tsv.gz"), key=lambda r: -int(r["sayi"]))
    dizin_, metinler = T.ek_dizini(), sorted((ROOT / "evals" / "outputs").glob("*.txt"))[::6]
    ekle_ = []
    for k in list(dizin_):
        eylem = "eylem" in dizin_[k]["taban"]
        tabanlar = [r["sozcuk"] for r in siklik[:9000:37] if (r["tur"] == "eylem") == eylem and " " not in r["sozcuk"]] + (["yakınsamak", "ayırmak", "gitmek", "çıkarmak"] if eylem else ["sözdizimi", "zeytinyağı", "hak", "renk", "saat"])
        ekle_ += [[[T.govde(b) if eylem else b, k, eylem], T.ekle(T.govde(b) if eylem else b, k, eylem)] for b in tabanlar]
    L = lambda rows: [f"{r['en']}={r['tr']}" for r in rows]  # noqa: E731

    def terim_(s: str) -> list:
        r = T.terim(s)
        return [L(r["tam"]), [[e, L(x)] for e, x in r["kavramdaslar"]], L(r["ornekseme"]), [[w, L(x)] for w, x in r["ogeler"].items()], [o["id"] for o in r["yabanci_oge"]], [[x["bicim"], x["sayi"]] for x in r["tamlamalar"]]]

    def turet_(s: str, k: str = "") -> list:
        r = T.turet(s, k)
        return [r["taban"], r["tur"], [[a["bicim"], a["kavram"], a["durum"], a["isleklik"], a["sayi"], bool(a["cakisma"]), a["eylemi"]] for a in r["adaylar"]], r["dolu"]]

    def palet_(s: str) -> list:
        p = K.palet(s)
        return [p["sozcuk"], *(sorted([w, n] for w, n in p[k].items()) for k in ("siradanlar", "sisenler", "kaliplar"))]

    sozcukler = [r["sozcuk"] for r in ag[::41]] + ["sürdürülebilirliğin", "kararlılığın", "ölçüm", "gözlük"]
    aileler = [[T.aile(s), s] for s in ("ölçüm", "göz", "kâr", "sürmek", "bilgi", "yakınsamak", "su")]
    terimler_ = [r["en"] for r in terimler[::613]] + [r["tr"] for r in terimler[5::1009]] + ["remote sensing", "stability", "interoperability", "quantum gravity sensor", "kararlılık", "detumbling", "finite element methods", "orbit determination", "station keeping maneuver", "surrogate model",
                                                                                                             "trajectory optimization problem", "rate of climb", "angle of the deflection", "low thrust trajectory", "uncertainty quantification framework", "neural network based controller", "advanced computer aided design", "low frequency noise", "raw material", "thyroid gland"]
    niteli = [e for e in T.terim_dizini()[0] if len(e.split()) in (2, 3) and any(w in T.niteleyiciler() for w in e.split()[1:])][::9]
    terimler_ += ["context aware system", "earthquake resistant building", "snow covered area", "hiv infected patient", "risk factor free patient", "surface free energy", "neural network driven design", "hydrogen rich gas", "attitude dependent torque", "genome wide association",
                  "ultrasound guided biopsy", "platelet rich plasma", "hard and soft tissue", "warm and wet", "heat proof coating", "olive oil free diet", "low pressure driven flow", "ibm compatible device"]
    tabanlar = ["yakınsamak", "çözmek", "ölçek", "ölçeklemek", "hak", "kararlı", "yörünge", "basınç", "sıcak", "böbrek", "görev paylaşmak", "küçük", "istatistik", "dönmek", "sönümlemek", "ağ", "veri", "hız", "yüksek", "iyon", "başlamak", "germek", "yarı iletken", "örnek", "kalkmak", "sürtünme", "doğrusal", "eylemsizlik"]
    O = katman("ozelad")
    adlar = [*list(O.tablo())[::3], "Türk Dil Kurumu", "Van Gölü", "Türkçe", "Avrupalı", "Türkler", "Kurtuluş Savaşı", "GPT-4", "COVID-19", "F-35", "MongoDB", "PostgreSQL", "Marseille", "Chomsky", "Titanic", "Atatürk Bulvarı", "XYZ", "ÖSYM", "İSKİ", "TOKİ", "Zorlu", "Çağlayan", "Brno"]
    metin_ = ["TDK'nun kararı, Google'nin geliri, Türkiyenin nüfusu ve Ankaradan gelen NATO'nin üyesi.", "PKK'nin, SQL'in, LDL'e, GPU'nin, AB'ne, ABD'na; İstanbulda, Almanyadaki, Denizde, Türkçenin.", "Facebook’da, Gaziantep'deki, IŞİD'ten, iPhone'nin, Boğaziçi'de; `TDK'nun` Shakespeare'ın."]
    return {
        "ozelcek": [[[a], [list(x) for x in O.cek(a)]] for a in adlar], "ozelmi": [[[a], O.ozel_mi(a)] for a in ("github", "ankara", "masa", "deniz", "TÜBİTAK", "tdk", "  Van   Gölü ", "iphone", "zzz")],
        "ozeldenet": [[[t], [list(x[:2]) for x in O.denetle(t)]] for t in [*metin_, *(p.read_text(encoding="utf-8") for p in metinler)]],
        "ekle": ekle_, "yapi": [[[s], [[r["taban"], r["ek"]] for r in T.yapi(s)]] for s in sozcukler], "aile": [[[s], [a[0], [[d, r["sozcuk"]] for d, r in a[1]], [r["sozcuk"] for r in a[2]]]] for a, s in aileler],
        "terim": [[[s], terim_(s)] for s in terimler_], "tamla": [[[s, s], [[x["bicim"], x["sayi"]] for x in T.tamla(s, s)]] for s in niteli],
        "yalin": [[[s], T.yalin_tumlec(s)] for s in ("ilaç dirençli", "platform bağımsız", "sıcaklığa bağlı", "altın kaplı", "tam bağımlı", "alan bağımlı", "sinir ağı bağımlı", "çevre duyarlı", "kapı", "yaş bağlı")], "oge": [[[s], [r["id"] for r in T.oge_bul(s)]] for s in ("-ization", "inter-", "interoperability", "polymerization", "nonlinear", "-zzz", "wireless", "self-", "determination", "disorder", "understanding", "interface", "biology", "subsystem", "unmanned", "decompression", "transaction", "antioxidant")],
        "turet": [[[s, k], turet_(s, k)] for s in tabanlar for k in ("", "özellik", "araç", "işlem")],
        "ingilizce": [[[s], T.ingilizce_mi(s)] for s in ("surrogate model", "vekil model", "model", "orbit", "yörünge", "deep learning", "kontrol", "drag coefficient")],
        "esdizim": [[[s], sorted([g, [K.birlesim(r) for r in rows]] for g, rows in K.esdizim(s).items())] for s in ("aihm", "api", "türkiye", "tübitak", "karar", "değinmek", "büyük", "çok", "hızla", "yöntemi", "kağıt", "etkilemek", "hoş", "ara", "gelmek", "can", "akıl", "peş", "mahkeme", "göz", "dış", "su")],
        "coklu": [[[s, a], ekle(s, a)] for s in [r["dogru"] for r in tablo("yazim.csv") if " " in r["dogru"]] + ["düşük itki", "yörünge belirleme", "on altı", "su", "atık su"] for a in ("(y)I", "(s)I", "DA", "lAr", "(I)mIz", "(n)In", "lI")],
        "yazim": [[[s], [yazim_bul(s).get("dogru", ""), yazim_notlari([s])]] for s in ("metod", "metodu", "metodlarda", "laboratuarın", "hammaddenin", "haketti", "ritmi", "matbaa", "işyerlerinde", "herşeyi", "ham madde", "tiroid hormonu", "avrupa")],
        "yazimcoz": [[[s], yazim_coz(s)[1]] for s in ("metodlarını", "makinayı", "orjinali", "laboratuarda", "yeralan", "yokoldu", "farkedilen", "haketti", "biraraya", "işyerlerinde", "kaldıkları", "varoluşsal", "metodda", "restorantta", "sağolun", "bir çoğu", "kitabı", "ard arda", "masada", "kitabı", "parelelde", "hiç birinde")],
        "ayrikek": [[[s], ayrik_ek(s)] for s in ("olurmu", "varmı", "değilmi", "yaparmısın", "geliyormusun", "geldimi", "olsada", "böylemi", "bumu", "evimi", "filmi", "resmi", "selamı", "masada", "kararmı", "arabamı", "istermisiniz", "söylesene", "gördünmü", "güzelmiydi", "kısmı", "ismi")],
        "ayri": [[list(x), ayri_yazilmis(*x)] for x in (("bir", "çok", "kişi"), ("bir", "çok", "büyük"), ("bir", "çok", "güzel"), ("hiç", "bir", "araya"), ("hiç", "bir", "şey"), ("alt", "yapısı", ""), ("her", "hangi", "bir"), ("yeni", "ev", ""), ("tabi", "ki", ""), ("ön", "görüşme", ""), ("bir", "çoğunluk", ""), ("ön", "görülen", ""), ("baş", "vurarak", ""))],
        "palet": [[[t], palet_(t)] for t in (p.read_text(encoding="utf-8") for p in metinler)],
    }


def web_sina() -> int:
    """Şablondaki biçim bilgisi kopyasını Node ile çalıştırır ve bu dosyadaki işlevlerle bütün köklerde karşılaştırır."""
    sablon = (ROOT / "sozluk" / "web" / "sablon.html").read_text(encoding="utf-8")
    cekirdek = re.search(r'<script id="cekirdek">(.*?)</script>', sablon, re.S)
    assert cekirdek, "şablonda cekirdek betiği yok"
    yuklenen = set(re.findall(r'"(\w+)"', "".join(re.findall(r"for\(const a of\[([^\]]+)\]\)\{t\[a\]=await oku", sablon))))
    assert (eksik := set(web_dizin()) - yuklenen) == set(), f"sayfa bu dizinleri yüklemiyor: {sorted(eksik)}"
    kokler = [k for k, (turler, _o) in kok_ozellikleri().items() if turler != {"eylem"}]
    bicimler = sorted({ekle(k, a) for k in kokler[::7] for a in ("(y)I", "lAr", "DAn")} | {"gidiyorlardı", "yapamaz", "başlıyor", "önleyici", "modernleşme", "ona", "bana", "birbirlerine"})
    sayilar = ["2024", "1.200", "3,5", "14.30", "%25", "2000", "10", "0", "1000000", "40", "6", "07.00", "105", "3,00", "%12,0"]
    ekler = [[s, e] for s in ("2024", "3", "6", "40", "8") for e in ("de", "te", "ü", "yı", "si", "i", "ncü", "üncü", "ncı", "ta")]
    eylemler = [k for k in {**kok_ozellikleri(), **dizin_madde()} if eylem_mi(k)]
    tablolar = [k for k in [*DUZENSIZ, *kokler[::23], *eylemler[::29], "sonraki", "benimki", "dünkü", "iş birliği", "veri tabanı"]]
    beklenen = {"eylem": {k: [eylem_cek(k, a) for _ad, a in EYLEM_CEKIMI] for k in eylemler}, "tablo": {k: [cekilir(k), [b for _ad, b in cekim_tablosu(k)[1:]]] for k in tablolar},
                "cekim": {k: [ekle(k, a) for _ad, a in CEKIM[1:]] for k in kokler}, "cozum": {b: cozumle(b) for b in bicimler},
                "okunus": {s: okunuslar(s) for s in sayilar}, "uyum": [[s, e, ek_uyar(sayi_okunusu(s), e)] for s, e in ekler], "katman": katman_beklenen()}
    veri = web_verisi()
    with tempfile.TemporaryDirectory() as klasor:
        (Path(klasor) / "b.json").write_text(json.dumps({"beklenen": beklenen, "dizin": web_dizin(), "tablo": {ad: str(VERI / dosya) for ad, dosya in WEB_TABLO.items()},
                                                         **{ad: veri[ad] for ad in ("turkce", "kokler", "yazim", "esgovde", "duzensiz")}}, ensure_ascii=False), encoding="utf-8")
        (Path(klasor) / "sina.js").write_text(cekirdek.group(1) + """
const V=JSON.parse(require("fs").readFileSync(__dirname+"/b.json","utf8")),B=V.beklenen,esit=(a,b)=>JSON.stringify(a)==JSON.stringify(b);kur(V.turkce,V.kokler,V.yazim,V.esgovde,V.duzensiz);const f=[];
for(const[k,v]of Object.entries(B.eylem))if(!esit(EYLEM_CEKIMI.map(([,a])=>eylemCek(k,a)),v))f.push(["eylem",k]);
for(const[k,v]of Object.entries(B.tablo))if(!esit([cekilir(k),cekimTablosu(k).map(x=>x[1])],v))f.push(["tablo",k,cekilir(k),cekimTablosu(k).map(x=>x[1]),v]);
for(const[k,v]of Object.entries(B.cekim))if(!esit(CEKIM.map(([,a])=>ekle(k,a)),v))f.push(["çekim",k]);
for(const[k,v]of Object.entries(B.cozum))if(!esit(cozumle(k),v))f.push(["çözümleme",k]);
for(const[k,v]of Object.entries(B.okunus))if(!esit(okunuslar(k),v))f.push(["okunuş",k]);
for(const[s,e,v]of B.uyum)if(uyar(okunus(s),e)!=v)f.push(["uyum",s+"'"+e]);
{const G=t=>require("zlib").gunzipSync(require("fs").readFileSync(t)).toString("utf8").replace(/\\r\\n/g,"\\n"),T=V.tablo,K=B.katman,L=l=>l.map(r=>r.en+"="+r.tr);kurTuretim(V.turkce,{...V.dizin,turetim:G(T.turetim),kullanim:G(T.kullanim),yakinlar:G(T.yakinlar),istem:G(T.istem),ozelad:G(T.ozelad)});kurTerim(G(T.terimler));kurEsdizim(G(T.esdizim));
const bak=(ad,islev)=>{for(const[k,v]of K[ad]){const s=islev(...k);if(!esit(s,v))f.push([ad,k,s,v])}};
bak("ekle",(k,e,y)=>turetEkle(k,e,y));bak("yapi",s=>yapi(s).map(r=>[r.taban,r.ek]));bak("aile",s=>{const a=aile(s);return[a.kok,a.turev.map(([d,r])=>[d,r.sozcuk]),a.birlesik.map(r=>r.sozcuk)]});
bak("terim",s=>{const r=terim(s);return[L(r.tam),r.kavramdas.map(([e,l])=>[e,L(l)]),L(r.ornek),r.parca.map(([w,l])=>[w,L(l)]),r.oge.map(o=>o.id),r.tamlama.map(x=>[x.bicim,x.sayi])]});bak("oge",s=>ogeBul(s).map(o=>o.id));bak("tamla",(s,g)=>tamla(s,24,g).map(x=>[x.bicim,x.sayi]));bak("yalin",yalinTumlec);bak("ozelcek",ozelCek);bak("ozelmi",ozelMi);bak("ozeldenet",ozelDenet);
bak("turet",(s,k)=>{const r=turet(s,k);return[r.taban,r.tur,r.adaylar.map(a=>[a.bicim,a.kavram,a.durum,a.isleklik,a.sayi,!!a.cakisma,a.eylemi]),r.dolu]});bak("ingilizce",ingilizceMi);bak("coklu",ekle);bak("yazim",s=>[yazimBul(s)?.[1]??"",yazimNotlari([s])]);bak("yazimcoz",s=>yazimCoz(s)[1]);bak("ayrikek",ayrikEk);bak("ayri",ayriYazilmis);bak("esdizim",s=>Object.entries(esdizim(s)).map(([g,l])=>[g,l.map(birlesim)]).sort((a,b)=>a[0]<b[0]?-1:1));
bak("palet",s=>{const p=palet(s),d=m=>[...m].sort((a,b)=>a[0]<b[0]?-1:1);return[p.n,d(p.sıradan),d(p.şişen),d(p.kalıp)]})}
console.log(f.length?JSON.stringify(f.slice(0,10)):"");process.exit(f.length?1:0)""", encoding="utf-8")
        try:
            sonuc = subprocess.run(["node", str(Path(klasor) / "sina.js")], capture_output=True, text=True, encoding="utf-8")
        except FileNotFoundError:
            print("Node bulunamadı; tarayıcı sürümü sınanmadı.")
            return 0
    if sonuc.returncode:
        print("Tarayıcı sürümü ayrıştı:", sonuc.stdout, sonuc.stderr[:500])
        return 1
    print(f"Tarayıcı sürümü aynı sonucu veriyor ({len(kokler)} ad kökü, {len(eylemler)} eylem, {len(bicimler)} ekli biçim, {sum(map(len, beklenen['katman'].values()))} türetim, terim ve kullanım sorgusu).")
    return 0


def web(hedef: Path, ayri: bool, yerel: bool = False) -> int:
    """Tek dosyalık çevrimdışı sayfa üretir; ``ayri`` ise veriyi yanına ``veri/*.json`` olarak yazar (sunucu için)."""
    sablon = (ROOT / "sozluk" / "web" / "sablon.html").read_text(encoding="utf-8")
    gomulu = []
    for ad, rows in web_verisi(yerel).items():
        text = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n"
        if ayri:
            (hedef / "veri").mkdir(parents=True, exist_ok=True)
            (hedef / "veri" / f"{ad}.json").write_text(text, encoding="utf-8")
        else:
            gomulu.append(f'<script type="text/plain" id="veri-{ad}">{base64.b64encode(gzip.compress(text.encode("utf-8"), 9, mtime=0)).decode("ascii")}</script>')
    for ad, icerik in web_dizin().items():
        text = json.dumps(icerik, ensure_ascii=False, separators=(",", ":"))
        if ayri:
            (hedef / "veri" / f"{ad}.json").write_text(text, encoding="utf-8")
        else:
            gomulu.append(f'<script type="text/plain" id="veri-{ad}">{base64.b64encode(gzip.compress(text.encode("utf-8"), 9, mtime=0)).decode("ascii")}</script>')
    for ad, dosya in WEB_TABLO.items():  # zaten sıkıştırılmış tablolar olduğu gibi girer
        ham = (VERI / dosya).read_bytes()
        if ayri:
            (hedef / "veri" / f"{ad}.tsv").write_bytes(gzip.decompress(ham))
        else:
            gomulu.append(f'<script type="text/plain" id="veri-{ad}">{base64.b64encode(ham).decode("ascii")}</script>')
    sayfa = hedef / "index.html" if ayri else hedef
    sayfa.write_text(sablon.replace("<!--VERI-->", "\n".join(gomulu)), encoding="utf-8")
    print(f"{sayfa} ({sayfa.stat().st_size / 1e6:.1f} MB)" + ("; bir sunucudan açın: python -m http.server" if ayri else "; tarayıcıda açın, internet gerekmez"))
    return 0


# --------------------------------------------------------------------------- #
# Çıktı
# --------------------------------------------------------------------------- #

def dlt_satiri(r: dict[str, str]) -> str:
    ek = "".join((f" [{r['bilimsel_ad']}]" if r["bilimsel_ad"] else "", f"; bugün: {r['guncel']}" if r["guncel"] else ""))
    yer = "yeri makalede verilmemiş" if r["dlt_yeri"] == "—" else f"DLT {r['dlt_yeri']}, {r['yayin']}"
    return f"{r['madde']} — {r['anlam']}{ek}  ({yer}; {r['dogrulama']})"


def yazim_satiri(y: dict[str, str]) -> str:
    n, m = (f"{int(y[k]):,}".replace(",", ".") for k in ("bicim_sayi", "dogru_sayi"))
    return f"Yazımı: {y['dogru']} (TDK)." + (f" Derlemde eksiz {y['bicim']} {n}, {y['dogru']} {m} kez." if n != m else "")


def cekim_satiri(madde: str, satirlar: list[tuple[str, str]]) -> str:
    """`Çekim: gidiyor, gider (olumsuzu gitmez), … ; giden, … ; gidip, …`"""
    parcalar: list[list[str]] = []
    for i, (ad, b) in enumerate(satirlar[1:]):
        if ad == "olumsuzu":
            parcalar[-1][-1] += f" (olumsuzu {b})"
        elif parcalar and (satirlar[0][0] == "yalın" or ad == satirlar[i][0] or ad not in ("ortaç", "ulaç", "ad-fiil", "mastar")):
            parcalar[-1].append(b)
        else:
            parcalar.append([b])
    ikinci = ikili_bicimler().get(madde)
    return ("Çekim: " + "; ".join(", ".join(p) for p in parcalar) + (f". Eş yazımlı kök: {ES_YAZIMLI[madde][1]}" if madde in ES_YAZIMLI else "")
            + (". Derlemde {0} {2}, {1} {3} kez".format(*ikinci) if ikinci else ""))


def bak_yazdir(r: dict, tam: bool) -> None:
    if r["yazim"]:
        print(yazim_satiri(r["yazim"]))
    if r["madde"] != r["aranan"]:
        ek = r["cozumleme"][0][1] if r["cozumleme"] else ""
        print(f"{r['aranan']} → {r['madde']}" + (f" + -{ek}" if ek else ""))
    if not any(r[k] for k in ("cagdas", "dlt", "yerel", "osmanlica", "macarca", "turk_dilleri", "terim")):
        if r["yazim"] or " " in r["aranan"] and r["kullanim"]:
            print(f"“{r['aranan']}” için anlam kaydı yok." + (f" Parçaları: {', '.join(r['aranan'].split())}." if " " in r["aranan"] else ""))
        elif ad := katman("ozelad").ozel_mi(r["aranan"]):
            print(f"{ad}: özel ad, sözlük maddesi değil. Ek alınca: " + ", ".join(b for _h, b in katman("ozelad").cek(ad)))
        else:
            print(f"“{r['aranan']}” bulunamadı." + (f" Bunu mu aradınız: {', '.join(r['oneri'])}?" if r["oneri"] else ""))
    for ad, rows in r["yerel"].items():
        print(f"\n{yerel_ad(ad)}")
        for x in rows[: None if tam else 4]:
            print(f"  {x['madde']} ({x['tur']}): {x['anlam']}" + (f"  ≈ {x['esanlam']}" if x.get("esanlam") else ""))
    for x in r["cagdas"][: None if tam else 3]:
        anlamlar = x["anlam_en"].split(" | ")
        zipf = f" · sıklık {float(x['zipf']):.1f}/8 (Zipf)".replace(".", ",") if x["zipf"] else ""
        print(f"\n{x['madde']} · {x['tur']}{zipf}")
        for i, a in enumerate(anlamlar[: None if tam else 5], 1):
            print(f"  {i}. {a}")
        if x["esanlam"]:
            print(f"  eş anlamlı: {x['esanlam']}")
        if x["koken"]:
            print(f"  köken{' (' + x['koken_dili'] + ')' if x['koken_dili'] else ''}: {koken_tr(x['koken'])}")
    if r["terim"]:
        turetim = katman("turetim")
        print(f"\nTerim dizininde {r['terim'][0].get('yazilis') or r['terim'][0]['tr']}: " + ", ".join(
            x["en"] + (f" ({turetim.alan_oku(x['alan'])[0][0]})" if x["alan"] else "") for x in r["terim"][: None if tam else 6]))
    if r["cekim"]:
        print("\n" + cekim_satiri(r["madde"], r["cekim"]))
    if r["cagdas"] or r["cozumleme"] or r["kullanim"]:
        kullanim_yazdir(r, tam)
    if r["tarihsel"]:
        print("\nTarihsel biçimler")
        for x in r["tarihsel"]:
            print(f"  {DONEMLER[x['dil']]:<24}{x['ceviriyazi']:<16}{x['yazi']:<14}{x['anlam_en']}".rstrip())
    if r["dlt"]:
        print("\nDîvânu Lugâti't-Türk")
        for x in r["dlt"]:
            print("  " + dlt_satiri(x))
    if r["osmanlica"] and (tam or not r["cagdas"]):
        print("\nOsmanlı Türkçesi")
        for x in r["osmanlica"]:
            print(f"  {x['yazi']} {x['latin']} ({x['tur']}): {x['anlam_en']}")
    if r["turk_dilleri"]:
        print("\nTürk dilleri" + ("" if tam else " (tümü için --tam)"))
        secili = {"Azerbaycanca", "Türkmence", "Özbekçe", "Kazakça", "Kırgızca", "Tatarca", "Yeni Uygurca", "Sahaca (Yakutça)", "Çuvaşça", "Eski Türkçe (Clauson)"}
        for kavram in dict.fromkeys(x["kavram_en"] for x in r["turk_dilleri"]):
            satir = [f"{x['dil']} {x['bicim']}" for x in r["turk_dilleri"] if x["kavram_en"] == kavram and (tam or x["dil"] in secili)]
            print(f"  {kavram}: " + " · ".join(satir))
    for x in r["macarca"]:
        print(f"\nMacarca {x['macarca']} ‘{x['anlam_en']}’ ← Batı Eski Türkçesi {x['bati_eski_turkce'] or '?'} (ilk kayıt {x['ilk_kayit'] or '?'})")
    if r["metinoskop"]:
        print("\nMetinoskop'ta geçtiği kurallar: " + "; ".join(r["metinoskop"]))
    print("\nBaşka sözlükler: " + " · ".join(f"{k} {v}" for k, v in r["baglantilar"].items()))
    if r["cagdas"] and not r["yerel"]:
        print("Çağdaş anlamlar İngilizcedir (Vikisözlük). Türkçe tanım için: python scripts/sozluk.py kur vikisozluk")


def kullanim_yazdir(r: dict, tam: bool) -> None:
    """`bak` çıktısının kullanım, eşdizim ve aile bölümü."""
    kullanim, turetim = katman("kullanim"), katman("turetim")
    if r["kullanim"]:
        print(f"\nKullanım: {kullanim.binlik(int(r['kullanim']['sayi']))} kez; milyonda {kullanim.profil_satiri(r['kullanim'])}")
    if r["istem"]["sayi"]:
        haller = sorted(((v, h) for h, v in r["istem"]["haller"].items() if v >= 0.05), reverse=True)
        print("İstem: " + ", ".join(f"{kullanim.HAL_ADI[h]} %{100 * v:.0f}" for v, h in haller) + (f"; ilgeçle {r['istem']['ilgec']}" if r["istem"]["ilgec"] else ""))
    for x in r["istem"]["sifat"]:
        print(f"İstem: tümlecini {kullanim.HAL_ADI[x['hal']]} hâlinde ister: " + x["ornekler"].replace("; ", ", "))
    sinir = 14 if tam else 7
    for ad, rows in r["esdizim"].items():
        if ad in ("eylemler", "tümleçler ve özneler", "sıfatlar", "kurduğu tamlamalar", "önüne gelen adlar", "nitelediği adlar", "belirteçler"):
            print(f"{ad[0].upper() + ad[1:]}: " + ", ".join(kullanim.birlesim(x) for x in rows[:sinir]))
    if r["yapi"] and r["yapi"][0]["ek"] != "+":
        zincir = " + ".join([r["yapi"][-1]["taban"], *(turetim.gosterim(x["ek"]) for x in reversed(r["yapi"]) if x["ek"] != "+")])
        print(f"Yapı: {zincir}")
    if len(r["aile"]["turevler"]) > 1:
        adet = None if tam else 14
        print(f"Aile ({r['aile']['kok']}): " + ", ".join(r["aile"]["turevler"][:adet]) + (f" ve {len(r['aile']['turevler']) - 14} sözcük daha" if not tam and len(r["aile"]["turevler"]) > 14 else ""))


def self_test() -> None:
    beklenen = {
        ("kitap", "(y)I"): "kitabı", ("hak", "(y)I"): "hakkı", ("hat", "(y)I"): "hattı", ("hat", "DA"): "hatta", ("saat", "(y)I"): "saati",
        ("saat", "lAr"): "saatler", ("saat", "DA"): "saatte", ("kontrol", "(y)I"): "kontrolü", ("kontrol", "DAn"): "kontrolden", ("rol", "(y)A"): "role",
        ("gönül", "(y)I"): "gönlü", ("akıl", "(y)A"): "akla", ("renk", "(y)I"): "rengi", ("metot", "(y)I"): "metodu", ("hukuk", "(y)I"): "hukuku",
        ("sanat", "(y)A"): "sanata", ("su", "(y)I"): "suyu", ("su", "(n)In"): "suyun", ("ret", "(y)I"): "reddi", ("tıp", "DA"): "tıpta", ("tıp", "(y)I"): "tıbbı",
        ("araba", "(y)I"): "arabayı", ("araba", "(n)In"): "arabanın", ("araba", "(s)I"): "arabası", ("ağaç", "DAn"): "ağaçtan", ("göz", "lAr"): "gözler",
        ("kayıp", "(y)I"): "kaybı", ("süreç", "(y)I"): "süreci", ("araba", "(y)lA"): "arabayla", ("kalem", "(y)lA"): "kalemle", ("biyolog", "(y)I"): "biyoloğu",
        ("zeytinyağı", "DA"): "zeytinyağında", ("zeytinyağı", "lAr"): "zeytinyağları", ("ayçiçeği", "lAr"): "ayçiçekleri", ("ayçiçeği", "(I)mIz"): "ayçiçeğimiz", ("aslanayağı", "lAr"): "aslanayakları",
        ("milletvekili", "DAn"): "milletvekilinden", ("milletvekili", "(s)I"): "milletvekili", ("denizanası", "(I)m"): "denizanam", ("gözaltı", "(I)m"): "gözaltım", ("sözdizimi", "(y)I"): "sözdizimini",
        ("birbiri", "(y)A"): "birbirine", ("soyadı", "lAr"): "soyadları",
    }
    for (kok, arketip), dogru in beklenen.items():
        assert ekle(kok, arketip) == dogru, (kok, arketip, ekle(kok, arketip), dogru)
    for sayi, okunus in (("2024", "dört"), ("1.200", "yüz"), ("3,5", "beş"), ("14.30", "otuz"), ("%25", "beş"), ("2000", "bin"), ("10", "on"), ("0", "sıfır"),
                         ("1000000", "milyon"), ("40", "kırk"), ("6", "altı"), ("07.00", "yedi"), ("14:00", "dört"), ("1.000", "bin")):
        assert sayi_okunusu(sayi) == okunus, (sayi, sayi_okunusu(sayi))
    for sayi, ek in (("2024", "te"), ("2024", "ten"), ("3", "ü"), ("6", "yı"), ("%25", "i"), ("40", "ta"), ("1990", "da"), ("100", "ü"), ("5", "inci"), ("9", "u"),
                     ("2", "nin"), ("20", "ye"), ("10", "ar"), ("8", "li"), ("1000", "i"), ("14.30", "da"), ("7", "si"), ("4", "ünde"), ("60", "ı"), ("3", "üncü"), ("2", "nci"), ("6", "ncı")):
        assert ek_uyar(sayi_okunusu(sayi), ek), f"{sayi}'{ek} doğru sayılmalı"
    for sayi, ek in (("2024", "de"), ("3", "i"), ("6", "ı"), ("40", "da"), ("1990", "ta"), ("9", "ı"), ("20", "e"), ("5", "de"), ("100", "u"), ("3", "de"), ("3", "ncü"), ("8", "si")):
        assert not ek_uyar(sayi_okunusu(sayi), ek), f"{sayi}'{ek} yanlış sayılmalı"
    assert okunuslar("07.00") == ["yedi", "sıfır"] and okunuslar("17.30") == ["otuz"] and "üç" in okunuslar("3,00")
    for bicim, madde in (("evlerimizden", "ev"), ("kitabı", "kitap"), ("gidiyorlardı", "gitmek"), ("başlıyor", "başlamak"), ("hakkımız", "hak"), ("gönlüm", "gönül"),
                         ("okuyarak", "okumak"), ("diyor", "demek"), ("suyu", "su"), ("saatlerce", "saat"), ("yapılmadığında", "yapmak"), ("yapamaz", "yapmak"), ("ekleyin", "eklemek"), ("milletvekilleri", "milletvekili"),
                         ("önleyici", "önlemek"), ("modernleşme", "modern"), ("ona", "o"), ("bana", "ben"), ("birbirlerine", "birbiri")):
        assert madde in [m for m, _ek in cozumle(bicim)[:2]], (bicim, cozumle(bicim))
    wrong = yanlis_ekliler()
    for yanlis, dogru in (("kontrolu", "kontrolü"), ("saatlar", "saatler"), ("metodu", None), ("saate", None), ("kitabı", None), ("alkolu", "alkolü"), ("hattı", None), ("izini", None),
                          ("koyunu", None), ("hali", None), ("boyunu", None), ("gönülü", "gönlü"), ("isimi", "ismi")):
        assert wrong.get(yanlis) == dogru, (yanlis, wrong.get(yanlis))
    r = bak("ağaç")
    assert any(x["dil"] == "xqa" and "yïɣač" in x["ceviriyazi"] for x in r["tarihsel"]), r["tarihsel"]
    assert len({x["dil"] for x in r["turk_dilleri"]}) > 20
    assert any(x["madde"] == "ütük" and x["dlt_yeri"] == "I:68" for x in dlt_bul("ütü"))
    assert dlt_bul("kürek"), "DLT anlamdan da bulunmalı"
    assert [p for p, _x in ara("bıçak")["Dîvânu Lugâti't-Türk"]][0] == 3
    assert anahtar("ḳılıç") == anahtar("kılıç") == anahtar("KILIÇ") == "kilic"
    assert "saadet" in {e["madde"] for e in yakin("mutluluk")}
    for w, a, beklenen in (("iş birliği", "(y)I", "iş birliğini"), ("iş birliği", "(s)I", "iş birliği"), ("iş birliği", "lAr", "iş birlikleri"), ("ön yargı", "(y)I", "ön yargıyı"), ("su altı", "DA", "su altında"), ("on altı", "DA", "on altıda"),
                          ("ham petrol", "(y)I", "ham petrolü"), ("atık su", "(I)mIz", "atık suyumuz"), ("yer bilimleri", "(y)I", "yer bilimlerini")):
        assert ekle(w, a) == beklenen, (w, a, ekle(w, a))
    for w, dogru in (("metod", "metot"), ("metodu", ""), ("metodlarda", "metot"), ("laboratuarın", "laboratuvar"), ("hammaddenin", "ham madde"), ("haketti", "hak etmek"), ("ritmi", ""), ("matbaa", ""), ("işyerlerinde", "iş yeri"), ("ham", "")):
        assert yazim_bul(w).get("dogru", "") == dogru, (w, yazim_bul(w))
    assert [x["öneri"] for x in denetle("Laboratuarda yanısıra iki metod denendi, metodu ekip seçti.")["yazım"]] == ["laboratuvarda", "yanı sıra", "metot"]
    for w, dogru in (("metodlarını", "metotlarını"), ("makinayı", "makineyi"), ("orjinali", "orijinali"), ("metodda", "metotta"), ("yeralan", "yer alan"), ("yokoldu", "yok oldu"), ("farkedilen", "fark edilen"), ("işyerlerinde", "iş yerlerinde"), ("sağolun", "sağ olun"),
                     ("biraraya", "bir araya"), ("varoluşu", ""), ("varoluşsal", ""), ("kaldıkları", ""), ("metodu", ""), ("kaydetti", "")):
        assert yazim_coz(w)[1] == dogru, (w, yazim_coz(w))
    for w, dogru in (("olurmu", "olur mu"), ("yaparmısın", "yapar mısın"), ("geliyormusun", "geliyor musun"), ("geldimi", "geldi mi"), ("varmı", "var mı"), ("güzelmiydi", "güzel miydi"), ("böylemi", "böyle mi"), ("olsada", "olsa da"), ("evimi", ""), ("filmi", ""),
                     ("resmi", ""), ("selamı", ""), ("arabamı", ""), ("kısmı", ""), ("masada", ""), ("fermi", ""), ("fırlatımı", ""), ("edilmi", "")):
        assert ayrik_ek(w) == dogru, (w, ayrik_ek(w))
    for a, b, c, dogru in (("bir", "çoğu", "", "birçoğu"), ("bir", "çok", "kişi", "birçok"), ("bir", "çok", "güzel", ""), ("hiç", "bir", "araya", ""), ("alt", "yapısı", "", "altyapısı"), ("ön", "görüşme", "", ""), ("bir", "çoğunluk", "", ""), ("ön", "görülen", "", "öngörülen")):
        assert ayri_yazilmis(a, b, c) == dogru, (a, b, ayri_yazilmis(a, b, c))
    b = denetle("Olurmu diye sordu. Selmi geldi, bir çok kişi hemde erken yeralan listeyi gördü.")
    assert [(x["biçim"], x["öneri"]) for x in b["yazım"]] == [("Olurmu", "olur mu"), ("bir çok", "birçok"), ("hemde", "hem de"), ("yeralan", "yer alan")], b["yazım"]
    assert (eylem_cek("var olmak", "Iyor"), eylem_cek("terk etmek", "(X)r"), eylem_mi("sarf etmek"), eylem_mi("öğle yemek")) == ("var oluyor", "terk eder", True, False)
    assert yazim_notlari(["ham madde"]) and yazim_notlari(["tiroid hormonu"]) and not yazim_notlari(["yöntem"])
    assert not denetle("Omuz omuza çalıştık, haber ağızdan ağıza yayıldı.")["ek uyumu"]
    assert not denetle("Alan 12 m², hız 3² oldu. Puan 3,00'ten düştü (`sozluk.py` ve `2024'de`), [dosya](ceviri-kokusu.md), -mAsI eki.")["ek uyumu"]
    b = denetle("Toplantı 2024'de yapıldı ve kontrolu ekip yaptı. `2024'de` kodu kalır. “kontrolu” alıntıdır. Saat 14.30'da başladı, 07.00'de bitti, 07.00'da açıldı.")
    assert [x["biçim"] for x in b["ek uyumu"]] == ["2024'de", "kontrolu"], b
    ornek = '{"word":"kalem","lang_code":"tr","pos_title":"Ad","senses":[{"glosses":["yazma aracı"]}]}\n{"word":"x","lang_code":"en","senses":[{"glosses":["y"]}]}'
    assert wiktextract_oku(io.StringIO(ornek), "tr") == [("kalem", "Ad", "yazma aracı", "")]
    ornek = '{"word":"اَلْمَ","lang_code":"xqa","pos":"noun","forms":[{"form":"alma","tags":["romanization"]}],"senses":[{"glosses":["apple"]}]}'
    assert wiktextract_oku(io.StringIO(ornek)) == [("alma", "noun", "اَلْمَ: apple", "")]
    assert kenet_oku("<SYNSET><SYNONYM><LITERAL>su<SENSE>1</SENSE></LITERAL><LITERAL>ab<SENSE>1</SENSE></LITERAL></SYNONYM><POS>n</POS><DEF>sıvı</DEF></SYNSET>")[0] == ("su", "ad", "sıvı", "ab")
    assert koken_tr("Inherited from Ottoman Turkish كتاب, borrowed from Arabic كِتَاب (kitāb).") == "Osmanlı Türkçesi كتاب ← Arapça كِتَاب (kitāb)."
    assert koken_tr("From çakır (“merlin”) + doğan (“falcon”).") == "çakır (“merlin”) + doğan (“falcon”)."
    assert koken_tr("Borrowed from French changeant.") == "← Fransızca changeant."
    assert koken_tr("From Arabic كُتُب (kutub), plural of كِتَاب (kitāb). Cognate to Azerbaijani kütüb, etc.") == "< Arapça كُتُب (kutub), çoğul ← tekil كِتَاب (kitāb). soydaş: Azerbaycanca kütüb vb."
    assert koken_tr("By surface analysis, saldır- (“to attack from the front”) + -ı (“deverbal nominal”). Coined by Turkish Language Association in 1935.") == "çözümleme: saldır- (“to attack from the front”) + -ı (“eylemden ad yapan ek”); türeten: Türk Dil Kurumu (1935)."
    paket = {"kalem": [{"p": "noun", "d": "yazma aracı"}, {"p": "name", "d": "Bir köy."}, {"p": "noun", "d": "kale sözcüğünün birinci tekil şahıs iyelik hâli"}], "kalemi": {"l": "kalem"}}
    assert paket_oku(paket) == [("kalem", "ad", "yazma aracı", "")], paket_oku(paket)
    for sozcuk, karsilik in (("göz", "köz"), ("yürek", "yürek"), ("su", "suw"), ("ayı", "adıg"), ("gece", "tün"), ("dokuz", "tokuz")):
        assert karsilik in {r["madde"] for r in dlt_bul(sozcuk)}, sozcuk
    assert "verilmemiş" in dlt_satiri(next(r for r in dlt_bul("su") if r["madde"] == "suw"))
    for eski, yeni in (("silâh", "silah"), ("hukukî", "hukuki"), ("korelâsyon", "korelasyon"), ("kâğıt", "kâğıt"), ("âşık", "âşık"), ("askerî", "askerî"), ("meslekî", "mesleki"), ("hissî", "hissî"), ("hâlâ", "hâlâ"), ("resmî", "resmî")):
        assert guncel_yazim(eski) == yeni, (eski, guncel_yazim(eski), yeni)
    assert (ekle("istiklal", "(y)I"), ekle("set", "(s)I"), ekle("katil", "(y)I"), ekle("koyun", "(y)I")) == ("istiklali", "seti", "katili", "koyunu")
    assert cozumle("seddi")[0][0] == "set" and cozumle("kağıda")[0][0] == "kâğıt" and cozumle("silâhı")[0][0] == "silah"
    for w, bicimler in (("bu", "bunu buna bunda bundan bunun bununla bunlar"), ("ben", "beni bana bende benden benim benimle"), ("kendi", "kendini kendine kendinde kendinden kendinin kendiyle kendileri kendisi"),
                        ("öteki", "ötekini ötekine ötekinde ötekinden ötekinin ötekiyle ötekiler ötekisi"), ("sonraki", "sonrakini sonrakine sonrakinde sonrakinden sonrakinin sonrakiyle sonrakiler sonrakisi"),
                        ("diğeri", "diğerini diğerine diğerinde diğerinden diğerinin diğeriyle diğerleri diğeri"), ("bazı", "bazıları bazısı"), ("ritim", "ritmi ritme ritimde ritimden ritmin ritimle ritimler ritmi"),
                        ("binbaşı", "binbaşıyı binbaşıya binbaşıda binbaşıdan binbaşının binbaşıyla binbaşılar binbaşısı")):
        assert [b for _ad, b in cekim_tablosu(w)[1:]] == bicimler.split(), (w, cekim_tablosu(w))
    for w, bicimler in (("gitmek", "gidiyor gider gitmez gitti gitmiş gidecek"), ("demek", "diyor der demez dedi demiş diyecek"), ("yemek", "yiyor yer yemez yedi yemiş yiyecek"), ("başlamak", "başlıyor başlar başlamaz başladı başlamış başlayacak"),
                        ("affetmek", "affediyor affeder affetmez affetti affetmiş affedecek"), ("söylemek", "söylüyor söyler söylemez söyledi söylemiş söyleyecek"), ("görmek", "görüyor görür görmez gördü görmüş görecek"), ("kesmek", "kesiyor keser kesmez kesti kesmiş kesecek")):
        assert [b for _ad, b in cekim_tablosu(w)[1:7]] == bicimler.split(), (w, cekim_tablosu(w))
    assert (eylem_cek("demek", "(y)Ip"), eylem_cek("yemek", "(y)Ip"), eylem_cek("gitmek", "DIğI"), eylem_cek("okumak", "(y)AcAğI")) == ("deyip", "yiyip", "gittiği", "okuyacağı")
    assert [w for w in ("için", "belki", "çünkü", "hızlıca", "ve", "sonra", "gibi", "üç", "güzel", "gitmek", "bu") if cekilir(w)] == ["sonra", "gibi", "üç", "güzel", "gitmek", "bu"]
    assert ikili_bicimler()["blok"][:2] == ("bloğu", "bloku") and ikili_bicimler()["blok"][2] > ikili_bicimler()["blok"][3]
    for madde in DUZENSIZ:  # her adıl biçimi kendi maddesine de çözülür
        assert all(madde in [m for m, _ek in cozumle(b, 8)] for _ad, b in cekim_tablosu(madde)[1:]) or madde == "ne", madde
    katman("turetim").self_test()
    katman("kullanim").self_test()
    katman("ozelad").self_test()
    sorunlar = kaynak_sorunlari() + belge_sorunlari()
    assert not sorunlar, sorunlar
    print(f"Sözlük öz sınaması geçti ({len(tablo('turkce.tsv.gz'))} çağdaş madde, {len(tablo('dlt.csv'))} DLT maddesi, "
          f"{len(tablo('tarihsel.tsv.gz'))} tarihsel biçim, {len(yanlis_ekliler())} yanlış ekli biçim).")


def kaynak_sorunlari() -> list[str]:
    """`sozluk/kaynaklar.csv` ile veri dosyaları ve DLT kayıtları tutarlı mı?"""
    with KAYNAKLAR.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    found = []
    listed = {d for r in rows for d in r["dosyalar"].split(";") if d}
    for path in VERI.iterdir():
        if path.name not in listed:
            found.append(f"sozluk/kaynaklar.csv veri dosyasını anmıyor: {path.name}")
    for r in rows:
        for alan in ("id", "ad", "lisans", "url", "okunma", "atif"):
            if not r[alan].strip():
                found.append(f"{r['id']}: boş alan {alan}")
        for d in filter(None, r["dosyalar"].split(";")):
            if not (VERI / d).is_file():
                found.append(f"{r['id']}: veri dosyası yok: {d}")
    ids = {r["id"] for r in rows}
    for n, r in enumerate(tablo("dlt.csv"), 2):
        if not (r["madde"] and r["anlam"] and r["dlt_yeri"]):
            found.append(f"dlt.csv satır {n}: madde, anlam ve DLT yeri zorunlu")
        if r["kaynak"] not in ids:
            found.append(f"dlt.csv satır {n}: kaynak kaynaklar.csv'de yok: {r['kaynak']}")
        if not re.fullmatch(r"(?:I{1,3}|IV):\d{1,3}|\d{1,3}/\d{1,3}|dizin \d{3}|\d{1,3}-\d{1,2}|—", r["dlt_yeri"]):
            found.append(f"dlt.csv satır {n}: DLT yeri biçimi: {r['dlt_yeri']}")
        if r["dogrulama"] not in ("aktarım denetlendi", "yalnız makale"):
            found.append(f"dlt.csv satır {n}: bilinmeyen doğrulama düzeyi")
    return found


def belge_sorunlari() -> list[str]:
    """`sozluk/README.md` ve `references/sozluk.md`'nin verdiği kayıt sayısı veriyle tutuyor mu?"""
    readme, kilavuz = ((ROOT / y).read_text(encoding="utf-8") for y in ("sozluk/README.md", "references/sozluk.md"))
    found = []
    for ad in ("turkce.tsv.gz", "tarihsel.tsv.gz", "osmanlica.tsv.gz", "ana-turkce.tsv", "dlt.csv", "macarca.tsv", "kokler.tsv.gz", "kullanim.tsv.gz", "esdizim.tsv.gz", "istem.tsv.gz", "yakin.tsv.gz", "terimler.tsv.gz",
               "turetim.tsv.gz", "ekler.csv", "ogeler.csv", "palet.csv", "cekim.csv", "yazim.csv", "kaliplar.csv", "tamlama.csv", "niteleyici.csv", "sifat-istem.csv", "ozel-ad.tsv.gz"):
        n = f"{len(tablo(ad)):,}".replace(",", ".")
        found += [f"{yer}: {ad} için {n} yazmıyor" for yer, metin in (("sozluk/README.md", readme), ("references/sozluk.md", kilavuz)) if not re.search(rf"(?<![\d.]){re.escape(n)}(?![\d.]\d)", metin)]
    return found


KATMAN_KOMUTLARI = ("kullanim", "esdizim", "istem", "fark", "terim", "aile", "yapi", "ekler", "oge", "turet")


def katman_komutu(args: argparse.Namespace) -> int:
    """Kullanım ve türetim katmanının komutları (scripts/kullanim.py, scripts/turetim.py)."""
    K, T = katman("kullanim"), katman("turetim")
    ifade = " ".join(args.ifade)
    if args.komut == "esdizim" and len(args.ifade) == 2:
        print(json.dumps(K.birlikte(*args.ifade), ensure_ascii=False, indent=1)) if args.json else K.birlikte_yazdir(*args.ifade)
        return 0
    if args.komut == "fark" and len(args.ifade) != 2:
        raise SystemExit("`fark` iki sözcük ister: python scripts/sozluk.py fark neden sebep")
    veri = {
        "kullanim": lambda: K.profiller().get(K.madde(ifade), {}), "esdizim": lambda: K.esdizim(ifade, args.tur), "istem": lambda: K.istem(ifade), "fark": lambda: K.fark(*args.ifade),
        "terim": lambda: T.terim(ifade), "aile": lambda: dict(zip(("kok", "turevler", "birlesikler"), T.aile(ifade))), "yapi": lambda: T.yapi(ifade),
        "ekler": lambda: T.ekler(args.kavram, ifade), "oge": lambda: T.oge_bul(ifade), "turet": lambda: T.turet(ifade, args.kavram),
    }
    yaz = {
        "kullanim": lambda: K.kullanim_yazdir(ifade), "esdizim": lambda: K.esdizim_yazdir(ifade, args.tur, args.tam), "istem": lambda: K.istem_yazdir(ifade), "fark": lambda: K.fark_yazdir(*args.ifade),
        "terim": lambda: T.terim_yazdir(ifade, args.tam), "aile": lambda: T.aile_yazdir(ifade, args.tam), "yapi": lambda: T.yapi_yazdir(ifade), "ekler": lambda: T.ekler_yazdir(args.kavram, args.tam, ifade),
        "oge": lambda: T.oge_yazdir(ifade), "turet": lambda: T.turet_yazdir(ifade, args.kavram, args.tam),
    }
    if args.json:
        print(json.dumps(veri[args.komut](), ensure_ascii=False, indent=1))
    else:
        yaz[args.komut]()
    return 0


def tireli_ifade(argv: list[str]) -> list[str]:
    """`oge -ization` ve `ekler -sAl` yazılabilsin: seçenek olmayan tireli sözcüğün tiresi `argparse`'tan saklanır."""
    return [("\u2011" + a[1:]) if re.match(r"-[^\W\d_(]|-\(", a) and a not in ("-h",) else a for a in argv]


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Metinoskop sözlüğü", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=(__doc__ or "").split("Usage:")[1])
    parser.add_argument("--self-test", action="store_true")
    sub = parser.add_subparsers(dest="komut")
    for ad, yardim in (("bak", "maddeyi bütün kaynaklarda göster"), ("koken", "köken zaman çizgisi"), ("yakin", "yakın anlam adayları"), ("ek", "çekim ve ek uyumu"),
                       ("ara", "anlamdan maddeye"), ("desen", "joker arama"), ("dlt", "Dîvânu Lugâti't-Türk"), ("denetle", "metindeki sözcükleri denetle"),
                       ("kullanim", "türlere göre sıklık"), ("esdizim", "birlikte geçtiği sözcükler"), ("istem", "eylemin istediği hâl"), ("fark", "iki sözcük nerede ayrılıyor"),
                       ("terim", "yerleşik terim karşılığı"), ("aile", "aynı kökten türeyenler"), ("yapi", "taban ve ek zinciri"), ("ekler", "yapım ekleri dizini"),
                       ("oge", "yabancı ögenin Türkçedeki yolu"), ("turet", "terim adayları")):
        p = sub.add_parser(ad, help=yardim)
        p.add_argument("ifade", nargs="*" if ad in ("dlt", "ekler") else "+")
        p.add_argument("--json", action="store_true")
        p.add_argument("--tam", action="store_true", help="kısaltmadan göster")
        if ad == "dlt":
            p.add_argument("--alan", help="alana göre listele (bitki, tarım, savaş ...)")
        if ad == "esdizim":
            p.add_argument("--tur", default="", choices=("", "akademik", "haber", "blog", "yorum"), help="yalnız bu türün metinleri")
        if ad in ("ekler", "turet"):
            p.add_argument("--kavram", default="", help="adlandırılacak kavramın türü (işlem, sonuç, araç, yapan, özellik ...)")
    p = sub.add_parser("web", help="tarayıcıda çalışan tek dosyalık sürümü üret")
    p.add_argument("--cikti", type=Path, default=Path("metinoskop-sozluk.html"))
    p.add_argument("--ayri", action="store_true", help="--cikti bir klasördür; veri ayrı JSON dosyalarına yazılır")
    p.add_argument("--yerel", action="store_true", help="kur ve ekle ile gelen kaynakları da kat; sayfa kişisel kullanım içindir")
    p.add_argument("--sina", action="store_true", help="tarayıcıdaki biçim bilgisini Node ile bu dosyaya karşı sına")
    p = sub.add_parser("kaynaklar", help="kaynak, lisans ve kayıt sayısı")
    p = sub.add_parser("kur", help="isteğe bağlı açık kaynağı indir")
    p.add_argument("ad", nargs="?", default="")
    p = sub.add_parser("ekle", help="kendi JSON/JSONL/CSV/TSV kaynağınızı bu bilgisayara ekle")
    p.add_argument("--ad", required=True)
    p.add_argument("--dosya", type=Path, required=True)
    p.add_argument("--dil", default="", help="wiktextract dökümünde yalnız bu dil kodu (tr, xqa, otk ...)")
    p.add_argument("--lisans", default="kullanıcının yerel kopyası; dağıtılmaz")
    args = parser.parse_args(tireli_ifade(sys.argv[1:]))
    if getattr(args, "ifade", None):
        args.ifade = [("-" + x[1:]) if x.startswith("\u2011") else x for x in args.ifade]
    if args.self_test:
        self_test()
        return 0
    if not args.komut:
        parser.print_help()
        return 0
    if args.komut in KATMAN_KOMUTLARI:
        return katman_komutu(args)
    ifade = " ".join(getattr(args, "ifade", []) or [])
    if args.komut == "bak":
        r = bak(ifade)
        print(json.dumps(r, ensure_ascii=False, indent=1)) if args.json else bak_yazdir(r, args.tam)
    elif args.komut == "koken":
        r = bak(ifade)
        if args.json:
            print(json.dumps({k: r[k] for k in ("madde", "tarihsel", "dlt")}, ensure_ascii=False, indent=1))
        else:
            for x in r["tarihsel"]:
                print(f"{DONEMLER[x['dil']]:<24}{x['ceviriyazi']:<16}{x['yazi']:<14}{x['anlam_en']}".rstrip())
            for x in r["dlt"]:
                print(f"{'DLT (1072–1077)':<24}{dlt_satiri(x)}")
            print(f"{'Türkiye Türkçesi':<24}{r['madde']}")
            for x in {c["koken"]: c for c in r["cagdas"] if c["koken"]}.values():
                print(f"\n{koken_tr(x['koken'])}")
    elif args.komut == "yakin":
        rows = yakin(ifade)
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=1))
        else:
            print("Yakın anlam adayları. Eş anlamlı listesi değildir; metindeki sözcüğü değiştirme gerekçesi olmaz. Ayrımı `fark` gösterir.")
            for e in rows[: None if args.tam else 20]:
                zipf = f"{e['zipf']:.1f}".replace(".", ",") if e["zipf"] else "—"
                yakinlik = f"bağlam {e['baglam']:.2f} ".replace(".", ",") if e["baglam"] else ""
                print(f"  {e['madde']:<20}{e['koken_dili'] or '—':<14}sıklık {zipf:<5}{yakinlik:<13}{'eskimiş · ' if e['eskimis'] else ''}{', '.join(e['ortak'][:4])}")
    elif args.komut == "ek":
        sozcuk = tr_lower(ifade)
        if re.fullmatch(r"%?\d+(?:[.,:]\d+)*", sozcuk):
            okunus = sayi_okunusu(sozcuk)
            ekler = [(ad, ekle(okunus, a)) for ad, a in CEKIM[1:]]
            govde = lambda b: b[len(os.path.commonprefix([okunus, b])):]  # noqa: E731
            print(f"{sozcuk} → {okunus}: " + ", ".join(f"{sozcuk}'{govde(b) if okunus != 'dört' else b[4:]}" for _ad, b in ekler))
            return 0
        if ad := katman("ozelad").ozel_mi(ifade):  # `ek TÜBİTAK`, `ek github`
            if args.json:
                print(json.dumps({"madde": ad, "bilinen": ad in katman("ozelad").tablo(), "ozellik": ["özel ad"], "cekim": dict(katman("ozelad").cek(ad))}, ensure_ascii=False))
            else:
                katman("ozelad").yazdir(ad)
                if sozcuk in kok_ozellikleri() and " " not in sozcuk:
                    print("Cins adıysa: " + ", ".join(b for h, b in cekim_tablosu(sozcuk)[1:6]))
            return 0
        if (y := yazimlar().get(sozcuk)) and y["karar"] == "tek":  # `sarfetmek` → `sarf etmek`
            sozcuk = y["dogru"]
            if not args.json:
                print(yazim_satiri(y))
        bilinen = sozcuk in kok_ozellikleri()
        if turleri(sozcuk) and not cekilir(sozcuk) and not args.json:
            print(f"{sozcuk}: {', '.join(sorted(turleri(sozcuk) - CEKILIR))}, çekim eki almaz.")
            return 0
        if args.json:
            print(json.dumps({"madde": sozcuk, "bilinen": bilinen, "ozellik": sorted(kok_ozellikleri().get(sozcuk, (set(), set()))[1]), "cekim": dict(cekim_tablosu(sozcuk))}, ensure_ascii=False))
        else:
            gruplar: dict[str, list[str]] = {}
            for ad, b in cekim_tablosu(sozcuk):
                gruplar.setdefault(ad, []).append(b)
            for ad, bicimler in gruplar.items():
                print(f"{ad:<16}{', '.join(bicimler)}")
            if ikinci := ikili_bicimler().get(sozcuk):
                print("Derlemde {0} {2}, {1} {3} kez geçiyor.".format(*ikinci))
            ozellik = sorted(kok_ozellikleri().get(sozcuk, (set(), set()))[1])
            print("Dayanak: " + ("düzensiz adıl" if sozcuk in DUZENSIZ else "ilgi eki -ki, hâl ekinden önce n gelir" if zamir_n(sozcuk) else "kök dizini" + (f" ({', '.join(ozellik)})" if ozellik else ", düzenli") if bilinen else "sözcük kök dizininde yok; biçimler kuralla tahmin edildi"))
    elif args.komut == "ara":
        found = ara(ifade, 40 if args.tam else 12)
        if args.json:
            print(json.dumps({k: [r for _p, r in v] for k, v in found.items()}, ensure_ascii=False, indent=1))
        else:
            for ad, hits in found.items():
                print(f"\n{ad}")
                for _p, r in hits:
                    bas = r.get("madde") or r.get("bicim") or r.get("macarca") or f"{r.get('yazi', '')} {r.get('latin', '')}"
                    print("  " + (dlt_satiri(r) if "dlt_yeri" in r else f"{bas} — {(r.get('anlam_en') or r.get('anlam', ''))[:110]}"))
            if not found:
                print("Eşleşme yok. Çağdaş kaynaklar İngilizce, DLT Türkçe anlamla aranır.")
    elif args.komut == "desen":
        pattern = tr_lower(ifade)
        maddeler = {r["madde"] for r in tablo("turkce.tsv.gz")} | {r["madde"] for rows in yerel_kaynaklar().values() for r in rows}
        hits = sorted((m for m in maddeler if fnmatch.fnmatchcase(tr_lower(m), pattern)), key=lambda m: (-frekans(m), m))
        print(json.dumps(hits, ensure_ascii=False) if args.json else ", ".join(hits[: None if args.tam else 60]) or "Eşleşme yok.")
    elif args.komut == "dlt":
        rows = dlt_bul(ifade) if ifade else [r for r in tablo("dlt.csv") if not args.alan or r["alan"] == args.alan]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=1))
        elif not ifade and not args.alan:
            alanlar: dict[str, int] = defaultdict(int)
            for r in rows:
                alanlar[r["alan"]] += 1
            print(f"{len(rows)} madde. Alanlar: " + ", ".join(f"{k} {v}" for k, v in sorted(alanlar.items(), key=lambda x: -x[1])))
        else:
            for r in rows:
                print(dlt_satiri(r))
            if ifade:
                for r in [x for x in dizin("tarihsel.tsv.gz", "madde", "ceviriyazi").get(anahtar(ifade), []) if x["dil"] == "xqa"]:
                    print(f"Karahanlı Türkçesi (Vikisözlük): {r['ceviriyazi']} {r['yazi']} {r['anlam_en']} → {r['madde']}")
                if not rows:
                    print("Depodaki DLT seçkisinde yok; seçki yapıtın tamamı değildir (sozluk/README.md).")
    elif args.komut == "denetle":
        path = Path(ifade)
        metin = path.read_text(encoding="utf-8") if path.is_file() else ifade
        found = denetle(metin)
        kullanim = katman("kullanim")
        if args.json:
            print(json.dumps({**found, "palet": kullanim.palet(metin)}, ensure_ascii=False, indent=1))
        else:
            for tur, items in found.items():
                print(f"{tur}: {len(items)}")
                for x in items[: None if args.tam else 25]:
                    print(f"  satır {x['satır']}: {x['biçim']}" + (f" → {x['öneri']}" if x["öneri"] else ""))
            kullanim.metin_yazdir(metin, args.tam)
            print("Bulgular inceleme işaretidir: terim, özel ad ve yazarın bilinçli seçimi kalır.")
    elif args.komut == "kaynaklar":
        with KAYNAKLAR.open(encoding="utf-8", newline="") as handle:
            for r in csv.DictReader(handle):
                n = sum(len(tablo(d)) for d in r["dosyalar"].split(";") if d and d != "dlt.csv") or sum(x["kaynak"] == r["id"] for x in tablo("dlt.csv"))
                print(f"{r['ad']} — {n} kayıt — {r['lisans']}\n    {r['url']}")
        for path in sorted(YEREL.glob("*.json")) if YEREL.is_dir() else []:
            b = json.loads(path.read_text(encoding="utf-8"))
            print(f"[yerel] {b.get('ad', path.stem)} — {b.get('kayit')} kayıt — {b.get('lisans')}")
    elif args.komut == "web":
        return web_sina() if args.sina else web(args.cikti, args.ayri, args.yerel)
    elif args.komut == "kur":
        return kur(args.ad)
    elif args.komut == "ekle" and not args.dosya.name.endswith((".jsonl", ".jsonl.gz")) and (liste := terim_listesi(satirlar(args.dosya))):
        print(f"Eklendi: {len(liste)} terim → {terim_yaz(args.ad, liste, args.lisans, str(args.dosya))}. `terim` ve `turet` bu listeye öncelik verir; liste yalnız bu bilgisayardadır.")
    elif args.komut == "ekle":
        path = yerel_yaz(args.ad, dosyadan(args.dosya, args.dil), {"ad": args.ad, "lisans": args.lisans, "url": str(args.dosya)})
        print(f"Eklendi: {path}. Bu kaynak yalnız bu bilgisayardadır; depoya girmez.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:  # `| head` borusu kapandı
        sys.stderr.close()
