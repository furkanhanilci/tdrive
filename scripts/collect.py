"""Read historical project files and create an independently checkable, local archive."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, csv, os, re, shutil, collections
from urllib.parse import quote
here=Path(__file__).resolve().parents[1]
os.chdir(here)
root=here.parent
dirs={'audit':Path('reports/audit/prior_audits'),'research':Path('docs/research/prior_research'),
      'test':Path('reports/tests/prior'),'action':Path('reports/development_actions/prior')}
suffixes=set('.md .pdf .log .txt .xlsx .docx .csv .json .html .vqa .tsv .svg .png .rst .tex .bib .parquet .yaml .yml .odt'.split())
excluded={'.git','.venv','.agents','.aws','.codex','.pytest_cache','__pycache__','vendor','vendor_extra','node_modules','envs','upstream_v2','solver','_build','CMakeFiles'}
rows=[];seen={}
for base,sub,files in os.walk(root,followlinks=False):
    folder=Path(base)
    sub[:]=sorted(s for s in sub if s not in excluded and folder/s!=here)
    for name in sorted(files):
        p=folder/name
        if p.is_symlink() or not p.is_file():continue
        rel=p.relative_to(root)
        key=str(rel).lower()
        if p.suffix.lower() not in suffixes:continue
        if any(s in key for s in ['/.env','/metric_cache/','/compiled/','/checkpoints/','/generated/']):continue
        if rel.parts[0] in ['urban_v2','tdrive'] and not re.search(r'(audit|test|logs|reports|experiment|runs|outputs|tables|docs|\.md$|\.html$|\.xlsx$|qualification|backups|\.pdf$|\.log$)',key):continue
        kind='action'
        if re.search('audit|denetim|carbon|neon|astra|verdict|qualification|integrity|violations|sonuclar',key):kind='audit'
        elif re.search('test|regress|pytest|smoke',key):kind='test'
        elif re.search(r'research|arastirma|optimization|decision|mimari|karar|entegrasyon|performans|plan\.json|\.md$|taudrive_v2\.(html|pdf)|\.bib$',key):kind='research'
        model=next((s for s in ['astra','neon','carbon','recogdrive','internvl','qwen','navsim'] if s in key),'project')
        ver='urban_v2' if key.startswith('urban_v2/') else ('v2' if re.search('v2|v_2',key) else 'legacy')
        date=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).date().isoformat()
        size=p.stat().st_size
        if size>50_000_000:raise RuntimeError(str(p))
        h=hashlib.sha256(p.read_bytes()).hexdigest()
        dst=dirs[kind]/ver/model/date/rel
        dst.parent.mkdir(exist_ok=True,parents=True)
        if not dst.exists(): shutil.copy2(p,dst)
        if h!=hashlib.sha256(dst.read_bytes()).hexdigest():raise RuntimeError(str(dst))
        rows.append([kind,ver,model,date,str(rel),size,h,str(dst)])
        if kind=='audit' and re.search('proposal|research|blueprint|optimization|sota',key):
            twin=dirs['research']/ver/model/date/rel
            twin.parent.mkdir(exist_ok=True,parents=True)
            if not twin.exists():shutil.copy2(p,twin)
            assert hashlib.sha256(twin.read_bytes()).hexdigest()==h
            rows.append(['research',ver,model,date,str(rel),size,h,str(twin)])
with open('manifests/prior.csv','w') as f:
    w=csv.writer(f);w.writerow(['kind','version','subject','modified_utc','source','bytes','sha256','copy']);w.writerows(rows)
for k,d in dirs.items():
    d.mkdir(exist_ok=True,parents=True)
    with (d/'INDEX.md').open('w') as f:
        group=[r for r in rows if r[0]==k]
        print('# Tarihsel kayıtlar\n\n',len(group),'dosya. Tarih kaynağın UTC değişiklik günüdür. Etiketler dosya yolundan gelir. İçerik özetleri manifests/prior.csv içinde.\n\n| Tarih | Grup | Kaynak ve kopya |\n|---|---|---|',file=f)
        for _,v,m,t,r,_,_,dest in group:
            print(f'| {t} | {v} · {m} | [{r}]({quote(str(Path(dest).relative_to(d)))}) |',file=f)
print(collections.Counter(r[0] for r in rows),sum(r[5] for r in rows))
