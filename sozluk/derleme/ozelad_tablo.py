"""ozel-ad.tsv.gz: özel ad ve kısaltmaların ek sınıfı. Satır: ad, sınıf, tanılayıcı gözlem, sınıfa uyan pay."""
import yol
import pickle,re,sys,collections
import sozluk as S,ozelad as O
from tablo_yaz import yaz
EK={s:set(O.ekler(s).values()) for s in O.SINIFLAR}; HEP=set().union(*EK.values())
ROMA=re.compile(r'[IVXLCM]+'); TUREMIS=re.compile(r'(?:l[ıiuü](?:l[ae]r)?|[cç][ae]|l[ae]r|l[ıiuü]k|[cç][ıiuü]l[ıiuü]k)$')
def cikar(ad,e):
    t={x:n for x,n in e.items() if x in HEP}; n=sum(t.values())
    if not n: return None
    puan={s:sum(k for x,k in t.items() if x in EK[s]) for s in O.SINIFLAR}; b=max(puan.values()); d=[s for s in O.SINIFLAR if puan[s]==b]; q=O.tahmin(ad); z=O.yazidan(ad)
    s=q if q in d else next((x for x in d if x[1]==z[1]),next((x for x in d if x[0]==z[0]),d[0]))
    # Ünsüzün sertliğini yazı belirler: `Test'de` sık bir yazım yanlışıdır, doğrusu `Test'te`. Okunmayan son `e`de sayım konuşur (`Skype'ta`).
    if s[1] in 'ys' and ad[-1].isalpha() and not (O.kisaltma(ad) and not O.sozcuk_gibi(ad)) and (h:=S.tr_lower(ad)[-1]) not in S.UNLULER+'c': s=s[0]+('s' if h in S.SERT+'xq' else 'y')
    elif s[1] in 'ys' and len(ad)>3 and ad.endswith('e') and puan[s[0]+'y']==puan[s[0]+'s']: s=s[0]+('s' if ad[-2] in S.SERT else 'y')
    return s,n,b/n
def tablo(c):
    out=[]
    for ad,e in c.items():
        if ROMA.fullmatch(ad) or ad=='oC' or re.fullmatch(r'\d+\w?|.',ad): continue
        r=cikar(ad,e)
        if not r: continue
        s,n,u=r; fark=s!=O.tahmin(ad)
        if re.search(r'an$',ad) and s[1]=='n' and (ad[:-2]+'arı' in c or ad[:-1]+'rı' in c or ad[:-1]+'nı' in c): continue  # tarama hatası: `Laboratuvan'nın`
        if ad[-1] in 'aıioöuü' and s[1] in 'ys' and n<20 and not O.kisaltma(ad): continue  # `Sema'ı`: ünlüyle biten yerli adda ünsüz sınıfı yanlış okumadır
        if n>=10 or n>=5 and u>=.9 and fark: out.append([ad,s,n,f'{100*u:.0f}'])
    adlar={r[0] for r in out}
    def tur(ad):  # Türkçe, Avrupalı, Türkler: türemiş ad kesme almaz, tabloda işi yok
        m=TUREMIS.search(ad); return bool(m) and not O.kisaltma(ad) and len(ad)-len(m[0])>=3 and (ad[:m.start()] in adlar or ad[:m.start()] in c)
    return sorted([r for r in out if not tur(r[0])],key=lambda r:(S.tr_lower(r[0]),r[0]))
# Derlemde tanığı olmayan ya da çok az olan adların okunuşu: elle (27 Aralık 2026). Sayı 0'dır, denetimde kullanılmaz.
ELLE='''OpenAI=ıy Anthropic=is Claude=uy ChatGPT=iv Midjourney=iv Face=is LangChain=iy Cursor=ıy Slack=is Notion=ıy Word=üy PowerPoint=is React=is Vue=uv Edge=iy Steam=iy Illustrator=ıy Bluesky=ıy Threads=is Jupyter=ıy Overleaf=is Renault=uv Peugeot=uv
 Bordeaux=uv Monet=iv Cézanne=ıy Cambridge=iy Princeton=ıy Leicester=ıy Edinburgh=uy Nature=ıy Science=ıs Joyce=us XML=iy LLM=iy Uber=iy Spotify=ıy Airbnb=iv'''
ELLE=dict(x.split('=') for x in ELLE.split())
if __name__=='__main__':
    c=pickle.load(open('ozel.pkl','rb')); R=tablo(c); print(len(R),'satır; kuraldan ayrılan',sum(r[1]!=O.tahmin(r[0]) for r in R),'; %90 altı',sum(int(r[3])<90 for r in R))
    V={r[0]:r for r in R}; R=[r for r in R if not(r[0] in ELLE and r[2]<20)]+[[a,s,0,''] for a,s in ELLE.items() if a not in V or V[a][2]<20]; R.sort(key=lambda r:(S.tr_lower(r[0]),r[0])); print('elle',sum(r[2]==0 for r in R))
    yaz('ozel-ad.tsv.gz',['ad','sinif','sayi','uyum'],R)
