"""The locked list of main drives and the paired analysis."""
import numpy as np
import pytest

from analysis import compare, holm, mcnemar
from campaign import plan, routes


def test_the_plan_follows_the_locked_lists():
    every, small = routes()
    assert len(every) == 30 and sum(r['steps'] for r in every) == 67180 and len(small) == 10
    p = [x for x in plan('flow') if x['stage'] < 3]
    assert len(p) == len(set((x['name'], x['route']) for x in p))
    n = {}
    for x in p:
        n[x['name']] = n.get(x['name'], 0)+1
    assert n == {**{k: 30 for k in ('V1-307', 'V2-307', 'V3-307', 'S0-307', 'RB')},
                 **{f'{a}-{s}': 10 for a in ('V1', 'V2', 'V3', 'S0', 'E1', 'E2', 'E3') for s in (431, 719)},
                 **{f'{a}-307': 10 for a in ('E1', 'E2', 'E3')}}
    assert {x['arm'] for x in p if x['name'] == 'RB'} == {'rb2'} and {x['arm'] for x in p if x['name'] != 'RB'} == {'thesis_flow'}
    assert {x['layer'] for x in p if x['name'] in ('E2-431', 'E1-431', 'RB')} == {'E2-431-r3.pt', 'E1-431.pt', None}


def test_every_block_holds_all_arms_of_its_routes():
    """An early stop must leave complete pairs: one town and route at a time, main arms first."""
    p = [x for x in plan('dit') if x['stage'] == 1]
    for i in range(0, len(p), 5):
        assert len({x['route'] for x in p[i:i+5]}) == 1 and len({x['name'] for x in p[i:i+5]}) == 5


def test_paired_difference_and_its_interval():
    a, b = {str(i): 10.+i for i in range(30)}, {str(i): float(i) for i in range(30)}
    r = compare(a, b)
    assert r['n'] == 30 and r['mean'] == pytest.approx(10.) and r['low'] == pytest.approx(10.) and r['high'] == pytest.approx(10.)
    with pytest.raises(ValueError):
        compare(a, {'0': 1.})


def test_mcnemar_is_exact_and_holm_is_ordered():
    a = {str(i): i < 8 for i in range(12)}
    b = {str(i): False for i in range(12)}
    assert mcnemar(a, b) == pytest.approx(2*.5**8) and mcnemar(a, a) == 1.
    assert holm(dict(x=.01, y=.04, z=.03)) == pytest.approx(dict(x=.03, z=.06, y=.06))


def test_no_difference_gives_a_large_p():
    rng = np.random.default_rng(1)
    a = {str(i): float(v) for i, v in enumerate(rng.normal(size=30))}
    b = {str(i): float(v) for i, v in enumerate(rng.normal(size=30))}
    assert compare(a, b)['p'] > .05 and compare({k: v+3 for k, v in a.items()}, a)['p'] < .001


def test_only_the_arm_without_language_gets_the_constant_command():
    said = {x['name'].split('-')[0]: x['command'] for x in plan('flow') if x['stage'] < 3}
    assert said == dict(V1='common', V2='heard', V3='heard', S0='heard', E1='heard', E2='heard', E3='heard', RB=None)
