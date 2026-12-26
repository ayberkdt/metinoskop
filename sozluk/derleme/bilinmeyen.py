"""Çözümleyicinin tanımadığı Türkçe sözcükler: gövde tahmini. Çıktı: bilinmeyen.json (yüzey → [gövde, iyelik mi])"""
import yol
import collections,re,json,sys
import sozluk as S
B=collections.Counter(); n=top=0
with open('cozum/tez.txt',encoding='utf-8') as C:
    for l in C:
        for x in l.split():
            top+=1
            if x.endswith('|?|') or '|?|' in x:
                w=x.split('|?|')[0]
                if re.fullmatch(r"[a-zçğıöşüâîû][a-zçğıöşüâîû\-]{2,}(?:'[a-zçğıöşü]+)?",w): B[w]+=1; n+=1
print(top,n,len(B),f'%{100*n/top:.2f}'); print(B.most_common(60))
print([ (w,c) for w,c in B.items() if w.startswith(('pertürb','mikrodenetle','validasyon','diferansiye'))][:30])
U='aeıioöuüâîû'; IYE=re.compile(r"(?:l[ae]r)?(?:s?[ıiuü])(?:n(?:[ıiuü]n?|[ae]|d[ae]n?|[cç][ae])|yl[ae])?$")
SER={'b':'p','c':'ç','d':'t','ğ':'k'}; G={}
for w,c in B.items():
    y=w.split("'")[0]
    if "'" in w: G[w]=(y,False); continue
    en=None
    for i in range(3,len(w)+1):
        g,ek=w[:i],w[i:]
        if not S.hece(g): continue
        for h in {g,g[:-1]+SER.get(g[-1],g[-1])}:
            if B.get(h,0)>=3 and (not ek or S.AD_RE.fullmatch(ek)) and (h==g or ek[:1] in U):
                p=B[h]*(1.0 if ek else 0.8)
                if en is None or p>en[0]*3: en=(p,h,ek)
    if en: G[w]=(en[1],bool(IYE.fullmatch(en[2])) if en[2] else False)
    elif c>=3: G[w]=(w,False)
json.dump(G,open('bilinmeyen.json','w'),ensure_ascii=False); print(len(G))
for w in 'pertürbasyon pertürbasyonların pertürbasyonu pertürbasyonunun mikrodenetleyici mikrodenetleyicili hidrojellerin nanopartikülleri'.split(): print(w,G.get(w),B.get(w))
