"""kaliplar.csv: tek sözcüklü Türkçe terimler hangi taban türünden hangi ek zinciriyle kurulmuş. `turet` adayları bu sayıma göre dizer."""
import yol
import sys,collections,csv,math
import sozluk as S,turetim as T
SONUC=('sonuç',); K={'mA':('işlem',),'(I)m':('sonuç','işlem'),'GI':SONUC,'(I)ntI':SONUC,'I':SONUC,'ad-(I)n':SONUC,'(I)t':('sonuç','araç'),'GA':('sonuç','araç'),'(A)nAk':('sonuç','yer'),'Am':SONUC,
 '(y)IcI':('araç','yapan','yatkın'),'(A)ç':('araç',),'GAç':('araç',),'(X)r':('araç','yapan'),'(A)k':('yer','araç','nitelik'),'(I)k':('nitelik','sonuç'),'GIn':('nitelik',),'(I)lI':('nitelik',),'mIş':('nitelik',),
 'GAn':('yatkın','nitelik'),'(y)AbIlIr':('yatkın',),'mAz':('yoksun',),'(y)An':('yapan',),'mAn':('yapan',),'(y)Iş':('tarz','işlem'),'lI':('nitelik','ilgi'),'sIz':('yoksun',),'sAl':('ilgi',),'(A)l':('ilgi',),
 'CI':('yapan',),'CIl':('yatkın',),'CIk':('küçük',),'sI':('benzer',),'(I)msI':('benzer',),'DAş':('ortak',),'CA':('tarz',),'gil':('topluluk',),
 'lA':('kılma',),'lAştIr':('kılma',),'ettirgen':('kılma',),'lAş':('olma',),'lAn':('olma',),'sA':('olma',),'eylem-(A)l':('olma',)}
def kavramlar(z,tur):
    if z[-1]!='lIk': return K.get(z[-1],())
    once=z[-2] if len(z)>1 else ''
    return ('öğreti',) if once=='CI' and tur in('ad','sıfat') else ('özellik',) if once or tur=='sıfat' else ('yer','topluluk')
def zincir(ekler):
    out=[]
    for e in map(T.norm,ekler):
        if e=='ettirgen' and out and out[-1]=='lAş': out[-1]='lAştIr'
        else: out.append(e)
    return tuple(out)
def ornekler():
    """(terim, taban, taban türü, zincir): her terim, ağın gösterdiği her derinlikteki tabanıyla."""
    n=collections.Counter()
    for r in S.tablo('terimler.tsv.gz'):
        if ' ' not in r['tr'] and r['tr'] in T.ag(): n[r['tr']]+=int(r['tez'] or 0)+3*int(r['makale'] or 0)
    for w,v in n.items():
        if v<3: continue
        ekler=[]
        for a in T.yapi(w)[:4]:
            if a['ek']=='+' or ' ' in a['taban']: break
            ekler.insert(0,a['ek']); t=a['taban']; yield w,t,T.taban_turu(t,T.taban_coz(t)[2]),zincir(ekler),v
# terimde seyrek ama kavramının tek ya da ana yolu olan açık ekler
EK=[('ad',('lAştIr',)),('ad',('lAş',)),('ad',('DAş',)),('ad',('DAş','lIk')),('ad',('CIl',)),('ad',('gil',)),('ad',('(I)msI',)),('ad',('sI',)),('sıfat',('(I)msI',)),('sıfat',('DAş',)),('ad',('lAştIr','(y)IcI')),('ad',('lAştIr','mA')),('ad',('lAş','mA')),
    ('geçişli',('mAz',)),('geçişsiz',('mAz',)),('geçişsiz',('mAz','lIk')),('geçişli',('çatı','mAz')),('geçişli',('(I)lI',)),('geçişli',('mIş',)),('geçişsiz',('mIş',))]
EYLEM=('lA','lAn','lAş','lAştIr')
if __name__=='__main__':
    C=collections.Counter(); O=collections.defaultdict(list)
    for w,t,tur,z,v in ornekler():
        if tur=='sıfat' and 'sıfat' not in T.ek_dizini()[z[0]]['taban'].split('; '): continue   # `yetersiz`: taban sözlükte sıfat, ek ad ister
        if tur and kavramlar(z,tur): C[tur,z]+=1; O[tur,z].append((v,w))
    acik=lambda z: all(T.islek(e)=='açık' for e in z)
    R=[(tur,z,n) for (tur,z),n in C.items() if n>=3 or (acik(z) and n>=1)]; R+=[(t,z,C[t,z]) for t,z in EK if (t,z,C[t,z]) not in R]
    # Yeni eylem hangi ekle kuruluyor? Sözlükte olmayan eylemlerdeki pay ile terimlerdeki pay oranının karekökü: sıfattan `-lA` yerine `-lAş`, `-lAştIr`
    YENI=collections.Counter()
    for r in S.tablo('turetim.tsv.gz'):
        if r['ek'] in EYLEM and r['dayanak']=='derlem': YENI[T.taban_turu(r['taban'],T.taban_coz(r['taban'])[2]),r['ek']]+=1
    print('sözlükte olmayan eylemler:',dict(YENI)); egilim={}
    for tur in ('ad','sıfat'):
        a={e:sum(n for (t,z),n in C.items() if t==tur and z[0]==e)+1 for e in EYLEM}; b={e:YENI[tur,e]+1 for e in EYLEM}
        for e in EYLEM: egilim[tur,e]=.5*math.log(b[e]/sum(b.values())/(a[e]/sum(a.values())))
    puan=lambda tur,z,n: math.log(n+.25)+egilim.get((tur,z[0]),0)-3*sum(T.islek(e)!='açık' for e in z)
    sira={'geçişli':0,'geçişsiz':1,'ad':2,'sıfat':3}; R.sort(key=lambda x:(sira[x[0]],-x[2],x[1]))
    with open(S.VERI/'kaliplar.csv','w',encoding='utf-8',newline='') as h:
        c=csv.writer(h,lineterminator='\n'); c.writerow(('taban','kalip','kavram','terim','puan','ornek'))
        for tur,z,n in R: c.writerow((tur,' '.join(z),'; '.join(kavramlar(z,tur)),n,f'{puan(tur,z,n):.2f}',' '.join(w for _v,w in sorted(O[tur,z],reverse=True)[:5])))
    print(len(R),'kalıp',{t:sum(1 for x in R if x[0]==t) for t in sira})
