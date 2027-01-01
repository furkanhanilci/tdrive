"""Later stages of the queue: words put into the model's mouth, and the taught models."""
import json

import pytest

from ready_campaign import plan, settings
from ready_extra import RED, donor, sentence_at


def test_the_locked_first_stage_did_not_change():
    first = [x for x in plan() if x['stage'] == 1]
    assert len(first) == 150 and {x['arm'] for x in first} == {'N0', 'N1', 'K0', 'K1', 'P0'}


def test_the_word_stage_has_twelve_routes_and_four_arms():
    s = [x for x in plan() if x['stage'] == 2]
    assert len(s) == 48 and {x['arm'] for x in s} == {'W0', 'W1', 'W2', 'W3'} and len({x['route'] for x in s}) == 12
    own = [i for i, x in enumerate(s) if x['arm'] == 'W1']
    assert max(own) < min(i for i, x in enumerate(s) if x['arm'] == 'W2')       # foreign words need the own ones first
    e = {a: settings(dict(arm=a), 0, 28940) for a in ('W0', 'W1', 'W2', 'W3')}
    assert [e[a]['READY_COMMENT'] for a in e] == ['0', '1', '1', '1'] and [e[a]['READY_WORDS'] for a in e] == ['', '', 'foreign', 'red']


def test_the_learning_stage_has_ten_routes_four_arms_three_seeds():
    s = [x for x in plan() if x['stage'] == 3]
    assert len(s) == 120 and {x['scale'] for x in s} == {'small'} and len({x['arm'] for x in s}) == 12
    e = settings(dict(arm='T4-431'), 1, 28840)
    assert e['READY_COMMENT'] == '0' and e['READY_TAUGHT'].endswith('T4-431/weights.pt')


def test_every_route_gets_words_from_a_different_route():
    r = [f'r{i}' for i in range(12)]
    assert sorted(donor(x, r) for x in r) == sorted(r) and all(donor(x, r) != x for x in r)


def test_foreign_words_follow_the_clock_and_start_over(tmp_path):
    d = tmp_path/'t.jsonl'
    d.write_text('\n'.join(json.dumps(dict(said=[s])) for s in ('a', 'a', 'b')))
    assert [sentence_at('foreign', n, d) for n in range(5)] == ['a', 'a', 'b', 'a', 'a']
    assert sentence_at('red', 7, None) == RED
    with pytest.raises(ValueError):
        sentence_at('green', 0, None)


def test_a_drive_waits_for_what_it_needs(tmp_path):
    from ready_campaign import claim, needs, waiting, word_routes
    a, b = word_routes()[:2]
    need = needs(dict(arm='W2', route=a), tmp_path)
    assert need == tmp_path/'W1'/donor(a, word_routes())/'end.json' and needs(dict(arm='W1', route=a), tmp_path) is None
    assert needs(dict(arm='N0', route=a), tmp_path) is None and needs(dict(arm='T1-307', route=a), tmp_path).name == 'weights.pt'
    todo = [dict(arm='W2', route=a), dict(arm='W0', route=b)]
    assert claim(todo, tmp_path) == todo[1] and claim(todo, tmp_path) is None and waiting(todo, tmp_path)
    need.parent.mkdir(parents=True)
    need.write_text('{}')
    assert claim(todo, tmp_path) == todo[0] and not waiting(todo, tmp_path)
