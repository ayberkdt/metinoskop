"""Kesme işaretiyle ayrılmış ekler: özel ad ve kısaltmanın hangi eki aldığı. Büyük harfi koruyan insan metinleri, 30 Kasım 2022 öncesi."""
import yol
import re,collections,pickle
P=re.compile(r"(?<![\w'’.@/-])((?:[A-ZÇĞİÖŞÜÂÎÛ]|[a-z]{1,3}(?=[A-Z])|\d{1,3}(?=[A-Z]))[\wâîûÂÎÛ]*(?:[-.&+][\wâîûÂÎÛ]+)*)['’´‘]([a-zçğıöşüâîû]{1,9})(?!\w)")
def say():
    c=collections.defaultdict(collections.Counter); yalin=collections.Counter()
    for f in 'tez akademik haber blog yorum mizah ansiklopedi edebiyat teknik hukuk'.split():
        for l in open(f'derlem/{f}.txt',encoding='utf-8'):
            for w,e in P.findall(l): c[w][e]+=1
    return c
if __name__=='__main__':
    c=say(); print(len(c),sum(sum(v.values()) for v in c.values())); pickle.dump({k:dict(v) for k,v in c.items()},open('ozel.pkl','wb'))
