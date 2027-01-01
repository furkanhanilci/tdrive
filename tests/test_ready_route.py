"""The ready model is told the route the way its authors tell it: sparse points with a turn word."""
import math

import numpy as np

from ready_route import words


def road(turn):
    a = np.r_[np.zeros(6), np.linspace(0, turn, 5), np.full(6, turn)]
    step = np.c_[np.cos(a), np.sin(a)]*5
    return np.cumsum(step, axis=0), [False]*6+[True]*5+[False]*6


def test_the_turn_word_covers_the_junction_only():
    for turn, word in ((math.pi/2, 'RIGHT'), (-math.pi/2, 'LEFT'), (.1, 'STRAIGHT')):      # y points right in the simulator
        xy, j = road(turn)
        assert words(xy, j) == ['LANEFOLLOW']*6+[word]*5+['LANEFOLLOW']*6, (turn, words(xy, j))


def test_a_bend_without_a_junction_is_no_command():
    xy, j = road(math.pi/2)
    assert set(words(xy, [False]*len(j))) == {'LANEFOLLOW'}


def test_a_junction_at_either_end_of_the_route_is_handled():
    xy, j = road(-math.pi/2)
    assert words(xy[7:], j[7:])[0] in ('LEFT', 'STRAIGHT') and words(xy[:9], j[:9])[-1] in ('LEFT', 'STRAIGHT')
