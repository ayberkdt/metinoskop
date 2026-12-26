"""Hizalama girdisini seyrelt (sayılar tek simge, <4 geçen sözcük UNK) ve üç parçaya böl."""
import yol
import collections,re
E=collections.Counter();T=collections.Counter(); n=0
for l in open('hiza/girdi.txt',encoding='utf-8'):
    a,b=l.rstrip('\n').split(' ||| '); E.update(a.split()); T.update(b.split()); n+=1
S=re.compile(r'[\d.,:/%\-]+$')
def g(w,C): return '0' if S.match(w) and any(c.isdigit() for c in w) else w if C[w]>=4 else 'UNK'
P=3; O=[open(f'hiza/p{i}.txt','w',encoding='utf-8') for i in range(P)]
for i,l in enumerate(open('hiza/girdi.txt',encoding='utf-8')):
    a,b=l.rstrip('\n').split(' ||| '); O[i*P//n].write(' '.join(g(w,E) for w in a.split())+' ||| '+' '.join(g(w,T) for w in b.split())+'\n')
print(n,len(E),len(T),sum(1 for w in E if E[w]>=4),sum(1 for w in T if T[w]>=4))
