"""Replay any predeclared plan into a new directory without overwriting a recorded episode."""
from drive import *
name=sys.argv[1]
if name not in ('main0','main1','loo0','loo1','Town03','Town05','Town10HD_Opt','restart','contact','factors','holdout0','holdout1','fix0','fix1'):raise ValueError(name)
fold=0 if name in ('main0','loo0') else 1 if name in ('main1','loo1') else 3 if name in ('Town03','contact','holdout1','fix1') else 2
assert int(os.environ['CARLA_PORT'])==dict(Town03=28790,Town05=28780,Town10HD_Opt=28770).get(name,[28740,28750,28770,28760][fold])
os.environ['OLD_PORT']=str(19647+fold%2)
os.environ['URBAN_SSD']=str(ROOT/'data'/['urban2.sock','urban.sock','p1ssd.sock','urban3.sock'][fold])
if name=='restart':
    import drive
    from supplement import LongStop
    drive.Traffic=LongStop
if name.startswith('fix'):
    import drive,vision_fix
    drive.Tracker=vision_fix.Tracker
jobs=json.loads((ROOT/'records'/name/'plan.json').read_text())
if sys.argv[2:]:
    assert sys.argv[2:]==['--smoke'] and name=='main0'
    jobs=jobs[:4]
port=19651+fold%2 if name.startswith('holdout') else [19644,19645,19649,19650][fold]
campaign('repeat_'+name+'_'+str(time.time_ns()),jobs,port)
