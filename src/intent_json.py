"""Constrained autoregressive JSON with a shared InternVL image prefix."""
import json,time
import numpy as np

SCHEMA={
    'event':('clear','occlusion','queue','crossing','merge','signal'),
    'lead':('absent','parked','waiting','moving','unknown'),
    'pedestrian':('absent','approaching','crossing','hidden','unknown'),
    'signal':('red','amber','green','irrelevant','unknown'),
    'intent':('proceed','observe','yield','stop','pass'),
    'risk':('low','medium','high')
}

def parse(text):
    def unique(pairs):
        if len(pairs)!=len(dict(pairs)):raise ValueError('duplicate field')
        return dict(pairs)
    fields=json.loads(text,object_pairs_hook=unique)
    if type(fields)!=dict or set(fields)!=set(SCHEMA) or any(fields[k] not in choices for k,choices in SCHEMA.items()):
        raise ValueError('M03 schema')
    return fields

def combine(scores,fields):
    p=np.asarray(scores,float)
    if p.shape!=(6,) or not np.isfinite(p).all() or min(p)<0 or not np.isclose(sum(p),1.):raise ValueError('semantic probability')
    # Uncalibrated context, never a direct traffic-light or driving command.
    extra=[fields['lead']=='parked',fields['pedestrian'] in ('approaching','hidden','crossing'),
           fields['signal'] in ('red','amber'),fields['intent'] in ('stop','yield','observe'),fields['risk']=='high']
    return float(np.mean(extra))

def decode(model,tok,embeddings):
    import torch
    text=''
    cache=None
    start=time.perf_counter()
    def advance(x):
        nonlocal cache
        out=model.language_model.model(inputs_embeds=x,past_key_values=cache,use_cache=True,return_dict=True)
        cache=out.past_key_values
        if cache is None:raise RuntimeError('missing KV state')
        return model.language_model.lm_head(out.last_hidden_state[0,-1]).float()
    def tokens(s):return tok.encode(s,add_special_tokens=False)
    def push(s):
        ids=torch.tensor([tokens(s)],device=embeddings.device)
        return advance(model.language_model.get_input_embeddings()(ids))
    advance(embeddings)
    for i,(name,values) in enumerate(SCHEMA.items()):
        prefix=('{' if i==0 else ',')+json.dumps(name)+':"'
        text+=prefix
        logits=push(prefix)
        allowed=[tokens(v) for v in values]
        if len(set(a[0] for a in allowed))!=len(values):raise ValueError('ambiguous enum tokens')
        probs=logits[[v[0] for v in allowed]].softmax(0)
        if not torch.isfinite(probs).all():raise ValueError('M03 logits')
        value=values[int(probs.argmax())]
        if not i:
            event=probs.tolist()
            ttft=(time.perf_counter()-start)*1000
        text+=value+'"'
        push(value+'"')
    text+='}'
    return text,parse(text),event,ttft
