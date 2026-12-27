"""Kullanım katmanı: sözcüğün türlere göre sıklığı, eşdizimi, eylemin istediği hâl, iki sözcüğün farkı ve metnin sözcük paleti.

`scripts/sozluk.py` bu modülün komut satırıdır:

    python scripts/sozluk.py kullanim yalnızca            # türlere göre sıklık, yapay metindeki kat, dönem değişimi
    python scripts/sozluk.py esdizim karar --tur haber    # insan metninde hangi eylem, sıfat ve adla geçiyor
    python scripts/sozluk.py esdizim karar yapmak         # bu iki sözcük birlikte kullanılıyor mu, yerine ne deniyor
    python scripts/sozluk.py istem değinmek               # eylemin aldığı hâl eki, oranıyla
    python scripts/sozluk.py fark neden sebep             # yakın iki sözcüğün gerçek ayrımı
    python scripts/sozluk.py denetle metin.md             # metnin sözcük paleti

Sayılar 30 Kasım 2022'den eski insan metninden gelir (sozluk/README.md › Kullanım derlemi). Sıklık kural değildir:
bir birleşimin derlemde bulunmaması onu yanlış yapmaz, yeniden bakılacak yeri gösterir.
"""

from __future__ import annotations

import csv
import math
import re
from collections import Counter, defaultdict
from functools import lru_cache

import ozelad as O
import sozluk as S

TURLER = ("tez", "akademik", "haber", "blog", "yorum", "mizah", "ansiklopedi")
TUR_ADI = {"tez": "tez özeti", "akademik": "makale özeti", "haber": "haber", "blog": "blog", "yorum": "ürün yorumu", "mizah": "mizah haberi", "ansiklopedi": "ansiklopedi"}
# esdizim.tsv.gz tür sütunları: tez ve makale özeti `akademik`te toplanır
ESDIZIM_TURLERI = ("akademik", "haber", "blog", "yorum")
HALLER = ("yalin", "ozne", "belirtme", "yonelme", "bulunma", "cikma", "vasita")
HAL_ADI = {"yalin": "yalın", "ozne": "özne", "belirtme": "belirtme (-I)", "yonelme": "yönelme (-A)", "bulunma": "bulunma (-DA)", "cikma": "çıkma (-DAn)", "vasita": "vasıta (-lA)"}
HAL_KODU = dict(zip("nsadlbi", HALLER))
HAL_ARKETIP = {"n": "", "s": "", "a": "(y)I", "d": "(y)A", "l": "DA", "b": "DAn", "i": "(y)lA"}
GRUPLAR = {"ileri": {"sıfat": "nitelediği adlar", "tamlama": "kurduğu tamlamalar", "belirteç": "nitelediği eylemler", "derece": "nitelediği sıfatlar"},
           "geri": {"sıfat": "sıfatlar", "tamlama": "önüne gelen adlar", "belirteç": "belirteçler", "derece": "derece sözcükleri"}}


@lru_cache(maxsize=None)
def profiller() -> dict[str, dict[str, str]]:
    found: dict[str, dict[str, str]] = {}
    for r in S.tablo("kullanim.tsv.gz"):
        if r["sozcuk"] not in found or int(r["sayi"]) > int(found[r["sozcuk"]]["sayi"]):
            found[r["sozcuk"]] = r
    return found


def toplam(sozcuk: str) -> int:
    r = profiller().get(sozcuk)
    return int(r["sayi"]) if r else 0


def madde(sozcuk: str) -> str:
    """Kullanım tablosundaki madde: `kararını` → `karar`, `değin-` → `değinmek`."""
    from turetim import mastar
    low = S.tr_lower(sozcuk.strip())
    if (y := S.yazimlar().get(low)) and y["karar"] == "tek":  # `varolmak` → `var olmak`
        low = y["dogru"]
    if low in profiller():
        return low
    if (alt := S.tr_lower(low.upper())) in profiller() and O.kisaltma_yazilisi(alt):  # `api` → `apı` (API)
        return alt
    if O.tablo().get(O.kucukten().get(low, ""), ("", 0))[1] >= 50 and low not in S.dizin_madde():  # `türkiye`, `tür` + `ki` + `ye` değildir
        return low
    if low.endswith("-") and mastar(low[:-1]) in profiller():
        return mastar(low[:-1])
    adaylar = [m for m, _ek in S.cozumle(low) if m in profiller()]
    return adaylar[0] if adaylar else mastar(low) if re.fullmatch(r"\w+", low) and mastar(low) in profiller() else low


