"""The light a car stands at. The simulator forgets it as soon as the car is at the line."""
from stop_lamp import at


def test_the_light_counts_from_before_the_line_to_just_behind_it():
    stops = [(100., 0., 0., 'mine'), (100., 7., 180., 'other way'), (100., 3.6, 0., 'next lane')]
    for x in (85., 99., 104.):
        assert at(x, .3, 2., stops) == 'mine', x
    assert at(70., 0., 0., stops) is None and at(110., 0., 0., stops) is None
    assert at(99., 3.5, 0., stops) == 'next lane' and at(99., 0., 90., stops) is None


def test_the_nearest_of_two_lines_counts():
    assert at(99., 0., 0., [(112., 0., 0., 'far'), (100., 0., 0., 'near')]) == 'near'
