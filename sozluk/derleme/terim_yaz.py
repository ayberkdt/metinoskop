"""terimler.tsv.gz: İngilizce terim, Türkçe karşılık, kanıt ve alan."""
import yol
import pickle,json,re,collections,sys,os
import sozluk as S, turetim as T
from tablo_yaz import yaz
from wordfreq import zipf_frequency as zf
from hiza_hazirla import kok
from terim_tablo_duzen import DUZEN
SON,CIZGI=pickle.load(open('terim_son.pkl','rb')); YU=json.load(open('yuzey_en.json')); KOD=list(T.ALANLAR)
AL={}
for f in ('hiza/alan_say.tsv','hiza_a/alan_say.tsv','hiza_g/alan_say.tsv'):
    if os.path.exists(f):
        for l in open(f,encoding='utf-8'):
            p=l.rstrip('\n').split('\t'); AL[p[0],p[1]]=list(map(int,p[2:]))
if os.path.exists('terim_anlam.pkl'): SON=[*SON,*pickle.load(open('terim_anlam.pkl','rb'))]      # alana özgü ikinci anlam (terim_anlam.py)
if os.path.exists('terim_genis.pkl'):      # eşikte kalan ama parçaları tanıklı terimler (terim_genis.py)
    G,GC=pickle.load(open('terim_genis.pkl','rb')); SON=[*SON,*G]; CIZGI={**GC,**CIZGI}
TERS={v:k for k,v in DUZEN.items()}; Y=set(DUZEN.values()); top=collections.Counter()
for e,t,r,s in SON: top[e]+=r['tez']
def en_goster(e,r):
    if '-' in CIZGI.get(e,''): e=CIZGI[e]
    if re.search(r'(?:^| )s(?: |$)',e):
        c=[(n,x) for x,n in r['en'].items() if re.search("['’]",x)]
        if c: return max(c)[1].replace('’',"'")
    return ' '.join(w if w in Y or len(w)<4 or zf(w,'en')>=1.8 or w not in YU else YU[w] for w in e.split())
rows=[]
for e,t,r,s in SON:
    a=''
    if r['kodlar']:
        v=[sum(x) for x in zip(*(AL[k] for k in set(r['kodlar']) if k in AL))]; n=sum(v)
        if n>=5:
            o=sorted(((x/n,k) for x,k in zip(v,KOD)),reverse=True); a=' '.join(f'{k}{100*x:.0f}' for x,k in o[:3] if x>=0.18)
    rows.append([en_goster(e,r),r['yaz'],r['makale'] or '',r['tez'] or '',f"{100*r['tez']/top[e]:.0f}" if r['tez'] and top[e] else '',a,''.join(x for x in 'vdp' if x in r['kay'])])
rows=[r for r in rows if re.fullmatch(r"[a-z0-9' .,/()+&\-]+",r[0])]
if os.path.exists('terim_uzay.json'):      # uzay ve havacılık: elle yazılan adayların derlemdeki tanığı (terim_uzay.py)
    VAR={(T.en_kok(r[0]),r[1]) for r in rows}
    for e,t,n,d,al in json.load(open('terim_uzay.json')):
        if (T.en_kok(e),t) in VAR: continue
        v=[al.get(str(i),0) for i in range(len(KOD))]; m=sum(v); o=sorted(((x/m,k) for x,k in zip(v,KOD)),reverse=True) if m>=5 else []
        rows.append([e,t,'',n or '','',' '.join(f'{k}{100*x:.0f}' for x,k in o[:3] if x>=0.18),('' if n or d else 'e')+(f'm{d}' if d and ' ' in t else '')])
import terim_duzelt; rows=terim_duzelt.duzelt(rows)
rows.sort(key=lambda r:(T.en_kok(r[0]),-(3*int(r[2] or 0)+int(r[3] or 0)),r[1]))
yaz('terimler.tsv.gz',['en','tr','makale','tez','pay','alan','kaynak'],rows)
print(collections.Counter(len(r[0].split()) for r in rows)); print(sum(1 for r in rows if r[5]),'alanlı')
