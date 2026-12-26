"""Ardıl niteleyici taşıyan terimlerde (`X based Y`, `X free`) geriye dönük sınama: gerçek karşılık adayların kaçıncısı? Sınanan terim kendi kuruluşunun sayımından düşülür."""
import yol
import collections,re,sys
import sozluk as S,turetim as T
N=T.niteleyiciler(); en=T.terim_dizini()[0]; s={2:collections.Counter(),3:collections.Counter()}; n=collections.Counter(); kacan=[]
for e,rs in en.items():
    w=e.split()
    if len(w) not in (2,3) or ' of ' in e or w[-1] in ('care','circuit','current') or not any(x in N for x in w[1:]): continue
    hedef={r['tr'] for r in rs if T.kanit(r)[0]>=3}
    if not hedef: continue
    dus=[r for r in N[next(x for x in w[1:] if x in N)] if int(r['terim']) and any(' '+r['tr'] in t if r['tr'] else re.search(r's[ıiuü]z\b',t) for t in hedef)]
    for r in dus: r['terim']=str(int(r['terim'])-1)
    R=[y['bicim'] for y in T.tamla(e,e)]; i=next((i for i,b in enumerate(R) if b in hedef),99); n[len(w)]+=1
    for r in dus: r['terim']=str(int(r['terim'])+1)
    for q in (1,3,5,10): s[len(w)][q]+=i<q
    if i>2: kacan.append((e,sorted(hedef)[:3],R[:3]))
for k in (2,3): print(k,'sözcüklü',n[k],'terim',' '.join(f'ilk{q} %{100*s[k][q]/n[k]:.1f}' for q in (1,3,5,10)))
for x in kacan[:int(sys.argv[1]) if len(sys.argv)>1 else 0]: print(x)
