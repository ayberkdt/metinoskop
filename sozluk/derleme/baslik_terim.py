"""İki dilli başlık ve anahtar sözcüklerden öbek eşleme (Dice)."""
import yol
import json,re,collections,sys,time,unicodedata
import sozluk as s, zeyrek
from cozum import madde
def low(t): return unicodedata.normalize('NFC',t).replace('I','ı').replace('İ','i').lower().replace('i̇','i')
def lowen(t): return unicodedata.normalize('NFC',t).replace('İ','i').lower().replace('i̇','i').replace('ı','i').replace('’',"'")
A=zeyrek.MorphAnalyzer()
STOP=set("a an the of and in to is that with for was were this are as by on from which it an be or at its their his her into between among under over through via using toward towards after before during within without about against not no do does did how what why who where when than more most has have had can been being also case study turkey turkish example research analysis investigation evaluation examination effect effects some new one two three approach perspective context terms light".split())
STOP2=set("a an the of and in to is that with for was were this are as by on from which it be or at its their his her into between among under over through via using toward towards after before during within without about against not no do does did how what why who where when than has have had can been being also".split())
def en_ob(t):
    w=re.findall(r"[a-z][a-z'\-]*|[^\sa-z]",lowen(t)); out=set()
    for i in range(len(w)):
        if w[i] in STOP2 or not re.match('[a-z]',w[i]): continue
        for n in range(1,5):
            x=w[i:i+n]
            if len(x)<n or not re.match('[a-z]',x[-1]): break
            if x[-1] in STOP2: continue
            out.add(' '.join(x))
    return out
def tr_ob(t):
    P=A.disambiguate(t); L=[]
    for p in P:
        try: m=madde(p.formatted) if p.formatted else None
        except Exception: m=None
        L.append((low(p.word),(m or '?|?|').split('|')))
    out=set()
    for j in range(len(L)):
        w,(m,tur,oz)=L[j][0],(L[j][1]+['',''])[:3]
        if tur=='V' and '@' in oz: m=oz.split('@')[1]; hal=re.search(r'=(\w)(\d)',oz); iy=hal.group(2) if hal else '0'; tur='N'
        elif tur in 'NAE' and tur: iy=oz[1:2] or '0'
        else: continue
        if tur=='?' or not re.match(r'[^\W\d_]',m): continue
        cog='lar' if False else ''
        bas=m if iy!='3' else None
        try: son=[m] if iy=='0' else [m,s.ekle(m,'(s)I')] if iy=='3' else [m]
        except Exception: son=[m]
        for n in range(0,4):
            if j-n<0: break
            ic=L[j-n:j]
            if any(not re.match(r"[^\W\d_]",x[0]) or x[1][1] in('C','P','T','R','Q','.','?') or low(x[0]) in('ile','ve') for x in ic): break
            for q in son: out.add(' '.join([x[0] for x in ic]+[q]))
    return out
if __name__=='__main__':
    t0=time.time(); B=json.load(open('basliklar.json')); K=json.load(open('terim_makale.json'))
    ce=collections.Counter(); ct=collections.Counter(); c=collections.Counter(); D=[]
    gor=set()
    for d,j,x,y in B:
        if (x,y) in gor: continue
        gor.add((x,y)); x=low(x) if x.isupper() or sum(q.isupper() for q in x)>0.6*sum(q.isalpha() for q in x) else x
        D.append((tr_ob(x),en_ob(y)))
    print(len(D),time.time()-t0)
    for T,E in D: ce.update(E); ct.update(T)
    for T,E in D:
        E=[e for e in E if ce[e]>=3]; T=[t for t in T if ct[t]>=3]
        c.update((e,t) for e in E for t in T)
    print(len(c),time.time()-t0)
    en=collections.defaultdict(list); tr=collections.defaultdict(list)
    for (e,t),n in c.items():
        if n<3: continue
        dc=2*n/(ce[e]+ct[t])
        if dc<0.2: continue
        en[e].append((dc,n,t)); tr[t].append((dc,n,e))
    out=[]
    for e,L in en.items():
        L.sort(reverse=True); 
        for dc,n,t in L[:4]:
            if dc>=0.6*L[0][0] and max(tr[t])[2]==e or dc>=0.5: out.append((e,t,n,round(dc,3)))
    print(len(out)); json.dump(out,open('baslik_terim.json','w'),ensure_ascii=False)
    import random; random.seed(4)
    for o in random.sample(out,50): print(o)
