"""Simulation-only rollback. No M05/M11 model allocation or hidden policy fallback."""
from drive import *
from fleet import probe
fold=int(sys.argv[1])
assert fold in (0,1) and int(os.environ['CARLA_PORT'])==28770-10*fold
port=19651+fold
assert probe(port)['learned'] is False
os.environ['URBAN_SSD']=str(ROOT/'data'/['p1ssd.sock','urban3.sock'][fold])
plan=[job(k,sc,'full',idx,off=('learned',)) for k,idx in [(40,18),(50,107)]
      for sc in (['clear'] if fold==0 else ['occluded_ped'])]
campaign('selected'+str(fold)+'_'+str(time.time_ns()),plan,port)
