"""Resolve the supplied metadata against publisher pages. Do not infer missing fields."""
import csv, html, os, re, subprocess, time, unicodedata
from pathlib import Path
from html.parser import HTMLParser
class Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields={}
    def handle_starttag(self,tag,attrs):
        row=dict(attrs)
        if tag=='meta':
            name=row.get('name',row.get('property',''))
            if name:
                self.fields.setdefault(name,[]).append(row.get('content',''))
def norm(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()))
out=Path(os.environ['R'])/'phase0'
with (out/'sources.csv').open('w') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow(['key','url','date','http','venue_type','title_match','author_match','year_match','resolved_title'])
    for block in Path('docs/audit/references.bib').read_text().split('@')[1:]:
        key=block.split('{',1)[1].split(',')[0]
        b={k:v.strip('{}') for k,v in re.findall(r'^ (\w+)=\{(.+)\},?$',block,re.M)}
        u=b['url']
        a=subprocess.run(['curl','--max-time','15','-sL','-w','\n%{http_code}',u],capture_output=True)
        raw,_,code=a.stdout.rpartition(b'\n')
        m=Meta()
        if b'%PDF' not in raw[:6]:
            m.feed(raw.decode('utf8','replace'))
        title=m.fields.get('citation_title',m.fields.get('og:title',['']))[0]
        authors=m.fields.get('citation_author',[])
        year=m.fields.get('citation_date',[''])[0][:4]
        actual=' and '.join(' '.join(reversed(s.split(', '))) for s in authors)
        w.writerow([key,u,time.strftime('%Y-%m-%d'),code.decode(),'arXiv' if 'arxiv.org' in u else 'publisher',
                    int(norm(title)==norm(b['title'])) if title else '',int(norm(actual)==norm(b['author'])) if actual else '',
                    int(year==b['year']) if year else '',title[:180]])
        fp.flush()
        if 'arxiv.org' in u:time.sleep(3.1)
