"""CPU-only ablation of warning flags for the exact M03 input alphabet."""
import json
from frozen import (get_conv_template, IMG_START_TOKEN, IMG_CONTEXT_TOKEN,
                    IMG_END_TOKEN, VLM_DIR, AutoTokenizer)
from transformers import Sam2Model
from intent_json import SCHEMA
import torch

tpl=get_conv_template('internvl2_5')
tpl.system_message='You analyze urban driving scenes.'
tpl.append_message(tpl.roles[0],IMG_START_TOKEN+IMG_CONTEXT_TOKEN*256+IMG_END_TOKEN+
    '\nAssess the driving scene and possible occlusion. Answer as JSON. For each field select one of its values. '+
    json.dumps(SCHEMA))
tpl.append_message(tpl.roles[1],None)
pieces=[]
for i,(name,values) in enumerate(SCHEMA.items()):
    pieces.append(('{' if i==0 else ',')+json.dumps(name)+':"')
    pieces.extend(x+s for x in values for s in ('','"'))
def encode(**kwargs):
    t=AutoTokenizer.from_pretrained(str(VLM_DIR),trust_remote_code=True,use_fast=False,**kwargs)
    return type(t).__name__,[t(tpl.get_prompt()).input_ids]+[t.encode(x,add_special_tokens=False) for x in pieces]
kind,base=encode()
print(json.dumps(dict(tokenizer=kind,n=len(base),prompt_tokens=len(base[0]),
    changes={str(flag):[i for i,(a,b) in enumerate(zip(base,encode(fix_mistral_regex=flag)[1])) if a!=b] for flag in (False,True)})),flush=True)
net,info=Sam2Model.from_pretrained('.local/sam',dtype=torch.bfloat16,output_loading_info=True)
print(json.dumps({k:len(v) for k,v in info.items()}))
print(json.dumps(sorted({x.split('.')[0] for x in info['unexpected_keys']})))
