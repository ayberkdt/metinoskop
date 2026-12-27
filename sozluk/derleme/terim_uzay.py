"""Uzay ve havacılık terimleri. Bu alanda tez az olduğu için hizalama eşiği (en az üç cümle) çoğunu eler. Adaylar elle yazıldı (elle/uzay_elle.csv), tanığı derlemden gelir.

tez: İngilizcesi ile Türkçesinin aynı cümle çiftinde geçtiği sayı. derlem: Türkçesinin 2026'ya kadarki tez, makale, haber, blog ve ansiklopedi metinlerinde geçtiği sayı.
Hiçbir yerde görülmeyen aday, elle listede `yerlesik` işareti taşımıyorsa alınmaz (`takım uydu`, `düzen uçuşu`); taşıyorsa tanıksız olduğu tabloda yazar (`halo yörüngesi`, `yörünge mekaniği`). Çıktı: terim_uzay.json"""
import yol
import csv,re,json,collections,subprocess
import numpy as np
L=list(csv.DictReader(open(yol.ELLE+'/uzay_elle.csv',encoding='utf-8'))); Y=yol.HAM+'/v3/yok_ac/yok.'
low=lambda s:s.replace('I','ı').replace('İ','i').lower().replace('\u0307','')
def en_desen(w,sinir=True):
    p=[re.escape(x).replace('\\ ',' ') for x in re.split(r'[ -]',w.replace(',',''))]; return ',?[ -]?'.join(p[:-1]+[p[-1]+'(?:s|es)?'])
EN={r['en']:re.compile(r'(?<!\w)'+en_desen(r['en'])+r'(?!\w)',re.I) for r in L}
TR=[(r['en'],r['tr'],re.compile(r'(?<!\w)'+r['desen']+r'(?!\w)'),'(?-i:' in r['desen']) for r in L]
def ara(desen,dosya,*sec):
    c=subprocess.run(['grep','-a',*sec,'(*UTF8)(*UCP)'+desen if 'n' not in sec[0] else desen,*dosya],capture_output=True); assert c.returncode<2,c.stderr[:300]
    return c.stdout.decode('utf-8','replace').split('\n')
YER={(r['en'],r['tr']) for r in L if r['yerlesik']}
satir={int(x.split(':',1)[0])-1:x.split(':',1)[1] for x in ara('(?<![a-z])(?:'+'|'.join(sorted({en_desen(w) for w in EN}))+')(?![a-z])',[Y+'en'],'-niP') if x}
AL=np.load('tez_alan.npy'); tez=collections.Counter(); alan=collections.defaultdict(collections.Counter)
with open(Y+'tr',encoding='utf-8') as f:
    for i,b in enumerate(f):
        if (a:=satir.get(i)) is None: continue
        W={w for w,c in EN.items() if c.search(a)}; lb=low(b)
        for e,t,d,buyuk in TR:
            if e in W and d.search(b if buyuk else lb): tez[e,t]+=1; alan[e,t][int(AL[i])]+=1
D=[f'derlem/{f}.txt' for f in('tez','akademik','akademik-sonra','trdizin','dp_makale','haber','blog','ansiklopedi','teknik','hukuk')]
P=sorted({r['desen'].replace('\\w','[\\p{L}\\p{N}_]') for r in L if '(?-i:' not in r['desen']})
say=collections.Counter(low(x) for x in ara('(?<!\\p{L})(?:'+'|'.join(P)+')',D,'-ohiP') if x); der=collections.Counter()
for e,t,d,buyuk in TR:
    if not buyuk: der[e,t]=sum(n for x,n in say.items() if d.search(x))
for e,t,k in(('lunar orbit','ay yörüngesi','yörünge'),('lunar surface','ay yüzeyi','yüzey')):   # `ay` küçük harfle takvim ayıdır
    der[e,t]=sum(1 for x in ara("(?<!\\p{L})Ay(?:['’][ıi]n)? "+k+"\\p{L}*",D,'-ohP') if x)
json.dump([[e,t,tez[e,t],der[e,t],{str(k):v for k,v in alan[e,t].items()}] for e,t,_d,_b in TR if tez[e,t] or der[e,t]>=2 or (e,t) in YER],open('terim_uzay.json','w'),ensure_ascii=False)
if __name__=='__main__': print(len(L),'aday',sum(1 for e,t,_d,_b in TR if tez[e,t] or der[e,t]>=2),'tanıklı'); print('; '.join(f'{e} → {t} {tez[e,t]} d{der[e,t]}' for e,t,_d,_b in TR))
