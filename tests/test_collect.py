"""The recording lists. Without junction turns the spoken command never changes and no arm can learn from it."""
from collections import Counter

from collect import specs


def test_turns_are_in_every_list():
    d0, held = list(specs('expert')), list(specs('check'))
    n = Counter(s['kind'] for s in d0)
    assert len(d0) == 20 and len(held) == 5 and n['turn_left'] == n['turn_right'] == 4 and {s['town'] for s in d0} == {'Town12'}
    assert {'turn_left', 'turn_right'} <= {s['kind'] for s in held} and {s['town'] for s in held} == {'Town15'}
    for r in (1, 2, 3):
        assert any(s['kind'].startswith('turn') for s in specs('round', 'E2', 307, r))


def test_both_iterative_arms_meet_the_same_roads_and_no_seed_repeats():
    a, b = ([(s['seed'], s['kind'], s['traffic_seed']) for r in (1, 2, 3) for s in specs('round', arm, 431, r)] for arm in ('E2', 'E3'))
    assert a == b and len(set(a)) == 12
    every = [s['seed'] for s in specs('expert')]+[s['seed'] for q in (307, 431, 719) for r in (1, 2, 3) for s in specs('round', 'E2', q, r)]
    assert len(set(every)) == len(every)


def test_a_turn_is_never_lost_to_a_red_light():
    for s in [*specs('expert'), *specs('check'), *specs('round', 'E2', 307, 1)]:
        assert bool(s.get('green')) == s['kind'].startswith('turn')


def test_every_weather_sees_more_than_one_kind_of_road():
    d0 = list(specs('expert'))
    for w in ('dry', 'rain', 'glare', 'dusk'):
        assert len({s['kind'] for s in d0 if s['weather'] == w}) >= 3
