"""Tablo üreticilerinin ortak yükleyicileri."""
import yol
import sys,pickle,collections,gzip,re,math,csv,json
import sozluk as S
VERI=S.VERI
TURAD={'N':'ad','A':'sıfat','V':'eylem','D':'belirteç','P':'ilgeç','C':'bağlaç','R':'adıl','M':'sayı','T':'belirleyici','J':'ünlem'}
GENEL=['haber','blog','yorum','mizah','ansiklopedi','edebiyat','teknik','hukuk']; AKAD=['akademik','tez']
R=pickle.load(open(yol.IS+'/sayim.pkl','rb')); Z=pickle.load(open(yol.IS+'/sayim_tez.pkl','rb'))
G=R['G']+['tez']; TOP=dict(zip(G,R['top']+Z['top'])); gi={g:i for i,g in enumerate(G)}
def birles(ad):
    """İki sayımı birleştirir ve ham sözlükleri bellekten düşürür. Birlikteliklerde türlerin ardından beş kanıt sayısı gelir (R['ek'])."""
    out=R.pop(ad); n=len(R['G'])
    for v in out.values(): v.insert(n,0)
    for k,v in Z.pop(ad).items():
        if k in out:
            o=out[k]; o[n]=v[0]
            for i,x in enumerate(v[1:],n+1): o[i]+=x
        elif v[0]>=2: out[k]=[0]*n+v
    return out
def tr_sira(s): return [('abcçdefgğhıijklmnoöprsştuüvyz'.find(c) if c in 'abcçdefgğhıijklmnoöprsştuüvyz' else 40+ord(c)%60) for c in S.tr_lower(s).translate(str.maketrans('âîû','aiu'))]
def yaz(ad,bas,rows,kok=VERI):
    m='\t'.join(bas)+'\n'+''.join('\t'.join(str(x) for x in r)+'\n' for r in rows)
    b=gzip.compress(m.encode('utf-8'),9,mtime=0); (kok/ad).write_bytes(b); print(ad,len(rows),'satır',round(len(b)/1024),'KB')
EKS=set()
M_SOZ={S.tr_lower(r['madde']) for r in S.tablo('turkce.tsv.gz')}|set(S.kok_ozellikleri())
