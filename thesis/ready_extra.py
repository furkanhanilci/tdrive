"""A drive of a later stage: the released runner with other weights or with words put into the model's mouth.

usage: as ready_drive.py. READY_TAUGHT=weights.pt of ready_learn.py, READY_WORDS=foreign|red
       READY_HARM=night|blur|late5|late10|late20|paraphrase|wrong
"""
import json
import os
import runpy
import sys
import zlib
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


def blurred(im):
    """Motion blur as of a fast turn: every pixel becomes the mean of 21 pixels side by side."""
    import cv2
    return cv2.blur(im, (21, 1))


class Late:
    """Hands out commands a fixed number of steps later. Until then the first one holds."""
    def __init__(self, steps):
        self.steps, self.line = steps, []

    def step(self, command):
        self.line.append(command)
        return self.line.pop(0) if len(self.line) > self.steps else self.line[0]


def opposite(words):
    return [dict(LEFT='RIGHT', RIGHT='LEFT').get(w, w) for w in words]


class Steady:
    """Stands in for `random` in the authors' wording code, which would pick a new sentence in every step."""
    def __init__(self, route):
        self.route = route

    def choice(self, options):
        return options[zlib.crc32((self.route+str(options)).encode()) % len(options)]


def harm(kind, route):
    import agent_simlingo
    agent = agent_simlingo.LingoAgent
    if kind == 'night':
        import run_main
        from run_route import SKY
        run_main.SKY = dict.fromkeys(SKY, SKY['night'])
        plan = agent.set_global_plan

        def lit(self, *a, **k):
            import carla
            light = carla.VehicleLightState
            self.hero_actor.set_light_state(light(light.Position | light.LowBeam))
            return plan(self, *a, **k)
        agent.set_global_plan = lit
    elif kind == 'blur':
        step = agent.run_step

        def dim(self, data, *a, **k):
            n, im = data['rgb_0']
            return step(self, dict(data, rgb_0=(n, blurred(im))), *a, **k)
        agent.run_step = dim
    elif kind.startswith('late'):
        step, line = agent.run_step, Late(int(kind[4:]))

        def later(self, *a, **k):
            self.control = line.step(step(self, *a, **k))       # the filter has to know what the car really got
            return self.control
        agent.run_step = later
    elif kind == 'wrong':
        import ready_route
        right = ready_route.words
        ready_route.words = lambda *a: opposite(right(*a))
    elif kind == 'paraphrase':
        setup, agent_simlingo.random = agent.setup, Steady(route)

        def more(self, *a, **k):
            setup(self, *a, **k)
            self.LMDRIVE_AUGM = True
            self.command_templates = json.loads((Path(os.environ['READY_CODE'])/'data/augmented_templates/lmdrive.json').read_text())
        agent.setup = more
    else:
        raise ValueError(kind)


def main():
    sys.path.insert(0, str(Path(__file__).parent))
    for p in ('Bench2Drive/leaderboard', 'Bench2Drive/scenario_runner', 'team_code', '.'):
        sys.path.insert(0, str(Path(os.environ['READY_CODE'])/p))
    from agent_simlingo import LingoAgent
    if os.environ.get('READY_TAUGHT'):
        from ready_learn import with_weights
        with_weights(os.environ['READY_TAUGHT'])
    if os.environ.get('READY_HARM'):
        harm(os.environ['READY_HARM'], sys.argv[3])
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
