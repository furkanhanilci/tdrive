"""Start missing research workers on reserved loopback endpoints. No commands are sent to archived services."""
from pathlib import Path
import socket,subprocess as sp,sys,os,json,time,datetime
BASE=Path(__file__).resolve().parent
PORTS=[19641,19644,19645,19647,19648,19649,19650,19651,19652]
GPUS={'urban.sock':0,'urban2.sock':0,'p1ssd.sock':1,'urban3.sock':0}
SIM={28740:('boot','Town04'),28750:('boot','Town04'),28760:('boot','Town04'),28770:('external','Town04'),
     28780:('epic','Town05'),28790:('epic','Town03')}
def connect(k):
    if isinstance(k,int):
        assert k in PORTS or k in SIM
        return socket.create_connection(('127.0.0.1',k),timeout=3.)
    assert k in GPUS
    s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
    s.settimeout(3)
    s.connect(str(BASE/'data'/k))
    return s
def probe(k):
    with connect(k) as sock:
        sock.settimeout(8)
        if k in SIM:return dict(listening=True)
        if k in GPUS:sock.sendall(bytes([3])+bytes(3*384*216*4))
        else:sock.sendall(b'{"op":"ping"}\n')
        with sock.makefile('rb') as f:raw=json.loads(f.readline(1000000))
        if k in GPUS:
            if len(raw['boxes'])!=3:raise ValueError(k)
            return dict(ok=True,images=3,gpu_ms=raw['gpu_ms'],device=GPUS[k])
        assert raw['ok']
        if k in (19647,19648):assert raw.get('rgb_trace') and 'ACADOS' in raw.get('engine','')
        elif k==19641:assert 'V2_SPLIT' in raw['engine']
        else:assert raw['profile']=='urban' and raw['port']==k and raw['learned']==(k not in (19651,19652))
        return raw
def startup(k):
    try:
        with connect(k):return
    except (ConnectionRefusedError,FileNotFoundError):pass
    env=os.environ.copy()
    if k in SIM:
        b,t=SIM[k]
        env['CARLA_PORT']=str(k)
        args=['bin/'+b,'sim',t]
    elif k in GPUS:
        s=BASE/'data'/k
        if s.exists():
            if s.is_symlink() or not s.is_socket() or s.stat().st_uid!=os.getuid():raise RuntimeError(s)
            s.rename(s.with_suffix('.inactive.'+str(time.time_ns())))
        env['CUDA_VISIBLE_DEVICES']=str(GPUS[k])
        args=['bash','-c','source bin/env.sh; export RGB_SOCKET="$BASE/data/$1"; exec "$PY" -u scripts/v2/detect.py','ssd',k]
    elif k==19641:args=['bin/boot','phase1']
    elif k in (19647,19648):args=['bash','bin/'+('v1fast' if k==19647 else 'reference')]
    else:args=['bin/boot','python','bridge.py',str(k)]+(['--learned'] if k not in (19651,19652) else [])
    with (BASE/'logs'/('up_'+str(k)+'.log')).open('ab') as log:
        p=sp.Popen(args,cwd=BASE,env=env,stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,start_new_session=True)
    for _ in range(120):
        if p.poll()!=None:raise RuntimeError((k,p.returncode))
        try:
            with connect(k):pass
            if k in SIM:sp.run(['bin/boot','client','init_world.py',SIM[k][1]],cwd=BASE,env=env,check=True,stdout=sp.DEVNULL)
            return
        except (ConnectionRefusedError,FileNotFoundError):time.sleep(1)
    raise TimeoutError(k)
def health():
    result={'scope':'CARLA experiment only','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'workers':{}}
    for k in PORTS+list(GPUS)+list(SIM):
        try:result['workers'][str(k)]=probe(k)
        except Exception as exc:result['workers'][str(k)]=dict(error=repr(exc))
    result['all_responding']=all('error' not in r for r in result['workers'].values())
    result['promoted']=False
    print(json.dumps(result,indent=2),flush=True)
    return result['all_responding']
if __name__=='__main__':
    if sys.argv[1:]==['up']:
        for k in PORTS+list(GPUS)+list(SIM):startup(k)
    elif sys.argv[1:]:raise ValueError('up or no arguments')
    sys.exit(int(not health()))
