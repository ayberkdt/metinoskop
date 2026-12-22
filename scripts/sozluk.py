#!/usr/bin/env python3
"""Metinoskop sözlüğü: anlam, köken, tarihsel biçim, Türk dilleri ve ek davranışı.

Usage:
    python scripts/sozluk.py bak kitabımızdan          # ekli biçim de aranır
    python scripts/sozluk.py bak ağaç --tam            # bütün anlamlar, 32 Türk dili
    python scripts/sozluk.py dlt ütük                  # Dîvânu Lugâti't-Türk maddesi
    python scripts/sozluk.py dlt --alan bitki          # alan dizini
    python scripts/sozluk.py ara "bıçak"               # ters arama: anlamdan maddeye
    python scripts/sozluk.py yakin mutluluk            # yakın anlam adayları, köken katmanıyla
    python scripts/sozluk.py koken gönül               # köken zaman çizgisi
    python scripts/sozluk.py ek hat                    # hattı, hatta, hattan ...
    python scripts/sozluk.py desen "k?l?ç"             # joker arama (? tek harf, * herhangi)
    python scripts/sozluk.py denetle metin.md          # ek uyumu, eskimiş sözcük, sözlükte olmayan biçim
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

@lru_cache(maxsize=None)
def kok_ozellikleri() -> dict[str, tuple[set[str], set[str]]]:
    """kök → (türler, ses özellikleri)."""
    found: dict[str, tuple[set[str], set[str]]] = {}
    for row in tablo("kokler.tsv.gz"):
        turler, ozellik = found.setdefault(row["kok"], (set(), set()))
        turler.add(row["tur"])
        ozellik.update(x for x in row["ozellik"].split("; ") if x)
    return found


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


def ekle(kok: str, arketip: str) -> str:
    """Arketipten çekimli biçim: `ekle('hak', '(y)I')` → `hakkı`. A = a/e, I = ı/i/u/ü, D = d/t."""
    kok = tr_lower(kok)
    _turler, ozellik = kok_ozellikleri().get(kok, (set(), set()))
    iyelikli = "birleşik iyelik" in ozellik  # zeytinyağı: zeytinyağını, zeytinyağında
    unluyle_biter = kok[-1] in UNLULER
    m = re.match(r"\((\w)\)(.*)", arketip)
    tampon, ek = (m.group(1), m.group(2)) if m else ("", arketip)
    govde = kok
    if unluyle_biter:
        if iyelikli and arketip != "lAr":
            tampon = "n"
        elif kok in ("su", "ne") and tampon:
            tampon = "y"
        if iyelikli and arketip.startswith("D"):
            govde += "n"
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


def cekim_tablosu(kok: str) -> list[tuple[str, str]]:
    return [(ad, ekle(kok, a) if a else tr_lower(kok)) for ad, a in CEKIM]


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
         rf"|y?{I}n(?:{I}z)?|y?{A}y{I}m)"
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
        if (madde, eylem, kosul) not in found[yuzey]:
            found[yuzey].append((madde, eylem, kosul))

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
                if "ünlü düşmesi" in kok_ozellikleri().get(madde, (set(), set()))[1]:  # avuç: avcu ve avucu
                    koy(madde[:-1] + {"ç": "c", "p": "b", "t": "d", "k": "ğ"}.get(madde[-1], madde[-1]), madde, False, "[aeıioöuü]")
            if "birleşik iyelik" in kok_ozellikleri().get(madde, (set(), set()))[1]:  # milletvekili → milletvekilleri
                koy(re.sub(r"s?[ıiuü]$", "", madde), madde, False, "(?:l[ae]r|[ıiuü]?[mn])")
            if re.search(r"[âîû]", madde):
                koy(madde.translate(str.maketrans("âîû", "aiu")), madde, False)
    for govde, madde, kosul in (("diy", "demek", ""), ("yiy", "yemek", ""), ("ban", "ben", "a$"), ("san", "sen", "a$"), ("ben", "ben", ""), ("sen", "sen", ""),
                                ("bun", "bu", ADIL_EKI), ("şun", "şu", ADIL_EKI), ("on", "o", ADIL_EKI), ("suy", "su", ""), ("birbir", "birbiri", "")):
        koy(govde, madde, madde in ("demek", "yemek"), kosul)
    return found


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
}
DIL_RE = re.compile("|".join(sorted(map(re.escape, DIL_ADLARI), key=len, reverse=True)))
KOKEN_KALIPLARI = tuple((re.compile(a, re.I), b) for a, b in (
    (r"\b(?:ultimately |probably |possibly |perhaps |likely )?(?:inherited|derived) from (?=[A-Z*])", "< "), (r"\b(?:unadapted |learned |semi-learned )?borrow(?:ed|ing) from ", "← "),
    (r"\b(?:a )?(?:partial )?calque of ", "çeviri ödünçleme: "), (r"\bsemantic loan from ", "anlam ödünçlemesi: "), (r"\bby surface analysis,? ", "çözümleme: "), (r"\bfrom (?:the )?(?=[A-Z*])", "< "),
    (r"\bequivalent to ", "eşdeğeri: "), (r"\bcognates? (?:cognate )?(?:with|include) ", "soydaş: "), (r"\b(?:akin|related) to ", "akraba: "), (r"\bcompare (?:to |with )?", "krş. "), (r"\bliterally,? ", "sözcüğü sözcüğüne: "),
    (r"\bsee the etymology of ", "bk. "), (r"\bonomatopoeic\b", "yansıma"), (r"\bpossessive suffix\b", "iyelik eki"), (r"\bof unknown origin\b|\buncertain\b|\bunknown\b", "kökeni bilinmiyor"),
    (r"\bfrom (?:the )?(?:verb |noun |adjective |stem |root )?", "< "), (r",? *< ", " < "), (r",? *← ", " ← "), (r"^\s*[<←] (?=\S+ (?:\([^)]*\) )?\+)", ""), (r"^\s*< (?=Osmanlı|Eski|Ana)", ""), (r"\bbk\. *$", ""), (r"\bdoublet of ", "ikiz sözcük: "),
))


def koken_tr(text: str) -> str:
    """Köken metninin kalıplarını Türkçe köken yazımına çevirir: `<` gelişme, `←` alıntı. Tırnaktaki anlamlar İngilizce kalır."""
    text = DIL_RE.sub(lambda m: DIL_ADLARI[m.group(0)], text)
    for pattern, yeni in KOKEN_KALIPLARI:
        text = pattern.sub(yeni, text)
    text = re.sub(rf" (and|or) (?=(?:{'|'.join(sorted(set(DIL_ADLARI.values())))})\b)", lambda m: " ve " if m.group(1) == "and" else " ya da ", text)
    return re.sub(r"\s{2,}", " ", text).strip()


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
    return {
        "aranan": aranan, "madde": madde, "cozumleme": cozum, "cagdas": cagdas,
        "yerel": {k: v for k, v in yerel.items() if v},
        "tarihsel": sorted((r for r in tam_ya_da_katli(dizin("tarihsel.tsv.gz", "madde").get(mkey, []), "madde", madde)),
                           key=lambda r: list(DONEMLER).index(r["dil"])),
        "dlt": dlt,
        "osmanlica": [r for r in dizin("osmanlica.tsv.gz", "latin").get(mkey, [])] or [r for r in tablo("osmanlica.tsv.gz") if r["yazi"] == aranan],
        "turk_dilleri": [r for r in tablo("turk-dilleri.tsv.gz") if r["kavram_en"] in kavramlar],
        "macarca": [r for r in tablo("macarca.tsv") if anahtar(r["macarca"]) == key],
        "cekim": cekim_tablosu(madde) if madde in kok_ozellikleri() and " " not in madde and not (cagdas and cagdas[0]["tur"] == "eylem") else [],
        "metinoskop": metinoskop_notu(madde), "baglantilar": baglantilar(madde),
        "oneri": [] if cagdas or dlt or cozum else oneriler(aranan),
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
    """Aynı İngilizce karşılığı paylaşan maddeler. Eş anlamlı değil, incelenecek aday listesidir."""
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


DUZELT = str.maketrans("âîû", "aiu")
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
    found: dict[str, list[dict[str, str]]] = {"ek uyumu": [], "eskimiş ya da yöresel": [], "sözlükte yok": []}
    seen: set[tuple[str, str]] = set()

    def ekle_bulgu(tur: str, biçim: str, oneri: str, start: int) -> None:
        if (tur, biçim) in seen:
            return
        seen.add((tur, biçim))
        found[tur].append({"biçim": biçim, "öneri": oneri, "satır": str(text.count("\n", 0, start) + 1)})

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
        cozum = cozumle(low)
        if not cozum:
            if not token[0].isupper():
                ekle_bulgu("sözlükte yok", token, ", ".join(oneriler(low, 3)) if oneri else "", m.start())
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


def dosyadan(path: Path, dil: str = "") -> list[tuple[str, str, str, str]]:
    """JSON (nesne listesi ya da {madde: anlam}), wiktextract JSONL, CSV ya da TSV okur; alan adları esnektir."""
    if path.name.endswith((".jsonl", ".jsonl.gz")):
        with (gzip.open if path.suffix == ".gz" else open)(path, "rt", encoding="utf-8") as handle:  # type: ignore[operator]
            return wiktextract_oku(handle, dil)
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix == ".json":
        data = json.loads(text)
        items = [{"madde": k, "anlam": v} for k, v in data.items()] if isinstance(data, dict) else data
    else:
        delimiter = "\t" if path.suffix in (".tsv", ".txt") or "\t" in text.split("\n", 1)[0] else ","
        items = list(csv.DictReader(io.StringIO(text), delimiter=delimiter))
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
        "kokler": satir("kokler.tsv.gz", "kok", "tur", "ozellik"), "yanlis": sorted([y, d] for y, d in yanlis_ekliler().items()),
        "yerel": [[r["madde"], r.get("tur", ""), r["anlam"], yerel_ad(ad)] for ad, rows in yerel_kaynaklar().items() for r in rows] if yerel else [],
    }


def web_sina() -> int:
    """Şablondaki biçim bilgisi kopyasını Node ile çalıştırır ve bu dosyadaki işlevlerle bütün köklerde karşılaştırır."""
    sablon = (ROOT / "sozluk" / "web" / "sablon.html").read_text(encoding="utf-8")
    cekirdek = re.search(r'<script id="cekirdek">(.*?)</script>', sablon, re.S)
    assert cekirdek, "şablonda cekirdek betiği yok"
    kokler = [k for k, (turler, _o) in kok_ozellikleri().items() if turler != {"eylem"}]
    bicimler = sorted({ekle(k, a) for k in kokler[::7] for a in ("(y)I", "lAr", "DAn")} | {"gidiyorlardı", "yapamaz", "başlıyor", "önleyici", "modernleşme", "ona", "bana", "birbirlerine"})
    sayilar = ["2024", "1.200", "3,5", "14.30", "%25", "2000", "10", "0", "1000000", "40", "6", "07.00", "105", "3,00", "%12,0"]
    ekler = [[s, e] for s in ("2024", "3", "6", "40", "8") for e in ("de", "te", "ü", "yı", "si", "i", "ncü", "üncü", "ncı", "ta")]
    beklenen = {"cekim": {k: [ekle(k, a) for _ad, a in CEKIM[1:]] for k in kokler}, "cozum": {b: cozumle(b) for b in bicimler},
                "okunus": {s: okunuslar(s) for s in sayilar}, "uyum": [[s, e, ek_uyar(sayi_okunusu(s), e)] for s, e in ekler]}
    veri = web_verisi()
    with tempfile.TemporaryDirectory() as klasor:
        (Path(klasor) / "b.json").write_text(json.dumps({"beklenen": beklenen, "turkce": veri["turkce"], "kokler": veri["kokler"]}, ensure_ascii=False), encoding="utf-8")
        (Path(klasor) / "sina.js").write_text(cekirdek.group(1) + """
