"""Dönem bulgusunu iki bağımsız kümede sınar: TR Dizin 2025–2026 özetleri (DergiPark'la örtüşenler çıkarılır) ve yedi modelin yazdığı akademik metin."""
import yol
import pickle,json,collections,sys
import numpy as np
from donem_ortak import parcala
out=pickle.load(open('donem2.pkl','rb')); meta=json.load(open('dp_meta.json'))
DP=open('derlem/dp_makale.txt',encoding='utf-8').read().split('\n')[:len(meta)]; anah=lambda s:''.join(ch for ch in s.lower() if ch.isalpha())[:120]
gor={anah(x) for x in DP}; gor2={anah(x)[40:100] for x in DP}
TL=open('derlem/trdizin.txt',encoding='utf-8').read().split('\n'); TC=open('cozum/trdizin.txt',encoding='utf-8').read().split('\n'); tm=json.load(open('trdizin_meta.json'))
trd=collections.Counter(); nt=0; k=0; ort=0
for m,x,c in zip(tm,TL,TC):
    if int(m[1] or 0)<2025: continue
    oz=x.split(' . ',1)[1] if ' . ' in x else x
    if anah(oz) in gor or anah(oz)[40:100] in gor2: ort+=1; continue
    a,n=parcala(c); trd.update(a); nt+=n; k+=1
print('trdizin 2025+',k,'örtüşen atılan',ort)
mod=[l.strip() for l in open('ai/akademik.tsv')]; AC=open('cozum/ai_akademik.txt',encoding='utf-8').read().split('\n')
aile=collections.defaultdict(collections.Counter); na=collections.Counter()
for m,c in zip(mod,AC): a,n=parcala(c); aile[m].update(a); na[m]+=n
print({m:n for m,n in na.items()})
ai=collections.Counter(); 
for m in aile: ai.update(aile[m])
nA=sum(na.values())
once=collections.Counter(); n0=0
for m,l in zip(meta,open('cozum/dp_makale.txt',encoding='utf-8')):
    if '2019-01-01'<=m[2]<='2022-11-30': a,n=parcala(l); once.update(a); n0+=n
for o in out:
    w=o['w']; h=(once[w]+0.5)/n0; o['trd']=((trd[w]+0.5)/nt)/h; o['ai']=((ai[w]+0.5)/nA)/h; o['mod']=sum(1 for m in aile if aile[m][w]/na[m]>h); o['once10b']=once[w]/n0*1e4; o['ain']=ai[w]
pickle.dump(out,open('donem3.pkl','wb'))
f=lambda o:f"{o['w']} {o['rr']:.1f}/{o['trd']:.1f}/{o['ai']:.1f}·{o['mod']}"
A=[o for o in out if o['lo']>=1.35 and o['trd']>=1.25]; print('doğrulanan artan',len(A)); 
print('AI de aşırı (≥1.5, ≥5 model):',' | '.join(map(f,sorted([o for o in A if o['ai']>=1.5 and o['mod']>=5],key=lambda o:-o['lo']))))
print('AI değil:',' | '.join(map(f,sorted([o for o in A if not(o['ai']>=1.5 and o['mod']>=5)],key=lambda o:-o['lo'])[:90])))
Z=[o for o in out if o['hi']<=0.88 and o['trd']<=0.85]; print('azalan',len(Z),' | '.join(map(f,sorted(Z,key=lambda o:o['hi'])[:140])))
