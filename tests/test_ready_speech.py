"""Restart rule of the ready model, and putting words into its mouth."""
from ready_speech import wants_to_go


def test_it_starts_again_only_if_the_model_itself_plans_to_go():
    assert wants_to_go(21, [[0.1, 0], [9.6, 0]])
    assert not wants_to_go(21, [[0.1, 0], [5.0, 0]])      # longest plan seen in front of a red light
    assert not wants_to_go(5, [[0.1, 0], [9.6, 0]])       # it has just stopped
    assert not wants_to_go(21, None)


def test_a_summarised_picture_keeps_the_layout_and_only_local_means():
    import torch
    from ready_speech import summarise
    x = torch.arange(2*256*3, dtype=torch.float32).reshape(2, 256, 3)
    y = summarise(x)
    g, h = x.reshape(2, 16, 16, 3), y.reshape(2, 16, 16, 3)
    assert y.shape == x.shape and torch.allclose(h[:, :2, :2], g[:, :2, :2].mean((1, 2), keepdim=True).expand(2, 2, 2, 3))
    assert len(torch.unique(y[0], dim=0)) == 64 and torch.allclose(y.mean(1), x.mean(1))


def test_a_sentence_is_written_every_fifth_step_and_driven_with_in_between():
    import torch
    from types import SimpleNamespace as N
    from ready_speech import speaker
    eye, calls = torch.eye(8), []

    class Model:                       # writes 1 2 7(end), then 3 2 7, a new first word each time it is asked afresh
        def __call__(self, inputs_embeds, past_key_values, **_):
            k = 0 if past_key_values is None else past_key_values+1
            calls.append(k)
            first = 1+2*((calls.count(0)-1) % 2)
            return N(past_key_values=k, hidden_states=[eye[torch.tensor([[(first, 2, 7)[k]]])]])
    step = [0]
    write = speaker(N(model=Model()), None, 'cpu', fresh=lambda: step[0] % 5 == 0)
    got = []
    for step[0] in range(7):
        ids, x = write(torch.zeros(1, 4, 8), eos_token_id=7, input_embed_matrix=eye, logit_matrix=eye)
        got.append(ids.tolist()[0])
        assert x.shape == (1, 7, 8)
    assert got == [[1, 2, 7]]*5+[[3, 2, 7]]*2 and len(calls) == 6
