"""Build a local workbook from the exact CSVs, keeping missing values blank."""
from pathlib import Path
import sys,math,zipfile,csv,xml.etree.ElementTree as ET
try:import xlsxwriter
except ImportError:
    sys.path.insert(0,str(next((Path.home()/'.cache/uv/archive-v0').glob('*/xlsxwriter/__init__.py')).parents[1]))
    import xlsxwriter
base=Path(__file__).resolve().parent
names=[
('03_total','Özet'),('01_decisions','1 Araştırma'),('01_timing','1 Gecikme'),('01_frozen_models','1 Arşiv'),
('02_targets','2 Hızlar'),('02_breakdown','2 Olaylar'),('02_inventory','2 Envanter'),('phase1','2 Ham koşular'),
('02_calibration','2 Kalibrasyon'),('02_clutch','2 Vites'),('02_speed25_transition','2 Hız25'),('02_extra_rgb_transition','2 Kalkış'),
('03_main','3 Dört kol'),('03_target','3 Hedef'),('03_episodes','3 Rotalar'),('03_extra','3 Ek sınavlar'),
('04_authority','4 Yetki'),('04_effect','4 Eşli farklar'),('04_influence','4 Aynı girdi'),('04_pairs','4 Tekil farklar'),
('04_ablation','4 Kapatma'),('04_holdout','4 İkinci rota ve düzeltme'),('04_tracks','4 İz kontrolü'),
('06_selected','6 Seçilen profil'),('06_repeat','6 Tekrar'),('06_integrity','6 Bütünlük'),('06_attempts','6 Kesintiler'),('06_violations','6 Sorunlar'),('06_force','6 İvme'),('06_development','6 Pilotlar')]
tr=dict(town='Harita',target='Hedef km/sa',arm='Kol',scenario='Senaryo',runs='Koşu',finish='Biten',frames='Kare',avg_kmh='Ort. km/sa',pooled_kmh='Birleşik km/sa',peak_kmh='Tepe km/sa',ever_near_target='Hedef −1 veya üstü',progress='İlerleme %',sim_s='Gözlem s',still_pct='Duruş %',restart_s='Kalkış s',restart_n='Kalkış n',contact_runs='Temaslı koşu',contact_frames='Temas karesi',lane_frames='Şerit karesi',jerk95='Jerk P95 m/s³',jerk_peak='Jerk tepe m/s³',ay_peak='Yanal tepe m/s²',initial='İlk durum reddi',primary_pct='M15 ana %',ms50='P50 ms',ms95='P95 ms',ms99='P99 ms',late='>50 ms',rtf='RTF',valid='Geçerli',band40_50_pct='40–50 payı %',out_of_bounds='Sınır dışı',phase='Faz',module='Modül',method='Yaklaşım',decision='Karar ve sınır',file='Dosya',role='İşlev',status='Durum',notes='Not',changed_pct='Komut farkı %',age50='Yaş P50 ms',age95='Yaş P95 ms',source='Kaynak',invalid='Geçersiz',unfinished='Bitmeyen',finish_s='Bitiş s',failure='Hata')
def numeric(v):
    if not v:return None
    try:
        a=float(v)
        if math.isfinite(a):return a
    except ValueError:pass
    return v
path=base/'tauDRIVE_Kanit.xlsx'
w=xlsxwriter.Workbook(str(path),{'strings_to_formulas':False,'strings_to_urls':False})
title=w.add_format(dict(font_name='Calibri',bold=True,font_size=15,bg_color='#112D42',font_color='white',valign='vcenter'))
cap=w.add_format(dict(font_color='#26475D',bg_color='#DBE9ED',valign='vcenter'))
header=w.add_format(dict(font_color='white',bg_color='#126756',bold=True,text_wrap=True,valign='vcenter'))
alert=w.add_format(dict(font_color='#91250D',bg_color='#FFE0D6'))
formats={}
for shade in range(2):
    for kind in ('text','num','wrap'):
        args=dict(valign='vcenter',bg_color=['#FFFFFF','#F0F5F7'][shade],font_size=10,font_color='#14324A')
        if kind=='num':args['num_format']='#,##0.000'
        if kind=='wrap':args['text_wrap']=True
        formats[shade,kind]=w.add_format(args)
for index,(file,name) in enumerate(names):
    with (base/'tables'/(file+'.csv')).open() as f:
        rd=csv.reader(f)
        cols=next(rd)
        data=list(rd)
    sh=w.add_worksheet(name)
    sh.hide_gridlines(2)
    sh.set_tab_color('#B04725' if name.startswith('6') else '#127268')
    sh.freeze_panes(3,2 if len(cols)>3 else 1)
    sh.set_row(0,32)
    sh.set_row(1,23)
    sh.set_row(2,31)
    sh.merge_range(0,0,0,min(7,len(cols)-1),'τDRIVE   /   '+name+'     •     CARLA 0.9.15',title)
    msg='KABUL YOK   ·   620 adım   ·   20 Hz   ·   Yalnız deney' if index==0 else file+'.csv   ·   '+str(len(data))+' satır   ·   Boş değer ölçülmedi veya uygulanamaz.'
    sh.merge_range(1,0,1,min(7,len(cols)-1),msg,cap)
    wrap=[]
    for c,k in enumerate(cols):
        sh.write(2,c,tr.get(k,k.replace('_',' ')),header)
        maxlen=max([len(r[c]) for r in data]+[len(k)])
        width=min(52,max(13,min(24,len(tr.get(k,k))+3),maxlen+1))
        if k in ['method','role','notes','failure','decision','evidence','file','path','status','source','module'] and maxlen>18:
            wrap.append(c)
            width=min(maxlen+3,60)
        sh.set_column(c,c,28 if k=='url' else width)
        threshold={'contact_runs':0,'contact_frames':0,'collisions':0,'lane_frames':0,'lanes':0,'initial':0,'out_of_bounds':0,'duplicate':0,'invalid':0,'late':0,'ms95':25,'max_run95':25}.get(k)
        if threshold is not None and data:sh.conditional_format(3,c,len(data)+2,c,dict(type='cell',criteria='>',value=threshold,format=alert))
    for i,row in enumerate(data,3):
        sh.set_row(i,72 if wrap else 17)
        for c,v in enumerate(row):
            if not v:continue
            if cols[c]=='url':sh.write_url(i,c,v,string='Kaynağı aç');continue
            n=numeric(v)
            kind='wrap' if c in wrap else 'num' if isinstance(n,float) and not n.is_integer() else 'text'
            sh.write(i,c,n,formats[i%2,kind])
    sh.autofilter(2,0,len(data)+2,len(cols)-1)
w.close()
with zipfile.ZipFile(path) as z:
    assert not z.testzip()
    for i,(file,name) in enumerate(names,1):
        sheet=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%i))
        with (base/'tables'/(file+'.csv')).open() as f:expected=sum(1 for _ in csv.reader(f))+2
        assert len(sheet.findall('.//{*}row'))==expected,name
print(len(names),'sheets',path.stat().st_size,'bytes')
