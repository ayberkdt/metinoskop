"""turetim.tsv.gz ve ekler.csv: sözcük ağı ile ölçülmüş işleklik."""
import yol
import sys,pickle,collections,gzip,re,csv
import sozluk as S
VERI=S.VERI
def tr_sira(s): return [('abcçdefgğhıijklmnoöprsştuüvyz'.find(c) if c in 'abcçdefgğhıijklmnoöprsştuüvyz' else 40+ord(c)%60) for c in S.tr_lower(s).translate(str.maketrans('âîû','aiu'))]
def yaz(ad,bas,rows):
    m='\t'.join(bas)+'\n'+''.join('\t'.join(str(x) for x in r)+'\n' for r in rows); b=gzip.compress(m.encode('utf-8'),9,mtime=0); (VERI/ad).write_bytes(b); print(ad,len(rows),'satır',round(len(b)/1024),'KB')
KAL='aıouâû'
def mast(b): return b[:-1]+('mak' if next((c for c in reversed(b[:-1]) if c in S.UNLULER),'e') in KAL else 'mek') if b.endswith('-') else b
A=pickle.load(open('ag_sozluk.pkl','rb')); Y=pickle.load(open('ag_yeni.pkl','rb')); F=pickle.load(open('sayim_F.pkl','rb')); Z=pickle.load(open('sayim_tez_F.pkl','rb'))
n=collections.Counter()
for D in (F,Z):
    for (m,t),v in D['F'].items():
        if t in 'NAVDPC': n[m,'eylem' if t=='V' else 'ad']+=sum(v)
SIF={'lI','sIz','sAl','(A)l','(y)AbIlIr','(I)msI','(I)lI','GIn','(I)k','mAz','CIl','sıfat-(I)l','eylem-sAl','ki','mIş','(y)AsI'}
tur={}; 
for r in S.tablo('kokler.tsv.gz'): tur.setdefault(r['kok'],set()).add(r['tur'])
for r in S.tablo('turkce.tsv.gz'): tur.setdefault(S.tr_lower(r['madde']),set()).add(r['tur'])
VT={}
for r in S.tablo('turkce.tsv.gz'): VT.setdefault(S.tr_lower(r['madde']),set()).add(r['tur'])
rows=[]
for D in (A,Y):
    for (w,t),(b,i,d) in D.items():
        s=(VT.get(w) or tur.get(w) or set())-{'eylem'}
        tt='eylem' if t=='eylem' else next((x for x in ('ad','sıfat','belirteç') if x in s),'') or next(iter(sorted(s)),'') or ('sıfat' if i in SIF else 'belirteç' if i=='CA' else 'ad')
        rows.append([w,tt,mast(b),'',i,d,n[w,t] or ''])
# köken metninde tabanın türü ya da eki açık olup dizindeki kurala uymayan sözcükler (elle okundu, 26 Aralık 2026)
ELLE={'akman':('ak','mAn'),'dikey':('dik','(A)y'),'düzey':('düz','(A)y'),'yüzey':('yüz','(A)y'),'eşey':('eş','(A)y'),'eşit':('eş','(I)t'),'yaşıt':('yaş','(I)t'),'karşıt':('karşı','(I)t'),'araç':('ara','(A)ç'),
 'genelge':('genel','GA'),'kocaman':('koca','mAn'),'korucu':('korumak','(y)IcI'),'kurul':('kurmak','sıfat-(I)l'),'sanal':('sanmak','(A)l'),'sinsi':('sinmek','sI'),'solak':('sol','(A)k'),'topak':('top','(A)k'),
 'yatsı':('yatmak','sI'),'ılıca':('ılı','CA'),'biner':None,'onar':None,'kısacası':None,'koklaşmak':None,'gereç':None,
 'karlılık':None,'kârlılık':('kârlı','lIk'),'gözenek':('göz','(A)nAk'),'bağıl':('bağ','sıfat-(I)l'),'ulaştırmak':('ulaşmak','DIr'),'asal':None,'özelik':None,'ödem':None,'yarışmak':None,'atlamak':None,'deizm':None,'teizm':None,'otizm':None,
 'anlı':None,'eslik':None,'essiz':None,'itli':None,'itlik':None,'isçi':None,'aycı':None,'imli':None,'seci':None,'adcı':None,'inli':None}
IKI=set('ad ak al an ar at av ay az ek el em en er es et ev iç im in ip iş it iz ne ok on ot oy öz su un us uz uç üç üs ün ah of oh uf me am'.split())   # iki harfli gerçek adlar; ötekiler çözümleme artığıdır: `ge+li`, `re+ci`
rows=[r for r in rows if r[5]=='köken' or len(r[2])>2 or r[2] in IKI]
rows=[r for r in rows if r[0] not in ELLE]+[[w,'eylem' if re.search('m[ae]k$',w) else 'sıfat' if w in ('bağıl','dikey','eşit','kocaman','sanal','sinsi','solak','karşıt') else 'ad',x[0],'',x[1],'köken',n[w,'eylem' if re.search('m[ae]k$',w) else 'ad'] or n[w.translate(str.maketrans('âîû','aiu')),'ad'] or ''] for w,x in ELLE.items() if x]
# köken kaydında iki sözcükle kurulmuş birleşikler
M={S.tr_lower(r['madde']) for r in S.tablo('turkce.tsv.gz')}|set(tur); ZATEN={r[0] for r in rows}; BIC=set('tan dan ten den na ne nin nın dır dir ta te da de ma me'.split()); gor=set()
for r in S.tablo('turkce.tsv.gz'):
    w=S.tr_lower(r['madde']); m=re.search(r"([a-zçğıöşüâîû]+) (?:\([^)]*\) )?\+ ([a-zçğıöşüâîû]+)(?: \([^)]*\))?(?:[.,;]|$| \+)",r['koken'])
    if not m or w in ZATEN or w in gor or len(w)>32: continue
    a,b=m.groups()
    if a in M and b in M and len(a)>1 and len(b)>1 and a not in BIC and b not in BIC and w[:2]==a[:2] and w not in ('amparator','iple','elle','alla'): gor.add(w); rows.append([w,r['tur'],a,b,'+','köken',n[w,'eylem' if r['tur']=='eylem' else 'ad'] or ''])
