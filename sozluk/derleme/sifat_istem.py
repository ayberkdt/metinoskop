"""Sıfatın istediği hâl: önündeki adın hâl dağılımı. `bağımlı` -A, `bağımsız` -DAn, `ilişkili` ile."""
import yol
import collections,pickle,sys
G='tez akademik haber blog yorum mizah ansiklopedi edebiyat teknik hukuk'.split(); c=collections.Counter(); onu=collections.defaultdict(collections.Counter)
for g in G:
    for l in open(f'cozum/{g}.txt',encoding='utf-8'):
        o=None
        for x in l.split(' '):
            p=x.rstrip('\n').split('|')
            if len(p)<3: o=None; continue
            w,t,e=p[0],p[1],p[2]
            if o and (t=='P' or t in 'AN' and e[:1]=='n'):
                if o[1] in 'NEZ': h=o[2][:1] if o[2][:1] in 'nadlbig' else 'n'
                elif o[0]=='ile': h='i'
                elif o[1]=='V' and o[2][:2]=='m=': h=o[2][2:3]   # adlaşmış eylem: çalışmaya bağlı
                else: h='-'
                c[g,w,t,h]+=1
                if h in 'dbil': onu[w,h][(o[2].split('@')[1] if '@' in o[2] else o[0])]+=1
            o=p
pickle.dump((c,{k:v.most_common(12) for k,v in onu.items()}),open('sifat_hal.pkl','wb'))
