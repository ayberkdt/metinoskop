"""Terim tablosunda düzenli yanlış arar, okunacak listeler basar. Bulunanlar terim_duzelt.py'deki GOVDE, SOYUT, TAMAM ve SIL listelerine elle işlenir.

  kesik    biçim çözümleyicinin ek sanıp kestiği alıntı: `leptin` → `lep`, `grafen` → `grafe`. İngilizcenin beklenen Türkçe yazımı derlemdeki tam biçimle karşılaştırılır
  olumsuz  olumsuzluğu ya da ön ögesi düşmüş karşılık: `inappropriate` → `uygun`, `overload` → `yük`
  soyut    `-lIk` eki düşmüş soyut ad: `ductility` → `sünek`
  mastar   adın eyleme indirildiği satır: `employee` → `çalışmak`

yuzey_say.cpp derlemdeki yüzey sözcükleri sayar: ./yuzey_say derlem/*.txt > yuzey.tsv"""
import yol
import re,sys,collections,bisect,os,subprocess
import sozluk as S, turetim as T
from wordfreq import zipf_frequency as zf
R=S.tablo('terimler.tsv.gz'); k=lambda r: 3*int(r['makale'] or 0)+int(r['tez'] or 0); goster=lambda r: f"{r['en']}→{r['yazilis'] or r['tr']} [{k(r)} %{r['pay']}]"
E=collections.defaultdict(dict)
for r in R: E[r['en']][r['tr']]=r
def yuzey():
    if not os.path.exists('yuzey.tsv'):
        if not os.path.exists('yuzey_say'): subprocess.run(['g++','-O3','-o','yuzey_say',os.path.join(os.path.dirname(os.path.abspath(__file__)),'yuzey_say.cpp')],check=True)
        with open('yuzey.tsv','w') as f: subprocess.run(['./yuzey_say',*(f'derlem/{x}.txt' for x in('tez','akademik','trdizin','dp_makale','ansiklopedi','haber'))],stdout=f,check=True)
    return {w:int(n) for w,n in (l.rstrip('\n').split('\t') for l in open('yuzey.tsv',encoding='utf-8'))}
def beklenen(x):
    x=re.sub(r'([a-z])\1',r'\1',x)
    for a,b in (('ph','f'),('rh','r'),('th','t'),('sch','ş'),('ch','k'),('sh','ş'),('qu','k'),('ck','k'),('ae','e'),('oe','ö'),('ou','u'),('eu','ö'),('tion','syon'),('sion','syon')): x=x.replace(a,b)
    x=re.sub(r'c(?=[eiy])','s',x).replace('c','k').replace('x','ks').replace('w','v').replace('y','i')
    return re.sub(r'(?<=[aeiou])s(?=[aeiou])','z',re.sub(r'(?<=[^aeiou])e$','',x))
KAT=str.maketrans('ıöüşçğâîû','iouscgaiu')
def benzer(a,b):
    a,b=a.translate(KAT),b.translate(KAT); p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return 1-p[-1]/max(len(a),len(b),1)
def kesik():
    F=yuzey(); V=sorted(w for w in F if F[w]>=5); O=collections.Counter(); bel={}
    for r in R:
        if r['kaynak'] in('v','p'): continue
        for w in (w for w in re.findall(r'[a-zçğıöşüâîû]+',r['tr']) if 2<=len(w)<=9):
            for x in T.en_anahtar(r['en']).split():
                if len(x)<4: continue
                if (x,w) not in bel:
                    t=beklenen(x); y=''
                    if len(t)>len(w) and benzer(w,t[:len(w)])>=.66:
                        i=bisect.bisect_left(V,w); e=[]
                        while i<len(V) and V[i].startswith(w):
                            if V[i]!=w and len(V[i])<=len(t)+2: e.append((benzer(V[i],t),F[V[i]],V[i]))
                            i+=1
                        if e and max(e)[0]>benzer(w,t)+.04 and max(e)[0]>=.6: y=max(e)[2]
                    bel[x,w]=y
                if bel[x,w]: O[x,w,bel[x,w]]+=k(r)
    print('; '.join(f'{x}:{w}>{s} {n} ({F.get(w,0)}<{F[s]})' for (x,w,s),n in O.most_common() if F.get(w,0)<F[s] or len(w)<=4))
def olumsuz():
    for ad,P,oran in (('olumsuz',('non-','non','un','in','im','ir','il','dis','anti-','anti','a','mis'),.1),('ön öge',('over-','over','super','hyper','under','sub-','sub','micro','nano','multi','ultra','semi-','semi','re','pre','post-','post','co-','co','self-','bio','inter','intra','cross-','mono','poly','photo','electro','thermo','hydro','geo','psycho','neuro'),.2)):
        o=[]
        for r in R:
            p=next((p for p in P if r['en'].startswith(p) and len(r['en'])-len(p)>=4 and r['tr'] in E.get(r['en'][len(p):],{})),None) if ' ' not in r['en'] else None
            if p and k(E[r['en'][len(p):]][r['tr']])>=oran*max(1,sum(map(k,E[r['en'][len(p):]].values()))): o.append(goster(r))
        print(ad,len(o),'; '.join(o))
def soyut():
    F=yuzey(); lik=lambda w: w+{'a':'lık','ı':'lık','e':'lik','i':'lik','o':'luk','u':'luk','ö':'lük','ü':'lük','â':'lık','î':'lik','û':'luk'}[next((c for c in reversed(w) if c in S.UNLULER),'e')]
    print('; '.join(f"{goster(r)} > {lik(r['tr'])} {F[lik(r['tr'])]}" for r in sorted(R,key=k,reverse=True) if ' ' not in r['en']+r['tr'] and re.search(r'(?:ity|ness|ship|ism|cy|ance|ence|hood|dom)$',r['en']) and not re.search('l[ıiuü]k$',r['tr']) and F.get(lik(r['tr']),0)>=8))
def mastar():
    ey=lambda e: max(zf(x,'en') for x in (e+'ing',e[:-1]+'ing' if e.endswith('e') else e+e[-1]+'ing'))
    print('; '.join(goster(r) for r in sorted(R,key=k,reverse=True) if ' ' not in r['en']+r['tr'] and re.search('m[ae]k$',r['tr']) and 'v' not in r['kaynak'] and k(r)>=5 and not re.search(r'(?:ed|ing|ate|ize|ise|ify|s)$',r['en']) and ey(r['en'])<zf(r['en'],'en')-1.2))
if __name__=='__main__': {'kesik':kesik,'olumsuz':olumsuz,'soyut':soyut,'mastar':mastar}[sys.argv[1]]()
