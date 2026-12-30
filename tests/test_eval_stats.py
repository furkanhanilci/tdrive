import pytest
from eval_stats import estimate,comfort,split


def case(i):
    return dict(id=str(i),town='Town04' if i<960 else 'Town06',
                section=str(i%10),pi=.5,proxy=i%7,y=i%7 if i%2 else None)


def test_perfect_proxy():
    rows=[case(i) for i in range(20)]
    a=estimate(rows)
    assert a['adjusted']==pytest.approx(sum(r['proxy'] for r in rows)/20)
    assert a['n_eff']==10 and a==estimate(rows)


def test_design_unbiased():
    # Enumerate all 2-of-4 samples with a fixed, deliberately wrong proxy.
    import itertools
    estimates=[]
    for pair in itertools.combinations(range(4),2):
        rows=[dict(case(i),y=i**2 if i in pair else None) for i in range(4)]
        estimates.append(estimate(rows,.7,100)['adjusted'])
    assert sum(estimates)/len(estimates)==pytest.approx(3.5)


def test_inclusion_and_coverage():
    for rows in ([case(1)]*2,[dict(case(1),pi=0)],[dict(case(2),pi=1)]):
        with pytest.raises(ValueError):
            estimate(rows)
    out=split([case(i) for i in range(1920)],1.)
    assert out['held']['n']==out['seen']['n']==480


def test_no_idle_credit():
    assert comfort([0,0],[True,True])['active_only'] is None
    assert comfort([0,.5,1],[True]*3)['active_lower_bound']==pytest.approx(1/3)
