import time,cProfile,pstats
from workers.taudrive_carla_server import FullArchitectureCarlaEngine
c=FullArchitectureCarlaEngine()
p=cProfile.Profile()
for n in range(24):
 if n==4:p.enable()
 r=c.decide(dict(mode='C8_tauDRIVE_Full',observation_ns=time.monotonic_ns(),ego=dict(x=0.,y=0.,yaw_rad=0.,speed_mps=4.,vy_mps=0.,steer_rad=0.),waypoints=[[2*i,0.,8.5] for i in range(16)]))
p.disable()
print(r['timings_ms'])
pstats.Stats(p).strip_dirs().sort_stats('cumtime').print_stats(24)
