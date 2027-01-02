"""Which part of a drive was outside the lanes the route may use. A lane of the same direction is allowed, as on the public leaderboard."""
from types import SimpleNamespace as N

from lanes import kind, share


def way(yaw, junction=False, kind='Driving'):
    return N(transform=N(rotation=N(yaw=yaw)), is_junction=junction, lane_type=kind)


def test_every_place_gets_its_name_from_the_heading_of_the_route():
    assert kind(way(0.), 0., .4) == 'route' and kind(way(1.), 0., -3.1) == 'beside' and kind(way(180.), 0., -3.1) == 'oncoming'
    assert kind(None, 0., 0.) == 'off' and kind(way(0., kind='Sidewalk'), 0., 0.) == 'off' and kind(way(0., kind='Parking'), 0., 2.) == 'off'
    assert kind(way(95., True), 0., 0.) == 'junction'      # crossing lanes overlap there, a heading says nothing
    assert kind(way(359.), -2., 0.) == 'route'


def test_the_share_counts_metres_and_not_standing_time():
    rows = [(0., 'route'), (10., 'route'), (10., 'off'), (10., 'off'), (15., 'oncoming'), (20., 'beside')]
    assert share(rows, 20.) == dict(wrong=.25, beside=.25)


def test_a_route_that_runs_on_a_marked_shoulder_may_be_followed():
    from types import SimpleNamespace as N

    from lanes import kind
    at = lambda what, yaw=0., j=False: N(lane_type=what, is_junction=j, transform=N(rotation=N(yaw=yaw)))
    assert kind(at('Shoulder'), 0., 1.) == 'route' and kind(at('Shoulder'), 0., -1.) == 'route'
    assert kind(at('Shoulder'), 0., 2.5) == 'off' and kind(at('Driving', 180.), 0., 3.) == 'oncoming'
    assert kind(at('Driving', 0., True), 0., 1.) == 'junction'


def test_a_hole_in_the_map_inside_a_lane_is_still_that_lane():
    from lanes import under
    lane = N(lane_type='Driving', lane_width=3.5, transform=N(location=N(x=0., y=0., z=0.)))
    hole, walk = (lambda x, y: None), (lambda x, y: N(lane_type='Sidewalk'))
    assert under(.8, 0., hole, lambda x, y: lane) is lane and under(2., 0., hole, lambda x, y: lane) is None
    assert under(2., 0., walk, lambda x, y: lane).lane_type == 'Sidewalk'
    other = N(lane_type='Driving')
    assert under(.1, 0., lambda x, y: other, lambda x, y: lane) is other