def taninir(low: str) -> bool:
    """Çekim dizininde olmayan biçim, derlemin ya da türetim ağının tanıdığı bir gövdeden mi geliyor?"""
    from turetim import SERTLES, ag
    for i in range(len(low), 3, -1):
        for g in (low[:i], low[: i - 1] + SERTLES.get(low[i - 1], low[i - 1])):
            if (g in profiller() or g in ag()) and S.AD_RE.fullmatch(low[i:]):
                return True
    return False


@lru_cache(maxsize=None)
def ciftler() -> tuple[dict[str, list[dict[str, str]]], dict[str, list[dict[str, str]]]]:
    """Birinci ve ikinci ögeye göre eşdizim satırları."""
    ilk: dict[str, list[dict[str, str]]] = defaultdict(list)
    son: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in S.tablo("esdizim.tsv.gz"):
        ilk[r["a"]].append(r)
        son[r["b"]].append(r)
    return ilk, son


def guc(r: dict[str, str]) -> float:
    """logDice. Yalnız akademik metinde güçlü birliktelik iki puan geriden gelir: alan dilidir (`sarsma masası`), gündelik söz önce okunur."""
    return max(float(r["guc"] or 0), float(r["guc_akademik"] or 0) - 2)


def birlesim(r: dict[str, str]) -> str:
    """Kaydın geçtiği biçim: `konuya değinmek` (d), `hoşuna gitmek` (d3, ad iyelikli), `bir araya gelmek` (1d)."""
    a, b, il = r["a"], r["b"], r["iliski"]
    if ad := O.kisaltma_yazilisi(a):  # `AİHM'ye başvurmak`, `TÜBİTAK projesi`
        return f"{ad} {S.ekle(b, '(s)I') if il == 'tamlama' else b}" if len(il) > 2 else ("bir " if "1" in il else "") + f"{O.ekli(ad, HAL_ARKETIP[il.strip('13')])} {b}"
    if len(il) < 3:
        ark = HAL_ARKETIP[il.strip("13")]
        ad = S.ekle(a, "(s)I") if "3" in il else a
        return ("bir " if "1" in il else "") + f"{(S.iyelikten_sonra(ad, ark, '(s)I') if '3' in il else S.ekle(a, ark)) if ark else ad} {b}"
    return f"{a} {S.ekle(b, '(s)I')}" if il == "tamlama" else f"{a} {b}"


def esdizim(sozcuk: str, tur: str = "") -> dict[str, list[dict[str, str]]]:
    """Sözcüğün güçlü birliktelikleri, ilişkiye göre. `tur` verilirse o türde en az iki kez geçenler, o türün sayısıyla."""
    m = madde(sozcuk)
    ilk, son = ciftler()
    grup: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in ilk.get(m, ()):
        grup[GRUPLAR["ileri"].get(r["iliski"], "eylemler")].append(r)
    for r in son.get(m, ()):
        grup[GRUPLAR["geri"].get(r["iliski"], "tümleçler ve özneler")].append(r)
    if tur:
        grup = {ad: [r for r in rows if int(r[tur] or 0) >= 2] for ad, rows in grup.items()}  # type: ignore[assignment]
    return {ad: sorted(rows, key=lambda r: (-int(r[tur]) if tur else 0, -guc(r))) for ad, rows in grup.items() if rows}


@lru_cache(maxsize=None)
def taniksizlar() -> dict[tuple[str, str], tuple[float, int]]:
    """Sık ad + sık eylem olduğu hâlde birlikte hiç ya da neredeyse hiç görülmeyenler: (beklenen, görülen)."""
    return {(r["ad"], r["eylem"]): (float(r["beklenen"]), int(r["gorulen"])) for r in S.tablo("taniksiz.tsv.gz")}


