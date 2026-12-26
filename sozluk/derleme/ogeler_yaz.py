"""ogeler.csv: elle yazılmış yabancı öge kayıtları + terim tablosundan ölçülen Türkçe kuruluş payı ve örnekler."""
import yol
import csv,re,collections,sys
import sozluk as S, turetim as T
# ögeyi taşımayan ya da örnek olarak yanıltan sözcükler
ATLA=set('''cancer liver water paper number order layer factor sector tumor motor under other river power matter letter center centre fiber polymer character spider ulcer border winter summer weather mother father brother sister gender
counter contrasting counterproductive anti-war counterpart misunderstanding mistake binary bilateral bivariate dilemma mono inter extra fable couscous assist argon wagon alike meter period parameter parallel direct diabetes diabetic diagram diet contrast contract contrary content context control
different considerable valuable predict prediction forecast forecasting return relation region report result research response respondent recent reason regard record real transport transfer transportation cross deep degree demand depth density design detail develop development device disease distance district discussion display distribution
undeniable insecticide equity equipment circumference periphery perimeter ecology hyperfine synchronized synchronic crossover island issue isolate inner input inside insect intend intention instrument'''.split())
G=collections.defaultdict(collections.Counter)
for r in S.tablo.__wrapped__('terimler.tsv.gz'):
    if ' ' in r['en'] or len(r['en'])<4 or r['en'] in ATLA or r['tr'].endswith(' bilim'): continue
    n=3*int(r['makale'] or 0)+int(r['tez'] or 0)
    if n>=3: G[r['en']][S.tr_lower(r['tr'])]+=n
O=list(csv.DictReader(open(yol.ELLE+'/ogeler_elle.csv',encoding='utf-8'))); out=[]
for o in O:
    al=re.compile(o['alinti']); tr=re.compile(o['tr']); n=0; tp=0.0; ex=[]; exa=[]
    for e,c in G.items():
        if not re.search(o['rx'],e): continue
        A={t:v for t,v in c.items() if al.search(t) and not tr.search(t)}; B={t:v for t,v in c.items() if tr.search(t)}
        a,b=sum(A.values()),sum(B.values())
        if not a+b: continue
        n+=1; tp+=b/(a+b)
        if B: t=max(B,key=B.get); ex.append((B[t],e,t))
        if A: t=max(A,key=A.get); exa.append((A[t],e,t))
    ex.sort(reverse=True); exa.sort(reverse=True)
    if o['id'].startswith('-ant'): ex=[x for x in ex if x[2] not in ('antioksidan','ajan')]
    f=lambda L,k: ', '.join(f'{e} → {t}' for _v,e,t in L[:k])
    out.append({**{k:o[k] for k in('id','konum','anlam','yollar','uyari','rx')},'sayi':n if n>=12 else '','turkce_pay':f'{100*tp/n:.0f}' if n>=12 else '','ornek_tr':f(ex,6),'ornek_alinti':f(exa,4)})
with open(S.VERI/'ogeler.csv','w',encoding='utf-8',newline='') as h:
    c=csv.DictWriter(h,list(out[0]),lineterminator='\n'); c.writeheader(); c.writerows(out)
for o in out: print(f"{o['id'][:36]:36} n={o['sayi'] or '—':>4} %{o['turkce_pay'] or '—':>3} | {o['ornek_tr']} || {o['ornek_alinti']}")
