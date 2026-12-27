"""tamlama.csv: iki sözcüklü terimlerde baş sözcük iyelik alıyor mu? Tamlayanın türüne, İngilizcesinin son ekine ve başın -mA'lı olup olmadığına göre sayım. `Z` satırları zincirin içindeki tamlamanın ekidir. Yanında `tamla`nın geriye dönük sınaması."""
import yol
import sys,collections,csv,re,random
import sozluk as S,turetim as T
en=T.terim_dizini()[0]
def cift():
    for e,rs in en.items():
        if len(e.split())!=2: continue
        rows=[r for r in rs if T.kanit(r)[0]>=4 and len(r['tr'].split())==2]
        if rows: yield e,rows
def say():
    C=collections.Counter()
    for e,rows in cift():
        a,b=e.split(); x,y=max(rows,key=T.kanit)['tr'].split()
        for q in sorted({r['tr'] for r in en.get(b,()) if ' ' not in r['tr']}):
            i=0 if y==q else 1 if y==T.iyelikli(q) else None
            if i is None: continue
            t,m='yok','mA' if re.search(r'm[ae]$',q) and q in T.ag() else '-'; t=T.niteleme_turu(x)
            for k in ((t,'*','*'),(t,'*',m),(t,T.en_sonek(a),m)): C[k,i]+=1
            break
    # üç sözcüklüde ilk iki sözcük kendi başına tamlamaysa içteki iyelik eki duruyor mu: `tedarik zinciri yönetimi`, `kalite kontrol sistemi`
    for e,rs in en.items():
        w=e.split()
        if len(w)!=3: continue
        for r in rs:
            t=r['tr'].split()
            if len(t)!=3 or T.kanit(r)[0]<3: continue
            for q in en.get(' '.join(w[:2]),()):
                u=q['tr'].split()
                if len(u)!=2 or u[0]!=t[0] or not (k:=T.yalin_bas(u[1])) or t[1] not in (u[1],k): continue
                for z in (('Z','*','*'),('Z','*',k)): C[z,int(t[1]==u[1])]+=1
                break
    K=sorted({k for k,_i in C}); sira={x:i for i,x in enumerate('SABsaZ')}; K.sort(key=lambda k:(sira[k[0]],k[1]!='*',k[2]!='*',-(C[k,0]+C[k,1]),k))
    with open(S.VERI/'tamlama.csv','w',encoding='utf-8',newline='') as h:
        c=csv.writer(h,lineterminator='\n'); c.writerow(('tur','en_sonek','bas','iyelik','yalin'))
        for k in K:
            if k[2]=='*' and k[1]=='*' or C[k,0]+C[k,1]>=3: c.writerow((*k,C[k,1],C[k,0]))
    print(len(K),'satır',{k[0]:(C[k,1],C[k,0]) for k in K if k[1]=='*' and k[2]=='*'})
def sina(n_soz,adet,esdizimle):
    D=[(e,{r['tr'] for r in rs if T.kanit(r)[0]>=4}) for e,rs in en.items() if len(e.split())==n_soz and any(T.kanit(r)[0]>=4 for r in rs)]
    random.seed(1); D=random.sample(D,min(adet,len(D))); s=collections.Counter()
    for e,hedef in D:
        R=[x['bicim'] for x in T.tamla(e,e,esdizimle)]; i=next((i for i,b in enumerate(R) if b in hedef),None)
        for q in (1,3,5,10): s[q]+= i is not None and i<q
    return f'{n_soz} sözcüklü {len(D)} terim, eşdizim {"açık" if esdizimle else "kapalı"}: '+' '.join(f'ilk{q} %{100*s[q]/len(D):.1f}' for q in (1,3,5,10))
if __name__=='__main__':
    if '--sina' in sys.argv:
        for n in (2,3):
            for e in (False,True): print(sina(n,6000,e))
    else: say()
