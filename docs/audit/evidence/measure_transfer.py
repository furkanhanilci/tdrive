import sys
import time,torch,json
from residency import inventory
assert not inventory()
assert torch.cuda.device_count()==2
def timer(fn):
    for _ in range(10):fn()
    values=[]
    for i in range(100):
        start=time.perf_counter_ns()
        fn()
        values.append((time.perf_counter_ns()-start)/1e6)
    return [round(sorted(values)[i],5) for i in (49,94,98,99)]
for a,b in ([(1,0),(0,1)] if "--reverse" in sys.argv else [(0,1),(1,0)]):
    assert torch.cuda.can_device_access_peer(a,b)
    for shape in [(6,8,3),(1263,1536),(6,3,540,960)]:
        src=torch.ones(shape,dtype=torch.bfloat16,device=f'cuda:{a}')
        dst=torch.zeros_like(src,device=f'cuda:{b}')
        host=torch.empty_like(src,device='cpu',pin_memory=True)
        def sync():
            torch.cuda.synchronize(a)
            torch.cuda.synchronize(b)
        def direct():
            dst.copy_(src,non_blocking=True)
            sync()
        def staged():
            host.copy_(src,non_blocking=True)
            torch.cuda.synchronize(a)
            dst.copy_(host,non_blocking=True)
            sync()
        sync()
        print(json.dumps(dict(src=a,dst=b,shape=shape,bytes=src.numel()*2,direct_ms=timer(direct),host_ms=timer(staged))))
        assert dst.min().item()==1.0 and dst.max().item()==1.0
