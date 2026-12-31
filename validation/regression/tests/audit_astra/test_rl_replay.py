import numpy as np
import torch
import pytest
from experiments import e6_real_navsim_cvar_ppo as real, e6_cvar_ppo_training as synth
from experiments import e4_e5_real_navsim_semantics as sem


def _episode():
    return [dict(cands=np.full((6,10),0.1,dtype=np.float32),
                 claims=np.zeros((2,6),dtype=np.float32),
                 rewards=np.ones(6),costs=np.ones(6)*(i+1)/10,
                 progress=np.ones(6),collisions=np.zeros(6)) for i in range(12)]


def test_delayed_expert_cost_causality():
    p = real.HybridRiskPolicy(real.HybridPPOConfig())
    e = _episode()
    def run():
        return real.rollout_policy(p,[e],device='cpu',deterministic=True,ablate_residual=True)['batch']
    base=run()
    e[0]['costs'][:]=4
    changed=run()
    for key in ['feedback','hidden','old_logp']:
        assert torch.equal(base[key][:4] if key!='hidden' else base[key][:,:4],
                           changed[key][:4] if key!='hidden' else changed[key][:,:4])
    assert changed['feedback'][4,0].item()==pytest.approx(.8)


@pytest.mark.parametrize("synthetic",[True,False])
def test_recurrent_batch(synthetic):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(608)
        p=real.HybridRiskPolicy(real.HybridPPOConfig())
        b=(synth.CandidateRiskEnv().sample_batch_episodes(p,2) if synthetic else
           real.rollout_policy(p,[_episode(),_episode()],device='cpu')['batch'])
        assert b['episode_start'].nonzero().flatten().tolist()==[0,12]
        assert torch.count_nonzero(b['hidden'][:,[0,12]])==0
        assert torch.count_nonzero(b['hidden'][:,1])>0
        assert not b['hidden'].requires_grad
        ev=p.evaluate_actions(*(b[k] for k in ['candidates','cand_mask','claims','feedback','j','z','hidden','episode_start']))
        torch.testing.assert_close(ev['logp'],b['old_logp'],atol=1e-5,rtol=1e-5)
        lag=real.CVaRLagrangianState(eta_init=0.25)
        tail=lag.tail_cost_target(b['ep_costs_per_step'])
        torch.testing.assert_close(tail,10*(b['ep_costs_per_step']-.25).relu())
        b['tail_adv']=tail-b['tail_values']
        b['tail_return']=tail
        loss,_=real.ppo_cvar_loss(p,b,lag)
        loss.backward()
        assert torch.isfinite(p.gru.weight_hh_l0.grad).all() and p.gru.weight_hh_l0.grad.abs().max()>0


@pytest.mark.parametrize('estimator',[real._cvar,synth.empirical_cvar])
def test_cvar_fractional_tail(estimator):
    assert estimator(np.array([0.,10.]),.9)[1]==pytest.approx(10)
    assert estimator(np.array([0.,0.,10.]),.5)[1]==pytest.approx(10/1.5)


@pytest.mark.parametrize('costs',[[],[float('nan')],[float('inf')]])
def test_cvar_invalid(costs):
    with pytest.raises(ValueError):
        real._cvar(np.array(costs),.9)


def test_m05_input_causality():
    frames=[dict(ego_dynamic_state=[i,0,0,0]) for i in range(12)]
    before=sem._encode_causal_past_features(frames,3)
    frames[4]['ego_dynamic_state'][0]=1000
    after=sem._encode_causal_past_features(frames,3)
    assert [a.shape for a in before]==[(896,),(256,)]
    assert all(np.array_equal(a,b) for a,b in zip(before,after))


def test_no_missing_log_skipped(tmp_path,monkeypatch):
    monkeypatch.setattr(real,'LOGS_DIR',tmp_path)
    with pytest.raises(FileNotFoundError):
        real.build_real_navsim_episodes(('train',))


def test_split_lock(tmp_path,monkeypatch):
    (tmp_path/'configs').mkdir()
    (tmp_path/'configs/split_manifest.json').write_text('{}')
    (tmp_path/'configs/protocol_lock.json').write_text('{"split_manifest_sha256":"other"}')
    monkeypatch.setattr(sem,'ROOT',tmp_path)
    with pytest.raises(ValueError,match='protocol lock'):
        sem.extract_real_navsim_dataset()


@pytest.mark.parametrize('mod',[sem,real])
def test_training_refuses_shared_origin(mod,tmp_path,monkeypatch):
    import json
    (tmp_path/'configs').mkdir()
    logs=[dict(log=f"2021.06.09.17.23.18_veh-38_{i}_{i+1}",split=s) for i,s in enumerate(['train','test'])]
    (tmp_path/'configs/split_manifest.json').write_text(json.dumps(dict(navsim_mini=dict(logs=logs))))
    monkeypatch.setattr(mod,'ROOT',tmp_path)
    with pytest.raises(ValueError,match="recording sessions overlap"):
        mod.main()
