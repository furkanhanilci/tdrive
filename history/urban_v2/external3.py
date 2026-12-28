import os,sys
from drive import *
town=sys.argv[1]
index=int(sys.argv[2])
os.environ['URBAN_SSD']=str(ROOT/'data/urban3.sock')
os.environ['OLD_PORT']='19648'
plans=[job(k,'clear',a,index,town=town,length=96) for k in (40,50) for a in (ARMS if k==40 else ARMS[::-1])]
for trial in range(4):
    try:
        campaign(town,plans,19650)
        break
    except RuntimeError as e:
        if 'rig_missing_stream' not in str(e) or trial==3:raise
        print('INVALID SENSOR STREAM',e)
