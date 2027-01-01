"""Single M03 backbone on card 0, M08 head on card 1. Static replay for co-residency."""
from astra_bench import measure,log,barrier,finish
from frozen import *
from navsim.agents.recogdrive.utils.internvl_preprocess import build_transform
from PIL import Image
import os

@torch.inference_mode()
def run(planning,resident=None,nav=None):
    torch.manual_seed(42)
    if os.environ['CUDA_VISIBLE_DEVICES']!=('0,1' if planning else '0'):raise ValueError('GPU placement')
    if resident is not None and 'model' in resident:
        model,tok,head,dtype=resident['model']
    else:
        model,tok,head,dtype=load('cuda:1' if planning else None)
        if resident is not None:resident['model']=(model,tok,head,dtype)
    for obj in (model,head):
        if obj is not None and any(p.dtype!=torch.bfloat16 for p in obj.parameters()):raise ValueError('dtype')
    data=np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/'scene_occluded_ped_0.npz')
    frame=int(data['frame'])
    transform=build_transform(448)
    images=torch.stack([transform(Image.fromarray(data[f'arr_{i}'][:,:,2::-1].copy())) for i in (0,1,2)]).to('cuda:0',torch.bfloat16)
    def hidden(q,features,embed=False):
        ids=tok(q,return_tensors='pt').input_ids.to('cuda:0')
        embeddings=model.language_model.get_input_embeddings()(ids)
        where=ids==model.img_context_token_id
        if where.sum().item()!=features.shape[0]*256:raise ValueError('patch count')
        embeddings[where]=features.flatten(0,1)
        if embed:return embeddings
        return model.language_model.model(inputs_embeds=embeddings,use_cache=False,return_dict=True).last_hidden_state
    tpl=get_conv_template('internvl2_5')
    tpl.system_message='You analyze urban driving scenes.'
    from intent_json import SCHEMA,decode
    tpl.append_message(tpl.roles[0],IMG_START_TOKEN+IMG_CONTEXT_TOKEN*256+IMG_END_TOKEN+
        '\nAssess the driving scene and possible occlusion. Answer as JSON. For each field select one of its values. '+
        json.dumps(SCHEMA))
    tpl.append_message(tpl.roles[1],None)
    barrier('heads')
    timings=[]
    for i in range(3 if resident is None else 1):
        torch.cuda.synchronize()
        t=time.perf_counter()
        view=model.extract_feature(images[:1])
        embed=hidden(tpl.get_prompt(),view,True)
        prefix_ms=(time.perf_counter()-t)*1000
        text,fields,scores,first_ms=decode(model,tok,embed)
        torch.cuda.synchronize()
        timings.append([(time.perf_counter()-t)*1000,first_ms+prefix_ms])
    log(module='M03',ms=np.percentile(np.array(timings)[:,0],[50,95,99,100]).tolist(),n=len(timings),
        allocated_peak_mib=torch.cuda.max_memory_allocated()/2**20,reserved_peak_mib=torch.cuda.max_memory_reserved()/2**20)
    from single_planner import planner_of
    single=planner_of(os.environ.get('ASTRA_ARM','full'))
    extra={}
    if single:
        from frozen_features import visual,spoken
        extra=dict(visual=visual(view),command=spoken(model,tok,os.environ['THESIS_SAID'],resident))
    log(frame=frame,scores=scores,semantic_json=text,ttft_ms=[r[1] for r in timings],**extra)
    if not planning or single in ('flow','geo'):return
    log(schedule=head.ddim_alphas.tolist(),rounded=head.ddim_alphas.bfloat16().tolist())
    h=data['hist'][::5]
    c,s=np.cos(h[-1,2]),np.sin(h[-1,2])
    rot=np.array([[c,s],[s,-c]])
    hist=np.c_[(h[:,:2]-h[-1,:2])@rot,np.unwrap(h[:,2])[-1]-np.unwrap(h[:,2])]
    cmd,vector=(1,(0.,1.,0.,0.)) if nav is None else nav[1:3]
    status=np.r_[list(vector),h[-1,3:5]@rot,h[-1,5:7]@rot]
    ctx=measure('context',lambda:hidden(prompt(cmd,hist,3),model.extract_feature(images)),6)
    if resident is not None:
        from generation import padded_context,exact_context
        batch,mask,lengths=padded_context([ctx[0]])
        ctx=exact_context(batch,mask,0)
        torch.cuda.synchronize(0)
        start=time.monotonic_ns()
        copied=ctx.to('cuda:1',dtype)
        torch.cuda.synchronize(1)
        log(frame=frame,copy_start_ns=start,copy_end_ns=time.monotonic_ns(),direction='0->1',
            context_tokens=lengths[0],context_bytes=ctx.numel()*ctx.element_size())
        embedded=copied.expand(6,-1,-1).contiguous()
    else:
        embedded=ctx.to('cuda:1',dtype).expand(6,-1,-1).contiguous()
    ht=torch.tensor(hist.flatten(),device='cuda:1',dtype=dtype).repeat(6,1)
    st=torch.tensor(status,device='cuda:1',dtype=dtype).repeat(6,1)
    a=BatchFeature(dict(state=torch.cat([st,ht],dim=1),his_traj=ht,status_feature=st))
    latents=torch.randn((6,8,3),device='cuda:1',dtype=dtype)
    latents[0].zero_()
    with torch.cuda.device(1),torch.autocast('cuda',dtype=dtype,cache_enabled=False):
        pred=measure('M08',lambda:head.get_action(embedded,a,init_actions=latents.clone(),deterministic=True)['pred_traj'],12,1)
    if pred.shape!=(6,8,3):raise ValueError('DiT shape')
    native=pred
    pred=pred.float().cpu().numpy()
    pred[:,:,1:]*=-1
    log(frame=frame,dit=pred.tolist())
    # Diagnostic echo of the real native prediction only after the CPU packet
    # is published. Never used to select, approve or deliver a command.
    if resident is not None and os.getenv('ASTRA_ECHO')=='1':
        if 'echo' not in resident:
            resident['echo']=(torch.empty_like(native,device='cuda:0'),
                              torch.empty_like(native,device='cpu',pin_memory=True))
        dst,host=resident['echo']
        for staged in (bool(frame%2),not bool(frame%2)):
            start=time.monotonic_ns()
            if staged:
                host.copy_(native,non_blocking=True)
                torch.cuda.synchronize(1)
            dst.copy_(host if staged else native,non_blocking=True)
            torch.cuda.synchronize(0)
            end=time.monotonic_ns()
            if not torch.equal(dst.cpu(),native.cpu()):raise ValueError('echo mismatch')
            log(frame=frame,copy_start_ns=start,copy_end_ns=end,direction='1->0',
                pinned=staged,diagnostic=True,context_bytes=native.numel()*native.element_size())
    finish('heads')
if __name__=='__main__':run(sys.argv[1]=='heads')
