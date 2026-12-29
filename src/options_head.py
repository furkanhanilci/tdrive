"""Compact CPU adapter over frozen actor features. Trained separately, no actuator."""
import torch
import torch.nn as nn

class Options(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.manager=nn.Linear(d,3)
        self.router=nn.Linear(d+3,3)
        self.bilinear=nn.Linear(d,1,bias=False)
        self.choice=nn.Linear(d,3,bias=False)

    def forward(self,joint,family,remove=None):
        candidates,state=joint.chunk(2,-1)
        state=state[:,0]
        opt=self.manager(state).softmax(-1)
        if remove=='manager':opt=torch.full_like(opt,1/3)
        trust=self.router(torch.cat((state,opt),-1)).softmax(-1)
        if remove=='router':trust=torch.full_like(trust,1/3)
        # Only the M11 logit head consumes the option-conditioned candidate score.
        interaction=self.bilinear(candidates*state[:,None]).squeeze(-1)
        if remove=='interaction':interaction=torch.zeros_like(interaction)
        term=(self.choice(candidates)*opt[:,None]).sum(-1)
        return term+interaction+trust.gather(1,family),opt,trust

class ContextualLogit(nn.Module):
    """Candidate dependent recurrent correction, CPU FP32. No alternative action head."""
    def __init__(self,linear):
        super().__init__()
        from pathlib import Path
        import hashlib,json
        path=Path('.local/options.pt')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=json.loads(Path('reports/astra/options_fit.json').read_text())['sha256']:
            raise ValueError('options checksum')
        self.adapter=Options(linear.in_features//2)
        self.adapter.load_state_dict(torch.load(path,map_location='cpu',weights_only=True),strict=True)
        self.base=linear
        self.family=None
        self.last=None
        self.audit_remove=None
        self.eval()

    def forward(self,joint):
        if self.family is None or joint.shape[:2]!=self.family.shape:raise ValueError('family alignment')
        adjust,opt,trust=self.adapter(joint,self.family,self.audit_remove)
        self.last={'options':opt[0].tolist(),'trust':trust[0].tolist()}
        return self.base(joint)+adjust.unsqueeze(-1)
