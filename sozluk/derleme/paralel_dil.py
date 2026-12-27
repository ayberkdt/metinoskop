import yol
import re
TR=set("ve bir bu için ile olarak olan daha gibi da de çok en ise ya her göre arasında üzerine".split()); EN=set("the of and in to is that with for was were this are as by on from which it an be".split())
W=re.compile(r"[^\W\d_]+",re.U)
def low(s): return s.replace('I','ı').replace('İ','i').lower()
def dil(t):
    w=W.findall(t.lower()); 
    if len(w)<4: return '?'
    a=sum(x in TR for x in w)/len(w); b=sum(x in EN for x in w)/len(w); c=len(re.findall('[çğışöüıÇĞİŞÖÜ]',t))/max(1,len(t))
    if b>=0.12 and b>a: return 'en'
    if a>=0.04 or c>0.03: return 'tr' if b<0.06 else '?'
    return '?'