# -(y)AbIlIr ve -(y)AbIlIrlIk: sürdürülebilirlik ← sürdürülebilir ← sürdürülmek ← sürdürmek
import turetim as T
VAR={r[0] for r in rows}; EYL={k for k,v in tur.items() if 'eylem' in v}
CATI=collections.defaultdict(list)
for v in EYL:
    if re.search(r'm[ae]k$',v) and ' ' not in v: CATI[T.edilgen(T.govde(v))].append(v)
SOZLUK=M|{w for w,_t in n}
def ekle_satir(*r):
    if r[0] not in VAR: VAR.add(r[0]); rows.append(list(r))
for w in sorted(SOZLUK):
    m=re.fullmatch(r'(\w{2,}?)(y?)([ae])bilir(li[kğ])?',w)
    if not m or ' ' in w or (w not in M and n[w,'ad']<3): continue
    g=m.group(1); e=T.mastar(g)
    if e not in VAR and e not in EYL:
        kay=sorted((v for v in CATI.get(g,()) if (v,g)!=('solmak','solun')),key=lambda v:-sum(n[v,x] for x in('eylem','ad')))
        ad=g[:-3] if re.search(r'l[ae]n$',g) else ''
        if kay: ekle_satir(e,'eylem',kay[0],'','çatı-(I)n' if g[-1]=='n' else 'çatı-(I)l','kural',n[e,'eylem'] or '')
        elif ad in M and T.ekle(ad,'lAn',False)==g: ekle_satir(e,'eylem',ad,'','lAn','kural',n[e,'eylem'] or '')
        else: continue
    s=w[:-3] if m.group(4) else w
    ekle_satir(s,'sıfat',e,'','(y)AbIlIr','kural',n[s,'ad'] or '')
    if m.group(4): ekle_satir(w,'ad',s,'','lIk','kural',n[w,'ad'] or '')
# sözlükte ya da terim tablosunda bulunan, bağı köken kaydından çıkmayan türevler: 759 aday okundu
for r in csv.DictReader(open(yol.ELLE+'/turetim_elle.csv',encoding='utf-8')):
    ey='eylem' if re.search('m[ae]k$',r['sozcuk']) else 'sıfat' if r['ek'] in SIF|{'(X)r','(y)An','GAn'} else 'ad'
    ekle_satir(r['sozcuk'],ey,r['taban'],'',r['ek'],'kural',n[r['sozcuk'],'eylem' if ey=='eylem' else 'ad'] or '')
G=S.guncel_yazim; T_={}
for r in rows:
    r[0],r[2]=G(r[0]),G(r[2]); r[3]=G(r[3]) if r[3] else ''
    T_.setdefault((r[0],r[1],r[2],r[3],r[4]),r)
rows=list(T_.values())
rows.sort(key=lambda r:(tr_sira(r[0]),r[1])); yaz('turetim.tsv.gz',['sozcuk','tur','taban','ikinci','ek','dayanak','sayi'],rows)
print(collections.Counter(r[5] for r in rows),sum(1 for r in rows if r[4]=='+'))
out,az=pickle.load(open('verim_tez.pkl','rb')); E=list(csv.DictReader(open(yol.ELLE+'/ekler_elle.csv',encoding='utf-8')))
KAPALI={'I','ad-(I)n','(I)ş','çatı-(I)n','çatı-(I)l','DA','mAk'}   # yeni görünenler okunduğunda çekim ya da çözümleme hatası çıktı
for e in E:
    s,v,N,n1,P,d=out[e['id']]; e['sozluk_tur']=s; e['derlem_tur']=v; e['yeni_tur']=0 if e['id'] in KAPALI else d
    e['isleklik']='açık' if e['yeni_tur']>=40 or e['id'] in('çatı-(I)l','çatı-(I)n') else 'yarı açık' if e['yeni_tur']>=10 else 'kapalı'
with open(VERI/'ekler.csv','w',encoding='utf-8',newline='') as h:
    c=csv.DictWriter(h,['id','gosterim','arketip','taban','sonuc','govde','grup','islev','kavram','terimde','kisit','ornek','sozluk_tur','derlem_tur','yeni_tur','isleklik'],lineterminator='\n'); c.writeheader(); c.writerows(E)
print(collections.Counter(e['isleklik'] for e in E)); print([ (e['id'],e['yeni_tur']) for e in E if e['isleklik']!='kapalı'])
