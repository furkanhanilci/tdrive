"""Local audit bundles. Never follow links into the installed models or external datasets."""
from pathlib import Path
import os,hashlib,zipfile,re,csv,json
os.chdir(Path(__file__).resolve().parent)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):h.update(block)
    return h.hexdigest()
def pack(name,paths):
    paths=sorted(set(p for p in paths if p.is_file() and not p.is_symlink()))
    out=Path(name+'.zip')
    lines=[]
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in paths:
            z.write(p,compress_type=zipfile.ZIP_STORED if p.suffix in ('.gz','.xlsx','.png','.npz') else zipfile.ZIP_DEFLATED)
            lines.append(digest(p)+'  '+str(p))
        z.writestr(name+'.sha256','\n'.join(lines)+'\n')
    with zipfile.ZipFile(out) as z:
        assert not z.testzip() and len(z.namelist())==len(paths)+1
    print(name,len(paths),out.stat().st_size,flush=True)
    return digest(out)+'  '+str(out)
for link in re.findall(r'\]\(([^)]*)\)',Path('SONUCLAR.md').read_text()):
    if not link.startswith('https://') and link not in ('tauDRIVE_Kanit.zip','tauDRIVE_Ham_Kayitlar.zip','SHA256SUMS'):assert Path(link).is_file(),link
assert json.loads(Path('records/qualification.json').read_text())['complete_records']==357
assert len(list(csv.DictReader(open('tables/06_repeat.csv'))))==8
core=[]
for pat in ['*.md','*.html','*.py','*.xlsx','tests/*','tables/*','logs/*','docs/*','bin/*','data/*.json','data/priors/*','versions/main/*.py','records/*.sha256','records/qualification.json','records/*/plan.json']:
    core.extend(Path('.').glob(pat))
raw=list(Path('records').rglob('*'))
Path('SHA256SUMS').write_text(pack('tauDRIVE_Kanit',core)+'\n'+pack('tauDRIVE_Ham_Kayitlar',raw)+'\n')
