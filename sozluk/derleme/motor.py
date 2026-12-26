"""Yeni türetme motoru denemesi: kalıplar terimlerden sayılır, sıra olasılıkla verilir."""
import yol
import sys,collections,math,random; import sozluk as S,turetim as T,kullanim as K
ETT={'DIr','t','(I)r','(A)r2'}; CAT={'çatı-(I)l','çatı-(I)n'}
TAMAM={'öğren':'öğret','gör':'göster','gel':'getir','git':'götür','kalk':'kaldır'}
ag=T.ag(); IST={r['eylem']:r for r in S.tablo('istem.tsv.gz')}
def son_ek(m):
    z=T.yapi(m); return z[0]['ek'] if z else ''
def gecis(e):
    r=IST.get(e)
    if r and int(r['sayi'])>=40: return 'geçişli' if float(r['belirtme'] or 0)>=.08 else 'geçişsiz'
    ek=son_ek(e)
    if ek in ETT|{'lAştIr','lA'}: return 'geçişli'
    if ek in CAT|{'lAş','lAn','(I)ş','sA','eylem-(A)l','(A)r'}: return 'geçişsiz'
    return ''
AD_EK={'lI','sIz','sAl','CIk','sI','gil'}
def sinif(m,turler):
    """eylem → geçişli/geçişsiz/'' ; ad ; sıfat. İkisi birden olan sözcükte ad ekleriyle kullanılma payına bakılır."""
    if 'eylem' in turler: return gecis(m)
    if turler=={'sıfat'}: return 'sıfat'
    if 'sıfat' in turler:
        n=sum(int(r['sayi'] or 0) for r in T.cocuklar().get(m,()) if r['ek'] in AD_EK and r['taban']==m); t=T.sayi(m) or 1
        return 'ad' if n/t>=.004 else 'sıfat'
    return 'ad'
def norm(ekler):
    out=[]
    for e in ekler:
        e='ettirgen' if e in ETT else 'çatı' if e in CAT else e
        if e=='ettirgen' and out and out[-1]=='lAş': out[-1]='lAştIr'
        else: out.append(e)
    return tuple(out)
def terimler():
    gor={}
    for r in S.tablo('terimler.tsv.gz'):
        w=r['tr']; n=int(r['tez'] or 0)+3*int(r['makale'] or 0)
        if ' ' in w or w not in ag: continue
        gor[w]=gor.get(w,0)+n
    return {w:n for w,n in gor.items() if n>=3}
def turler(m): return T.taban_coz(m)[2]
def ornekler():
    out=[]
    for w,n in terimler().items():
        z=T.yapi(w); ekler=[]
        for a in z[:4]:
            if a['ek']=='+': break
            ekler.insert(0,a['ek']); t=a['taban']
            if ' ' in t: break
            out.append((w,t,sinif(t,turler(t)),norm(ekler),son_ek(t)))
    return out
if __name__=='__main__':
    O=ornekler(); print(len(O)); C=collections.Counter((c,k) for _w,_t,c,k,_e in O)
    for c in ('geçişli','geçişsiz','','ad','sıfat'):
        v=[(n,'+'.join(k)) for (cc,k),n in C.items() if cc==c]; v.sort(reverse=True); print('##',c or '?',sum(n for n,_ in v),' '.join(f'{k}:{n}' for n,k in v if n>=4))
