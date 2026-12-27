import yol
import sys,pickle,re
import sozluk as s
BEL=pickle.load(open(yol.IS+'/belirtec.pkl','rb')); n=lambda w: sum(BEL.get(w,(0,0)))
KOK=s.kok_ozellikleri()
E=[m for m,(t,o) in KOK.items() if s.eylem_mi(m)]+[m for m,r in s.dizin_madde().items() if m not in KOK and s.eylem_mi(m)]
AR=[a for _x,a in s.EYLEM_CEKIMI]
def f(m,oz=None):
    if oz is None: return [s.eylem_cek(m,a) for a in AR]
    ek=m not in KOK; t,a0=KOK.setdefault(m,({'eylem'},set())); KOK[m]=(t,oz)
    try: return [s.eylem_cek(m,a) for a in AR]
    finally:
        if ek: del KOK[m]
        else: KOK[m]=(t,a0)
top=gor=0; bad=[]
MAD=set(s.dizin_madde())|set(KOK)
for m in E:
    a=f(m); top+=len(a); gor+=sum(n(x)>0 for x in a); oz=KOK.get(m,(0,set()))[1]
    for ad,o in (('yumuşama',oz^{'yumuşama'}),('ince',oz^{'ince ek'}),('-Ar',oz^{'geniş zaman -Ar'})):
        if ad=='yumuşama' and m[-4]!='t': continue
        b=f(m,o); q=[(x,y) for x,y in zip(a,b) if x!=y and y not in MAD and not any(k!=m and s.frekans(k)>=2 for k,_e in s.cozumle(y,8))]
        x,y=sum(n(i) for i,_ in q),sum(n(j) for _,j in q)
        if y>=4 and y>x: bad.append((y,x,m,ad,[(i,n(i),j,n(j)) for i,j in q if n(j)][:4]))
bad.sort(reverse=True); print(len(E),'eylem;',top,'biçim, derlemde görülen',gor); print(len(bad)); [print(*x) for x in bad[:60]]
# kural dışı kalan gövde: derlemde sık olup hiçbir biçimi bulunmayanlar
yok=[(n(m),m) for m in E if n(m)>=5 and not any(n(x) for x in f(m)[:12])]; print('hiç görülmeyen',sorted(yok,reverse=True)[:40])
