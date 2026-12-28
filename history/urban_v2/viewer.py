"""Static, offline trial browser. Every recorded speed and acceleration sample, no downsampling."""
from pathlib import Path
import csv,gzip,json
B=Path(__file__).resolve().parent
data=[]
for row in csv.DictReader((B/'tables/03_episodes.csv').open()):
    m,r=json.load(gzip.open(B/'records'/row['group']/(row['id']+'.json.gz')))
    row['series']=[[round(x['state'][0]*3.6,4),round(x['state'][1],5),round(x['wall'],4)] for x in r]
    data.append(row)
assert len(data)==152
(B/'incele.html').write_text((B/'docs/viewer.html').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))))

