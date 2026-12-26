"""Terim adaylarını birleştirir: iki dilli anahtar sözcük + hizalı tez öbekleri + açık listeler. Çıktı: terim_aday.pkl"""
import yol
import sys,re,collections,json,pickle,unicodedata
import sozluk as S
D=sys.argv[1] if len(sys.argv)>1 else 'hiza'
from hiza_hazirla import kok
def low(s): return unicodedata.normalize('NFC',s).replace('I','ı').replace('İ','i').lower().replace('i̇','i')
DUZ=str.maketrans('âîû','aiu')
def anah(t): return re.sub(r'[^a-zçğıöşü0-9 ]+','',low(t).translate(DUZ).replace('-',' ')).strip()
def enk(e): return ' '.join(kok(w) for w in re.sub(r"[^a-z0-9]+",' ',low(e).replace('ı','i')).split())
def yuzey(t):
    w=t.split(); s=w[-1]
    if s.endswith('+'):
        s=s[:-1]; s=S.ekle(s,'(s)I') if re.search(r'[aeıioöuüâîû]',s) else s
    return ' '.join(w[:-1]+[s])
print('okunuyor')
R=[]
for l in open(f'{D}/obek.tsv',encoding='utf-8'):
    e,t,n,c,x=l.rstrip('\n').split('\t'); R.append((e,t,int(n),int(c),int(x)))
print(len(R),'öbek çifti')
CE={e:c for e,_,_,c,_ in R}; TT=collections.Counter()
for e,t,n,c,x in R: TT[t]+=n
# parça öbek: bir sözcük uzunu neredeyse hep birlikte geçiyor
uz=collections.Counter()
for e,c in CE.items():
    w=e.split()
    if len(w)>=3:
        for k in (' '.join(w[1:]),' '.join(w[:-1])):
            if CE.get(k): uz[k]=max(uz[k],c)
PAR={e for e in CE if ' ' in e and uz[e]/CE[e]>=0.6}
TU=collections.Counter()
for t,n in TT.items():
    w=t.split()
    if len(w)>=2:
        for k in (' '.join(w[1:]),' '.join(w[:-1])): TU[k]=max(TU[k],n)
# beyaz liste: anahtar sözcüklerde ve sözlüklerde geçen İngilizce terimler
KW=json.load(open('terim_puan.json')); KUC=json.load(open('kucuk_terim.json')); BEY=collections.Counter()
for e,t,a,b,j,p in KW: BEY[enk(e)]+=a+b
for e,t,k in KUC: BEY[enk(e)]+=2
V=collections.defaultdict(list)
for l in open(yol.HAM+'/v3/wd/src/en-tr-enwiktionary.txt',encoding='utf-8'):
    m=re.match(r"([^{:#]+?) \{([^}]*)\}.*? :: (.*)$",l)
    if not m or 'prop' in m.group(2): continue
    e,tur,tr=m.groups()
    for x in re.split(r'[;,]',re.sub(r'\[[^\]]*\]|\([^)]*\)|\{[^}]*\}','',tr)):
        x=low(x.strip())
        if x and re.fullmatch(r"[a-zçğıöşüâîû' \-]{2,40}",x): V[enk(e)].append((x,tur))
for e in V: BEY[e]+=1
print('beyaz liste',len(BEY),'parça',len(PAR))
A={}   # (en_kök, tr_anahtar) -> kayıt
def kay(e,t): return A.setdefault((e,anah(t)),dict(en=collections.Counter(),tr=collections.Counter(),makale=0,once=0,tez=0,topl=0,ters=0.0,puan=0.0,kay=set(),kod=''))
for e,t,n,c,x in R:
    p=n/c; q=n/TT[t]; kel=e.count(' ')+1
    if e in PAR: continue
    if kel==1: ok=(p>=0.02 and n>=3 and q>=0.01) or (p>=0.05 and q>=0.004 and n>=10)
    else: ok=p>=0.08 and q>=0.02 and (BEY[e]>0 and n>=3 or n>=6 and p>=0.15 or n>=4 and p>=0.4)
    if not ok: continue
    if ' ' in e and ' ' not in t and p<0.35 and BEY[e]==0: continue
    y=yuzey(t); r=kay(e,y); r['en'][e]+=n; r['tr'][y]+=n; r['tez']+=n; r['topl']=max(r['topl'],c); r['ters']=max(r['ters'],q); r['kod']=r['kod'] or t
print('tezden',len(A))
for e,t,a,b,j,p in KW:
    k=enk(e); n=a+b
    if not k or not(2<=len(t)<=60): continue
    if anah(t)==anah(e) and n<3: continue
    tz=A.get((k,anah(t)))
    if not (n>=2 and p>=0.1 or p>=0.65 or tz): continue
    r=kay(k,t); r['en'][low(e).replace('ı','i')]+=3*n; r['tr'][t]+=3*n; r['makale']+=n; r['once']+=a; r['puan']=max(r['puan'],p)
print('anahtar sözcükle',len(A))
for e,t,k in KUC: r=kay(enk(e),low(t)); r['en'][low(e).replace('ı','i')]+=1; r['tr'][low(t)]+=1; r['kay'].add({'L':'d','P':'p'}[k])
for e,L in V.items():
    for t,tur in L:
        if (e,anah(t)) in A or len(L)<=6: r=kay(e,t); r['en'][e]+=1; r['tr'][t]+=1; r['kay'].add('v')
print('açık listelerle',len(A)); pickle.dump(A,open('terim_aday.pkl','wb'))
print(collections.Counter((bool(r['tez']),bool(r['makale']),bool(r['kay'])) for r in A.values()))
if __name__=='__main__':
    import random; random.seed(7)
    L=[(k,r) for k,r in A.items() if r['tez'] and not r['makale']]
    print(' | '.join(f"{k[0]} = {r['tr'].most_common(1)[0][0]} {r['tez']}/{r['topl']}" for k,r in random.sample(L,150)))
