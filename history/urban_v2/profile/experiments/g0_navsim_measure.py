import os, sys, json, hashlib, datetime, platform, traceback, lzma, pickle
from pathlib import Path

root = Path.cwd()
version = sys.argv[1]
assert version in ('navsim_v1.1', 'navsim_v2.1.2')
setup = Path(os.environ['TAULAB_SETUP'])
vendor = Path(os.environ['TAULAB_VENDOR']) / version
data = Path(os.environ['OPENSCENE_DATA_ROOT'])
maps = root / 'experiments/g0_maps'
out = root / 'outputs' / ('g0_measure_' + version)
out.mkdir(parents=True, exist_ok=True)
cache = out / 'metric_cache'
cache.mkdir(exist_ok=True)
os.environ.update(NUPLAN_MAPS_ROOT=str(maps), NAVSIM_EXP_ROOT=str(out), NAVSIM_DEVKIT_ROOT=str(vendor), MPLCONFIGDIR=str(root / 'experiments/mpl'))
sys.path.insert(0, str(vendor))
def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()
basefile = setup / version / 'baseline.json'
base = json.loads(basefile.read_text())
record = base['output']['results'][0]
token = record['token']
log = record['log']
logfile = data / 'navsim_logs/mini' / (log + '.pkl')
now = datetime.datetime.now(datetime.timezone.utc)
report = out / (token + '_' + now.strftime('%Y%m%dT%H%M%S%f') + '.json')
info = dict(utc=now.isoformat(), command=[sys.executable]+sys.argv, cwd=str(root), python=sys.version, platform=platform.platform(), version=version, commit=base['commit'], token=token, log=log, split='mini', agent=base['output']['agent'], environment={k:os.environ[k] for k in ('NUPLAN_MAPS_ROOT','NAVSIM_EXP_ROOT','NAVSIM_DEVKIT_ROOT','OPENSCENE_DATA_ROOT','MPLCONFIGDIR')}, scope='single_scene_official_evaluator', status='started')
def save():
    report.write_text(json.dumps(info, indent=2, ensure_ascii=False, default=str, allow_nan=False))
save()
try:
    assert maps.joinpath('.maplocks').is_dir() and os.access(maps / '.maplocks',os.W_OK)
    assert Path(sys.executable).parent.parent == setup / 'envs' / version
    info['inputs'] = {str(p):digest(p) for p in (basefile, logfile, maps/'nuplan-maps-v1.0.json', vendor/'navsim/evaluate/pdm_score.py', Path(__file__))}
    from hydra import initialize_config_dir, compose
    from hydra.utils import instantiate
    from omegaconf import OmegaConf
    from navsim.common.dataloader import SceneLoader
    from navsim.common.dataclasses import SceneFilter, Trajectory
    from navsim.planning.scenario_builder.navsim_scenario import NavSimScenario
    from navsim.planning.metric_caching.metric_cache_processor import MetricCacheProcessor
    from navsim.evaluate.pdm_score import pdm_score
    import numpy as np
    configdir = vendor / 'navsim/planning/script/config/pdm_scoring'
    with initialize_config_dir(config_dir=str(configdir), version_base=None):
        cfg = compose(config_name='default_run_pdm_score')
    simulator = instantiate(cfg.simulator)
    scorer = instantiate(cfg.scorer)
    sampling = simulator.proposal_sampling
    assert sampling == scorer.proposal_sampling
    info['scoring_config'] = {k:OmegaConf.to_container(cfg[k],resolve=True) for k in ('simulator','scorer','agent','traffic_agents_policy') if k in cfg}
    filt = SceneFilter(log_names=[log], tokens=[token])
    loader = SceneLoader(logfile.parent, data/'sensor_blobs/mini', filt)
    assert token in loader.tokens, (token,loader.tokens[:5])
    scene = loader.get_scene_from_token(token)
    scenario = NavSimScenario(scene, map_root=str(maps), map_version='nuplan-maps-v1.0')
    assert scenario.token == token
    info['map_name'] = scene.scene_metadata.map_name
    kwargs = dict(cache_path=str(cache), force_feature_computation=False)
    if version == 'navsim_v2.1.2':
        kwargs['proposal_sampling'] = sampling
    processor = MetricCacheProcessor(**kwargs)
    files = list(cache.glob('**/'+token+'/metric_cache.pkl'))
    if not files:
        if version == 'navsim_v1.1':
            processor.compute_metric_cache(scenario)
        else:
            processor.compute_and_save_metric_cache(scenario)
        files = list(cache.glob('**/'+token+'/metric_cache.pkl'))
    assert len(files)==1, list(cache.rglob('*.pkl'))[:5]
    info['metric_cache'] = {'path':str(files[0]),'sha256':digest(files[0])}
    save()
    with lzma.open(files[0],'rb') as f:
        metric_cache = pickle.load(f)
    trajectory = Trajectory(poses=np.asarray(record['poses'],dtype=np.float32))
    info['poses'] = trajectory.poses.tolist()
    args = dict(metric_cache=metric_cache,model_trajectory=trajectory,future_sampling=sampling,simulator=simulator,scorer=scorer)
    if version == 'navsim_v2.1.2':
        args['traffic_agents_policy'] = instantiate(cfg.traffic_agents_policy.reactive,sampling)
        row, states = pdm_score(**args)
        info['stage_one_components'] = json.loads(row.to_json(orient='records'))
        info['scope'] = 'official_stage_one_only'
        info['status'] = 'stage_one_completed'
        info['remaining'] = 'EPDMS requires official mapping, stage two and weighted aggregation'
    else:
        from dataclasses import asdict
        result = pdm_score(**args)
        info['pdms'] = {k:float(v) for k,v in asdict(result).items()}
        assert np.isfinite(info['pdms']['score'])
        info['status'] = 'single_scene_pdms_completed'
    info['exit_code'] = 0
except Exception:
    info.update(status='failed',exit_code=1,error=traceback.format_exc())
    raise
finally:
    save()
    print(report,info['status'],info.get('pdms',info.get('stage_one_components','')),flush=True)
