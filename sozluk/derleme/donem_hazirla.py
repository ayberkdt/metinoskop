import yol
import sqlite3,re,html,json,sys
from paralel_dil import dil
con=sqlite3.connect('file:'+yol.HAM+'/v3/dp/seed.db?mode=ro',uri=True); meta=[]; gor=set()
with open('derlem/dp_makale.txt','w') as o:
    for j,a,d,ab in con.execute("select journal_slug,art_id,date,abstract from articles"):
        if not ab or not d or len(d)<10: continue
        ab=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',ab))); s=re.split(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ"“])',ab)
        tr=' '.join(x for x in s if dil(x)!='en')
        if len(tr.split())<60 or dil(tr)!='tr' or tr[:200] in gor: continue
        gor.add(tr[:200]); o.write(tr+'\n'); meta.append((j,a,d[:10]))
json.dump(meta,open('dp_meta.json','w')); print(len(meta))
import collections; c=collections.Counter(m[2][:4] for m in meta); print(sorted(c.items())[-14:])
