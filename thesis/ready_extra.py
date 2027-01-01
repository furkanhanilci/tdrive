"""A drive of a later stage: the released runner with other weights or with words put into the model's mouth.

usage: as ready_drive.py. READY_TAUGHT=weights.pt of ready_learn.py, READY_WORDS=foreign|red
"""
import json
import os
import runpy
import sys
from functools import lru_cache
from pathlib import Path

RED = 'Follow the route. Remain stopped due to the red traffic light. Waypoints:'


def donor(route, routes):
    """The next route of the sorted list, so every route gives its words once and nobody gets their own."""
    s = sorted(routes)
    return s[(s.index(route)+1) % len(s)]


@lru_cache(None)
def spoken(path):
    return [s for s in ((json.loads(x)['said'] or [None])[0] for x in Path(path).open()) if s]


def sentence_at(words, n, path):
    """What the model is made to say at step n. Foreign words are what it said itself at the same step of another route."""
    if words == 'red':
        return RED
    if words != 'foreign':
        raise ValueError(words)
    s = spoken(path)
    return s[n % len(s)]


def main():
    sys.path.insert(0, str(Path(__file__).parent))
    for p in ('Bench2Drive/leaderboard', 'Bench2Drive/scenario_runner', 'team_code', '.'):
        sys.path.insert(0, str(Path(os.environ['READY_CODE'])/p))
    from agent_simlingo import LingoAgent
    if os.environ.get('READY_TAUGHT'):
        from ready_learn import with_weights
        with_weights(os.environ['READY_TAUGHT'])
    words = os.environ.get('READY_WORDS')
    if words:
        from ready_campaign import word_routes
        out, route = Path(sys.argv[2]).resolve(), sys.argv[3]
        said = out.parent.parent/'W1'/donor(route, word_routes())/'ticks.jsonl'
        step = LingoAgent.run_step

        def speak(self, *a, **k):
            self.say = sentence_at(words, max(0, self.step), said)
            return step(self, *a, **k)
        LingoAgent.run_step = speak
    runpy.run_path(str(Path(__file__).with_name('ready_drive.py')), run_name='__main__')


if __name__ == '__main__':
    main()
