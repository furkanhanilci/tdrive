"""Numbers the frozen InternVL hands to the trained layer. Fixed projections, nothing here is trained."""
import torch

COMMANDS = dict(left='Turn left at the next junction.', straight='Go straight ahead.', right='Turn right at the next junction.')


def fixed(n, k, seed, like):
    g = torch.Generator().manual_seed(seed)
    return (torch.randn(n, k, generator=g)/k**.5).to(like.device)


@torch.inference_mode()
def visual(view):
    """The image encoder output before any word is read, averaged over a 4 x 4 grid."""
    with torch.autocast('cuda', enabled=False):
        x = view[0].float()
        side = round(len(x)**.5)
        cells = torch.nn.functional.adaptive_avg_pool2d(x.T.reshape(1, -1, side, side), 4).flatten()
        cells = cells/cells.norm()*16
        return (cells@fixed(len(cells), 256, 11, cells)).cpu().tolist()


@torch.inference_mode()
def spoken(model, tok, said, resident):
    """Mean hidden state of the command sentence alone. `said` is a turn class or any sentence."""
    text = COMMANDS.get(said, said)
    known = resident.setdefault('spoken', {}) if resident is not None else {}
    if text not in known:
        ids = tok(text, return_tensors='pt').input_ids.to(next(model.parameters()).device)
        h = model.language_model.model(input_ids=ids, use_cache=False, return_dict=True).last_hidden_state[0]
        with torch.autocast('cuda', enabled=False):
            h = h.float().mean(0)
            h = h/h.norm()*4
            known[text] = (h@fixed(len(h), 16, 12, h)).cpu().tolist()
    return known[text]
