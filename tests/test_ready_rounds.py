"""Order of work of the learning arms."""
from ready_rounds import jobs


def test_one_pass_arms_train_once_on_all_expert_drives(tmp_path):
    j = jobs('T2', 307, tmp_path)
    assert len(j) == 1 and j[0]['drive'] == [] and j[0]['before'] is None and [len(g) for g in j[0]['groups']] == [20]


def test_every_round_drives_with_the_newest_student_and_keeps_all_old_drives(tmp_path):
    j = jobs('T4', 431, tmp_path)
    assert [[len(g) for g in r['groups']] for r in j] == [[8], [8, 4], [8, 4, 4], [8, 4, 4, 4]]
    for n in (1, 2, 3):
        assert len(j[n]['drive']) == 4 and j[n]['before'] == j[n-1]['out']/'weights.pt'
        assert [s['id'] for s in j[n]['drive']] == [p.name for p in j[n]['groups'][-1]]
    assert len({p for g in j[3]['groups'] for p in g}) == 20


def test_teaching_uses_its_own_card_and_tries_again_after_a_full_memory(tmp_path, monkeypatch):
    import ready_rounds as rr
    j, tried, downs = jobs('T1', 307, tmp_path)[0], [], []
    world = type('W', (), dict(port=28640, up=lambda s: None, down=lambda s: downs.append(1)))()

    def call(args, log, env, limit):
        tried.append((args[0], env['CUDA_VISIBLE_DEVICES']))
        return 0 if len(tried) == 3 else 1
    monkeypatch.setattr(rr, 'call', call)
    monkeypatch.setattr(rr.time, 'sleep', lambda s: None)
    monkeypatch.setenv('READY_TEACH', '0')
    rr.work(j, world, 1)
    assert tried == [('train', '0')]*3 and downs
