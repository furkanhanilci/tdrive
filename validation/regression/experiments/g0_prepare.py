"""Read cached baselines and prepare a local Bench2Drive subset. Never start a server."""
import datetime, hashlib, json, os, platform, subprocess, sys
from pathlib import Path
from xml.etree import ElementTree

def fingerprint(path):
    return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def probe(name, paths, module):
    python = setup/'envs'/name/'bin/python'
    cmd = [str(python), '-B', '-c', 'import '+module]
    env = dict(PYTHONPATH=os.pathsep.join(map(str, paths)), PYTHONNOUSERSITE='1',
               CARLA_ROOT=str(carla_root), SCENARIO_RUNNER_ROOT=str(bench/'scenario_runner'),
               MPLCONFIGDIR=str(Path.cwd()/'experiments/mpl'))
    result = subprocess.run(cmd, env={**os.environ, **env}, capture_output=True, text=True)
    return dict(command=cmd, environment=env, exit=result.returncode,
                error=result.stderr.splitlines()[-1:] if result.returncode else [])

setup, vendor, destination = map(Path, sys.argv[1:4])
previous = json.loads(Path(sys.argv[4]).read_text()) if len(sys.argv)>4 else None
report = dict(command=[sys.executable, *sys.argv[1:]], cwd=os.getcwd(),
              utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              platform=platform.platform(), python=sys.version, scope='preparation_only',
              baselines={}, imports={}, evaluators={})
bench = vendor/'Bench2Drive'
carla_root = Path(json.loads((setup/'Bench2Drive/baseline.json').read_text())['sample'])
paths = [bench/'leaderboard', bench/'scenario_runner', carla_root/'PythonAPI/carla']
for name in ['navsim_v1.1', 'navsim_v2.1.2', 'Bench2Drive']:
    base = setup/name/'baseline.json'
    data = json.loads(base.read_text())
    report['baselines'][name] = dict(**fingerprint(base), commit=data['commit'],
                                     records=data['output'].get('records'))
    if name == 'Bench2Drive':
        module = 'leaderboard.leaderboard_evaluator'
        source = paths[0]/'leaderboard/leaderboard_evaluator.py'
        roots = paths
    else:
        module = 'navsim.planning.script.run_pdm_score'
        source = vendor/name/'navsim/planning/script/run_pdm_score.py'
        roots = [vendor/name]
    report['evaluators'][name] = fingerprint(source)
    if previous and previous['evaluators'][name] == report['evaluators'][name]:
        report['cached_imports_from'] = fingerprint(Path(sys.argv[4]))
        report['imports'][name] = previous['imports'][name]
    else:
        report['imports'][name] = probe(name, roots, module)

dataset = setup.parents[1]/'dataset'
report['dataset'] = dict(root=str(dataset), entries=sorted(p.name for p in dataset.iterdir()),
                         mini_logs=len(list(dataset.glob('navsim_logs/mini/*.pkl'))),
                         metric_files=len(list(dataset.rglob('metric_cache.pkl'))),
                         map_files=len(list(dataset.rglob('*.gpkg'))))
maps = carla_root/'CarlaUE4/Content/Carla/Maps'
xml = paths[0]/'data/bench2drive_0.0.4_val.xml'
routes = ElementTree.parse(xml).findall('route')
available = {}
missing = {}
for route in routes:
    town = route.get('town')
    road = maps/'OpenDrive'/(town+'.xodr')
    if road.is_file() and (maps/(town+'.umap')).is_file():
        available[route.get('id')] = town
    else:
        missing.setdefault(town, []).append(route.get('id'))
subset = ','.join(available)
report.update(routes=fingerprint(xml), missing=missing, routes_subset=subset,
              maps={t:fingerprint(maps/'OpenDrive'/(t+'.xodr')) for t in sorted(set(available.values()))})
sys.path[:0] = list(map(str, paths))
try:
    import carla
    from leaderboard.utils.route_parser import RouteParser
    configs = RouteParser.parse_routes_file(str(xml), subset)
    index = {c.name:c for c in configs}
    prepared = []
    for town in sorted(set(available.values())):
        geometry = carla.Map(town, (maps/'OpenDrive'/(town+'.xodr')).read_text())
        for rid, expected in available.items():
            if expected != town:
                continue
            config = index['RouteScenario_'+rid]
            points = config.keypoints
            waypoints = [geometry.get_waypoint(p) for p in points]
            prepared.append(dict(id=rid, town=town, scenarios=[s.type for s in config.scenario_configs],
                                 keypoints=len(points), projected=sum(w is not None for w in waypoints),
                                 roads=list(dict.fromkeys(w.road_id for w in waypoints if w is not None))))
    if len(prepared) != len(configs) or len(configs) != len(available):
        raise ValueError('subset mismatch')
    report['prepared'] = prepared
except Exception as exc:
    report['route_error'] = str(exc)
with destination.open('x') as stream:
    json.dump(report, stream, indent=2)
print({n:i['error'] for n,i in report['imports'].items()}, report.get('route_error'), len(report.get('prepared', [])))
if 'route_error' in report:
    sys.exit(1)
