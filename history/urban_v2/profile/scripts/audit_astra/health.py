import json,subprocess,os,sys,shutil,socket,time,statistics
from pathlib import Path
cfg=json.load(open('configs/environment.json'))
out=Path(__file__).parent
for k,p in cfg.items():
 if isinstance(p,str):print(k,Path(p).exists(),flush=True)
for env,py in {'main':sys.executable,**cfg['isolated_model_envs'],**cfg['benchmark_envs']}.items():
 mods={'main':'torch casadi acados_template taudrive','qwen_drive':'torch qwen_drive','recogdrive':'torch transformers diffusers','auto_e2e':'torch','Bench2Drive':'carla'}.get(env,'navsim nuplan')
 print(env,py,flush=True)
 if not Path(py).exists():continue
 run=subprocess.run([py,'-c',"""import importlib,sys,importlib.metadata as m
for name in sys.argv[1:]:
 try:
  obj=importlib.import_module(name)
  print(name,getattr(obj,'__version__','ok'))
  if name=='torch':print('GPU',obj.cuda.device_count(),'CUDA',obj.version.cuda,'cudnn',obj.backends.cudnn.version())
 except Exception as exc:print(name,type(exc).__name__,str(exc))
print(sorted(str(i.metadata["Name"])+'=='+i.version for i in m.distributions()))
""",*mods.split()],capture_output=True,text=True,env=dict(os.environ,PYTHONPATH=str(Path("vendor",env).resolve()),PYTHONDONTWRITEBYTECODE='1'),timeout=90)
 print(*run.stdout.splitlines()[:-1],run.returncode,run.stderr[-250:],flush=True)
 (out/(env+'.lock')).write_text(run.stdout.splitlines()[-1] if run.stdout else '')
print('shm',shutil.disk_usage('/dev/shm'))
a,b=socket.socketpair()
with a,b:
 lat=[]
 for i in range(1000):
  t=time.perf_counter_ns();a.sendall(b'a'*4096);assert len(b.recv(4096))==4096;lat.append((time.perf_counter_ns()-t)/1000)
 print('unix 4KiB p95 us',sorted(lat)[949])
