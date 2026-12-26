"""palet.csv: modelin kaçındığı sıradan ve aşırı kullandığı şişen sözcükler. Ölçüt sayıyla, konu sözcükleri elle ayıklandı."""
import yol
import pickle,csv,sys,re,collections
import sozluk as S
T=pickle.load(open('palet.pkl','rb')); D={o['w']:o for o in pickle.load(open('donem3.pkl','rb'))}
g3=['akademik','haber','blog']; TUR={'N':'ad','A':'sıfat','V':'eylem','D':'belirteç','P':'ilgeç','C':'bağlaç','R':'adıl','T':'belirleyici'}
# elle okunmuş genel sözcükler: konu adı (hükümet, banka, savaş …), sayı ve özel ad alınmadı
SIR='''biz/R ki/C fakat/C ait/P pek/D yine/D dair/P dolayısıyla/D nitekim/D öyle/D beraber/P rağmen/P meselâ/D dolayı/P fazla/D dahi/C birtakım/T zira/C kısaca/D bazı/R hâlen/D maalesef/D
bahsetmek/V değinmek/V inanmak/V varmak/V başarmak/V faydalanmak/V rastlamak/V zannetmek/V anmak/V nitelendirmek/V konmak/V içermek/V gelişmek/V bilmek/V barındırmak/V
ilgili/A diğer/A isimli/A başka/A çeşitli/A bütün/A mümkün/A gerekli/A herhangi/A belli/A türlü/A değişik/A faydalı/A yok/A böyle/A
konu/N şekil/N örnek/N taraf/N içeri/N söz/N sebep/N gelişme/N isim/N düşünce/N kelime/N defa/N tane/N adet/N husus/N netice/N tarz/N vakit/N sene/N ihtimal/N sıkıntı/N esna/N çeşit/N yarar/N birçok/T dünya/N insan/N'''.split()
SIS='''yalnızca/D yeniden/D doğrudan/D artırmak/V azaltmak/V güçlendirmek/V vurgulamak/V sergilemek/V kolaylaştırmak/V iyileştirmek/V dönüştürmek/V yapılandırmak/V derinleştirmek/V sunmak/V
kritik/A modern/A düzenli/A kapsayıcı/A esnek/A kalıcı/A bütüncül/A katmanlı/A sistematik/A sınırlı/A odaklı/A temelli/A belirleyici/A derinlemesine/D
biçim/N koşul/N deneyim/N etkileşim/N dönüşüm/N mekanizma/N süreklilik/N derinlik/N erişilebilirlik/N potansiyel/N eksen/N katman/N'''.split()
rows=[]; red=[]
for yon,L in (('sıradan',SIR),('şişen',SIS)):
    for w in L:
        m,p=w.split('/'); v={g:T[g][w] for g in g3 if w in T[g]}; d=D.get(w)
        if yon=='sıradan': ok=len(v)>=2 and sum(x[2]<=0.6 for x in v.values())>=2 and sum(x[5]>=5 for x in v.values())>=2
        else:
            a=v.get('akademik'); ok=(len(v)>=2 and sum(x[2]>=1.3 for x in v.values())>=2 and sum(x[4]>=5 for x in v.values())>=2) or (a and a[2]>=1.5 and a[4]>=5 and d and d['lo']>=1.3)
        if not ok: red.append((w,[(round(x[2],2),x[4],x[5]) for x in v.values()],(round(d['rr'],1),round(d['lo'],1)) if d else '')); continue
        rows.append([S.guncel_yazim(m),TUR[p],yon]+[f"{v[g][2]:.2f}" if g in v else '' for g in g3]+[max(x[5] if yon=='sıradan' else x[4] for x in v.values())]+([f"{d['rr']:.2f}",f"{d['lo']:.2f}",f"{d['hi']:.2f}"] if d and (d['lo']>1.1 or d['hi']<.9) else ['','','']))
# kalıplaşmış eylemler: ham metinde desenle sayılır
import kullanim as K, turetim
KALIP="""var olmak;ele almak;söz konusu olmak;iddia etmek;üzerinde durmak;göz önüne almak;göz önünde bulundurmak;satın almak;arz etmek;sebep olmak;neden olmak;mümkün olmak;mümkün değil;ilgili olmak;bilgi vermek;talep etmek;yerine getirmek;örnek olmak;dikkate almak;teşkil etmek;ele geçirmek;bir araya gelmek;söz etmek;zarar vermek;kaleme almak;öne sürmek;gündeme gelmek;dâhil olmak;maruz kalmak;devam etmek;devam ettirmek;yardım etmek;önem vermek;temin etmek;talepte bulunmak;belli olmak;kabul etmek;ortaya çıkmak;sahip olmak;terk etmek;yola çıkmak""".split(';')
W=re.compile(r"\w+(?:['’]\w+)?"); MET={}
for g in g3:
    h=S.tr_lower(open(f'derlem/{g}.txt',encoding='utf-8').read()); L=[S.tr_lower(l) for l in open(f'derlem/ai_{g}.txt',encoding='utf-8')]; M=[l.strip() for l in open(f'ai/{g}.tsv',encoding='utf-8')]
    bm=collections.defaultdict(list)
    for l,m in zip(L,M): bm[m].append(l)
    MET[g]=(h,len(W.findall(h)),{m:'\n'.join(v) for m,v in bm.items()})
for k in KALIP:
    d=re.compile(rf"(?<!\w){K.kalip_deseni(k).replace('dâhil','d[âa]hil')}(?!\w)"); v={}
    for g in g3:
        h,nh,bm=MET[g]; x=len(d.findall(h))/nh*1e6; na=sum(len(W.findall(t)) for t in bm.values()); a=sum(len(d.findall(t)) for t in bm.values())
        if x>=30: v[g]=(x,((a+.5)/na*1e6)/x,sum(len(d.findall(t))/len(W.findall(t))*1e6<x for t in bm.values()))
    if len(v)>=2 and sum(z[1]<=0.7 for z in v.values())>=2 and max(z[1] for z in v.values())<=1.0: rows.append([k,'eylem','kalıp']+[f"{v[g][1]:.2f}" if g in v else '' for g in g3]+[max(z[2] for z in v.values()),'','',''])
    else: red.append((k,{g:(round(z[0]),round(z[1],2),z[2]) for g,z in v.items()}))
rows.sort(key=lambda r:({'sıradan':0,'kalıp':1,'şişen':2}[r[2]],[('abcçdefgğhıijklmnoöprsştuüvyz'.find(c)) for c in r[0].translate(str.maketrans('âîû','aiu'))]))
with open(S.VERI/'palet.csv','w',encoding='utf-8',newline='') as h:
    c=csv.writer(h,lineterminator='\n'); c.writerow(['sozcuk','tur','yon','akademik','haber','blog','model','donem','donem_alt','donem_ust']); c.writerows(rows)
print(len(rows),collections.Counter(r[2] for r in rows)); print('ölçüte uymayan',red)
