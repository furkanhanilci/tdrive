"""Results of the sentence experiment and of the learning question."""
import pytest

from ready_analysis import learning, sentences_matter


def row(ds):
    return dict(rc=ds, contacts={}, red=0, wrong=0., mean_kmh=ds/4, success=ds >= 100.)


def test_seeds_are_averaged_within_a_route_before_the_test():
    t = {f'T{i}-{q}': {f'r{k}': row(50.+10*(i == 4)*(1+(q == 431))) for k in range(10)} for i in (1, 2, 3, 4) for q in (307, 431, 719)}
    t['N0'] = {f'r{k}': row(40.) for k in range(30)}
    q = learning(t)
    assert q['T4-T1']['n'] == 10 and q['T4-T1']['mean'] == pytest.approx(40/3)
    assert q['T1-N0']['mean'] == pytest.approx(10.) and q['interaction']['mean'] == pytest.approx(40/3)
    del t['T4-719']['r3']
    with pytest.raises(ValueError, match='not complete'):
        learning(t)


def test_foreign_words_are_compared_with_own_words_on_twelve_routes():
    t = {a: {f'r{k}': row(v) for k in range(12)} for a, v in dict(W0=70., W1=80., W2=60., W3=20.).items()}
    q = sentences_matter(t)
    assert q['W2-W1 ds']['mean'] == pytest.approx(-20.) and q['W3-W1 kmh']['mean'] == pytest.approx(-15.)
    with pytest.raises(ValueError, match='not complete'):
        sentences_matter({k: v for k, v in t.items() if k != 'W2'})


def test_all_three_p_values_are_corrected_together_once_the_learning_is_there():
    from ready_analysis import questions
    t = {a: {f'r{i}': dict(row(90.+(a != 'N0')*i/3), id=i) for i in range(30)} for a in ('N0', 'N1', 'P0')}
    alone = questions(t)['Q2']
    t.update({f'T{i}-{q}': {f'r{k}': row(50.+30*(i == 4)) for k in range(10)} for i in (1, 2, 3, 4) for q in (307, 431, 719)})
    q = questions(t)
    assert q['Q3']['p_holm'] >= q['Q3']['p'] and q['Q2']['p'] == alone['p'] and set(alone) == set(q['Q2'])
