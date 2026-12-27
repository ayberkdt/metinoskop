"""Yazım katmanı: ikinci yazım → ölçünlü yazım. Çıktı: yazim.json {biçim: doğru} ve sözlük tablosu yazim.csv

Kaynak: ek/yazim_elle.txt (elle okunan çiftler) ve yazım kılavuzunda ayrı yazılan birleşiklerden tablolarda bitişik görülenler (ek/yazim_ayri.txt)."""
import yol
import sys; sys.argv0=sys.argv; sys.argv=['x']
from yazim_aday import *
def oku(f): return {a.replace('_',' '):b.replace('_',' ') for l in open(f,encoding='utf-8') if not l.startswith('#') for a,b in (x.split('→') for x in l.split())}
AYRI=oku(yol.ELLE+'/yazim_ayri.txt')
if '--tara' in sys.argv0:      # yeni aday: tablolarda bitişik, kılavuzda ayrı yazılanlar
    AB={h.replace(' ',''):h for h in A if ' ' in h and re.fullmatch(r"[a-zçğıöşüâîû ]+",h)}
    print('listede olmayan:',[(w,AB[w]) for w in KN if w in AB and w not in A and w not in AYRI])
ELLE={a:b for a,b in oku(yol.ELLE+'/yazim_elle.txt').items() if a!=b}
yok=[(a,b) for a,b in ELLE.items() if b not in A and not all(tanir(z) for z in b.split())]
ters=[(a,b) for a,b in ELLE.items() if a in A]
print('ayrı',len(AYRI),'elle',len(ELLE)); print('doğrusu kılavuzda yok:',yok); print('yanlışı kılavuzda var:',ters)
import json,csv,os,subprocess
CIFT_={**AYRI,**ELLE}
json.dump(CIFT_,open('yazim_ham.json','w'),ensure_ascii=False)
if not os.path.exists('yazim_say.json') or set(CIFT_)-set(json.load(open('yazim_say.json'))): subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'yazim_say.py')],check=True)
Z=json.load(open('yazim_say.json'))
# yanlış: hiçbir kılavuzun kabul etmediği yazım. Alıntının ikinci yazımı ancak ölçünlü biçim de kullanılıyorsa (%20 ve üstü) onunla birleşir; yoksa yalnız not düşülür: `tiroid` (TDK `tiroit`)
KESIN=set("""molekü simulasyon algi super virus entellektüel türkuaz agressif orjinal proğram klavuz mamül periyod ritm vücûd usûl mûsiki divân bilya kollej postmenapozal laparatomi laparaskopik amprik asimtotik adsorbsiyon döküman coğrafik mükemmelliyetçilik
transistor parallel maximum stress monitor diagram simulator sensor version index extra operator inhibitor process laser digital latex alpha minor major maximum standard şehâdet mânâ kollektör sahtekar sahtekarlık ınternal""".split())
SATIR=[]
for a,b in sorted(CIFT_.items()):
    n,m=(0,0) if b.endswith(('mek','mak')) else Z.get(a,[0,0]); tek=' ' in a+b or a in KESIN or b in A and n<5 or m>=0.25*n or n==0
    SATIR.append((a,b,n,m,'tek' if tek else 'not'))
json.dump({a:[b,t] for a,b,_n,_m,t in SATIR},open('yazim.json','w'),ensure_ascii=False)
with open(S.VERI/'yazim.csv','w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(['bicim','dogru','bicim_sayi','dogru_sayi','karar']); w.writerows(s for s in SATIR if s[0] not in('molekü','ınternal'))      # ikisi yalnız derleme hatasını düzeltir
print(len(SATIR),collections.Counter(s[4] for s in SATIR)); print('NOT:','; '.join(f'{a} {n}→{b} {m}' for a,b,n,m,t in SATIR if t=='not'))
