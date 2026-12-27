"""Çözümlenmiş derlemden sayımlar: madde sıklığı, ad–eylem, sıfat–ad, ad–ad, belirteç–eylem/sıfat, eylem istemi.

Her birliktelik için tür tür sayımın yanında kanıtın biçimi de tutulur: kaç ayrı belgede geçtiği, eylemin adlaşmış (`-mA`, `-Iş`) ve
edilgen payı, adın iyelik eki taşıyıp taşımadığı (`hoşuna gitmek`), bu ekin tamlamadan gelip gelmediği, önündeki `bir` (`bir araya gelmek`). Tablo bu bilgiyle kurulur (tablo_kullanim.py)."""
import yol
import collections,pickle,re,sys,time
G=['akademik','haber','blog','yorum','mizah','ansiklopedi','edebiyat','teknik','hukuk']
ONEK={'ölçü','şekil','biçim','oran','derece','düzey'}  # önemli ölçüde, hızlı bir şekilde
GEC={'de','da','mi','bile','dahi','ki'}
import sys as _s
_s.path.insert(0,str(yol.DEPO/"scripts"))
import sozluk as _z
_SZ={r['madde'] for r in _z.tablo('turkce.tsv.gz') if r['tur']=='eylem'}|{r['kok'] for r in _z.tablo('kokler.tsv.gz') if r['tur']=='eylem'}
_KK=_z.kok_ozellikleri(); _AD=lambda w: w in _KK and bool(_KK[w][0]&{'ad','sıfat'})
# Eylemi nitelemeyen belirteç: derece, söylem, zaman çerçevesi ve gösterme sözcükleri
SOYLEM=set('en daha pek bence belki sanki aslında zaten artık henüz hâlâ hala yine gene ayrıca üstelik hatta özellikle genellikle genelde sadece yalnızca yalnız ancak neredeyse adeta âdeta işte nitekim örneğin mesela dolayısıyla böylece böylelikle öylece öyle böyle şöyle nasıl niye niçin neden nerede asla hiç mutlaka kesinlikle elbette tabii herhâlde herhalde galiba muhtemelen maalesef ne bir hem çok az biraz oldukça gayet son bugün dün yarın sonra önce şimdi keşke meğer gerçekten hakikaten bilhassa bizzat ilk ikinci tekrar halen hâlen hâlihazırda bazen kimi bugüne burada orada şurada buraya oraya nereye nereden buradan oradan ta ise bile dahi sonunda başta boyuna ihtimal falan filan vesaire beraberinde bile hep'.split())
GOSTEREN=set('hangi aynı benzer bu şu o böyle başka diğer öteki ilk son bir hiçbir her'.split())  # benzer şekilde, hangi düzeyde: tarz bildirmez
# Tümleç alan sıfat yalnız tümleciyle anlamlıdır (X'e dayalı model): tek başına ad niteledi sayılmaz
TUMLECLI=set('dayalı yönelik ilişkin ilgili ait bağlı özgü dair sahip mensup ibaret karşın istinaden müteakip'.split())
LI=re.compile(r'l[ıiuü]$'); OCR=re.compile(r'(\w{2,})l([ae])n$'); OCR2=re.compile(r'(\w{2,})l([ae])nn([ıiuü]n?|[ae]|[dt][ae]n?)$')
_K=None
def kalip(G,yol='cozum'):
    c=collections.Counter()
    for g in G:
        for l in open(f'{yol}/{g}.txt',encoding='utf-8'):
            for x in l.split():
                p=x.split('|')
                if len(p)>=3 and p[1]=='V': c[p[0],'E' in p[2].split('=')[0]]+=1
    out={}
    for v in {k for k,_ in c}:
        e,a=c[v,True],c[v,False]
        if e<20 or e/(e+a)<0.80: continue
        g=v[:-3]; son=g[-1]; U='aeıioöuü'; u=[q for q in g if q in U][-1]
        i={'a':'ı','ı':'ı','e':'i','i':'i','o':'u','u':'u','ö':'ü','ü':'ü'}[u]
        y=(g+'n' if son in U else g+i+('n' if son=='l' else 'l'))+v[-3:]
        if y in _SZ: out[v]=y
    return out
