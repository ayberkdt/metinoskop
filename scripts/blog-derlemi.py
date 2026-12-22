#!/usr/bin/env python3
"""ChatGPT öncesi Türkçe blog yazılarını ve kamu malı öyküleri kaynağından indirir, ölçüme hazırlar.

Usage:
    python scripts/blog-derlemi.py indir HEDEF            # references/blog-kaynaklar.csv'deki yazıları GitHub'dan al
    python scripts/blog-derlemi.py indir HEDEF --yerel K  # K altındaki klonlardan al (depo adı: sahip_depo)
    python scripts/blog-derlemi.py sec KLONLAR            # seçimi yeniden yap ve CSV'yi yaz
    python scripts/blog-derlemi.py --self-test

The posts stay in their own repositories: Metinoskop stores only the address, the commit, the date and
the SHA-256 of each file, and publishes nothing but counts. ``indir`` writes HEDEF/manifest.tsv in the
same format as yontu-derlem, so ``ses-profili.py --olc`` can read both.

Selection rules, fixed before anything was measured: public GitHub repository of one blog, Turkish text,
dated before 30 November 2022 (front matter or file name), 120-1500 words after cleaning. ``kisisel``
needs at least 40 first-person verbs per 1,000 words, no code block and no how-to title; every other post
is ``blog``. At most 12 and 8 posts per author, picked by the hash of the path, never by how a post reads.
``oyku`` is a second human baseline: public-domain stories by Ömer Seyfettin (d. 1920) and Kenan Hulusi
Koray (d. 1943) and a novel by Sabahattin Ali (d. 1948), at most 30 texts per writer.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import html
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KAYNAKLAR = ROOT / "references" / "blog-kaynaklar.csv"
SUTUNLAR = ("kayit", "yazar", "depo", "commit", "yol", "tarih", "sozcuk", "sha256")
SINIR = "2022-11-30"
TAVAN = {"kisisel": 12, "blog": 8, "oyku": 30}
OYKULER = {"Mahoni789_miras-kenan-hulusi": r"content/docs/hikaye/(?!.*mukaddeme).*\.md$", "birtohum_sesli-klasikler": r"site/kitap/[^/]+/metin\.json$"}
W = re.compile(r"\w+(?:['’]\w+)?")
TURKCE = frozenset("ve bir bu için de da ile çok daha gibi ama ne o ben biz mı mi değil var yok kadar sonra olarak".split())
BIRINCI = re.compile(r"\w{2,}(?:[dt][ıiuü]m|yorum|yordum|m[ıiuü]ş[ıiuü]m|m[ıiuü]şt[ıiuü]m|[ae]c[ae]ğ[ıi]m|[dt][ıiuü]k|yoruz|yorduk|m[ıiuü]şt[ıiuü]k|"
                     r"[ae]c[ae]ğ[ıi]z|[ıiuüae]r[ıiuü]m|[ae]y[ıi]m|mal[ıi]y[ıi]m)$")
OGRETICI = re.compile(
    r"nasıl (?:yapıl|engellen|kullanıl|yazılımcı)|kurulum|çözüm|hatası|\bnedir|webiner|\bders[- ]?\d|öğreniyorum ders|formül|giriş$|kotlin|codeigniter|opendns|"
    r"usb flash|scikit|entity framework|\bwcf\b|\brust\b|missile command|tek fotoluk|hesabı|makale:|^iletişim|uzantıları|android galeri|red alert|bitcoin|crypto|"
    r"inner join|web api|logo renk|kampı|koçluğu eğitimi|başkan.dan|veri bilimci|film arşiv|edit top|online biletleme|sosyal girişimler|duymayanlar|"
    r"yazilimci olunur|hedeflerim|logoları|modern frontend")
# Tek kişinin blogu olmayan ya da yazıları elle yazılmış saymak için dayanağı bulunmayan depolar.
DISARIDA = frozenset("Mahoni789_miras-kenan-hulusi kuzey-yildizi_dergi evaktim_egitimvaktim.github.io-old AUCyberClub_website-repo gnometurk_gnomeorgtr "
                     "kubilaysabah_project_a yagizergil_ingilizce-hikaye-app trnsrt_ts mertnuhoglu_testnetlify13 mertnuhoglu_nuhogluvakfi01 kemalgencay_blog cortix_hsnclk "
                     "ambertide_hayaletliizmir birtohum_sesli-klasikler".split())


def tr_lower(text: str) -> str:
    return text.replace("I", "ı").replace("İ", "i").lower()


def coz(raw: bytes) -> str:
    for kod in ("utf-8", "cp1254"):
        try:
            return raw.decode(kod)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def ayir(text: str) -> tuple[str, str]:
    """Ön bilgi (YAML ya da TOML) ve gövde."""
    m = re.match(r"\s*(?:---|\+\+\+)\s*\n(.*?)\n(?:---|\+\+\+)\s*\n", text, re.S)
    return (m.group(1), text[m.end():]) if m else ("", text)


def temizle(t: str) -> str:
    """Markdown ve HTML'den düz paragraf metni: kod, tablo, alıntı, başlık ve bağlantı adresi atılır."""
    t = re.sub(r"```.*?```|~~~.*?~~~|<pre.*?</pre>|<code.*?</code>|\{%\s*highlight.*?endhighlight\s*%\}|<script.*?</script>|<style.*?</style>|"
               r"<iframe.*?</iframe>|<!--.*?-->|<figure.*?</figure>|<table.*?</table>", "\n", t, flags=re.S | re.I)
    t = re.sub(r"\{%.*?%\}|\{\{.*?\}\}|\{:.*?\}", " ", t, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)|!\[[^\]]*\]\[[^\]]*\]", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", t)
    t = re.sub(r"^\s*\[[^\]]+\]:\s.*$", "", t, flags=re.M)
    t = re.sub(r"<\s*(?:br|/p|/div|/li|/h\d)\s*/?>", "\n\n", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    satirlar = []
    for ham in t.split("\n"):
        s = ham.strip()
        if re.match(r"^(#{1,6}\s|>|\||={3,}|-{3,}|\*{3,}|import\s|export\s)", s):
            satirlar.append("")
            continue
        s = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", s)
        s = re.sub(r"\*\*|__|(?<!\w)[*_](?=\w)|(?<=\w)[*_](?!\w)|`", "", s)
        satirlar.append(re.sub(r"https?://\S+", "", s))
    t = re.sub(r"[ \t\u00a0]+", " ", "\n".join(satirlar))
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def oyku_metni(raw: bytes, yol: str) -> tuple[str, str]:
    """Yazar ve metin. Kenan Hulusi derlemesinin köşeli ayraç içi sözlük notları atılır."""
    if yol.endswith(".json"):
        d = json.loads(raw)
        yazar = "Sabahattin Ali" if "kurk-mantolu" in yol else str(d["yazar"])
        return yazar, "\n\n".join(" ".join(s["t"] for s in p) for p in d["paragraflar"])
    metin = temizle(ayir(coz(raw))[1])
    return "Kenan Hulusi Koray", re.sub(r"[ \t]+", " ", re.sub(r"\s*\[[^\]]{1,40}\]|\{[^}\n]*\}", "", metin)).strip()


def govde_metni(kayit: str, raw: bytes, yol: str) -> str:
    return oyku_metni(raw, yol)[1] if kayit == "oyku" else temizle(ayir(coz(raw))[1])


def tarih(on: str, ad: str) -> str:
    m = (re.search(r"^(?:date|pubDate|publishDate|published|publish_at|publishedAt|tarih)\s*[:=]\s*['\"]?(\d{4})-(\d{2})-(\d{2})", on, re.M | re.I)
         or re.search(r"(\d{4})[-.](\d{2})[-.](\d{2})", ad))
    return "-".join(m.groups()) if m else ""


def birinci_kisi(words: list[str]) -> float:
    return 1000 * sum(bool(BIRINCI.match(w)) for w in words) / max(1, len(words))


def sirala(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest(), 16)


def kunye(klon: Path) -> tuple[str, str]:
    sor = lambda *args: subprocess.run(["git", "-C", str(klon), *args], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
    return re.sub(r"^https://github\.com/|\.git$", "", sor("remote", "get-url", "origin")), sor("rev-parse", "HEAD")


def sec(klonlar: Path) -> list[dict[str, str]]:
    aday: dict[tuple[str, str], list[dict[str, str]]] = collections.defaultdict(list)
    for ad, kalip in OYKULER.items():
        klon = klonlar / ad
        depo, commit = kunye(klon)
        for path in sorted(p for p in klon.rglob("*") if p.is_file() and re.match(kalip, p.relative_to(klon).as_posix())):
            raw, yol = path.read_bytes(), path.relative_to(klon).as_posix()
            yazar, metin = oyku_metni(raw, yol)
            n = len(W.findall(metin))
            if n >= 250:
                aday[("oyku", yazar)].append({"kayit": "oyku", "yazar": yazar, "depo": depo, "commit": commit, "yol": yol, "tarih": "", "sozcuk": str(n), "sha256": hashlib.sha256(raw).hexdigest()})
    for klon in sorted(p for p in klonlar.iterdir() if (p / ".git").exists() and p.name not in DISARIDA):
        depo, commit = kunye(klon)
        gorulen: set[str] = set()
        for path in sorted(klon.rglob("*")):
            if path.suffix.lower() not in (".md", ".markdown", ".mdx") or not path.is_file() or path.is_symlink():
                continue
            raw = path.read_bytes()
            on, govde = ayir(coz(raw))
            gun = tarih(on, path.name)
            if not gun or gun >= SINIR:
                continue
            words = W.findall(tr_lower(temizle(govde)))
            if not 120 <= len(words) <= 1500 or sum(w in TURKCE for w in words) / len(words) < 0.07:
                continue
            iz = hashlib.sha256(" ".join(words).encode()).hexdigest()
            if iz in gorulen:
                continue
            gorulen.add(iz)
            baslik = re.search(r"^title\s*[:=]\s*(.+)$", on, re.M)
            kodlu = re.search(r"```|<pre|<code|\{%\s*highlight", govde)
            kisisel = birinci_kisi(words) >= 40 and not kodlu and not OGRETICI.search(tr_lower(baslik.group(1).strip(" \"'")) if baslik else "")
            yol = path.relative_to(klon).as_posix()
            aday[("kisisel" if kisisel else "blog", depo)].append({
                "kayit": "kisisel" if kisisel else "blog", "yazar": depo.split("/")[0], "depo": depo, "commit": commit, "yol": yol, "tarih": gun, "sozcuk": str(len(words)),
                "sha256": hashlib.sha256(raw).hexdigest()})
    found = []
    for (kayit, _depo), rows in sorted(aday.items()):
        found += sorted(rows, key=lambda r: sirala(r["yol"]))[:TAVAN[kayit]]
    return sorted(found, key=lambda r: (r["kayit"], r["yazar"], r["yol"]))


def getir(row: dict[str, str], yerel: Path | None) -> bytes:
    if yerel:
        return (yerel / row["depo"].replace("/", "_") / row["yol"]).read_bytes()
    url = f"https://raw.githubusercontent.com/{row['depo']}/{row['commit']}/{urllib.parse.quote(row['yol'])}"
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def indir(hedef: Path, yerel: Path | None) -> int:
    hedef.mkdir(parents=True, exist_ok=True)
    with KAYNAKLAR.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    eksik = 0
    with (hedef / "manifest.tsv").open("w", encoding="utf-8", newline="") as handle:
        handle.write("path\tregister\tauthor\tdate\tsha256\n")
        for i, row in enumerate(rows, 1):
            try:
                raw = getir(row, yerel)
            except OSError as error:
                print(f"alınamadı: {row['depo']}/{row['yol']}: {error}", file=sys.stderr)
                eksik += 1
                continue
            if hashlib.sha256(raw).hexdigest() != row["sha256"]:
                print(f"özet tutmuyor, atlandı: {row['depo']}/{row['yol']}", file=sys.stderr)
                eksik += 1
                continue
            ad = f"{row['kayit']}-{i:04d}.txt"
            (hedef / ad).write_text(govde_metni(row["kayit"], raw, row["yol"]) + "\n", encoding="utf-8", newline="\n")
            handle.write(f"{ad}\t{row['kayit']}\t{row['yazar']}\t{row['tarih']}\t{row['sha256']}\n")
    print(f"{len(rows) - eksik} yazı hazır, {eksik} yazı alınamadı: {hedef}")
    return 0


def self_test() -> None:
    on, govde = ayir("---\ntitle: Deneme\ndate: 2014-05-09 10:00\n---\n\n# Başlık\n\nİlk [yazı](http://a.b) **burada**.\n\n```py\nx=1\n```\n\n> alıntı\n\n- madde bir\n")
    assert tarih(on, "x.md") == "2014-05-09" and tarih("", "2011-01-02-a.md") == "2011-01-02" and tarih("", "a.md") == ""
    assert temizle(govde) == "İlk yazı burada.\n\nmadde bir", repr(temizle(govde))
    assert birinci_kisi("eve gittim ve bunu yazdım".split()) == 400
    assert OGRETICI.search("sql nedir") and not OGRETICI.search("bayramda dayak yemek")
    with KAYNAKLAR.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows and tuple(rows[0]) == SUTUNLAR
    assert all((r["tarih"] < SINIR if r["kayit"] != "oyku" else not r["tarih"]) and len(r["sha256"]) == 64 and len(r["commit"]) == 40 for r in rows)
    for kayit, tavan in TAVAN.items():
        assert max(collections.Counter(r["yazar"] for r in rows if r["kayit"] == kayit).values()) <= tavan
    print(f"Blog derlemi öz sınaması geçti ({len(rows)} yazı, {len({r['yazar'] for r in rows})} yazar).")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("Usage:")[0], epilog=(__doc__ or "").split("Usage:")[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="komut")
    p = sub.add_parser("indir")
    p.add_argument("hedef", type=Path)
    p.add_argument("--yerel", type=Path)
    p = sub.add_parser("sec")
    p.add_argument("klonlar", type=Path)
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if a.komut == "indir":
        return indir(a.hedef, a.yerel)
    if a.komut == "sec":
        rows = sec(a.klonlar)
        with KAYNAKLAR.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, SUTUNLAR, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        for kayit in TAVAN:
            group = [r for r in rows if r["kayit"] == kayit]
            print(kayit, len(group), "yazı", len({r["yazar"] for r in group}), "yazar")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