def karsi_cati(x: str, y: str) -> bool:
    """`y`, `x` eyleminin edilgeni mi: `almak`, `alınmak`."""
    from turetim import edilgen, mastar
    return y in {"koymak": ("konmak", "konulmak", "koyulmak"), "demek": ("denmek", "denilmek"), "yemek": ("yenmek", "yenilmek")}.get(x, (mastar(edilgen(x[:-3])),))


def birlikte(a: str, b: str) -> dict[str, object]:
    """`karar yapmak` sorusu: tanıklar, beklenen sayı ve adın tanıklı eylemleri."""
    a, b = madde(a), madde(b)
    ilk, _son = ciftler()
    # Öbek hep öteki çatıyla geçiyor olabilir: `dikkate almak` → `dikkate alınmak`. `Tavsiyede bulunmak` ise `bulmak` eyleminin edilgeni değildir.
    cati = [r for r in ilk.get(a, ()) if r["b"] != b and len(r["iliski"]) < 3 and b.endswith(("mak", "mek")) and (karsi_cati(r["b"], b) or karsi_cati(b, r["b"])) and "l" not in r["iliski"]]
    tanik = sorted([r for r in ilk.get(a, ()) if r["b"] == b] + cati, key=lambda r: -int(r["sayi"]))
    beklenen, gorulen = taniksizlar().get((a, b), (0.0, 0))
    eylemler: dict[str, dict[str, str]] = {}  # her eylemin en sık hâliyle
    for r in ilk.get(a, ()):
        if len(r["iliski"]) < 3 and r["b"] != b and r not in cati and guc(r) >= 5 and (r["b"] not in eylemler or int(r["sayi"]) > int(eylemler[r["b"]]["sayi"])):
            eylemler[r["b"]] = r
    return {"a": a, "b": b, "tanik": tanik, "beklenen": beklenen, "gorulen": gorulen, "secenek": sorted(eylemler.values(), key=lambda r: -int(r["sayi"]))[:8]}


@lru_cache(maxsize=None)
def istemler() -> dict[str, dict[str, str]]:
    return {r["eylem"]: r for r in S.tablo("istem.tsv.gz")}


@lru_cache(maxsize=None)
def sifat_istemleri() -> dict[str, list[dict[str, str]]]:
    """Tümleç alan sıfat, ad ve ilgeçlerin istediği hâl: `bağımlı` -A, `bağımsız` -DAn, `ilgili` -lA."""
    out: dict[str, list[dict[str, str]]] = {}
    for r in S.tablo("sifat-istem.csv"):
        out.setdefault(r["sozcuk"], []).append(r)
    return out


def istem(eylem: str) -> dict[str, object]:
    m = madde(eylem)
    r = istemler().get(m)
    if not r:
        return {"eylem": m, "sayi": 0, "haller": {}, "ilgec": "", "ornek": [], "sifat": sifat_istemleri().get(m, sifat_istemleri().get(S.tr_lower(eylem.strip()), []))}
    ornek = sorted((x for x in ciftler()[1].get(m, ()) if len(x["iliski"]) < 3), key=lambda x: -int(x["sayi"]))
    return {"eylem": m, "sayi": int(r["sayi"]), "haller": {h: float(r[h] or 0) for h in HALLER}, "ilgec": r["ilgec"], "ornek": ornek, "sifat": []}


# Ayrımı göstermeyen ögeler: bulunma hâli her adla kurulur, parçacıklar her sözcüğün önüne gelir.
FARK_DISI = frozenset("ise de da ki daha çok en".split())


