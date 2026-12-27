"""İngilizcesi yanlış yazılmış anahtar sözcükler: aynı Türkçe karşılığı taşıyan, bir harf farklı ve en az beş kat sık terimin ikizi."""
import yol
import sys,collections; import sozluk as S
from wordfreq import zipf_frequency as zf
def bir_fark(a,b):
    if a==b or abs(len(a)-len(b))>1: return False
    if len(a)==len(b):
        d=[i for i in range(len(a)) if a[i]!=b[i]]
        return len(d)==1 or (len(d)==2 and d[1]==d[0]+1 and a[d[0]]==b[d[1]] and a[d[1]]==b[d[0]])
    if len(a)>len(b): a,b=b,a
    for i in range(len(b)):
        if b[:i]+b[i+1:]==a: return True
    return False
def bul(rows):
    G=collections.defaultdict(list); k=lambda r:3*int(r['makale'] or 0)+int(r['tez'] or 0)
    for r in rows: G[S.tr_lower(r['tr'])].append(r)
    out={}
    for t,L in G.items():
        if len(L)<2: continue
        for r in L:
            w=r['en'].split()
            for q in L:
                if q is r or k(q)<5*max(k(r),1): continue
                z=q['en'].split()
                if len(w)!=len(z): continue
                f=[(a,b) for a,b in zip(w,z) if a!=b]
                if len(f)==1 and bir_fark(*f[0]) and len(f[0][0])>4 and zf(f[0][0],'en')<2.0 and zf(f[0][1],'en')>zf(f[0][0],'en')+1.2: out[r['en'],r['tr']]=q['en']; break
    return out
if __name__=='__main__':
    R=S.tablo('terimler.tsv.gz'); o=bul(R); print(len(o)); print(' | '.join(f'{a} → {b}' for (a,t),b in list(o.items())[:150]))
