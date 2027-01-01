"""The language model judge on answers with a known score."""
import pytest

from vlm_report import macro_f1, missed, table


def test_macro_f1_weighs_rare_classes_equally():
    truth = ['a']*9+['b']
    assert macro_f1(truth, truth) == 1.
    assert macro_f1(truth, ['a']*10) == pytest.approx((18/19)/2)


def test_an_unknown_answer_is_wrong_and_adds_no_class():
    assert macro_f1(['a', 'b'], ['a', 'unknown']) == pytest.approx(.5)


def test_a_missed_danger_is_proceed_in_front_of_one():
    go, halt = dict(intent='proceed'), dict(intent='stop')
    calm = dict(lead='moving', pedestrian='absent', signal='green', stop=False)
    for danger in (dict(pedestrian='crossing'), dict(signal='red'), dict(lead='parked')):
        assert missed(dict(calm, **danger), go) and not missed(dict(calm, **danger), halt)
    assert missed(calm, go) is None                                       # no danger, nothing to miss


def test_the_table_has_the_constant_answer_as_floor():
    truth = {f's{i}': dict(lead='moving' if i % 4 else 'parked', pedestrian='absent', signal='irrelevant', stop=not i % 4)
             for i in range(8)}
    right = {k: dict(lead=v['lead'], pedestrian='absent', signal='irrelevant', intent='stop' if v['stop'] else 'proceed')
             for k, v in truth.items()}
    rows = {r['model']: r for r in table(truth, dict(perfect=right), {k: k for k in truth}, repeats=200)}
    assert rows['perfect']['lead']['f1'] == 1. and rows['perfect']['missed']['rate'] == 0.
    assert rows['constant']['lead']['f1'] < .5 and rows['constant']['missed']['rate'] == 1.