def fark(a: str, b: str, sinir: int = 9) -> dict[str, object]:
    """İki sözcüğün ayrıldığı yerler: türlere göre sıklık ve yalnız birine yakışan birliktelikler."""
    a, b = madde(a), madde(b)
    ilk, son = ciftler()
    na, nb = max(toplam(a), 1), max(toplam(b), 1)
    sayac: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])  # (a ile okunuşu, b ile okunuşu) → sayılar
    for i, w in enumerate((a, b)):
        for r in ilk.get(w, ()):
            if r["iliski"].strip("13") != "l" and r["b"] not in FARK_DISI | {a, b}:
                sayac[birlesim({**r, "a": a}), birlesim({**r, "a": b})][i] += int(r["sayi"])
        for r in son.get(w, ()):
            if r["iliski"].strip("13") != "l" and r["a"] not in FARK_DISI | {a, b}:
                sayac[birlesim({**r, "b": a}), birlesim({**r, "b": b})][i] += int(r["sayi"])
    puanli = [(math.log2(((x + 0.5) / na) / ((y + 0.5) / nb)), x, y, okunus) for okunus, (x, y) in sayac.items() if x + y >= 6]

    def sec(isaret: int) -> list[tuple[str, int, int]]:
        i = 0 if isaret > 0 else 1
        rows = sorted((p for p in puanli if isaret * p[0] >= 1.3), key=lambda p: -(abs(p[0]) * math.log2(1 + p[1 + i])))
        return [(p[3][i], p[1], p[2]) for p in rows[:sinir]]

    ortak = sorted((p for p in puanli if abs(p[0]) < 0.8 and min(p[1], p[2]) >= 5), key=lambda p: -min(p[1], p[2]))[:6]
    return {"a": a, "b": b, "profil": (profiller().get(a), profiller().get(b)), "yalniz_a": sec(1), "yalniz_b": sec(-1), "ortak": [(p[3][0], p[1], p[2]) for p in ortak]}


@lru_cache(maxsize=None)
def yakinlar() -> dict[str, list[dict[str, str]]]:
    """Aynı İngilizce sözcüğü karşılayan ve benzer çevrede geçen sözcükler (koşut tez derlemi ve madde vektörleri)."""
    found: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in S.tablo("yakin.tsv.gz"):
        found[r["a"]].append(r)
    return found


# --------------------------------------------------------------------------- #
# Metin: sıradan sözcük, modele özgü sözcük ve kalıplaşmış eylem payı
# --------------------------------------------------------------------------- #

@lru_cache(maxsize=None)
def paletler() -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]]]:
    rows = S.tablo("palet.csv")
    return {r["sozcuk"]: r for r in rows if r["yon"] == "sıradan"}, {r["sozcuk"]: r for r in rows if r["yon"] == "şişen"}


def simgeler(text: str) -> list[tuple[str, str, int]]:
    """(biçim, madde, konum). Madde yaklaşık çözümlemedir; palet sayımı için yeterlidir. Noktalama boş maddeyle durur."""
    masked = S.MASKE_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    out = []
    for m in re.finditer(r"[^\W\d_]+(?:['’][a-zçğıöşü]+)?|\d+|[.!?…:;,()\n]", masked):
        w = m.group(0)
        low = S.tr_lower(w)
        out.append((low, _madde(low) if w[0].isalpha() else "", m.start()))
    return out


# Bağlama bakmayan çözümlemenin başka köke bağladığı palet sözcükleri: `içeriyor` → içmek, `güçlendirdi` → güçlenmek
PALET_GOVDE = tuple((re.compile(p), m) for p, m in (
    (r"içer(?:ir|en|iyor|di|m[ei]|ecek|ebil|se)\w*", "içermek"), (r"geliş(?:ir|en|iyor|ti|miş|ecek|ip|ebil|tiğ|mekte|mek$)\w*", "gelişmek"), (r"barındır\w*", "barındırmak"),
    (r"güçlendir\w*", "güçlendirmek"), (r"kolaylaştır\w*", "kolaylaştırmak"), (r"katmanlı\w*", "katmanlı"), (r"erişilebilirli\w*", "erişilebilirlik")))


@lru_cache(maxsize=100_000)
def _madde(low: str) -> str:
    siradan, sisen = paletler()
    if low in siradan or low in sisen:
        return low
    for desen, madde_ in PALET_GOVDE:
        if desen.fullmatch(low):
            return madde_
    c = S.cozumle(low, 1)
    return c[0][0] if c else low