# Çözümleyicinin iyelik sandığı sözcükler: `satın` almak, bunun `aksine`, `medyan`, `Hasan`
YANLIS={('satı','2'):('satın','D',''),('medya','2'):('medyan','N','n0'),('hasa','2'):('hasan','E','n0'),('de','2'):('den','?',''),('akis','3'):('aksine','P','')}
def coz(x):
    p=x.split('|')
    if len(p)<3: return (x,'?','')
    t=(p[0],p[1],'|'.join(p[2:]))
    return YANLIS.get((t[0],t[2][1:2]),t) if t[1]=='N' and t[0] in('satı','medya','hasa','de','akis') and (t[0]!='akis' or t[2][:1]=='d') else t
_ON={}
def onar(t,w):
    """Tez özetlerinin tarama hatası: `ları` → `lan`. `sonuçlan`, `gruplannda` → sonuç, grup (çoğul, iyelikli)."""
    k=(w,t)
    if k in _ON: return _ON[k]
    r=None
    if t[1]=='V' and t[2] in('!','E!') and (m:=OCR.fullmatch(w)) and _AD(m.group(1)): r=(m.group(1),'N','n3c')
    elif t[1]=='?' and (m:=OCR2.fullmatch(w)) and _AD(m.group(1)): e=m.group(3); r=(m.group(1),'N',{'a':'d','e':'d'}.get(e,('b' if e[-1]=='n' else 'l') if e[0] in 'dt' else 'g' if e[-1]=='n' else 'a')+'3c')
    _ON[k]=r or t
    return _ON[k]
