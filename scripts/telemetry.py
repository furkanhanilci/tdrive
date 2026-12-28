"""Record global board readings separately from the PyTorch allocator's per-process high-water marks."""
import csv,subprocess,time,psutil,sys
from pathlib import Path
with open('reports/benchmarks/'+sys.argv[1]+'.csv','x') as f:
    w=csv.writer(f)
    w.writerow(['unix_s','cpu_avg','cpu_busiest','gpu_id','model','gpu_busy','MiB_total','MiB_board_used','power_W'])
    psutil.cpu_percent(percpu=True)
    n=0
    while not Path('.local/stop_'+sys.argv[1]).exists():
        time.sleep(1)
        cpu=psutil.cpu_percent(percpu=True)
        raw=subprocess.check_output(['nvidia-smi','--query-gpu=index,name,utilization.gpu,memory.total,memory.used,power.draw','--format=csv,noheader,nounits'],text=True)
        for row in csv.reader(raw.splitlines(),skipinitialspace=True):
            w.writerow([time.time(),sum(cpu)/len(cpu),max(cpu),*row])
        f.flush()
