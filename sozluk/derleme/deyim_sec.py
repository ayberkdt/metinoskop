import yol
import pickle,sys,collections,math
import kullanim as K
H,A=pickle.load(open('deyim.pkl','rb'))
def ad(k): return K.birlesim({'a':k[0],'b':k[2],'iliski':k[1]}) if k[1] in K.HAL_ARKETIP else ' '.join(k)
R={}
for g in H:
    h,nh=H[g]; a,na,ist,mod=A[g]
    for k in set(h)|set(a): R.setdefault(k,{})[g]=(h[k]/nh*1e6,a[k]/na*1e6,(a[k]+.5)/na/((h[k]+.5)/nh),h[k],a[k])
az=[];cok=[]
for k,v in R.items():
    u={g:x for g,x in v.items() if x[0]>=35 or x[1]>=60}
    if len([1 for x in u.values() if x[0]>=35])>=2 and all(x[2]<=0.6 for x in u.values()):
        E=sum(x[0]*A[g][1]/1e6 for g,x in u.items()); O=sum(x[4] for x in u.values())
        if E>=8 and O/E<=0.45: az.append((E-O,k,u,E,O))
    if len(u)>=2 and all(x[2]>=1.6 for x in u.values()): cok.append((sum(x[1]-x[0] for x in u.values()),k,u))
f=lambda u:' '.join(f"{g[:2]} {x[0]:.0f}→{x[1]:.0f}" for g,x in u.items())
print('AZ',len(az)); print(' | '.join(f"{ad(k)} [{f(u)}] {O}/{E:.0f}" for d,k,u,E,O in sorted(az,reverse=True)))
print('ÇOK',len(cok)); print(' | '.join(f"{ad(k)} [{f(u)}]" for d,k,u in sorted(cok,reverse=True)[:40]))
