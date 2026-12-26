"""yontu-derlem'in yapay ve insan metinleri, tür tür; cozum.py ile çözümlenmek üzere."""
import yol
import csv,pathlib,re
Y=pathlib.Path(yol.HAM+'/yontu-derlem/tr'); 
def temiz(t):
    t=re.sub(r'```.*?```',' ',t,flags=re.S); t=re.sub(r'^\s*#{1,6}\s*','',t,flags=re.M); t=re.sub(r'\*\*|__|`','',t); t=re.sub(r'^\s*[-*]\s+','',t,flags=re.M); return re.sub(r'\s+',' ',t).strip()
for ad,k in (('ai','karsi'),):
    rows=list(csv.DictReader(open(Y/k/'manifest.tsv',encoding='utf-8'),delimiter='\t'))
    by={}
    for r in rows: by.setdefault(r['register'],[]).append(r)
    for g,rs in by.items():
        with open(f'derlem/ai_{g}.txt','w') as o, open(f'ai/{g}.tsv','w') as m:
            for r in rs: o.write(temiz((Y/k/r['path']).read_text(encoding='utf-8'))+'\n'); m.write(r['model']+'\n')
        print(ad,g,len(rs))
