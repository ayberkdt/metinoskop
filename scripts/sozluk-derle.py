#!/usr/bin/env python3
"""Rebuild the dictionary data in ``sozluk/veri/`` from the raw open-licence sources.

The raw files are not kept in the repository. ``sozluk/kaynaklar.csv`` records where each one came
from, its licence, the date it was read and its SHA-256. Give the paths you downloaded:

    python scripts/sozluk-derle.py \\
        --stardict tr-wiktionary.dict \\
        --osmanlica "Ottoman Turkish-English Wiktionary dictionary.tsv" \\
        --ana-turkce "Proto-Turkic-English Wiktionary dictionary.tsv" \\
        --turk-dilleri savelyevturkic/cldf --macarca ronataswestoldturkic/cldf \\
        --zemberek master-dictionary.dict --siklik small_tr.msgpack.gz

``sozluk/veri/dlt.csv`` is compiled by hand from cited articles and is never overwritten here.
Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import html
import io
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERI = ROOT / "sozluk" / "veri"

# Vikisözlük'ün İngilizce tür adları → Türkçe.
TURLER = {
    "noun": "ad", "adjective": "sıfat", "verb": "eylem", "adverb": "belirteç", "interjection": "ünlem", "phrase": "söz öbeği",
    "numeral": "sayı", "proverb": "atasözü", "postposition": "ilgeç", "preposition": "ilgeç", "pronoun": "adıl",
    "conjunction": "bağlaç", "determiner": "belirleyici", "particle": "edat", "classifier": "sınıflayıcı",
    "prepositional phrase": "söz öbeği",
}
# Kökendeki dil adları: kod, Türkçe ad. Uzun ad kısa addan önce sınanır.
DILLER = (
    ("Old Anatolian Turkish", "oat", "Eski Anadolu Türkçesi"), ("Ottoman Turkish", "ota", "Osmanlı Türkçesi"),
    ("Karakhanid", "xqa", "Karahanlı Türkçesi"), ("Old Uyghur", "oui", "Eski Uygurca"), ("Old Turkic", "otk", "Eski Türkçe"),
    ("Chagatai", "chg", "Çağatayca"), ("Kipchak", "kpc", "Kıpçakça"), ("Proto-Common Turkic", "trk-cmn-pro", "Ana Ortak Türkçe"),
    ("Proto-Oghuz", "trk-ogz-pro", "Ana Oğuzca"), ("Proto-Turkic", "trk-pro", "Ana Türkçe"),
)
KOKEN_DILLERI = (
    ("Classical Persian", "Farsça"), ("Middle Persian", "Orta Farsça"), ("Persian", "Farsça"), ("Arabic", "Arapça"), ("French", "Fransızca"),
    ("Ottoman Turkish", ""), ("Ancient Greek", "Eski Yunanca"), ("Byzantine Greek", "Bizans Yunancası"), ("Greek", "Yunanca"),
    ("Italian", "İtalyanca"), ("Venetan", "Venedikçe"), ("Venetian", "Venedikçe"), ("Latin", "Latince"), ("English", "İngilizce"), ("German", "Almanca"),
    ("Armenian", "Ermenice"), ("Russian", "Rusça"), ("Mongolian", "Moğolca"), ("Mongol", "Moğolca"), ("Spanish", "İspanyolca"),
    ("Serbo-Croatian", "Sırp-Hırvatça"), ("Bulgarian", "Bulgarca"), ("Hungarian", "Macarca"), ("Romanian", "Rumence"),
    ("Japanese", "Japonca"), ("Chinese", "Çince"), ("Sanskrit", "Sanskritçe"), ("Hebrew", "İbranice"), ("Kurdish", "Kürtçe"),
    ("Georgian", "Gürcüce"), ("Albanian", "Arnavutça"), ("Portuguese", "Portekizce"), ("Dutch", "Felemenkçe"), ("Aramaic", "Aramice"),
    ("Syriac", "Süryanice"), ("Sogdian", "Soğdca"),
)
ARAP = r"؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿‌-‏"
TAG_RE = re.compile(r"<[^>]+>")


def temiz(text: str) -> str:
    text = html.unescape(TAG_RE.sub("", text)).replace("\xa0", " ").replace("⁠", "")
    return re.sub(r"\s+", " ", text).strip().replace("\t", " ")


def anlam_ayir(text: str) -> str:
    """Kaynakta alt satıra yazılmış çatı notu anlamla bitişir: `causative of atlamakto overcome` → `causative of atlamak: to overcome`."""
    return re.sub(r"(?i)\b((?:causative|passive|reflexive|reciprocal|frequentative) of [a-zçğıöşüâîû ]*?m[ae]k)(?=(?:to|used|the|of|a|an) |[(\[])", r"\1: ", text)


def stardict(path: Path):
    """(anahtar, html) çiftleri; `.idx` ve `.dict` aynı adla yan yana durur."""
    index = path.with_suffix(".idx").read_bytes()
    data = path.read_bytes()
    pos = 0
    while pos < len(index):
        end = index.index(b"\0", pos)
        offset, size = struct.unpack(">II", index[end + 1:end + 9])
        yield index[pos:end].decode("utf-8"), data[offset:offset + size].decode("utf-8", "replace")
        pos = end + 9


BASLIK_RE = re.compile(r'<p><font size="\+1"><b>(.*?)</b></font>(.*?)&#183; <i>(.*?)</i></p>', re.S)
KOKEN_RE = re.compile(r"<b>Etymology\.</b>&#160;(.*?)</p>", re.S)
BAG_RE = re.compile(r"<i>(syn|ant|alt|abbr)\.</i>&#160;(.*?)</p>", re.S)
YAPI_RE = re.compile(r"(?:From|from|By surface analysis,|Equivalent to|equivalent to|analy[sz]able as) +(-?[\wâîûç'’-]+)(?: \([^)]*\))? \+ +(-?[\wâîû'’-]+)")
# `Karakhanid يِغَجْ (yïɣač, “tree, wood”)`, `Proto-Turkic *yaŕ- (“to write”)`, `Old Turkic öküz (“ox”)`
BICIM_RE = re.compile(
    r"(?P<dil>" + "|".join(re.escape(d[0]) for d in DILLER) + r") "
    r"(?P<yazi>\[script needed\]|[" + ARAP + r"]+(?:(?:,? )[" + ARAP + r"]+)*|\*?[\w՚ʾʿ'’¹²³()/-]+(?: /[^/]+/)?)"
    r"(?:,? ?/(?P<ses>[^/]+)/)?"
    r"(?: \((?P<ic>[^()]*(?:\([^()]*\)[^()]*)*)\))?")


# Yerini aldığı ya da ilgisiz olduğu söylenen sözcük ata biçim değildir: `Displaced Ottoman Turkish عنعنه (an'ane)`
YERINE_RE = re.compile(r"\b(?:displac(?:ed|ing)|replac(?:ed|ing)|to (?:replace|displace)|unrelated to|not (?:from|related to))\b(?! *,)[^.;]*?(?:, but\b|[.;]|$)", re.I)


def bicim_coz(etym: str) -> list[tuple[str, str, str, str]]:
    """Köken metnindeki Türk dili biçimleri: (dil kodu, yazı, çeviriyazı, İngilizce anlam)."""
    kod = {ad: k for ad, k, _ in DILLER}
    found = []
    for m in BICIM_RE.finditer(etym):
        yazi = m.group("yazi").strip()
        ic = m.group("ic") or ""
        gloss = "; ".join(re.findall(r"“([^”]+)”", ic))
        roman = re.split(r"[“,]", ic)[0].strip() if ic else ""
        if roman.startswith(("literally", "see", "compare", "with", "from")) or " " in roman and len(roman) > 30:
            roman = ""
        if yazi == "[script needed]":
            yazi = ""
        if re.match(r"^[\w*]", yazi) and not re.search(f"[{ARAP}]", yazi):
            # Latin çeviriyazı ya da yeniden kurulmuş biçim doğrudan yazılmış.
            yazi, roman = "", (m.group("ses") or yazi).strip() if not roman else roman
        elif m.group("ses"):
            roman = m.group("ses").strip()
        roman = roman.strip("⁠ ")
        if roman.casefold() in {"or", "and", "in", "the", "influence", "word", "form", "root", "term", "origin", "script", "language", "suffix", "but"}:
            continue
        if not roman and not yazi:
            continue
        found.append((kod[m.group("dil")], yazi, roman, gloss))
    return list(dict.fromkeys(found))


def koken_dili(etym: str) -> str:
    """Kökendeki ilk alıntı dili; bulunamazsa ve Ana Türkçe biçim varsa `Türkçe`."""
    head = re.split(r"(?:Cognate|cognate|Compare|compare|Doublet|doublet|Related|See also)", etym)[0]
    best: tuple[int, str] | None = None
    for ad, tr in KOKEN_DILLERI:
        m = re.search(rf"(?:[Bb]orrowed from|[Bb]orrowing from|[Ff]rom|[Uu]ltimately from|,) (?:the )?{ad}\b", head)
        if m and tr and (best is None or m.start() < best[0]):
            best = (m.start(), tr)
    if best:
        return best[1]
    if re.search(r"Proto-(?:Common )?Turkic|Old Turkic|Karakhanid|Old Uyghur", head):
        return "Türkçe"
    return ""


def turkce(path: Path, zipf: dict[str, float]) -> tuple[list[list[str]], list[list[str]]]:
    rows, tarih = [], []
    seen: set[tuple[str, ...]] = set()
    for _key, body in stardict(path):
        head = BASLIK_RE.search(body)
        if not head:
            continue
        tur_en = temiz(head.group(3))
        tur = TURLER.get(re.split(r"[,(]", tur_en)[0].strip())
        if tur is None:  # özel adlar, ek öbekleri
            continue
        madde = temiz(head.group(1))
        cekim = ", ".join(x for x in re.findall(r"-[\wçğıöşüâîû'’]+", temiz(head.group(2))))
        anlam = [anlam_ayir(temiz(x)) for x in re.findall(r"<li>(.*?)</li>", body, re.S)]
        anlam = [a for a in anlam if a]
        if not anlam:
            continue
        bag = {k: temiz(v) for k, v in BAG_RE.findall(body)}
        k = KOKEN_RE.search(body)
        etym = temiz(k.group(1)) if k else ""
        etym = re.sub(r"\s*\[script needed\]\s*", " [yazı eksik] ", etym).strip()
        row = [madde, tur, cekim, " | ".join(anlam), bag.get("syn", ""), bag.get("ant", ""), bag.get("alt", ""),
               koken_dili(etym), etym, f"{zipf[madde.lower()]:.2f}" if madde.lower() in zipf else ""]
        key = tuple(row)
        if key in seen:
            continue
        seen.add(key)
        rows.append(row)
        if k:
            for kod, yazi, roman, gloss in bicim_coz(YERINE_RE.sub(" ", temiz(k.group(1)))):
                tarih.append([madde, kod, yazi, roman, gloss])
    rows.sort(key=lambda r: (tr_key(r[0]), r[1], r[3]))
    tarih = sorted({tuple(t) for t in tarih}, key=lambda t: (tr_key(t[0]), t[1], t[3], t[2], t))
    return rows, [list(t) for t in tarih]


TR_ALPHABET = {c: i for i, c in enumerate(" -'’abcçdefgğhıijklmnoöpqrsştuüvwxyz")}


def tr_lower(text: str) -> str:
    return text.replace("I", "ı").replace("İ", "i").lower()


def tr_key(text: str) -> tuple[int, ...]:
    text = tr_lower(text).replace("â", "a").replace("î", "i").replace("û", "u")
    return tuple(TR_ALPHABET.get(c, 99) for c in text)


def vuizur(path: Path, arap: bool) -> list[list[str]]:
    """`biçim|biçim<TAB><i>tür</i><br><ol><li>…` satırları."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        head, _, body = line.partition("\t")
        forms = head.split("|")
        tur = TURLER.get(re.sub(r"\W", "", (re.search(r"<i>(.*?)</i>", body) or [None, ""])[1]).strip(), "")
        anlam = " | ".join(x for x in (temiz(a) for a in re.findall(r"<li>(.*?)</li>", body)) if x)
        if not anlam or not tur:
            continue
        if arap:
            yazi = forms[0]
            latin = next((f for f in forms[1:] if not re.search(f"[{ARAP}]", f)), "")
            if not re.search(f"[{ARAP}]", yazi):
                continue
            rows.append([yazi, latin, tur, anlam])
        else:
            rows.append(["*" + forms[0], tur, anlam])
    return sorted({tuple(r) for r in rows}, key=lambda r: (tr_key(r[1] if arap else r[0]), r))


