"""Pre-registered logical stimuli only. No driver imports, no generator access to outcomes."""
import argparse
import csv
import hashlib
import json
import math
import random
from pathlib import Path

BASE='d280f8bd7c40f93fb483775c8996b4dd1e676bc6'
SEED=307
TOWNS=('Town04','Town05','Town03','Town10HD_Opt','Town01','Town02','Town06','Town07')
FAMILIES={
    'surround':'blind_approach squeeze cut_in cross_T',
    'perception':'far_ped cyclist cone fallen_cargo',
    'memory':'bus_occlusion id_cross dropout queue_wave',
    'cognition':'breakdown queue works ambulance',
    'planning':'narrow bend obstacle_pair merge',
    'routing':'pass_park wait_queue early_exit multilane_turn',
    'risk':'lead_brake ambiguous_cross secondary_brake late_intent',
    'control':'creep_release upshift descent low_grip',
    'freshness':'future_stamp worker_lag duplicate_packet partial_write',
    'signal':'adjacent_green arrow glare_signal junction_gap',
    'recovery':'lead_resume door_open camera_freeze rain_exit',
    'compound':'rain_occlusion work_merge queue_glare blind_cross',
    'general':'clear follow curve rare'
}
SCALES={'small':(80,148,1),'medium':(320,760,3),
        'large':(1550,2780,5),'marathon':(5100,6100,8)}
COMBINATIONS={
    'rain_occlusion':['bus_occlusion','cut_in','queue'],
    'work_merge':['works','merge','cyclist'],
    'queue_glare':['queue','glare_signal','late_intent'],
    'blind_cross':['blind_approach','cross_T','lead_brake']
}
def seed(*args):
    return int(hashlib.sha256(json.dumps([SEED,*args]).encode()).hexdigest()[:8],16)

def generate():
    for pack,names in FAMILIES.items():
        for size,(low,high,n) in SCALES.items():
            for i in range(64 if pack in ('general','compound') else 32):
                key=f'{pack}-{size}-{i:02d}'
                ident=seed(key)
                rng=random.Random(ident)
                kind=names.split()[i%4]
                # Randomize membership within each event and scale without outcome selection.
                slot=i//4
                closed=slot%4==seed(pack,size,kind,slot//4)%4
                town=TOWNS[(slot+seed(pack,size,kind))%len(TOWNS)]
                goal=40+10*((slot+i)%2)
                length=rng.randint(low,high)
                duration=max(dict(small=15,medium=55,large=200,marathon=610)[size],
                             math.ceil(length/(goal/3.6)*1.28)+dict(small=7,medium=15,large=25,marathon=50)[size])
                closing=round(rng.uniform(3,goal/3.6),2)
                ttc=round(rng.uniform(1.2,4.5),2)
                angle=rng.choice([5,12,25,45,65,90])
                weather=rng.choice(['dry','rain','glare','dusk'])
                if kind in ('rain_exit','rain_occlusion'):weather='rain'
                if kind in ('glare_signal','queue_glare'):weather='glare'
                primary=COMBINATIONS.get(kind,[kind])
                if kind=='rare':primary=[rng.choice(['ambulance','door_open','late_intent'])]
                events=[]
                for j in range(n):
                    types=primary if j==0 else [rng.choice(['follow','curve','clear','queue','lead_resume','cut_in'])]
                    if pack=='general' and kind!='rare' and j:types=[rng.choice(['clear','curve','follow'])]
                    events.append(dict(at_m=round(length*(j+.5)/n,1),types=types))
                yield dict(id=key,seed=ident,package=pack,scale=size,closed=closed,town=town,
                    split='prior_exposure' if town in TOWNS[:4] else 'holdout_candidate',
                    length_m=length,steps=20*duration,target_kmh=goal,events=events,
                    intent=kind,threat_side=rng.choice([-1,1]),relative_mps=closing,
                    closing_ttc_s=ttc,trigger_gap_m=round(closing*ttc,3),
                    angle_deg=angle,spawn_gap_m=rng.randint(22,60),
                    occlusion_pct=rng.choice([25,50,75,95,100]) if kind in ('bus_occlusion','rain_occlusion','blind_cross') else rng.choice([0,10,30]),
                    weather=weather,final_weather=('dry' if weather!='dry' else 'rain') if size=='marathon' or kind=='rain_exit' else weather,
                    actors=rng.randint(12,30) if pack=='freshness' else rng.randint(2,16),
                    grade_pct=rng.choice([-8,-5,-3]) if kind=='descent' else 0,
                    friction_pct=rng.choice([40,55,70]) if kind=='low_grip' else 100,
                    release_mps=rng.choice([.2,.29,.34,.45]) if kind=='creep_release' else None,
                    worker_delay_ms=rng.choice([49,50,51,250,1150,3000]) if pack=='freshness' else 0,
                    geometry='junction' if kind in ('cross_T','multilane_turn','blind_cross') or pack=='signal' else
                        ('multi_lane' if pack in ('surround','routing') or kind in ('cut_in','merge') else
                         'curve' if kind in ('bend','curve') else 'driving'))

def document():
    return dict(version='v2_pre_antigravity_frozen',scope='logical_only',seed=SEED,
                baseline=BASE,dt_s=.05,scenarios=list(generate()))

def bind(doc,roads):
    rows=list(csv.DictReader(roads.read_text().splitlines()))
    if len(rows)!=len(doc['scenarios']):
        raise ValueError('missing routes')
    seen=set()
    for s,r in zip(doc['scenarios'],rows):
        if (s['id']!=r['id'] or s['town']!=r['initial'] or
                r['status']!='geometry_only' or r['route_sha256'] in seen or
                int(r['seed'])!=s['seed']+10**10*int(r['rebind']) or
                TOWNS.index(s['town'])//4!=TOWNS.index(r['town'])//4 or
                float(r['metres'])<s['length_m'] or float(r['spawn_distance'])<6 or
                float(r['distinct_pct'])<60):
            raise ValueError(s['id'])
        seen.add(r['route_sha256'])
        s.update(town=r['town'],route_sha256=r['route_sha256'],
                 route_seed=int(r['seed']),map_sha256=r['map_sha256'])
    doc['scope']='definitions_and_evaluator_routes_only'
    doc['routes_sha256']=hashlib.sha256(roads.read_bytes()).hexdigest()
    return doc

def encode(doc):
    return (json.dumps(doc,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--roads',type=Path)
    args=parser.parse_args()
    doc=document()
    if args.roads:
        bind(doc,args.roads)
    with args.output.open('xb') as f:
        f.write(encode(doc))
