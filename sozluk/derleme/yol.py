"""Derleme betiklerinin ortak yolları. METINOSKOP_HAM indirilen kaynakları, METINOSKOP_IS ara dosyaları tutar."""
import os
import sys
from pathlib import Path

DEPO = Path(__file__).resolve().parents[2]
ELLE = str(Path(__file__).resolve().parent / "elle")
HAM = os.environ.get("METINOSKOP_HAM", str(Path.home() / "metinoskop-ham"))
IS = os.environ.get("METINOSKOP_IS", str(Path.home() / "metinoskop-derleme"))
os.environ["METINOSKOP_SOZLUK"] = os.path.join(IS, "yerel-yok")  # kişisel terim listesi derlemeye karışmaz
for alt in ("derlem", "cozum", "hiza", "tablo", "ai"):
    os.makedirs(os.path.join(IS, alt), exist_ok=True)
sys.path[:0] = [str(Path(__file__).resolve().parent), str(DEPO / "scripts")]
os.chdir(IS)  # betikler ara dosyaları göreli adla açar
