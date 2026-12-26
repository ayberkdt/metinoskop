import yol
import sys,pickle,collections,re
import sozluk as s
BEL=pickle.load(open(yol.IS+'/belirtec.pkl','rb')); n=lambda w: sum(BEL.get(w,(0,0)))
KOK=s.kok_ozellikleri(); AR=("(y)I","(y)A","(n)In","DA","DAn","(y)lA","lAr","(s)I")
def bicimler(kok,oz):
    t,asil=KOK[kok]; KOK[kok]=(t,oz)
    try: return [s.ekle(kok,a) for a in AR]
    finally: KOK[kok]=(t,asil)
MAD=set(KOK)|{m for m in s.dizin_madde()}
def baska(b,kok):
    if b in MAD and b!=kok: return True
    for m,e in s.cozumle(b,12):
        if m!=kok and s.frekans(m)>=2.5: return True
    return False
out=[]
for kok,(t,oz) in list(KOK.items()):
    if t=={'eylem'} or not kok.isalpha() or len(kok)<2 or n(kok)<10: continue
    asil=bicimler(kok,oz); kume=[]; son=kok[-1]
    if son in 'pçtkg': kume+= [('sert kalır',(oz-{'yumuşama'})|{'yumuşamaz'}), ('yumuşar',(oz-{'yumuşamaz'})|{'yumuşama'})]
    if 'ince ek' in oz: kume.append(('kalın ek',oz-{'ince ek'}))
    elif next((c for c in reversed(kok) if c in s.UNLULER),'e') in s.KALIN: kume.append(('ince ek',oz|{'ince ek'}))
    if 'ikizleşme' in oz: kume.append(('ikizleşmez',oz-{'ikizleşme'}))
    elif son not in s.UNLULER: kume.append(('ikizleşir',oz|{'ikizleşme'}))
    if 'ünlü düşmesi' in oz: kume.append(('ünlü düşmez',oz-{'ünlü düşmesi'}))
    elif s.hece(kok)==2 and son not in s.UNLULER and kok[-2] in 'ıiuü': kume.append(('ünlü düşer',oz|{'ünlü düşmesi'}))
    if 'birleşik iyelik' in oz: kume.append(('iyelik yok',oz-{'birleşik iyelik'}))
    elif son in 'ıiuü': kume.append(('iyelikli',oz|{'birleşik iyelik'}))
    for ad,o in kume:
        try: alt=bicimler(kok,set(o))
        except Exception: continue
        f=[(a,b) for a,b in zip(asil,alt) if a!=b and b!=kok and n(b) and not baska(b,kok)]
        if not f: continue
        x,y=sum(n(a) for a,_ in f),sum(n(b) for _,b in f)
        if y>=4 and y>x: out.append((y,x,kok,'/'.join(sorted(t)),sorted(oz),ad,f))
out.sort(reverse=True); print(len(out)); pickle.dump(out,open('ad_sina2.pkl','wb'))
for y,x,kok,t,oz,ad,f in out[:260]: print(y,x,kok,t,','.join(oz),'~',ad,' '.join(f'{a}:{n(a)}→{b}:{n(b)}' for a,b in f[:3]))
