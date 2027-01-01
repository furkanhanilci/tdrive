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
