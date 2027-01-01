"""Driving score of a main route: completion times penalties, each violation counted once."""
import numpy as np
import pytest

from main_score import red_crossings, score, stuck

LINE = np.c_[np.arange(0., 205., 5.), np.zeros(41)]


def rows(v=10., n=400, upto=1e9, **k):
    out, x = [], 0.
    for i in range(n):
        x = min(upto, x+v*.05)
        out.append(dict(dict(x=x, y=0., kmh=3.6*v if x < upto else 0., contacts=[], light=None, interface='NORMAL', ax=0., ay=0.), **k))
    return out


def test_a_clean_route_scores_one_hundred():
    s = score(rows(), LINE, None, 190.)
    assert s['rc'] == 100. and s['penalty'] == 1. and s['ds'] == 100. and s['success']


def test_half_a_route_with_one_car_contact():
    r = rows(upto=95.)
    for q in r[200:]:
        q['contacts'] = [[i, 'vehicle'] for i in range(200, 210)]
    s = score(r, LINE, None, 190.)
    assert s['rc'] == pytest.approx(50.) and s['ds'] == pytest.approx(30.) and not s['success'] and s['contacts'] == dict(vehicle=1)


def test_a_person_costs_more_than_a_car_and_a_wall():
    cost = {}
    for who in ('walker', 'vehicle', 'static'):
        r = rows()
        r[-1]['contacts'] = [[5, who]]
        cost[who] = score(r, LINE, None, 190.)['ds']
    assert cost == dict(walker=50., vehicle=pytest.approx(60.), static=pytest.approx(65.))


def test_entering_the_junction_on_red_is_one_crossing():
    junction = np.zeros(41, bool)
    junction[20:24] = True                                        # 100 m along
    red, green = rows(), rows(light='Green')
    for q in red:
        q['light'] = 'Red' if q['x'] < 99. else None
    assert red_crossings(red, LINE, junction) == 1 and red_crossings(green, LINE, junction) == 0
    waits = rows(upto=90., light='Red')
    assert red_crossings(waits, LINE, junction) == 0
    assert score(red, LINE, junction, 190.)['ds'] == pytest.approx(70.)


def test_stuck_is_standing_on_a_free_road_only():
    free, held = rows(upto=50.), rows(upto=50., light='Red')
    assert stuck(free, LINE) and not stuck(held, LINE)
    behind = rows(upto=50., actors=[[7, 'vehicle', 58., 0., 0., 0., 0., 2.4, 1.]])
    assert not stuck(behind, LINE) and not stuck(rows(), LINE)


def test_the_wrong_lane_share_lowers_the_score():
    r = rows()
    for q in r[100:200]:
        q['y'] = 2.5
    s = score(r, LINE, None, 190.)
    assert s['off_lane'] == pytest.approx(50/190, abs=.02) and s['ds'] == pytest.approx(100*(1-s['off_lane']), abs=.1)


def test_the_finish_is_on_the_line_even_when_the_listed_length_is_longer():
    from main_score import finish
    assert finish(LINE, 204.) == pytest.approx(199.) and finish(LINE, 150.) == pytest.approx(149.)
    s = score(rows(n=420), LINE, None, finish(LINE, 204.)+1.)
    assert s['rc'] == 100. and s['success']


def test_stuck_is_found_far_along_a_long_route():
    line = np.c_[np.arange(0., 2005., 5.), np.zeros(401)]
    there = [dict(r, x=r['x']+1500., s=r['x']+1500.) for r in rows(upto=50.)]
    moving = [dict(r, x=r['x']+1500., s=r['x']+1500.) for r in rows()]
    assert stuck(there, line) and not stuck(moving, line)
    queue = [[7, 'vehicle', 1563., 0., 0., 0., 0., 2.4, 1.]]
    assert not stuck([dict(r, actors=queue) for r in there], line)
