"""Bilim alanı sınıflayıcısı: TR Dizin konu etiketleriyle eğitilmiş çok terimli naif Bayes. Tez cümlelerine çevresiyle (±4 cümle) uygulanır."""
import yol
import json,re,collections,sys,pickle
import numpy as np, scipy.sparse as sp
AL=['sağlık','yaşam ve tarım','kimya ve malzeme','fizik ve gök bilimi','matematik ve istatistik','bilişim','mühendislik','yer bilimleri','eğitim','iktisat ve işletme','hukuk ve siyaset','toplum ve ruh bilimi','beşerî bilimler']
K=[(0,r'> Tıp >|Eczacılık|Veteriner|Diş Hek|Hemşire|Sağlık Pol|Beslenme|Bağımlılı'),(4,r'Matematik$|İstatistik ve Olas|Fizik, Matematik'),(5,r'Bilgisayar|Robotik|Telekom|Bilgi, Belge|Tıbbi İnformatik'),(7,r'Jeo|Maden|Mineral|Meteoroloji|Su Kaynak|Limnol|Oşinog|Paleont|Coğrafya|Petrol'),
   (2,r'Kimya|Malzeme|Polimer|Metalürji|Nanobilim|Spektro|Fizikokimya'),(3,r'Fizik|Astronomi|Optik|Termodinamik|Akustik|Nükleer|Mikroskopi'),(1,r'Biyoloji|Bitki|Zooloji|Ziraat|Ekoloji|Balıkçılık|Entomo|Mantar|Kuş|Viroloji|Genetik|Parazit|Gıda|Orman|Deniz ve Tatlı|Biyoçeş|Çevre Bilim|Çeşitlil'),
   (6,r'Mühendis|Enerji|Taşınım|Denizcilik|İnşaat|Savunma|Yeşil|Görüntüleme'),(8,r'Eğitim'),(9,r'İktisat|İşletme|Otelcilik|Ekonomi'),(10,r'Hukuk|Siyasi|Kamu Yön|Uluslararası|Krimin'),
   (12,r'Tarih|Edebi|Din Bil|Felsefe|Sanat|Folklor|Arkeoloji|Dil ve|Müzik|Tiyatro|Ortaçağ|Beşeri|Mantık|Mimarlık|Film|Asya|Etik'),(11,r'Sosyal')]
def alan(s):
    for k,r in K:
        if re.search(r,s): return k
    return None
def madde(l):
    o=[]
    for x in l.split():
        p=x.split('|')
        if len(p)>=3 and p[1] in 'NAV' and len(p[0])>2: o.append(p[2].split('@')[1].rstrip('!') if p[1]=='V' and '@' in p[2] else p[0])
    return o
if __name__=='__main__':
    m=json.load(open('trdizin_meta.json')); L=open('cozum/trdizin.txt',encoding='utf-8').read().split('\n')
    X=[];Y=[]
    for r,l in zip(m,L):
        c=collections.Counter(alan(s[2]) for s in r[2]); c.pop(None,None)
        if not c: continue
        t=sum(c.values()); y=np.zeros(len(AL)); 
        for k,n in c.items(): y[k]=n/t
        X.append(collections.Counter(madde(l))); Y.append(y)
    Y=np.array(Y); print(len(X),dict(zip(AL,Y.sum(0).round())))
    df=collections.Counter(w for c in X for w in c); V=[w for w,n in df.items() if n>=5]; ix={w:i for i,w in enumerate(V)}; print('sözcük',len(V))
    r=[];c=[];v=[]
    for i,d in enumerate(X):
        for w,n in d.items():
            if w in ix: r.append(i);c.append(ix[w]);v.append(np.log1p(n))
    M=sp.csr_matrix((v,(r,c)),shape=(len(X),len(V)))
    def egit(I):
        C=(M[I].T@Y[I]).T+0.1; T=np.log(C/C.sum(1,keepdims=True)); 
        pr=np.log(np.ones(len(AL))/len(AL)); return T,pr
    rng=np.random.default_rng(0); F=rng.integers(0,5,len(X)); d1=d2=n=0; conf=np.zeros((13,13))
    for f in range(5):
        T,pr=egit(np.where(F!=f)[0]); J=np.where(F==f)[0]; S=M[J]@T.T+pr; p=S.argmax(1); d1+=(Y[J,p]>0).sum(); d2+=(Y[J].argmax(1)==p).sum(); n+=len(J)
        for a,b in zip(Y[J].argmax(1),p): conf[a,b]+=1
    print(f'5 katlı: etiketlerinden biri {d1/n:.3f}, baskın etiket {d2/n:.3f}'); print(np.round(conf/conf.sum(1,keepdims=True),2).diagonal())
    T,pr=egit(np.arange(len(X))); pickle.dump((AL,ix,T,pr),open('alan.pkl','wb'))
