"""Ad + eylem kalıplarının insan ve yapay metindeki sıklığı, tür tür (milyonda)."""
import yol
import collections,csv,pathlib,pickle,sys
import kullanim as K
Y=pathlib.Path(yol.HAM+'/yontu-derlem/tr/karsi/manifest.tsv'); rows=list(csv.DictReader(open(Y,encoding='utf-8'),delimiter='\t')); by=collections.defaultdict(list)
for r in rows: by[r['register']].append((r['model'],r['prompt']))
def say(f):
    for l in open(f,encoding='utf-8'):
        c=collections.Counter(); n=0; pr=None
        for x in l.split():
            p=x.split('|')
            if len(p)<3 or p[1] in '.?': pr=None; continue
            n+=1; m,t,fx=p[0],p[1],'|'.join(p[2:])
            if t=='V' and pr: c[pr[0],pr[1][:1],m]+=1
            if m in('de','da','bir','mi','bile'): continue
            pr=(m,fx) if t in 'NA' else None
        yield c,n
H={}; A={}
for g in ('akademik','haber','blog'):
    h=collections.Counter(); nh=0
    for c,n in say(f'cozum/{g}.txt'): h.update(c); nh+=n
    a=collections.Counter(); na=0; ist=collections.defaultdict(set); mod=collections.defaultdict(set)
    for (c,n),(m,p) in zip(say(f'cozum/ai_{g}.txt'),by[g]):
        a.update(c); na+=n
        for w in c: ist[w].add(p); mod[w].add(m)
    H[g]=(h,nh); A[g]=(a,na,ist,mod); print(g,nh,na)
pickle.dump((H,{g:(a,n,dict(i),dict(m)) for g,(a,n,i,m) in A.items()}),open('deyim.pkl','wb'))
def ad(k): return K.birlesim({'a':k[0],'b':k[2],'iliski':k[1]}) if k[1] in K.HAL_ARKETIP else ' '.join(k)
for g in H:
    h,nh=H[g]; a,na,ist,mod=A[g]; R=[]
    for k in set(h)|set(a):
        x,y=h[k]/nh*1e6,a[k]/na*1e6
        if x<25 and y<60: continue
        R.append((x,y,k,(a[k]+.5)/na/((h[k]+.5)/nh),len(ist.get(k,())),len(mod.get(k,()))))
    az=sorted((r for r in R if r[3]<=0.45 and r[0]>=40),key=lambda r:-r[0]); cok=sorted((r for r in R if r[3]>=2.5 and r[4]>=6 and r[5]>=5),key=lambda r:-r[1])
    print(f'\n## {g}: insanda çok, modelde az',len(az)); print(' | '.join(f'{ad(k)} {x:.0f}→{y:.0f}' for x,y,k,*_ in az[:110]))
    print(f'## {g}: modelde çok',len(cok)); print(' | '.join(f'{ad(k)} {x:.0f}→{y:.0f}' for x,y,k,*_ in cok[:70]))
