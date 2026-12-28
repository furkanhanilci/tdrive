import os,sys,subprocess as sp,socket,time,json,signal,random
from pathlib import Path
d=Path('scripts/audit_astra/live_frames');d.mkdir(exist_ok=True)
cfg=json.load(open('configs/environment.json'))
if len(sys.argv)==1:
 children=[]
 def launch(cmd,log,**extra):
  p=sp.Popen(cmd,env=dict(os.environ,PYTHONPATH='.:src',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',HF_HUB_OFFLINE='1',**extra),start_new_session=True,stdout=open(d/log,'w'),stderr=sp.STDOUT)
  children.append(p)
 def wait(port):
  for i in range(150):
   if any(c.poll()!=None for c in children):raise RuntimeError('child stopped')
   try:
    with socket.create_connection(('127.0.0.1',port),timeout=.4):return
   except OSError:time.sleep(1)
  raise TimeoutError(port)
 try:
  for port in [25880,25881,25882,29205,29206]:
   with socket.socket() as sock:sock.bind(('',port))
  launch([cfg['carla_root']+'/CarlaUE4.sh','/Game/Carla/Maps/Town03_Opt','-RenderOffScreen','-nosound','-quality-level=Low','-graphicsadapter=0','-carla-rpc-port=25880'],'sim.log',VK_ICD_FILENAMES='/usr/share/vulkan/icd.d/nvidia_icd.json')
  launch([sys.executable,'workers/taudrive_carla_server.py','29205'],'bridge.log')
  launch(['envs/qwen_drive/bin/python','workers/qwen_drive_carla_worker.py','29206'],'qwen.log',CUDA_VISIBLE_DEVICES='1')
  for port in (29205,29206,25880):wait(port)
  sp.run([cfg['benchmark_envs']['Bench2Drive'],__file__,'client'],env=dict(os.environ,PYTHONPATH=cfg['carla_root']+'/PythonAPI/carla:.'),check=True,timeout=300)
 finally:
  for child in children:
   try:os.killpg(child.pid,signal.SIGTERM)
   except ProcessLookupError:pass
  for child in children:
   try:child.wait(timeout=8)
   except sp.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL)
else:
 import carla,numpy as np
 from experiments import carla_complete_c01_c24_and_c4 as c
 random.seed(42);np.random.seed(42)
 client=carla.Client('127.0.0.1',25880);client.set_timeout(60.)
 w=client.get_world()
 if not w.get_map().name.endswith('Town03_Opt'):w=client.load_world('Town03_Opt')
 s=w.get_settings();s.synchronous_mode=True;s.fixed_delta_seconds=.05;w.apply_settings(s)
 bridge=c.TaudriveBridgeClient('127.0.0.1',29205)
 q=c.TaudriveBridgeClient('127.0.0.1',29206)
 for i in range(3):
  rid,start,dest=c._find_roundabout_spawn(w)
  if i==2:start,dest=c._route_from_spawn_idx(w,1);rid='audit_sp1'
  name=['C13a','C13b','C4'][i]
  ep,rows=c.run_micro_episode(w,bridge,run_id=name,town='Town03_Opt',route_id=rid,scenario='C13_Roundabout' if i<2 else 'C01_UrbanRoute',weather_name='Clear',agent_name='C8_tauDRIVE_Full' if i<2 else 'C4_QwenDrive_acados_NMPC',spawn_tf=start,dest_loc=dest,steps=200 if i<2 else 44,qwen_client=q if i==2 else None)
  (d/(name+'.json')).write_text(json.dumps(dict(ep=ep,rows=rows),indent=2))
  print(name,{k:v for k,v in ep.items() if k!='decision_wall_ms'},flush=True)
 bridge.close();q.close()
