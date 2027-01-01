"""The first time limit stays as a second score. A drive itself may take longer, so a red light cannot use it all up."""
from main_score import allowed, stuck, tight

LINE = [(5.*i, 0.) for i in range(60)]
JUNCTION = [False]*60


def row(s, kmh, light=None):
    return dict(frame=0, s=s, x=s, y=0., yaw=0., kmh=kmh, light=light, actors=[], contacts=[])


def test_a_drive_may_take_twice_its_time_and_ninety_seconds_more():
    assert allowed(340) == 2480 and allowed(4000) == 9800


def test_the_longer_patience_is_named_and_the_old_rule_is_the_default():
    still = [row(20., 0.)]*500
    assert stuck(still, LINE) and not stuck(still, LINE, 60.) and stuck([row(20., 0.)]*1300, LINE, 60.)


def test_late_but_clean_counts_as_success_only_under_the_longer_limit():
    wait = [row(10., 0., 'Red')]*400
    go = [row(10.+.5*i, 36.) for i in range(200)]
    assert tight(wait+go, LINE, JUNCTION, 101., 440)['success'] is False
    assert tight(wait+go, LINE, JUNCTION, 101., 700)['rc'] > tight(wait+go, LINE, JUNCTION, 101., 440)['rc']
    assert tight([row(.5*i, 36.) for i in range(201)], LINE, JUNCTION, 101., 440)['success'] is True


def test_the_old_score_also_ends_at_the_old_standstill():
    rows = [row(0., 0.)]*500+[row(.5*i, 36.) for i in range(210)]
    assert tight(rows, LINE, JUNCTION, 101., 2000)['rc'] == 0.
    from main_score import score
    assert score(rows, LINE, JUNCTION, 101.)['rc'] == 100.


def test_metres_of_the_rolling_start_count_as_driven(tmp_path):
    import json

    from main_score import judge
    rows = [dict(row(.5*i, 36.), frame=i) for i in range(201)]
    (tmp_path/'spec.json').write_text(json.dumps(dict(id='r', arm='a', line=LINE, junction=JUNCTION, length_m=101., steps=440)))
    (tmp_path/'referee.jsonl').write_text('\n'.join(map(json.dumps, rows)))
    (tmp_path/'ticks.jsonl').write_text('\n'.join(json.dumps(dict(decision=dict(frame=f))) for f in range(12, 200)))
    (tmp_path/'end.json').write_text(json.dumps(dict(why='finished')))
    r = judge(tmp_path)
    assert r['success'] and r['rc'] == 100. and r['tight']['success'] and r['ticks'] == 189