def kalip_deseni(kalip: str) -> str:
    """`söz etmek` → eylemin bütün çekimleriyle desen; araya `de/da` girebilir: `söz edildi`, `dikkate da alınmalı`."""
    *on, eylem = kalip.split()
    govde = re.sub(r"m[ae]k$", "", eylem)
    kok = eylem if govde == eylem else govde[:-1] + "[td]\\w*" if govde in ("et", "git") else govde + "\\w*"
    return r"\s+".join([*on[:-1], on[-1] + r"(?:\s+d[ae])?", kok])


@lru_cache(maxsize=None)
def kaliplar() -> dict[str, re.Pattern[str]]:
    """Kalıplaşmış eylemler: insan metninde sık, yapay metinde seyrek (palet.csv, yön `kalıp`)."""
    return {r["sozcuk"]: re.compile(rf"(?<!\w){kalip_deseni(r['sozcuk'])}(?!\w)") for r in S.tablo("palet.csv") if r["yon"] == "kalıp"}


def palet(text: str) -> dict[str, object]:
    """1.000 sözcükte sıradan sözcük, şişen sözcük ve kalıplaşmış eylem. Karşılaştırma değerleri references/sozcuk-secimi.md'dedir."""
    siradan, sisen = paletler()
    maddeler = [m for _w, m, _p in simgeler(text) if m]
    n = max(len(maddeler), 1)
    a, b = Counter(m for m in maddeler if m in siradan), Counter(m for m in maddeler if m in sisen)
    low = S.tr_lower(S.MASKE_RE.sub(" ", text))
    k = Counter({ad: s for ad, desen in kaliplar().items() if (s := len(desen.findall(low)))})
    return {"sozcuk": len(maddeler), "siradan": 1000 * sum(a.values()) / n, "sisen": 1000 * sum(b.values()) / n, "kalip": 1000 * sum(k.values()) / n,
            "siradanlar": a, "sisenler": b, "kaliplar": k}


# --------------------------------------------------------------------------- #
# Çıktı
# --------------------------------------------------------------------------- #

def ondalik(x: float, n: int = 1) -> str:
    return f"{x:.{n}f}".replace(".", ",")