# Savelyev ve Robbeets'in çeviriyazısından Türkiye Türkçesi yazımına (yalnız Turkish satırları için).
YAZIM = (("ï", "ı"), ("ḳ", "k"), ("č", "ç"), ("š", "ş"), ("ǯ", "c"), ("ǰ", "c"), ("ɣ", "ğ"), ("ġ", "ğ"), ("γ", "ğ"), ("ŋ", "n"), ("ȫ", "ö"), ("ǖ", "ü"))
DIL_ADI = {
    "Azeri": "Azerbaycanca", "Baraba": "Baraba Tatarcası", "Bashkir": "Başkurtça", "Chuvash": "Çuvaşça", "CodexCumanicus": "Kumanca (Codex Cumanicus)",
    "CrimeanTatar": "Kırım Tatarcası", "Dolgan": "Dolganca", "Gagauz": "Gagavuzca", "KarachayBalkar": "Karaçay-Balkarca", "Karaim": "Karayca",
    "KaraKalpak": "Karakalpakça", "Kazakh": "Kazakça", "Khakas": "Hakasça", "Khalaj": "Halaçça", "Kirghiz": "Kırgızca", "Kumyk": "Kumukça",
    "MiddleChulym": "Orta Çulımca", "Nogai": "Nogayca", "NorthAltai": "Kuzey Altayca", "OldUyghur": "Eski Türkçe (Clauson)", "Salar": "Salarca",
    "SarygYugur": "Sarı Uygurca", "Shor": "Şorca", "SouthAltai": "Güney Altayca", "Tatar": "Tatarca", "Tofa": "Tofaca", "Turkish": "Türkiye Türkçesi",
    "Turkmen": "Türkmence", "Tuvan": "Tuvaca", "Uighur": "Yeni Uygurca", "Uzbek": "Özbekçe", "Yakut": "Sahaca (Yakutça)",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def turk_dilleri(cldf: Path) -> list[list[str]]:
    params = {r["ID"]: r.get("Name") or r["ID"] for r in read_csv(cldf / "parameters.csv")}
    forms = read_csv(cldf / "forms.csv")
    kokdes = {r["Form_ID"]: r["Cognateset_ID"] for r in read_csv(cldf / "cognates.csv")}
    turkish: dict[str, list[str]] = {}
    for f in forms:
        if f["Language_ID"] == "Turkish":
            value = f["Value"]
            for a, b in YAZIM:
                value = value.replace(a, b)
            turkish.setdefault(f["Parameter_ID"], []).append(re.sub(r"\s*\([^)]*\)", "", value).strip())
    rows = []
    for f in forms:
        if f["Language_ID"] not in DIL_ADI:
            raise SystemExit(f"Bilinmeyen dil: {f['Language_ID']}")
        rows.append([params[f["Parameter_ID"]], "; ".join(dict.fromkeys(turkish.get(f["Parameter_ID"], []))),
                     DIL_ADI[f["Language_ID"]], f["Value"], kokdes.get(f["ID"], ""), f.get("Source", "")])
    return sorted(rows, key=lambda r: (r[0], r[2], r[3]))


def macarca(cldf: Path) -> list[list[str]]:
    params = {r["ID"]: r.get("Name") or r["ID"] for r in read_csv(cldf / "parameters.csv")}
    groups: dict[str, dict[str, str]] = {}
    for f in read_csv(cldf / "forms.csv"):
        g = groups.setdefault(f["Cognacy"], {"anlam": params[f["Parameter_ID"]], "yil": f.get("Year", "")})
        g.setdefault(f["Language_ID"], f["Value"])
    return sorted([[g["H"], g.get("WOT", ""), g["anlam"], g["yil"]] for g in groups.values() if g.get("H")],
                  key=lambda r: r[0].casefold())


KOK_TURU = {"Noun": "ad", "Adj": "sıfat", "Verb": "eylem", "Adv": "belirteç", "Interj": "ünlem", "Conj": "bağlaç", "Postp": "ilgeç", "Pron": "adıl",
            "Num": "sayı", "Det": "belirleyici", "Dup": "ikileme", "Ques": "soru"}
OZELLIK = {
    "Voicing": "yumuşama", "NoVoicing": "yumuşamaz", "Doubling": "ikizleşme", "InverseHarmony": "ince ek", "LastVowelDrop": "ünlü düşmesi",
    "CompoundP3sg": "birleşik iyelik", "NoSuffix": "ek almaz", "Passive_In": "edilgen -In", "Aorist_A": "geniş zaman -Ar",
    "Causative_t": "ettirgen -t", "Reciprocal": "işteş",
}


def kokler(path: Path) -> list[list[str]]:
    """Kök, tür ve köke bağlı ses davranışı. Kuralla çıkan yumuşama (çok heceli ad + p/ç/t/k) yazılmaz; `sozluk.py` hesaplar."""
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("##")[0].strip()
        m = re.match(r"([^\[]+?)\s*(?:\[(.*)\])?$", line)
        if not line or line.startswith("#") or not m:
            continue
        word, meta = m.group(1).strip(), m.group(2) or ""
        fields = dict((x.split(":", 1) + [""])[:2] for x in (y.strip() for y in meta.split(";")) if ":" in x)
        pos = fields.get("P", "").split(",")[0].strip()
        if pos == "Punc" or not re.fullmatch(r"[a-zçğıöşüâîû' -]+", word):
            continue
        attrs = [OZELLIK[x.strip()] for x in fields.get("A", "").split(",") if x.strip() in OZELLIK]
        rows.append([word, KOK_TURU.get(pos, "eylem" if re.search(r"m[ae]k$", word) and not pos else "ad"), "; ".join(attrs)])
    return sorted({tuple(r) for r in rows}, key=lambda r: (tr_key(r[0]), r))


def siklik(path: Path) -> dict[str, float]:
    """wordfreq cBpack: i. sıradaki küme -i/100 log10 sıklığıdır; Zipf = log10(sıklık) + 9."""
    raw = gzip.decompress(path.read_bytes())
    buckets = msgpack(io.BytesIO(raw))
    zipf: dict[str, float] = {}
    for rank, words in enumerate(buckets[1:]):
        for w in words:
            zipf[w] = 9 - rank / 100
    return zipf


def msgpack(buf: io.BytesIO):
    """cBpack'in kullandığı kadarıyla msgpack okuyucusu (dizi, metin, tamsayı, sözlük)."""
    b = buf.read(1)[0]
    n = lambda k: int.from_bytes(buf.read(k), "big")  # noqa: E731
    if b <= 0x7F:
        return b
    if 0x80 <= b <= 0x8F or b in (0xDE, 0xDF):
        size = b & 0x0F if b <= 0x8F else n(2 if b == 0xDE else 4)
        return {msgpack(buf): msgpack(buf) for _ in range(size)}
    if 0x90 <= b <= 0x9F or b in (0xDC, 0xDD):
        size = b & 0x0F if b <= 0x9F else n(2 if b == 0xDC else 4)
        return [msgpack(buf) for _ in range(size)]
    if 0xA0 <= b <= 0xBF or b in (0xD9, 0xDA, 0xDB):
        size = b & 0x1F if b <= 0xBF else n({0xD9: 1, 0xDA: 2, 0xDB: 4}[b])
        return buf.read(size).decode("utf-8")
    if b in (0xCC, 0xCD, 0xCE, 0xCF):
        return n({0xCC: 1, 0xCD: 2, 0xCE: 4, 0xCF: 8}[b])
    if b == 0xC0:
        return None
    raise ValueError(f"beklenmeyen msgpack baytı 0x{b:02x}")


def yaz(name: str, header: tuple[str, ...], rows: list) -> None:
    """Belirlenimci TSV; `.gz` dosyasında zaman damgası sıfırdır, aynı girdi aynı baytları üretir."""
    text = "\t".join(header) + "\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows)
    path = VERI / name
    if name.endswith(".gz"):
        with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as handle:
            handle.write(text.encode("utf-8"))
    else:
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"{name}: {len(rows)} satır, {path.stat().st_size / 1024:.0f} KB, sha256 {hashlib.sha256(path.read_bytes()).hexdigest()[:12]}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("stardict", "osmanlica", "ana-turkce", "turk-dilleri", "macarca", "zemberek", "siklik"):
        p.add_argument(f"--{name}", type=Path)
    a = p.parse_args()
    VERI.mkdir(parents=True, exist_ok=True)
    zipf = siklik(a.siklik) if a.siklik else {}
    if a.stardict:
        rows, tarih = turkce(a.stardict, zipf)
        yaz("turkce.tsv.gz", ("madde", "tur", "cekim", "anlam_en", "esanlam", "zitanlam", "baska_yazim", "koken_dili", "koken", "zipf"), rows)
        yaz("tarihsel.tsv.gz", ("madde", "dil", "yazi", "ceviriyazi", "anlam_en"), tarih)
    if a.osmanlica:
        yaz("osmanlica.tsv.gz", ("yazi", "latin", "tur", "anlam_en"), vuizur(a.osmanlica, True))
    if a.ana_turkce:
        yaz("ana-turkce.tsv", ("bicim", "tur", "anlam_en"), vuizur(a.ana_turkce, False))
    if a.turk_dilleri:
        yaz("turk-dilleri.tsv.gz", ("kavram_en", "turkce", "dil", "bicim", "kokdes", "kaynak"), turk_dilleri(a.turk_dilleri))
    if a.macarca:
        yaz("macarca.tsv", ("macarca", "bati_eski_turkce", "anlam_en", "ilk_kayit"), macarca(a.macarca))
    if a.zemberek:
        yaz("kokler.tsv.gz", ("kok", "tur", "ozellik"), kokler(a.zemberek))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
