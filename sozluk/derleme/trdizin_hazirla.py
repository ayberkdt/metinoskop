import yol
import csv,json,re,collections,html,sys
csv.field_size_limit(10**9); from paralel_dil import dil
sub=collections.defaultdict(list)
for r in csv.DictReader(open(yol.HAM+'/v3/trd1/data/article_subjects.csv',encoding='utf-8-sig')):
    if r.get('external_id'): sub[r['external_id']].append((r['subject_name'],r['root_name'],r['subject_fullname']))
n=0; meta=[]; kc=collections.Counter()
with open(yol.HAM+'/v3/trd1/data/balanced_articles.csv',encoding='utf-8-sig',errors='replace') as h, open('derlem/trdizin.txt','w') as o:
    for r in csv.DictReader(h):
        ab=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',r['abstract'] or ''))); s=re.split(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ"“])',ab)
        tr=' '.join(x for x in s if dil(x)!='en'); t=re.sub(r'\s+',' ',r['title'] or '').strip()
        if len(tr.split())<30 or dil(tr)=='en': continue
        try: kw=json.loads(r['keywords'] or '[]')
        except Exception: kw=[]
        o.write((t+' . '+tr+' . '+' , '.join(kw))+'\n'); meta.append((r['external_id'],r['publication_year'],sub.get(r['external_id'],[]),kw)); n+=1
print(n,'makale'); json.dump(meta,open('trdizin_meta.json','w'),ensure_ascii=False)
c=collections.Counter(x[2] for m in meta for x in m[2]); print(len(c)); print(c.most_common(70))