def binlik(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def profil_satiri(r: dict[str, str]) -> str:
    return " · ".join(f"{TUR_ADI[t]} {ondalik(float(r[t]), 0 if float(r[t]) >= 10 else 1)}" for t in TURLER if r[t])


def kullanim_yazdir(sozcuk: str) -> None:
    m = madde(sozcuk)
    r = profiller().get(m)
    if not r:
        print(f"“{sozcuk}” kullanım derleminde beşten az geçiyor ya da yok.")
        return
    print(f"{O.kisaltma_yazilisi(m) or m} ({r['tur']}) · {binlik(int(r['sayi']))} kez\n  milyonda: {profil_satiri(r)}")
    if r["yapay"]:
        kat = dict(zip(("akademik", "haber", "blog"), r["yapay"].split("/")))
        print("  yapay metinde insandakinin katı: " + ", ".join(f"{k} {v.replace('.', ',')}" for k, v in kat.items() if v))
    if r["donem"]:
        o, alt, ust = r["donem"].split()
        print(f"  aynı dergilerde 2024 sonrası / 2019–Kasım 2022: ×{o.replace('.', ',')} (%95 aralık {alt.replace('.', ',')}–{ust.replace('.', ',')})")
    if m in paletler()[1]:
        print("  Modellerin aşırı kullandığı sözcüklerden. Tek başına sorun değildir, yığılıyorsa bak.")


def esdizim_yazdir(sozcuk: str, tur: str, tam: bool) -> None:
    g = esdizim(sozcuk, tur)
    m = madde(sozcuk)
    if not g:
        print(f"{m}: yeterince geçen birliktelik yok.")
        return
    print((O.kisaltma_yazilisi(m) or m) + (f" · {tur}" if tur else ""))
    for ad in ("eylemler", "tümleçler ve özneler", "sıfatlar", "önüne gelen adlar", "kurduğu tamlamalar", "nitelediği adlar", "belirteçler", "nitelediği eylemler", "derece sözcükleri", "nitelediği sıfatlar"):
        if rows := g.get(ad):
            print(f"  {ad}: " + ", ".join(f"{birlesim(r)} {binlik(int(r[tur] if tur else r['sayi']))}" for r in rows[: None if tam else 16]))


def istem_yazdir(eylem: str) -> None:
    r = istem(eylem)
    for x in r["sifat"]:  # type: ignore[attr-defined]
        print(f"{x['sozcuk']} · {x['tur']}, tümlecini {HAL_ADI[x['hal']]} hâlinde ister · hemen önündeki sözcük {binlik(int(x['toplam']))} kullanımın {binlik(int(x['sayi']))} tanesinde bu hâlde")
        print("  " + x["ornekler"].replace("; ", ", "))
    if r["sifat"]:
        return
    if not r["sayi"]:
        print(f"{r['eylem']}: istem tablosunda yok.")
        return
    haller: dict[str, float] = r["haller"]  # type: ignore[assignment]
    print(f"{r['eylem']} · önünde ad bulunan {binlik(r['sayi'])} kullanım")  # type: ignore[arg-type]
    print("  " + ", ".join(f"{HAL_ADI[h]} %{100 * v:.0f}" for h, v in sorted(haller.items(), key=lambda x: -x[1]) if v >= 0.02))
    if r["ilgec"]:
        print(f"  ilgeçle: {r['ilgec']}")
    if r["ornek"]:
        print("  " + ", ".join(birlesim(x) for x in r["ornek"][:8]))  # type: ignore[index]


def fark_yazdir(a: str, b: str) -> None:
    r = fark(a, b)
    for w, p in zip((r["a"], r["b"]), r["profil"]):  # type: ignore[arg-type]
        print(f"{w}: " + (f"{binlik(int(p['sayi']))} kez; milyonda {profil_satiri(p)}" if p else "derlemde yok"))
    for w, ad in ((r["a"], "yalniz_a"), (r["b"], "yalniz_b")):
        if r[ad]:
            print(f"  {w} yakışır: " + ", ".join(f"{x} ({n}/{k})" for x, n, k in r[ad]))  # type: ignore[attr-defined]
    if r["ortak"]:
        print("  ikisi de olur: " + ", ".join(f"{x} ({n}/{k})" for x, n, k in r["ortak"]))  # type: ignore[attr-defined]


def birlikte_yazdir(a: str, b: str) -> None:
    r = birlikte(a, b)
    if r["tanik"]:
        print("derlemde: " + ", ".join(f"{birlesim(x)} {binlik(int(x['sayi']))}" for x in r["tanik"]))  # type: ignore[attr-defined]
    elif r["beklenen"]:
        print(f"{r['a']} + {r['b']}: rastgele dizilseler {r['beklenen']:.0f} kez yan yana gelirlerdi, {r['gorulen']} kez gelmişler. Alışılmış birleşim değil.")
    else:
        print(f"{r['a']} + {r['b']}: tabloda yok. Ya dört kereden az geçiyor ya da iki sözcüğün de belli başlı birliktelikleri arasında değil. Tek başına yanlış saydırmaz.")
    if r["secenek"]:
        print(f"{r['a']} en çok şunlarla: " + ", ".join(f"{birlesim(x)} {binlik(int(x['sayi']))}" for x in r["secenek"]))  # type: ignore[attr-defined]


@lru_cache(maxsize=None)
def palet_insan() -> dict[str, tuple[float, float, float]]:
    """Tür → insan metninde 1.000 sözcükte sıradan sözcük, kalıplaşmış eylem ve modele özgü sözcük ortalaması (ses-profili.py --olc)."""
    found: dict[str, dict[str, float]] = defaultdict(dict)
    with (S.ROOT / "references" / "insan-yz-olcumu.csv").open(encoding="utf-8", newline="") as handle:
        for r in csv.DictReader(handle):
            if r["yz_ort"]:
                found[r["kayit"]][r["ozellik"]] = float(r["insan_ort"])
    return {k.replace("kisisel", "kişisel"): (v["siradan_sozcuk"], v["kalip_eylem"], v["sisen_sozcuk"]) for k, v in found.items() if "siradan_sozcuk" in v}


def metin_yazdir(text: str, tam: bool) -> None:
    """`denetle` çıktısının palet bölümü."""
    p = palet(text)
    if p["sozcuk"] < 60:  # type: ignore[operator]
        return
    sisen = ", ".join(f"{w} {n}" for w, n in p["sisenler"].most_common(None if tam else 12))  # type: ignore[attr-defined]
    print(f"sözcük paleti (1.000 sözcükte): sıradan {p['siradan']:.0f}, kalıplaşmış eylem {p['kalip']:.0f}, modele özgü {p['sisen']:.0f}" + (f" ({sisen})" if sisen else ""))
    print("  insan metninde ortalama: " + ", ".join(f"{g} {a:.0f}/{k:.0f}/{b:.0f}" for g, (a, k, b) in palet_insan().items()))


def self_test() -> None:
    eylemler = [r["b"] for r in sorted(esdizim("karar")["eylemler"], key=lambda r: -int(r["sayi"]))[:3]]
    assert "vermek" in eylemler and "almak" in eylemler, eylemler
    assert istem("değinmek")["haller"]["yonelme"] > 0.6, istem("değinmek")  # type: ignore[index]
    assert [istem(w)["sifat"][0]["hal"] for w in ("bağımlı", "bağımsız", "ilgili", "göre")] == ["yonelme", "cikma", "vasita", "yonelme"]  # type: ignore[index]
    for r in S.tablo("sifat-istem.csv"):
        assert r["hal"] in HALLER and all(x.endswith(" " + r["sozcuk"]) for x in r["ornekler"].split("; ")) and 0 < int(r["sayi"]) <= int(r["toplam"]), r
    assert birlikte("karar", "vermek")["tanik"] and not birlikte("karar", "yapmak")["tanik"]
    assert [birlesim(r) for r in birlikte("dikkat", "almak")["tanik"]] == ["dikkate alınmak"] and birlesim(birlikte("ortaya", "konmak")["tanik"][0]) == "ortaya koymak"  # type: ignore[index,attr-defined]
    assert not birlikte("tavsiye", "bulmak")["tanik"]
    for a, b, il, beklenen in (("hoş", "gitmek", "d3", "hoşuna gitmek"), ("can", "sıkılmak", "n3", "canı sıkılmak"), ("ara", "gelmek", "1d", "bir araya gelmek"), ("dikkat", "çekmek", "a3", "dikkatini çekmek"), ("peş", "koşmak", "b3", "peşinden koşmak")):
        assert birlesim({"a": a, "b": b, "iliski": il}) == beklenen, birlesim({"a": a, "b": b, "iliski": il})
    assert birlesim({"a": "konu", "b": "değinmek", "iliski": "d"}) == "konuya değinmek" and birlesim({"a": "yörünge", "b": "hesap", "iliski": "tamlama"}) == "yörünge hesabı"
    f = fark("neden", "sebep")
    assert any(x.startswith("mücbir") for x, _n, _k in f["yalniz_b"]), f["yalniz_b"]  # type: ignore[attr-defined]
    assert madde("kararını") == "karar" and madde("değin-") == "değinmek"
    p = palet("Bu konuda bütüncül ve kritik bir yaklaşım yalnızca süreci güçlendirir. Bazı sebepler söz konusu olabilir, yöntemi kabul ettik.")
    assert set(p["sisenler"]) == {"bütüncül", "kritik", "yalnızca", "güçlendirmek"}, p["sisenler"]  # type: ignore[arg-type]
    assert {"konu", "bazı", "sebep"} <= set(p["siradanlar"]) and set(p["kaliplar"]) == {"söz konusu olmak", "kabul etmek"}, (p["siradanlar"], p["kaliplar"])  # type: ignore[arg-type]
    assert not re.search(r"[âîû]", " ".join(S.guncel_yazim(w) for w in ("silâh", "hukukî", "korelâsyon")))
    for ad in ("kullanim.tsv.gz", "esdizim.tsv.gz", "terimler.tsv.gz", "turetim.tsv.gz"):  # eski yazım tabloya sızmaz
        r = S.tablo(ad)
        assert not [x for x in r[:: max(1, len(r) // 400)] for v in list(x.values())[:3] if v and " " not in v and S.guncel_yazim(v) != v], ad
