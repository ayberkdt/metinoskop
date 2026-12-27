"""Terim tablosundaki öbeğin başı iyelik eki alıyor mu, derlemdeki hâl ekli biçimlerden denetler: `arazi kullanım` → `arazi kullanımı`, `aylık getirisi` → `aylık getiri`.

Yalın biçim uzun tamlamanın içinde de geçer (`arazi kullanım planı`), belirtme eki iyelikle eş yazılır. Bu yüzden yalnız ikisini ayıran biçimler sayılır:
`kullanımında`, `kullanımının` iyelik eklidir, `kullanımda`, `kullanımın` yalındır. Önünde ilgi hâli olan (`ürünün birim maliyeti`) iyelik sayılmaz."""
import yol
import sys,re,json,os,subprocess,collections
import sozluk as S, turetim as T
R=S.tablo('terimler.tsv.gz'); HARF=re.compile(r'[a-zçğıöşüâîû-]+$')
DM=S.dizin_madde(); ILGECSI=set('öz iç dış ön art alt üst orta ara tek çift en on iki üç dört beş altı yedi sekiz dokuz yüz bin yarı yeniden geri ileri ortaya sona kontrol hazır iyi kötü yok var söz çok az bir ayak motor hedef birim erken geç kaynak yakın sık elektrik kötüye sol sağ aşağı yukarı dalga'.split())
O=collections.defaultdict(set)      # (niteleyen, yalın baş) → tablodaki öbekler
for r in R:
    w=r['tr'].split()
    if len(w)<2 or r['kaynak'] in('v','p') or not HARF.match(w[-1]) or not HARF.match(w[-2]) or w[-2] in('ve','ile','veya','ya','da','bir'): continue
    b=T.yalin_bas(w[-1]) if T.tamlanan_mi(w[-1]) and w[-1] not in DM else w[-1]
    if len(b)>=2: O[w[-2],b].add(r['tr'])
open('ikili_cift.tsv','w',encoding='utf-8').write(''.join(f'{a}\t{b}\n' for a,b in sorted(O)))
if not os.path.exists('ikili_say'): subprocess.run(['g++','-O3','-o','ikili_say',os.path.join(os.path.dirname(os.path.abspath(__file__)),'ikili_say.cpp')],check=True)
cikti=subprocess.run(['./ikili_say','ikili_cift.tsv',*(f'derlem/{f}.txt' for f in('tez','akademik','trdizin','dp_makale','ansiklopedi','haber','blog'))],capture_output=True,text=True,check=True).stdout
C=collections.defaultdict(collections.Counter)
for l in cikti.splitlines():
    a,b,x,g,n=l.split('\t'); C[a,b][x,g]+=int(n)
def ayir(b):
    """Başın iyelik ekli ve yalın hâl biçimleri."""
    p=S.ekle(b,'(s)I'); cog=S.ekle(b,'lAr'); ce=cog+('ı' if cog.endswith('ar') else 'i'); I={x for e in('(y)A','DA','DAn','(n)In') for x in (S.ekle(b,e),)}|{cog,S.ekle(cog,'(y)A'),S.ekle(cog,'DA'),S.ekle(cog,'DAn'),ce+'n'}
    unlu=b[-1] in S.UNLULER
    return p,ce,I,unlu
KALSIN=set('toplam etki|yer yer|zaman alan|fiziki coğrafya|norm kadro|durumluk kaygı|iş birlikçi|istihdam edilebilirlik|metin işlemi|video işlemi|metre karesi|lie ideali'.split('|'))      # elle ayrılanlar
SIFATSI=set('toplam tıbbi idari ulusal uluslararası meta siber değer reaktif limit sosyalist medyan klasik harmonik materyal termal fotovoltaik kız katma metabolik saatlik'.split())
OLCULU=set('günlük aylık yıllık haftalık saatlik dakikalık mevsimlik dönemlik kişilik yazlık kışlık yüzlük binlik gündelik güncellik ilk anlık zayıflık bağımsızlık denklik karanlık yönelik'.split())
def soyut_ad(a):
    """`-lIk` ile türemiş ad: `süneklik`, `tükenmişlik` evet, `hidrolik`, `sembolik`, `çelik` hayır."""
    g=a[:-3]; return bool(re.search('l[ıiuü]k$',a)) and len(g)>2 and (g in DM or T.bilinen(g) or bool(S.cozumle(g,1)))
def nitelik(a,b):
    """Niteleyen ad mı: `heyelan`, `süneklik` evet, `tıbbi`, `günlük` hayır."""
    if a in ILGECSI or a in SIFATSI or a in OLCULU or re.search('l[ıiuü]$',b) or a.endswith(('ara','ya','ye')): return False
    return soyut_ad(a) or T.niteleme_turu(a) not in 'Ss' and T.iyelik_payi(a,'',b)>=.88
SAY={}; BAS=collections.defaultdict(lambda:[0,0])
for ab in O:
    p,ce,I,unlu=ayir(ab[1]); P=B=0
    for (x,g),n in C.get(ab,{}).items():
        if x in I: B+=n
        elif (x.startswith(p) and (unlu or len(x)>len(p)+1 and x[len(p)]=='n')) or x.startswith(ce+'n') and len(x)>len(ce)+1: P+=n*(g=='0')
    SAY[ab]=(P,B)
    if nitelik(*ab): BAS[ab[1]][0]+=P; BAS[ab[1]][1]+=B
SON={}; LOG=[]
for (a,b),(P,B) in SAY.items():
    p=S.ekle(b,'(s)I'); pay=P/max(1,P+B); hp,hb=BAS[b]; tutarli=hp>=40 and hp/(hp+hb)>=.93      # `düzey`, `oran`, `kapasite`: ad tamlamasında hep iyelik eki alan baş
    for t in O[a,b]:
        if t in KALSIN: continue
        s=t.split()[-1]; iy=s!=b and s==p
        if s==b and nitelik(a,b) and (P>=4 and P+B>=5 and pay>=.75 or tutarli and (P>=2 and not B or soyut_ad(a) and pay>=.75*(P+B>0)*1)): SON[t]=t[:len(t)-len(s)]+p
        elif iy and B>=4 and P+B>=5 and pay<=.12 and t.count(' ')==1 and s not in DM: SON[t]=t[:len(t)-len(s)]+b
        else: continue
        LOG.append((t,SON[t],P,B))
json.dump(SON,open('iyelik_duzelt.json','w'),ensure_ascii=False); json.dump(LOG,open('iyelik_log.json','w'),ensure_ascii=False)
print('çift',len(O),'düzelen öbek',len(SON),'iyelik eklenen',sum(len(b)>len(a) for a,b in SON.items()),'düşen',sum(len(b)<len(a) for a,b in SON.items()))
