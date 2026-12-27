"""Süzgeçte düşen ama terim kuran tek sözcükler: genel İngilizce sözcükler (`ground`, `gene`, `tracking`) ve iki dilde aynı yazılanlar (`problem`). Listeler okundu (26 Aralık 2026)."""
import yol
import re,sys,collections
import sozluk as S,turetim as T
from wordfreq import zipf_frequency as zf
# aynı yazım: İngilizce sütunu Türkçe metinden gelenler ve Türkçesi başka yazılanlar
AYNI_DISI=set('''standart alfa personel organize tarih reel tire inci para nail manuel yaman kale usul serin kaza ince lazer bant profil polis nice blok stabilize flor mani dere ayak plastik eter elektron sure karma vana post master
 random inan mobil elit amin arter gama salin marn mangan genom emboli prob lift cart bold restore slap inal optimize star stop talk mouse mail ring link mesh marker determinant ramp slot haram chat notebook'''.split())
AYNI_AZ=set('problem element total global limit trend transport dominant mental gamma format sediment online partner server fiber apron realist mason tandem marina segment portal solvent antagonist abdomen damper dogma banker illegal broker font site poster factoring soda filament'.split())
# genel sözcük: terim değil, bağlaç, belirteç, belirsiz niteleme ya da eylem çekimi
EN_DISI=set('''various given higher lower best especially considered major present provide become except around including considering further rather today below alone leave united highly newly mostly became according following existing remaining
 becoming getting going being having coming making doing taking giving showing bringing putting trying wanting needing seeing looking finding? else ever even every each either neither other another both all any some many much more most few less least own
 still yet already again always never often sometimes soon later now then here there thus therefore however although though while since because until unless whether instead despite beside besides within without upon toward towards through throughout between among
 across along against about over under above beyond behind before after during per via like unlike such same different similar only just too very quite almost enough up down out off away back together apart
 thing something anything nothing everything someone anyone everyone people person man men woman women boy girl child children way ways kind sort lot lots
 did done made got gone went came took gave saw knew thought said told asked felt kept left held led met paid put ran sent set sat stood taken given known shown seen'''.replace('?','').split())
HAFIF=set('el neden sebep devam kabul dahil ilgili tespit karar katkı var yok yer orta ad adlı tercih takip ifade rapor temsil teşvik talep hizmet ihtiyaç etki sonuç kalem ilan terk fark mücadele tehdit iddia tavsiye yeniden aynı nitekim'.split())   # birleşik eylemin adı ya da kalıbın parçası: `elde edilen` → `el`
DUZENSIZ=set('built lost frozen grown shown proven worn drawn written bound broken driven hidden fed met kept led sent spent wrote began begun became took brought bought caught felt found fought understood chosen forced armed'.split())
EN_DISI2=set('''physical earlier earliest creation succeed semi desing immediate john george york david paul michael washington version once indeed meanwhile alongside ahead placement strengthen beat longer owing concerning relating regarding dominant
 leaving asking telling knowing attending causing becoming containing providing affecting explaining comparing assuming accepting replacing introducing presenting contributing participating handling dealing underlying helping raising losing staying lowering informing answering hiding demanding threatening traveling
 helped sized titled entitled dated non expect meantime happening restored laying suited dying strengthening closing typing fiction sole fired opposing succeeded'''.split())
EKLE={('tracking','takip'),('ground','yer'),('track','takip'),('keeping','tutma'),('lunar','ay'),('launch','fırlatma')}
def sifat(t):
    s=t.split()[-1]
    return bool(re.search(r'(?:l[ıiuü]|m[ıiuü]ş|s[ıiuü]z|sal|sel)$',s)) or T.niteleme_turu(s) in 'SBs'
def katilim(w):
    """çekimli ortaç ya da edilgen eylem adı: `gelişen`, `sağlanma`"""
    s=w.split()[-1]
    if re.search(r'm[ae]k$',s): return True
    if re.search(r'[ae]n$|[ae]cak$|[ae]cek$|d[ıiuü][kğ][ıi]?$',s): return not (s in S.dizin_madde() and not any(r['ek']=='(y)An' for r in T.ag().get(s,())))
    if m:=re.fullmatch(r'(\w+)m[ae]',s): z=T.yapi(T.mastar(m[1])); return bool(z) and z[0]['ek'] in T.EDILGENLER and T.mastar(m[1]) not in('kullanmak','öğrenmek','bağlanmak','beslenmek','ısınmak')
    return False
def geri(dusen):
    """dusen: {neden: [(sayı, en, tr, pay)]} → eklenecek (en, tr) kümesi"""
    out=set(); D=S.dizin_madde(); from kullanim import profiller; PR=profiller()
    for n,e,t,p in dusen['aynı yazım']:
        if ' ' in t or n<8 or t in AYNI_DISI or not(t in D or t in PR): continue
        if (p>=.3 and zf(e,'en')>=2.2) or t in AYNI_AZ: out.add((e,t))
    for n,e,t,p in dusen['genel sözcük']:
        if n<20 or e in EN_DISI or e.endswith('ly') or "'" in e or len(t.split())>2 or katilim(t): continue
        if e in EN_DISI2 or t in HAFIF: continue
        ed=e in DUZENSIZ or (e.endswith('ed') and e not in('need','speed','seed','breed','bed','feed','weed','reed'))
        if ed and not sifat(t): continue
        if e.endswith('ing') and p<.1 and n<200: continue
        if p>=.06 or (p>=.04 and n>=200): out.add((e,t))
    return out|{(e,t) for v in dusen.values() for _n,e,t,_p in v if (e,t) in EKLE}
