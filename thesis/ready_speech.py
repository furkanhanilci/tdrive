"""What we add to the ready model: a restart rule, faster word by word writing, and words put into its mouth."""
STAND, GO = 20, 6.       # ticks standing, metres planned for the next 2.5 s


def wants_to_go(standing, plan):
    """The authors' controller reads only the first .75 s of a plan and can hold a car whose model plans to leave.

    On recordings the plan ended at most 5.0 m ahead in front of a red light, at least 7.4 m ahead on a free road.
    """
    return bool(plan) and standing > STAND and plan[-1][0] >= GO


def speaker(language, tokenizer, device, say=None, fresh=None):
    """Replaces the writing step of the model. Same words as the authors' loop, each word computed once.

    say() may return a sentence. The model then drives as if it had written that sentence itself.
    fresh() tells whether to write anew. Otherwise the plan of this step is made with the last sentence.
    """
    import torch
    last = []

    def write(input_embeds, eos_token_id=None, max_new_tokens=100, input_embed_matrix=None, logit_matrix=None, attention_mask=None, **_):
        said = say() if say else None
        if said is not None:
            ids = tokenizer(said, add_special_tokens=False, return_tensors='pt')['input_ids'].to(device)
            ids = torch.cat([ids, torch.tensor([[eos_token_id]], device=device)], 1)
        elif last and fresh and not fresh():
            ids = last[0]
        else:
            x, past, ids = input_embeds, None, []
            for _ in range(max_new_tokens):
                out = language.model(inputs_embeds=x, past_key_values=past, use_cache=True, output_hidden_states=True, return_dict=True)
                past = out.past_key_values
                ids.append(torch.nn.functional.linear(out.hidden_states[-1][:, -1], logit_matrix).argmax(-1, keepdim=True))
                x = torch.nn.functional.embedding(ids[-1], input_embed_matrix)
                if ids[-1].item() == eos_token_id:
                    break
            ids = torch.cat(ids, 1)
            last[:] = [ids]
        return ids, torch.cat([input_embeds, torch.nn.functional.embedding(ids, input_embed_matrix).to(input_embeds.dtype)], 1)
    return write


def summarise(tokens):
    """Picture tokens in 2 x 2 blocks, every token replaced by the mean of its block. 64 different ones stay of 256.

    Number and places of the tokens stay, so the model meets no shape it was not trained with.
    """
    n, k, d = tokens.shape
    side = int(round(k**.5))
    g = tokens.reshape(n, side, side, d).permute(0, 3, 1, 2)
    m = g.reshape(n, d, side//2, 2, side//2, 2).mean((3, 5))
    return m.repeat_interleave(2, 2).repeat_interleave(2, 3).permute(0, 2, 3, 1).reshape(n, k, d)
