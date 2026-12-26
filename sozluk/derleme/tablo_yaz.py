"""Küçük yazıcı: tsv.gz tabloyu yazar (bellek gerektirmez)."""
import yol
import sys,gzip
import sozluk as S
ABC='abcçdefgğhıijklmnoöprsştuüvyz'
def tr_sira(s): return [(ABC.find(c) if c in ABC else 40+ord(c)%60) for c in S.tr_lower(s).translate(str.maketrans('âîû','aiu'))]
def yaz(ad,bas,rows,kok=None):
    m='\t'.join(bas)+'\n'+''.join('\t'.join(str(x) for x in r)+'\n' for r in rows)
    b=gzip.compress(m.encode('utf-8'),9,mtime=0); ((kok or S.VERI)/ad).write_bytes(b); print(ad,len(rows),'satır',round(len(b)/1024),'KB')
