"""Derlemi biçim bilgisi bakımından çözümler: satır başına paragraf, simge başına `madde|TÜR|özellik`."""
import yol
import zeyrek,sys,re,time,pathlib
from multiprocessing import Pool
DON={'lığ':'lık','liğ':'lik','luğ':'luk','lüğ':'lük','cığ':'cık','ciğ':'cik','cuğ':'cuk','cüğ':'cük','çığ':'çık','çiğ':'çik','çuğ':'çuk','çüğ':'çük'}
HAL={'Nom':'n','Acc':'a','Dat':'d','Loc':'l','Abl':'b','Ins':'i','Gen':'g','Equ':'e'}
IYE={'P1sg':'1','P2sg':'2','P3sg':'3','P1pl':'4','P2pl':'5','P3pl':'6'}
TUR={'Noun':'N','Adj':'A','Verb':'V','Adv':'D','Postp':'P','Conj':'C','Pron':'R','Num':'M','Ques':'Q','Det':'T','Interj':'J','Punc':'.','Dup':'U'}
A=None
def low(s): return s.replace('I','ı').replace('İ','i').lower().replace('i̇','i')
def madde(f):
    """formatted: `[karar:Noun] karar:Noun+A3sg|lı:With→Adj|lığ:Ness→Noun+A3sg+ı:P3sg` → simge."""
    m=re.match(r'\[(.+):([A-Za-z]+)([^\]]*)\] (.*)$',f)
    if not m: return None
    kok,kt,ek,g=m.groups(); ozel='Prop' in ek
    gr=g.split('|'); kok=low(kok)
    # son türün belirlenmesi
    son=gr[-1]; tur=kt
    m2=re.search(r'→([A-Za-z]+)',son)
    if m2: tur=m2.group(1)
    elif len(gr)>1: tur='Verb' if re.match(r'[^:]*:(?:Pass|Caus|Able|Recip|Reflex|Hastily|EverSince|Repeat|Almost|Stay|Start)',son) else kt
    oz=[]
    # addan eylem (odaklan-, güzelleş-): eylemleştiren öbekten sonrası eylem gibi okunur
    if kt!='Verb':
        q=[re.match(r'([^:→+|]*):([A-Za-z0-9]+)',x) for x in gr]
        ei=next((i for i,x in enumerate(q) if i and x and x.group(2) in('Acquire','Become')),None)
        if ei is not None:
            y=low(''.join(s_.split(':')[0] for s_ in gr[0].split('+') if ':' in s_)); y+=''.join(low(x.group(1)) for x in q[1:ei+1] if x)
            kok=y+('mek' if [c for c in y if c in 'aeıioöuü'][-1] in 'eiöü' else 'mak'); kt='Verb'; gr=[y+':Verb']+gr[ei+1:]; son=gr[-1]; g='|'.join(gr)
            m2=re.search(r'→([A-Za-z]+)',son); tur=m2.group(1) if m2 and len(gr)>1 else 'Verb'
    if kt=='Verb' and len(gr)>1:
        # eylemden türemiş ad ve sıfat: etkileyici, sürdürülebilir(lik), araştırmacı, anlaşmazlık
        q=[(lambda z:(low(z.group(1)),z.group(2)) if z else ('',re.split(r'[→+]',x)[0]))(re.match(r'([^:→+|]*):([A-Za-z0-9]+)',x)) for x in gr]
        adlar=[b for _,b in q]; lx=None
        for i in range(1,len(q)):
            b=adlar[i]
            if b in('Agt','NotState','ActOf') or b=='AorPart' and 'Able' in adlar[1:i] or b in('Inf2','Inf3') and i+1<len(q) and adlar[i+1] in('With','Without','Ness','Agt','Related','Dim','JustLike','Become','Acquire'): lx=i; break
            if b not in('Caus','Recip','Reflex','Pass','Able','Inf2','Inf3','Neg'): break
        if lx is not None and ':Neg' not in gr[0] and not any(':Neg' in x for x in gr[1:lx]) :
            y=q[0][0]; m0=y
            for s_,b in q[1:]:
                if b in('Rel','Zero','Cop','Pres'): break
                y+=s_; m0=y
            for a,b in DON.items():
                if m0.endswith(a): m0=m0[:-3]+b
            hal=next((HAL[h] for h in re.findall(r'[:+]([A-Z][a-z]+)\b',son) if h in HAL),'n'); iy=next((IYE[h] for h in re.findall(r'[:+](P\d(?:sg|pl))\b',son)),'0')
            c='c' if 'A3pl' in son else ''
            if ':Rel' in g: hal='k'
            t_={'Noun':'N','Adj':'A','Adv':'D'}.get(tur,'A'); 
            if tur=='Verb': c+='!'
            return f"{m0}|{t_}|{hal}{iy}{c}"
    if kt=='Verb':
        # çatı: ettirgen, işteş ve dönüşlü maddeye katılır, edilgen işarettir
        cati=[re.match(r'([^:]*):([A-Za-z0-9]+)',x).groups() if re.match(r'([^:]*):([A-Za-z0-9]+)',x) else ('',x.split('→')[0].split('+')[0]) for x in gr[1:]]
        govde=low(gr[0].split(':')[0].split('+')[0]); mad=kok; ekl=''
        for y,ad in cati:
            if ad in('Caus','Recip','Reflex'): ekl+=low(y)
            elif ad=='Pass': oz.append('E')
            else: break
        if ekl:
            v=mad[:-3]; b=govde if len(govde)>=len(v)-1 else v
            mad=b+ekl; mad=mad+('mek' if [c for c in mad if c in 'aeıioöuü'][-1] in 'eiöü' else 'mak')
        if '+' in g and ':Neg' in g: oz.append('O')
        bic={'Inf1':'k','Inf2':'m','Inf3':'ş','PastPart':'d','FutPart':'c','PresPart':'y','AorPart':'r','NarrPart':'s'}
        for _,ad in cati:
            if ad in bic: oz.append(bic[ad]); break
        if tur=='Noun':
            hal=next((HAL[h] for h in re.findall(r'[:+]([A-Z][a-z]+)\b',son) if h in HAL),'n'); iy=next((IYE[h] for h in re.findall(r'[:+](P\d(?:sg|pl))\b',son)),'0'); oz.append('='+hal+iy)
            # -mA, -Iş: adlaşmış biçim
            i=next((i for i,x in enumerate(gr) if re.search(r':(?:Inf2|Inf3)→',x)),None)
            if i is not None and i==len(gr)-1:
                ad=low(''.join(re.sub(r'\+[^:|+]*','',re.sub(r':[^+|]*','',p)) if False else ''.join(s.split(':')[0] for s in p.split('+') if ':' in s) for p in gr[:i])+gr[i].split(':')[0])
                oz.append('@'+ad)
        return f"{mad}|V|{''.join(oz)}"+('' if tur!='Verb' else '!')
    # ad soylu: türemiş madde
    m0=kok
    if len(gr)>1:
        y=low(''.join(s.split(':')[0] for s in gr[0].split('+') if ':' in s))
        for x in gr[1:]:
            q=re.match(r'([^:→+|]*):([A-Za-z0-9]+)',x)
            s,ad=(low(q.group(1)),q.group(2)) if q else ('',re.split(r'[→+]',x)[0])
            if ad in('Rel','Zero','Cop','Pres'): break
            y+=s; m0=y
        for a,b in DON.items():
            if m0.endswith(a): m0=m0[:-3]+b
    hal=next((HAL[h] for h in re.findall(r'[:+]([A-Z][a-z]+)\b',son) if h in HAL),'n'); iy=next((IYE[h] for h in re.findall(r'[:+](P\d(?:sg|pl))\b',son)),'0')
    c='c' if 'A3pl' in son else ''
    if ':Rel' in g or '|ki:' in g: hal='k'
    t=TUR.get(tur,'X')
    if t=='V': t='N' if kt=='Noun' else TUR.get(kt,'X'); c+='!'
    if ozel: t='E'
    return f"{m0}|{t}|{hal}{iy}{c}" if t in 'NEAMR' else f"{m0}|{t}|"
def isle(l):
    global A
    if A is None: A=zeyrek.MorphAnalyzer()
    out=[]
    for p in A.disambiguate(l.strip()):
        try: x=madde(p.formatted) if p.formatted else None
        except Exception: x=None
        w=low(p.word)
        out.append((x or f'{w}|?|').replace(' ','_'))
    return ' '.join(out)
if __name__=='__main__':
    if sys.argv[1]=='dene':
        for s in ["Yöntemin kararlılığı önemli ölçüde artmıştır.","Kurul kararını dün açıkladı, çalışmanın değerlendirilmesine karar verildi.","Araştırmada elde edilen bulgulara dikkat çekilmiştir.","Ankara'daki öğrencilerin kitaplığını yeniden düzenlettirdik.","Modelin çalışması hızlandırıldı."]: print(isle(s))
        sys.exit()
    for g in sys.argv[1:]:
        t=time.time(); n=0
        with Pool(2) as pool, open(f'derlem/{g}.txt',encoding='utf-8') as h, open(f'cozum/{g}.txt','w',encoding='utf-8') as o:
            for r in pool.imap(isle,h,chunksize=400): o.write(r+'\n'); n+=r.count(' ')+1
        print(g,n,f'{time.time()-t:.0f} sn',flush=True)
