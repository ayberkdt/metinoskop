"""İnsan ve yapay metinde madde oranları, tür tür: yapay metnin kullanmadığı gündelik sözcükler ve aşırı kullandıkları."""
import yol
import collections,pickle,math,json
from donem_ortak import parcala
def oku(f): return [parcala(l) for l in open(f,encoding='utf-8')]
H={'akademik':'akademik','haber':'haber','blog':'blog'}; out={}
pr=json.load(open('ai_istem.json')) if False else None
import csv,pathlib
Y=pathlib.Path(yol.HAM+'/yontu-derlem/tr/karsi/manifest.tsv'); rows=list(csv.DictReader(open(Y,encoding='utf-8'),delimiter='\t')); by=collections.defaultdict(list)
for r in rows: by[r['register']].append((r['model'],r['prompt']))
TOP={}
for g,f in H.items():
    h=collections.Counter(); nh=0; par=collections.Counter()
    for c,n in oku(f'cozum/{f}.txt'): h.update(c); nh+=n
    A=oku(f'cozum/ai_{g}.txt'); a=collections.Counter(); na=0; ist=collections.defaultdict(set); mod=collections.defaultdict(collections.Counter); nm=collections.Counter()
    for (c,n),(m,p) in zip(A,by[g]):
        a.update(c); na+=n; nm[m]+=n; mod[m].update(c)
        for w in c: ist[w].add(p)
    R={}
    for w in set(h)|set(a):
        x,y=h[w]/nh*1e6,a[w]/na*1e6
        if x<60 and y<150: continue
        R[w]=(x,y,(a[w]+0.5)/na/((h[w]+0.5)/nh),len(ist[w]),sum(1 for m in nm if mod[m][w]/nm[m]>h[w]/nh),sum(1 for m in nm if mod[m][w]/nm[m]<0.5*h[w]/nh))
    TOP[g]=R; print(g,'insan',nh,'yapay',na,len(R))
pickle.dump(TOP,open('palet.pkl','wb'))
f=lambda w,r:f"{w} {r[0]:.0f}→{r[1]:.0f}"
for g,R in TOP.items():
    az=[(w,r) for w,r in R.items() if ' ' not in w and r[0]>=130 and r[2]<=0.4 and r[5]>=6 and w[-1] in 'VDANPCRT']; az.sort(key=lambda x:-x[1][0])
    print(f'\n## {g}: yapay metnin kullanmadığı',len(az)); print(' | '.join(f(w,r) for w,r in az[:170]))