const V=JSON.parse(require("fs").readFileSync(__dirname+"/b.json","utf8")),B=V.beklenen,esit=(a,b)=>JSON.stringify(a)==JSON.stringify(b);kur(V.turkce,V.kokler);const f=[];
for(const[k,v]of Object.entries(B.cekim))if(!esit(CEKIM.map(([,a])=>ekle(k,a)),v))f.push(["çekim",k]);
for(const[k,v]of Object.entries(B.cozum))if(!esit(cozumle(k),v))f.push(["çözümleme",k]);
for(const[k,v]of Object.entries(B.okunus))if(!esit(okunuslar(k),v))f.push(["okunuş",k]);
for(const[s,e,v]of B.uyum)if(uyar(okunus(s),e)!=v)f.push(["uyum",s+"'"+e]);
console.log(f.length?JSON.stringify(f.slice(0,10)):"");process.exit(f.length?1:0)""", encoding="utf-8")
        try:
            sonuc = subprocess.run(["node", str(Path(klasor) / "sina.js")], capture_output=True, text=True, encoding="utf-8")
        except FileNotFoundError:
            print("Node bulunamadı; tarayıcı sürümü sınanmadı.")
            return 0
    if sonuc.returncode:
        print("Tarayıcı sürümü ayrıştı:", sonuc.stdout, sonuc.stderr[:500])
        return 1
    print(f"Tarayıcı sürümü aynı sonucu veriyor ({len(kokler)} kök, {len(bicimler)} ekli biçim).")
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


def bak_yazdir(r: dict, tam: bool) -> None:
    if r["madde"] != r["aranan"]:
        ek = r["cozumleme"][0][1] if r["cozumleme"] else ""
        print(f"{r['aranan']} → {r['madde']}" + (f" + -{ek}" if ek else ""))
    if not any(r[k] for k in ("cagdas", "dlt", "yerel", "osmanlica", "macarca", "turk_dilleri")):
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
    if r["cekim"]:
        print("\nÇekim: " + ", ".join(b for _a, b in r["cekim"][1:]))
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


def self_test() -> None:
    beklenen = {
        ("kitap", "(y)I"): "kitabı", ("hak", "(y)I"): "hakkı", ("hat", "(y)I"): "hattı", ("hat", "DA"): "hatta", ("saat", "(y)I"): "saati",
        ("saat", "lAr"): "saatler", ("saat", "DA"): "saatte", ("kontrol", "(y)I"): "kontrolü", ("kontrol", "DAn"): "kontrolden", ("rol", "(y)A"): "role",
        ("gönül", "(y)I"): "gönlü", ("akıl", "(y)A"): "akla", ("renk", "(y)I"): "rengi", ("metot", "(y)I"): "metodu", ("hukuk", "(y)I"): "hukuku",
        ("sanat", "(y)A"): "sanata", ("su", "(y)I"): "suyu", ("su", "(n)In"): "suyun", ("ret", "(y)I"): "reddi", ("tıp", "DA"): "tıpta", ("tıp", "(y)I"): "tıbbı",
        ("araba", "(y)I"): "arabayı", ("araba", "(n)In"): "arabanın", ("araba", "(s)I"): "arabası", ("ağaç", "DAn"): "ağaçtan", ("göz", "lAr"): "gözler",
        ("kayıp", "(y)I"): "kaybı", ("süreç", "(y)I"): "süreci", ("araba", "(y)lA"): "arabayla", ("kalem", "(y)lA"): "kalemle", ("biyolog", "(y)I"): "biyoloğu",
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
    paket = {"kalem": [{"p": "noun", "d": "yazma aracı"}, {"p": "name", "d": "Bir köy."}, {"p": "noun", "d": "kale sözcüğünün birinci tekil şahıs iyelik hâli"}], "kalemi": {"l": "kalem"}}
    assert paket_oku(paket) == [("kalem", "ad", "yazma aracı", "")], paket_oku(paket)
    for sozcuk, karsilik in (("göz", "köz"), ("yürek", "yürek"), ("su", "suw"), ("ayı", "adıg"), ("gece", "tün"), ("dokuz", "tokuz")):
        assert karsilik in {r["madde"] for r in dlt_bul(sozcuk)}, sozcuk
    assert "verilmemiş" in dlt_satiri(next(r for r in dlt_bul("su") if r["madde"] == "suw"))
    sorunlar = kaynak_sorunlari()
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


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Metinoskop sözlüğü", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=(__doc__ or "").split("Usage:")[1])
    parser.add_argument("--self-test", action="store_true")
    sub = parser.add_subparsers(dest="komut")
    for ad, yardim in (("bak", "maddeyi bütün kaynaklarda göster"), ("koken", "köken zaman çizgisi"), ("yakin", "yakın anlam adayları"), ("ek", "çekim ve ek uyumu"),
                       ("ara", "anlamdan maddeye"), ("desen", "joker arama"), ("dlt", "Dîvânu Lugâti't-Türk"), ("denetle", "metindeki sözcükleri denetle")):
        p = sub.add_parser(ad, help=yardim)
        p.add_argument("ifade", nargs="*" if ad == "dlt" else "+")
        p.add_argument("--json", action="store_true")
        p.add_argument("--tam", action="store_true", help="kısaltmadan göster")
        if ad == "dlt":
            p.add_argument("--alan", help="alana göre listele (bitki, tarım, savaş ...)")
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
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.komut:
        parser.print_help()
        return 0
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
            print("Aynı İngilizce karşılığı paylaşan maddeler. Eş anlamlı listesi değildir; metindeki sözcüğü değiştirme gerekçesi olmaz.")
            for e in rows[: None if args.tam else 20]:
                zipf = f"{e['zipf']:.1f}".replace(".", ",") if e["zipf"] else "—"
                print(f"  {e['madde']:<20}{e['koken_dili'] or '—':<14}sıklık {zipf:<5}{'eskimiş · ' if e['eskimis'] else ''}{', '.join(e['ortak'][:4])}")
    elif args.komut == "ek":
        sozcuk = tr_lower(ifade)
        if re.fullmatch(r"%?\d+(?:[.,:]\d+)*", sozcuk):
            okunus = sayi_okunusu(sozcuk)
            ekler = [(ad, ekle(okunus, a)) for ad, a in CEKIM[1:]]
            govde = lambda b: b[len(os.path.commonprefix([okunus, b])):]  # noqa: E731
            print(f"{sozcuk} → {okunus}: " + ", ".join(f"{sozcuk}'{govde(b) if okunus != 'dört' else b[4:]}" for _ad, b in ekler))
            return 0
        bilinen = sozcuk in kok_ozellikleri()
        if args.json:
            print(json.dumps({"madde": sozcuk, "bilinen": bilinen, "ozellik": sorted(kok_ozellikleri().get(sozcuk, (set(), set()))[1]), "cekim": dict(cekim_tablosu(sozcuk))}, ensure_ascii=False))
        else:
            for ad, b in cekim_tablosu(sozcuk):
                print(f"{ad:<16}{b}")
            ozellik = sorted(kok_ozellikleri().get(sozcuk, (set(), set()))[1])
            print("Dayanak: " + ("kök dizini" + (f" ({', '.join(ozellik)})" if ozellik else ", düzenli") if bilinen else "sözcük kök dizininde yok; biçimler kuralla tahmin edildi"))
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
        found = denetle(path.read_text(encoding="utf-8") if path.is_file() else ifade)
        if args.json:
            print(json.dumps(found, ensure_ascii=False, indent=1))
        else:
            for tur, items in found.items():
                print(f"{tur}: {len(items)}")
                for x in items[: None if args.tam else 25]:
                    print(f"  satır {x['satır']}: {x['biçim']}" + (f" → {x['öneri']}" if x["öneri"] else ""))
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
    elif args.komut == "ekle":
        path = yerel_yaz(args.ad, dosyadan(args.dosya, args.dil), {"ad": args.ad, "lisans": args.lisans, "url": str(args.dosya)})
        print(f"Eklendi: {path}. Bu kaynak yalnız bu bilgisayardadır; depoya girmez.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:  # `| head` borusu kapandı
        sys.stderr.close()
