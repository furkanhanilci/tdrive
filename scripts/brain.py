from frozen import *
from navsim.agents.recogdrive.utils.internvl_preprocess import build_transform
import socketserver,base64,io,os
from PIL import Image
from time import perf_counter
torch.set_num_threads(1)
torch.manual_seed(42)
names=['OPEN','OCCLUDED','WAITING','CROSSING','CUT_IN','SIGNAL']
questions=[
'Which event should the driver anticipate? A clear road, B parked van masking a pedestrian, C traffic queue, D pedestrian crossing, E vehicle cutting in, F traffic signal. Answer only with a letter.',
'Inspect the front driving corridor. Choose the most visible cue: A no relevant road user, B van or other sight obstruction, C lead vehicle in lane, D person near roadway, E merging car, F relevant traffic light. Answer with the letter only.']
def metrics(t):
    torch.cuda.synchronize()
    return [(perf_counter()-t)*1e3,torch.cuda.max_memory_allocated()/2**20,torch.cuda.max_memory_reserved()/2**20]
def start():
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    return perf_counter()
@torch.inference_mode()
def run(x):
    stats={}
    t=start()
    images=[Image.open(io.BytesIO(base64.b64decode(s))).convert('RGB') for s in x['views']]
    pix=torch.stack([transform(im) for im in images]).to('cuda',torch.bfloat16)
    feats=model.extract_feature(pix)
    stats['vit']=metrics(t)
    def hidden(q,features):
        ids=tokenizer(q,return_tensors='pt').input_ids.to('cuda')
        embeddings=model.language_model.get_input_embeddings()(ids)
        where=ids==model.img_context_token_id
        assert where.sum().item()==features.shape[0]*256
        embeddings[where]=features.flatten(0,1)
        return model.language_model.model(inputs_embeds=embeddings,use_cache=False,return_dict=True).last_hidden_state
    scores=[]
    for k in x['tasks']:
        t=start()
        tpl=get_conv_template('internvl2_5')
        tpl.system_message='You analyze urban driving scenes.'
        tpl.append_message(tpl.roles[0],IMG_START_TOKEN+IMG_CONTEXT_TOKEN*256+IMG_END_TOKEN+'\n'+questions[k])
        tpl.append_message(tpl.roles[1],None)
        h=hidden(tpl.get_prompt(),feats[:1])
        scores.append(model.language_model.lm_head(h[0,-1])[options].float().softmax(0).tolist())
        stats['M03_'+str(k)]=metrics(t)
    pred=None
    if x['plan']:
        t=start()
        hist=np.asarray(x['history'],np.float32).reshape(4,3)
        status=x['status']
        h=hidden(prompt(int(np.argmax(status[:3])),hist,len(images)),feats)
        h=h.to(dtype).expand(6,-1,-1).contiguous()
        stats['plan_context']=metrics(t)
        t=start()
        ht=torch.tensor(hist.flatten(),device='cuda',dtype=dtype).repeat(6,1)
        st=torch.tensor(status,device='cuda',dtype=dtype).repeat(6,1)
        a=BatchFeature(dict(state=torch.cat([st,ht],dim=1),his_traj=ht,status_feature=st))
        pred=head.get_action(h,a,init_actions=latents.clone(),deterministic=True)['pred_traj'].float().cpu().numpy()
        assert pred.shape==(6,8,3) and np.isfinite(pred).all()
        pred[:,:,1:]*=-1
        pred=pred.tolist()
        stats['M08']=metrics(t)
    return dict(frame=x['frame'],scores=scores,pred=pred,stats=stats)
class Serve(socketserver.StreamRequestHandler):
    def handle(self):
        for line in self.rfile:
            x=json.loads(line)
            y=run(x) if 'views' in x else dict(ready=True,pid=os.getpid(),gpu=os.environ['CUDA_VISIBLE_DEVICES'],names=names)
            self.wfile.write(json.dumps(y,allow_nan=False).encode()+b'\n')
if __name__=='__main__':
    model,tokenizer,head,dtype=load()
    transform=build_transform(448)
    options=[tokenizer.encode(c,add_special_tokens=False)[0] for c in 'ABCDEF']
    assert len(set(options))==6 and head.ddim_steps==2
    latents=torch.randn((6,8,3),generator=torch.Generator(device='cuda').manual_seed(42),device='cuda',dtype=dtype)
    latents[0].zero_()
    addr='.local/brain.sock'
    with socketserver.UnixStreamServer(addr,Serve) as server:
        os.chmod(addr,0o600)
        print('ready',metrics(perf_counter()),flush=True)
        server.serve_forever()
