"""Tersine türetme: sözcüğün olası (taban, ek) çözümleri; her aday ileri doğru yeniden üretilerek doğrulanır."""
import yol
import sys,re,csv,collections
from motor import *
from sozluk_birlik import evren,govde
EK=[x for x in csv.DictReader(open(yol.ELLE+'/ekler_elle.csv'))]
for x in EK:
    x['tb']=set(x['taban'].split('; ')); x['sn']=set(x['sonuc'].split('; '))
GERI={'ğ':'kg','b':'p','c':'ç','d':'t','g':'k'}
def yuzeyler(ark):
    """arketipin bütün alomorfları"""
    ark=ark.replace('(X)r','(A)r|(I)r')
    out=set()
    for a in ark.split('|'):
        m=re.match(r'\((\w)\)(.*)',a); B=[m.group(2),m.group(1)+m.group(2)] if m else [a]
        for b in B:
            P=['']
            for c in b:
                sec={'A':'ae','I':'ıiuü','D':'dt','C':'cç','G':'gk'}.get(c,c); P=[p+q for p in P for q in sec]
            out|=set(P)
    return out
for x in EK: x['yz']=sorted(yuzeyler(x['arketip']) | ({'ç'} if x['id']=='(I)nç' else set()) | ({'tı','ti','tu','tü'} if x['id']=='(I)ntI' else set()) | ({'l'} if x['id']=='eylem-(A)l' else set()),key=len,reverse=True)
L=evren(); EYL={govde(w) for w,x in L.items() if 'eylem' in x['tur'] and re.search('m[ae]k$',w)}
AD={w:x['tur']-{'eylem'} for w,x in L.items() if x['tur']-{'eylem'}}
def coz(w,tur):
    """w: ad/sıfat maddesi ya da eylem gövdesi; tur: 'eylem' ya da ad soylu türler kümesi."""
    out=[]
    for x in EK:
        if ('eylem' in x['sn'])!=(tur=='eylem'): continue
        ey='eylem' in x['tb']
        for y in x['yz']:
            if not w.endswith(y) or len(w)-len(y)<1: continue
            b=w[:-len(y)]; aday={b}
            if b[-1] in GERI: aday|={b[:-1]+c for c in GERI[b[-1]]}
            if len(b)>=2 and b[-1] not in U and b[-2] not in U:   # ünlü düşmesi: ayr → ayır, akl → akıl, ikizleşme: hakk → hak
                aday|={b[:-1]+v+b[-1] for v in 'ıiuü'}
                if b[-1]==b[-2]: aday.add(b[:-1])
            if x['id'] in('CIk','eylem-(A)l'): aday|={b+'k'}
            aday|={a.replace('e','i') for a in ()}
            for a in aday:
                if ey and a in EYL and a!=w:
                    if turet(a,x['arketip'],True,bool(x['govde']),False,x['id'])==w: out.append((a+'-',x['id']))
                if x['tb']-{'eylem'} and a in AD and a!=w:
                    T=AD[a]
                    if not ({'ad','sıfat','sayı','belirteç','ünlem','adıl','yansıma'}&x['tb']&T or 'ad' in x['tb'] and T&{'ad','sıfat','adıl','sayı'}): continue
                    if x['tb']=={'sayı'} and 'sayı' not in T and a not in('çok',): continue
                    if x['id'] in('CIk','eylem-(A)l') and a.endswith('k') and 'sıfat' in T:
                        if turet(a,x['arketip'],False,False,True,x['id'])==w: out.append((a,x['id'])); continue
                    if turet(a,x['arketip'],False,False,False,x['id'])==w: out.append((a,x['id']))
                    elif x['id'] in('sAl','lI','sIz','CI','lIk') and re.search('[ıiuü]$',a) and 'birleşik iyelik' in s.kok_ozellikleri().get(a,(0,set()))[1]:
                        g=re.sub(r's?[ıiuü]$','',a); g={'ğ':g[:-1]+'k','b':g[:-1]+'p','c':g[:-1]+'ç'}.get(g[-1],g)
                        if turet(g,x['arketip'],False,False,False,x['id'])==w: out.append((a,x['id']))
    return sorted(set(out))
if __name__=='__main__':
    for w,t in [('kararlı','ad'),('yakınsak','ad'),('gözlem','ad'),('ölçüm','ad'),('basınç','ad'),('dolaşık','ad'),('yörünge','ad'),('uydu','ad'),('mutfak','ad'),('balık','ad'),('sayısal','ad'),('sayısallaş','eylem'),('yakınsa','eylem'),('sözdizimsel','ad'),('yerçekimsel','ad'),('parçacık','ad'),('kısal','eylem'),('ayrım','ad'),('iletken','ad'),('geçirgen','ad'),('çokgen','ad'),('özdeş','ad'),('bağıntı','ad'),('beklenti','ad'),('girdi','ad'),('eğri','ad')]: print(w,coz(w,t))
