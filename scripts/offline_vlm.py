"""Rival vision language models on the front image of the common scenes. Same words, same six fields, same constraint.

usage: offline_vlm.py MODEL_FOLDER SCENES OUT.jsonl [every]     one process per model, bf16, no quantization
"""
import json
import sys
import time
from pathlib import Path

from intent_json import SCHEMA, parse

SYSTEM = 'You analyze urban driving scenes.'
TASK = ('Assess the driving scene and possible occlusion. Answer as JSON. For each field select one of its values. '
        + json.dumps(SCHEMA))


class Walk:
    """Tokens that may follow. Field names are fixed, a value is any listed one with its closing quote."""
    def __init__(self, encode, end):
        self.end, self.parts = end, []
        for i, (name, values) in enumerate(SCHEMA.items()):
            self.parts += [[encode(('{' if not i else ',')+json.dumps(name)+':"')], [encode(v+'"') for v in values]]
        self.parts.append([encode('}')])

    def allowed(self, done):
        done = list(done)
        for options in self.parts:
            whole = [o for o in options if done[:len(o)] == o]
            if not whole:
                return sorted({o[len(done)] for o in options if o[:len(done)] == done})
            done = done[len(whole[0]):]
        return [self.end]


def main(model_dir, root, out, every=1):
    import numpy as np
    import torch
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor
    processor = AutoProcessor.from_pretrained(model_dir, local_files_only=True)
    model = AutoModelForImageTextToText.from_pretrained(model_dir, dtype=torch.bfloat16, local_files_only=True,
                                                        device_map={'': 0}).eval()
    tok = processor.tokenizer
    walk = Walk(lambda s: tok.encode(s, add_special_tokens=False), tok.eos_token_id)
    scenes = sorted(p.parent for p in Path(root).glob('*/*/*/meta.json'))[::every]
    seen = {json.loads(line)['scene'] for line in out.open()} if out.exists() else set()
    with out.open('a') as f, torch.inference_mode():
        for n, scene in enumerate(scenes):
            if '-'.join(scene.parts[-3:]) in seen:
                continue
            with np.load(scene/'scene_occluded_ped_0.npz') as z:
                image = Image.fromarray(z['arr_0'][:, :, 2::-1].copy())
            torch.cuda.synchronize()
            start = time.perf_counter()
            talk = [dict(role='system', content=[dict(type='text', text=SYSTEM)]),
                    dict(role='user', content=[dict(type='image', image=image), dict(type='text', text=TASK)])]
            x = processor.apply_chat_template(talk, add_generation_prompt=True, tokenize=True, return_dict=True,
                                              return_tensors='pt').to(0, torch.bfloat16)
            size = x['input_ids'].shape[1]
            y = model.generate(**x, max_new_tokens=160, do_sample=False, eos_token_id=tok.eos_token_id,
                               pad_token_id=tok.eos_token_id,
                               prefix_allowed_tokens_fn=lambda _, ids: walk.allowed(ids[size:].tolist()))
            torch.cuda.synchronize()
            ms = (time.perf_counter()-start)*1000
            text = tok.decode(y[0, size:], skip_special_tokens=True)
            print(json.dumps(dict(scene='-'.join(scene.parts[-3:]), answer=parse(text), ms=ms, input_tokens=size, first=n == 0,
                                  peak_mib=torch.cuda.max_memory_reserved()/2**20)), file=f, flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1)
