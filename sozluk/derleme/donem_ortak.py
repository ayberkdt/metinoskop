import yol
import collections
def parcala(l):
    c=collections.Counter(); prev=None; n=0
    for x in l.split():
        p=x.split('|')
        if len(p)<3 or p[1] in '.?': prev=None; continue
        n+=1
        if p[1]=='E': prev=None; continue
        m,t,f=p[0],p[1],'|'.join(p[2:]); k=m+'/'+t
        if t=='V' and '@' in f: c[f.split('@')[1].rstrip('!')+'/N']+=1
        c[k]+=1
        if prev: c[prev.split('/')[0]+' '+k]+=1
        prev=k
    return c,n
