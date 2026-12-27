"""Koşut tez derlemini fast_align girdisine çevirir ve öbek çıkarımı için Türkçe simge etiketlerini yazar.
girdi.txt : İngilizce tekil gövde ||| Türkçe madde
etiket.txt: simge başına  iç yüzey \\x01 son biçim(+ = 3. kişi iyeliği) \\x01 izin (1 başta, 2 sonda, 4 içeride, 8 ad: tamlama iyeliğini taşır)"""
import yol
import re,sys
TK=re.compile(r"[a-z][a-z'\-]*[a-z]|[a-z]|\d+(?:[.,]\d+)*|[^\sa-z0-9]")
def kok(w):
    if len(w)>4 and w.endswith('ies'): return w[:-3]+'y'
    if len(w)>4 and re.search(r'(ss|sh|ch|x|z|cus)es$',w): return w[:-2]
    if len(w)>3 and w.endswith('s') and not re.search(r'(ss|us|is|ics)$',w): return w[:-1]
    return w
def lowen(t): return t.replace('İ','i').lower().replace('i̇','i').replace('ı','i').replace('’',"'")
DUR_TR=set('bu şu o bir ve ile için gibi kadar daha her tüm bütün bazı diğer olarak ise de da ki mi ya veya ama ancak fakat göre üzere sonra önce arasında olan olup oldu olmak etmek edilmek yapmak yapılmak kendi hem ne böyle şöyle öyle birlikte beri dek değin ait dair karşı rağmen dolayı ötürü başka çok az en'.split())
BASTA=set('en çok az öz ön yarı birden'.split())
BAG=set('ama ancak fakat lakin oysa ayrıca üstelik zira çünkü nitekim yalnız halbuki dolayısıyla böylece böylelikle örneğin mesela özellikle genellikle ise'.split())
ONEK={'ölçü','şekil','biçim','oran','derece','düzey','yön','yol','taraf','an'}
def etiket(m,t,f,w):
    """(iç, son, izin)"""
    if t in '.?' or not re.search(r'[a-zçğıöşüâîû]',w): return w,m,0
    if t=='V':
        on,_,hal=f.partition('='); ad=f.split('@')[1].rstrip('!') if '@' in f else ''
        cekim=f.endswith('!')
        if ad:
            h=hal[:2]; return w,ad+('+' if h[1:2] in '36' and h[1:2] else ''),7|(8 if h[:1] in 'ng' else 0)
        if cekim: return w,m,3 if m not in DUR_TR else 0       # çekimli eylem yalnız tek başına ya da öbek sonunda
        if any(c in on for c in 'ysr') and (not hal or hal[:2]=='n0'): return w,w,7 if m not in('olmak','etmek','yapmak') or 'O' in on else 6
        if 'k' in on and (not hal or hal[:2] in('n0','')): return w,m,3 if m not in DUR_TR else 2
        return w,m,3 if m not in DUR_TR else 0
    if m in BAG: return w,m,3
    if m in DUR_TR or t in 'CPQTRJ':
        if m in BASTA: return w,m,5
        return w,m,4 if m=='ve' else 0
    if t in 'NE':
        h=f[:2]; cog='c' in f
        if m in ONEK and f[:2] in('l0','i0','b0'): return w,w,6
        return w,m+('+' if h[1:2] in('3','6') else ''),7|(8 if h[:1] in 'ng' else 0)
    if t=='A': return w,m+('' if f[1:2] not in('3','6') else '+'),7
    if t=='D': return w,m,7
    if t=='M': return w,m,5
    return w,m,0
if __name__=='__main__':
    n=0; T='\x01'
    with open(yol.HAM+'/v3/yok_ac/yok.en',encoding='utf-8',errors='replace') as E, open('cozum/tez.txt',encoding='utf-8') as C, open('cozum/tez_yuzey.txt',encoding='utf-8') as Y, open('hiza/girdi.txt','w',encoding='utf-8') as o, open('hiza/etiket.txt','w',encoding='utf-8') as et, open('hiza/no.txt','w') as nn:
        for i,(e,t,y) in enumerate(zip(E,C,Y)):
            ew=[kok(w) for w in TK.findall(lowen(e))]; X=t.split(); W=y.split()
            if len(X)!=len(W) or not(3<=len(ew)<=70 and 3<=len(X)<=60) or not 0.4<len(ew)/len(X)<3.2: continue
            tw=[];ee=[]
            for x,w in zip(X,W):
                p=x.split('|')
                if len(p)<3: tw.append(w); ee.append(w+T+w+T+'0'); continue
                m,tt,f=p[0],p[1],'|'.join(p[2:])
                h=m
                if tt=='V' and '@' in f: h=f.split('@')[1].rstrip('!') or m
                a,b,z=etiket(m,tt,f,w); tw.append(h or w); ee.append(f'{a}{T}{b or a}{T}{z}')
            o.write(' '.join(ew)+' ||| '+' '.join(tw)+'\n'); et.write(' '.join(ee)+'\n'); nn.write(f'{i}\n'); n+=1
    print(n,'cümle')
