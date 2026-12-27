import yol
import sys,json,pickle,collections,random
from ag_kur import *
from ag_karar import *
def sec():
    out={}
    for (w,t),c in aday.items():
        if (w,t) in koken:
            k=koken[w,t]; out[w,t]=(k[0][0],k[0][1],'köken'); continue
        iyi=[]
        for b,i in c:
            if w in YOK.get(i,()) or (w,b) in TABAN_YOK: continue
            if i in YALNIZ and w not in YALNIZ[i]: continue
            iyi.append((b,i))
        if not iyi: continue
        def puan(x):
            b,i=x; v=cos(mast(b),w); v=0.1 if v is None else v
            tercih={'lAştIr':0.12,'lAn':-0.05,'çatı-(I)n':0.0,'(I)ntI':0.0,'(A)k':0.02}.get(i,0)
            return v+tercih+0.03*min(poz.get(i,0),100)/100-(0.08 if i=='(I)ntI' and b.endswith('n-') else 0)
        b,i=max(iyi,key=puan); out[w,t]=(b,i,'kural')
    return out
if __name__=='__main__':
    S=sec(); print(len(S),collections.Counter(x[2] for x in S.values())); pickle.dump(S,open('ag_sozluk.pkl','wb'))
    random.seed(11); K=[k for k in S if S[k][2]=='kural']; O=random.sample(sorted(K),200)
    print(' '.join(f"{w}={S[w,t][0]}+{S[w,t][1]}" for w,t in O))
