"""The separate language test: locked routes with one early turn, and what is said in each condition."""
import json
from collections import Counter
from pathlib import Path

import pytest

from campaign import plan, routes
from events import NATURAL, STAGED
from language import WORDS, say


def nav(m):
    return dict(frame=1, forward_m=20., right_m=5., maneuver=m)


def test_the_list_is_balanced_and_apart_from_the_main_routes():
    rows = json.loads(Path('thesis/language_routes.json').read_text())['routes']
    every, _ = routes()
    assert len(rows) == 12 and Counter(r['turn'] for r in rows) == dict(L=6, R=6)
    assert not {r['id'] for r in rows} & {s['id'] for s in every}
    known = {s['id']: s for s in json.loads(Path('scenarios_manifest.json').read_text())['scenarios']}
    assert all(t in {**STAGED, **NATURAL} for r in rows for e in known[r['id']]['events'] for t in e['types'])
    assert len({tuple(r['start']) for r in rows}) == 12 and len({r['town'] for r in rows}) >= 4


def test_what_planner_and_layer_hear():
    assert say(nav('left'), None, 'heard', 'a') == (nav('left'), 'left')
    assert say(nav('left'), None, 'common', 'a') == (nav('straight'), 'left')         # the layer of V1 is blind to it
    told, words = say(nav('right'), 'paraphrase', 'heard', 'a')
    assert told == nav('right') and words in WORDS['right'] and words == say(nav('right'), 'paraphrase', 'heard', 'a')[1]
    assert say(nav('left'), 'wrong', 'heard', 'a') == (nav('right'), 'right')
    assert say(nav('straight'), 'wrong', 'heard', 'a') == (nav('straight'), 'straight')
    with pytest.raises(ValueError):
        say(nav('left'), 'loud', 'heard', 'a')


def test_ten_ways_to_say_each_command():
    assert all(len(set(w)) == 10 for w in WORDS.values()) and set(WORDS) == {'left', 'straight', 'right'}


def test_the_drives_of_the_language_test():
    p = [x for x in plan('flow') if x['stage'] == 3]
    n = Counter(x['name'] for x in p)
    assert n == {**{f'D-{a}-{s}': 12 for a in ('V1', 'V2') for s in (307, 431, 719)}, 'D-V2-307.paraphrase': 12, 'D-V2-307.wrong': 12}
    assert not set(n) & {x['name'] for x in plan('flow') if x['stage'] < 3}
    assert {x['say'] for x in p} == {None, 'paraphrase', 'wrong'}
