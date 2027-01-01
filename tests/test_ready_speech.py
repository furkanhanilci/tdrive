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
