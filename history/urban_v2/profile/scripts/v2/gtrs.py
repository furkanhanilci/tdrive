"""GTRS-Aug teacher, external proposals only. No refinement or test labels."""
from devdata import *
import numpy as np,cv2,torch,time
from types import SimpleNamespace as NS
from PIL import Image
from gtrs_local.model import HydraModel
base=ROOT/'upstream_v2'
out=D/'gtrs'
out.mkdir(exist_ok=True)
w=base/'gtrs_aug_vov.ckpt'
meta=json.loads((base/'gtrs_weights.json').read_text())
expected=next(x['lfs']['sha256'] for x in meta['siblings'] if x['rfilename']==w.name)
assert sha(w.read_bytes())==expected
state=torch.load(w,map_location='cpu',weights_only=True)['state_dict']
prefix='agent.model.teacher.model.'
weights={k[len(prefix):]:v for k,v in state.items() if k.startswith(prefix) and not k.startswith(prefix+'_trajectory_offset_head.')}
vocab=out/'vocab.npy'
np.save(vocab,weights['_trajectory_head.vocab'].numpy())
conf=NS(num_bounding_boxes=30,backbone_type='vov',vov_ckpt=None,img_vert_anchors=16,img_horz_anchors=64,tf_d_model=256,tf_d_ffn=1024,use_back_view=False,num_ego_status=1,trajectory_sampling=NS(num_poses=40),vadv2_head_nhead=8,vadv2_head_nlayers=3,vocab_path=str(vocab),lab=NS(optimize_prev_frame_traj_for_ec=any('imi_prev' in k for k in weights),use_higher_res_feat_in_refinement=False),normalize_vocab_pos=True,use_nerf=False,inference_imi_weight=.1,inference_da_weight=1.,refinement=NS(use_multi_stage=False))
model=HydraModel(conf)
print(model.load_state_dict(weights,strict=True),len(weights),flush=True)
model.cuda().eval()
def dense(traj):
    x=np.concatenate([np.zeros((12,1,3)),np.array(traj)],axis=1)
    x[:,:,2]=np.unwrap(x[:,:,2],axis=1)
    y=np.array([[np.interp(np.arange(1,41)/10,np.arange(9)/2,col) for col in row.T] for row in x]).transpose(0,2,1)
    y[:,:,2]=np.arctan2(np.sin(y[:,:,2]),np.cos(y[:,:,2]))
    assert y.shape==(12,40,3) and np.isfinite(y).all()
    return y.astype('float32')
with torch.inference_mode():
 for lg,fs,info in scenes():
    f=fs[3]
    token=info['token']
    def view(k):
        return np.asarray(Image.open(Path(cfg['sensor_blobs_root'])/'mini'/f['cams'][k]['data_path']).convert('RGB'))[28:-28]
    img=np.concatenate([view('CAM_L0')[:,416:-416],view('CAM_F0'),view('CAM_R0')[:,416:-416]],1)
    img=torch.tensor(cv2.resize(img,(2048,512))).permute(2,0,1)[None].cuda().float()/255
    status=torch.tensor(np.r_[f['driving_command'],f['ego_dynamic_state'][:4]],dtype=torch.float32)[None].cuda()
    for seed in [42,43,44]:
        save=out/f'{seed}_{token}.json'
        if save.exists():continue
        pool=[json.loads((D/'pool'/f'{p}_{seed}_{token}.json').read_text()) for p in ('planner-rl','ddim5')]
        assert all(x['images']==info['images'] and x['token']==token and x['seed']==seed for x in pool)
        model._trajectory_head.dp_preds={token:dict(interpolated_proposal=dense(pool[0]['pred']+pool[1]['pred']))}
        torch.cuda.synchronize()
        start=time.perf_counter()
        result=model(dict(camera_feature=img,status_feature=[status]),tokens=[token])
        scores=result['external_scores'][0,-12:].cpu().numpy()
        ms=(time.perf_counter()-start)*1000
        assert len(scores)==12 and np.isfinite(scores).all()
        save.write_text(json.dumps(dict(info,seed=seed,ms=ms,scores=scores.tolist(),selected=int(scores.argmax()),heads={k:v[0,-12:].tolist() for k,v in result.items() if v.ndim==2 and v.shape[1]==8204}),allow_nan=False))
        print(save,ms,flush=True)