def satirlar(g,yol):
    """Belge numarası ve çözümlenmiş satır. Tez ve makale özetinde satır bir belgedir, ötekilerde paragraf: sekiz paragraf bir belge sayılır."""
    tek=g in('tez','akademik')
    if g=='tez':
        with open(f'{yol}/tez.txt',encoding='utf-8') as a, open(f'{yol}/tez_yuzey.txt',encoding='utf-8') as b:
            for i,(l,y) in enumerate(zip(a,b)): yield i,[onar(coz(x),w) for x,w in zip(l.split(),y.split())]
    else:
        for i,l in enumerate(open(f'{yol}/{g}.txt',encoding='utf-8')): yield (i if tek else i//8),[coz(x) for x in l.split()]
YERSEL=set('el orta ara geri karşı iç ön'.split())
def say(G,yol='cozum',K=None):
    ng=len(G); bos=lambda: [0]*ng+[0,-1,0,0,0,0,0,0]
    F=collections.defaultdict(lambda:[0]*ng); NV=collections.defaultdict(bos); AN=collections.defaultdict(bos); NN=collections.defaultdict(bos); DV=collections.defaultdict(bos); DA=collections.defaultdict(bos); IS=collections.defaultdict(lambda:[0]*ng); top=[0]*ng
    B,SN,AS,ED,IY,SH,BL,BR=range(ng,ng+8)
    K=kalip([g for g in G if g!='akademik'],yol) if K is None else K; print('kalıplaşmış çatı',len(K),dict(list(K.items())[:40]))
    for gi,g in enumerate(G):
        def ekle(D,k):
            r=D[k]; r[gi]+=1
            if r[SN]!=dk: r[SN]=dk; r[B]+=1
            return r
        for di,T in satirlar(g,yol):
            dk=di*16+gi; n=len(T)
            T=[(K[m],t,f.replace('E','',1)) if t=='V' and m in K and 'E' in f.split('=')[0] else (m,t,f) for m,t,f in T]
            for i,(m,t,f) in enumerate(T):
                if t in '.?': continue
                top[gi]+=1
                ad=None
                if t=='V':
                    F[m,'V'][gi]+=1
                    if '@' in f: ad=f.split('@')[1].rstrip('!'); F[ad,'N'][gi]+=1; h=f.split('=')[1][:2] if '=' in f else 'n0'
                elif t in 'NADEPRMCTU': F[m,t][gi]+=1
                if t in 'NE': ad,h=m,f[:2]
                # sıfat + ad, ad + ad
                if ad and t!='E':
                    j=i-1
                    if j>=0 and T[j][0]=='bir': j-=1
                    ic=h=='n0' and i+1<n and T[i+1][1]=='N' and T[i+1][2][1:2]=='3'  # kabuklu [deniz canlısı]: sıfat başı niteler
                    if j>=0:
                        a=T[j]
                        if a[1]=='A' and a[2][:2]=='n0' and '!' not in a[2]:
                            o=T[j-1] if j>0 else ('','.','')
                            if a[0] in TUMLECLI or o[1] in 'NE' and o[2][:1] in 'dbi' and o[2][:1] or o[1]=='N' and o[2][:2]=='n3' or LI.search(a[0]) and o[1] in 'NMA' and o[2][:2] in('n0','') or ic: pass  # X'e dayalı, bilgisayar destekli, üç boyutlu, ağzı bozuk
                            elif ad in ONEK and h[:1]=='l': pass  # ciddi biçimde: belirteçtir
                            elif ad in YERSEL and h[:1] in ('d','l','b') and i+1<n and T[i+1][1]=='V': pass  # yeni ortaya çıktı, kolay elde edildi: sıfat eylemi niteler
                            else: r=ekle(AN,(a[0],ad)); r[IY]+=h[1:2]=='3'
                            if o[1]=='D': ekle(DA,(o[0],a[0]))
                        elif a[1]=='N' and a[2]=='n0' and h[1:2]=='3' and j==i-1: ekle(NN,(a[0],ad))
                        elif a[1]=='V' and '@' in a[2] and '=n0' in a[2] and h[1:2]=='3' and j==i-1: ekle(NN,(a[2].split('@')[1].rstrip('!'),ad))
                if t!='V': continue
                j=i-1; adim=0
                while j>=0 and adim<4:
                    a,at,af=T[j]
                    if at in 'CQ' and a in GEC: j-=1; adim+=1; continue
                    if at=='D':
                        if a not in SOYLEM: ekle(DV,(a,m))
                        j-=1; adim+=1; continue
                    if at=='N' and a in ONEK and af[:2]=='l0' and j>0:
                        k=j-1
                        if T[k][0]=='bir' and k>0: k-=1
                        if T[k][1]=='A':
                            if T[k][0] not in TUMLECLI and T[k][0] not in GOSTEREN: ekle(DV,(T[k][0]+' '+('bir ' if k<j-1 else '')+{'ölçü':'ölçüde','şekil':'şekilde','biçim':'biçimde','oran':'oranda','derece':'derecede','düzey':'düzeyde'}[a],m))
                            j=k-1; adim+=2; continue
                    break
                if j<0 or T[j][1] in '.?': continue
                a,at,af=T[j]; h=None; k=None
                if at in 'NE': k=a if at=='N' else None; h,iy=af[:1],af[1:2]; cog='c' in af
                elif at=='R': h,iy,cog=af[:1],'0',False
                elif at=='V' and '=' in af: h=af.split('=')[1][:1]; iy=af.split('=')[1][1:2]; cog=False; k=af.split('@')[1].rstrip('!') if '@' in af else None
                elif at=='A' and af[:2]!='n0': h,iy,cog=af[:1],af[1:2],False
                elif at=='P': IS[m,'p:'+a][gi]+=1; continue
                if not h or h in 'gek': continue
                fe=f.split('=')[0].split('@')[0]; ed='E' in fe
                if h=='n':
                    if iy in '123456' or cog: h='p' if ed else 's'  # p: edilgen eylemin iyelikli öznesi (analizi yapıldı, devre dışı bırakıldı)
                    elif at!='N' and not(at=='V' and k): h='a' if ed else 's'  # artış göstermek: adlaşmış eylem ad gibi sayılır
                IS[m,'a' if h=='p' else h][gi]+=1
                if k:
                    r=ekle(NV,(k,h,m)); r[AS]+='m' in fe or 'ş' in fe; r[ED]+=ed
                    o=T[j-1] if j>0 else ('','.',''); bl=iy=='3' and (o[1] in 'NE' and o[2][:2]=='n0' or o[1]=='?' or o[1]=='V' and '=n0' in o[2])  # Boğaz Köprüsü'ne: iyelik tamlamanındır
                    r[IY]+=iy=='3' and not bl; r[BL]+=bl; r[SH]+=iy in '12' and iy!=''; r[BR]+=o[0]=='bir' and iy=='0'
    for D in (NV,AN,NN,DV,DA):
        for v in D.values(): del v[SN]
    return dict(F=dict(F),NV=dict(NV),AN=dict(AN),NN=dict(NN),DV=dict(DV),DA=dict(DA),IS=dict(IS),top=top,G=G,ek=['belge','adlasmis','edilgen','iyelik','sahis','bilesik','bir'])
if __name__=='__main__':
    t=time.time(); R=say(G); print('simge',dict(zip(G,R['top'])),sum(R['top']),f'{time.time()-t:.0f} sn'); print({k:len(v) for k,v in R.items() if isinstance(v,dict)})
    pickle.dump(R,open('sayim.pkl','wb'),protocol=4); pickle.dump({k:R[k] for k in('F','G','top')},open('sayim_F.pkl','wb'),protocol=4)  # türetim ağı yalnız sıklığı okur
