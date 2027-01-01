"""What the system is told in the language test, and how its twelve routes were chosen.

usage: language.py CANDIDATES.json    writes language_routes.json once, before any drive of a trained system
"""
import json
import random
import sys
import zlib
from pathlib import Path

WORDS = dict(
    left=['Turn left at the next junction.', 'Take the next left.', 'Go left here.', 'Make a left turn ahead.', 'At the intersection, head left.',
          'Please turn to the left.', 'Follow the road on the left.', 'We need to go left now.', 'Left at the crossing, please.', 'Bear left and leave this road.'],
    straight=['Go straight on.', 'Keep going straight ahead.', 'Continue on this road.', 'Do not turn, drive on.', 'Stay on this street.',
              'Carry on ahead.', 'Just follow the road.', 'Drive straight through.', 'Keep to this road, please.', 'Move on ahead without turning.'],
    right=['Turn right at the next junction.', 'Take the next right.', 'Go right here.', 'Make a right turn ahead.', 'At the intersection, head right.',
           'Please turn to the right.', 'Follow the road on the right.', 'We need to go right now.', 'Right at the crossing, please.', 'Bear right and leave this road.'])
OTHER = dict(left='right', right='left', straight='straight')


def say(navigation, condition, hearing, route):
    """Navigation for the planner and the words for the layer. Only the words change, the numeric target never does."""
    turn = navigation['maneuver']
    if condition == 'wrong':
        turn = OTHER[turn]
    elif condition not in (None, '', 'paraphrase'):
        raise ValueError(('condition', condition))
    words = WORDS[turn][zlib.crc32(route.encode()) % 10] if condition == 'paraphrase' else turn
    return dict(navigation, maneuver=turn if hearing == 'heard' else 'straight'), words


def choose(rows, used, known):
    """Exactly one junction turn, 25 to 75 m after the start, events the runner can stage, no start twice.

    Unseen candidates first, then one town after the other in a fixed random order, six turns to each side.
    """
    fine = [r for r in rows if len(r['turns']) == 1 and 25 <= r['turns'][0][1] <= 75 and r['id'] not in used and set(r['events']) <= known]
    random.Random(307).shuffle(fine)
    fine.sort(key=lambda r: r['split'] != 'holdout_candidate')
    out, starts, towns = [], set(), {}
    while len(out) < 12:
        side = {k: sum(r['turn'] == k for r in out) for k in 'LR'}
        left = [r for r in fine if side[r['turns'][0][0]] < 6 and tuple(r['xy']) not in starts]
        r = min(left, key=lambda q: (q['split'] != 'holdout_candidate', towns.get(q['town'], 0)))
        fine.remove(r)
        starts.add(tuple(r['xy']))
        towns[r['town']] = towns.get(r['town'], 0)+1
        out.append(dict(id=r['id'], town=r['town'], split=r['split'], turn=r['turns'][0][0], turn_m=r['turns'][0][1], start=r['xy']))
    return sorted(out, key=lambda r: (r['town'], r['id']))


if __name__ == '__main__':
    from campaign import routes
    from events import NATURAL, STAGED
    target = Path(__file__).with_name('language_routes.json')
    with target.open('x') as f:
        json.dump(dict(rule=choose.__doc__, seed=307, routes=choose(json.loads(Path(sys.argv[1]).read_text()), {s['id'] for s in routes()[0]},
                                                                  set(STAGED) | set(NATURAL))), f, indent=1)
