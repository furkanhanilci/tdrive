import unittest,json,ast,math,copy
from pathlib import Path
from unittest.mock import patch
import numpy as np
from actuator import Servo
from control import Writer
from vision import Tracker,radar_points,to_body,to_world
from drive_service import Driver
from decision import Decision
from mapfree import occupancy,points3,Corridor,Lamps,F
from planner import pool,verify,choose
from semantic import request
from score import comfort
def packet():return dict(arm='full',kmh=50,off=[],goals=[[50.,0.],[100.,0.]])
ROAD=np.array([[0.,0.],[55.,0.]])
OCC=dict(blind=1000.,shadow=0,occupied=0)
OPEN=('VERIFIED','OPEN',0.)
class Mechanics(unittest.TestCase):
    def test_emergency(self):
        for v in (0.,.04,.45,2.,4.,11.,14.):
            s=Servo()
            s.u=.99
            self.assertEqual(s.step(v,9.,0,3.5,0,True),-.95)
            self.assertEqual(s.slack,5.5)
    def test_windup_and_shift(self):
        s=Servo()
        for i in range(200):s.step(8.,0.,3,2.,0.)
        self.assertLessEqual(abs(s.i),.035)
        s.step(8.,3.,4,2.,0.)
        self.assertEqual(s.i,0)
    def test_initial(self):
        d=Decision('initial','full',[])
        for n,a in enumerate([4.3,-9.97,3.51]):
            r=d.step(n,[6.,a,0.,0.,0.,3,0.],50,[],ROAD,OCC,None,OPEN,[])
            self.assertGreater(r['slack'],0.)
            self.assertNotEqual(r['reason'],'initial_constraint')
            self.assertTrue(r['accepted'])
    def test_emergency_full(self):
        d=Decision('emergency','full',[])
        t=dict(kind='vehicle',x=6.,y=0.,vx=0.,vy=0.)
        r=d.step(0,[12.,0.,0.,0.,0.,3,0.],50,[t],ROAD,OCC,None,OPEN,[(3.,0.)])
        self.assertEqual(r['cmd'][2],.95)
        self.assertEqual(r['cmd'][0],0.)
    def test_order(self):
        d=Writer('t')
        r=d.send(0,50_000_000,(.1,0.,0.),True)
        self.assertTrue(r['accepted'])
        with self.assertRaises(ValueError):d.send(0,50_000_000,(.1,0.,0.),True)
        with self.assertRaises(ValueError):d.send(2,50_000_000,(.1,0.,0.),True)
    def test_release(self):
        for v in (0.,.01,1.2,11.,13.89):
            d=Decision('release','core',[])
            r=d.step(0,[v,0.,0.,0.,0.,3,0.],50,[],ROAD,OCC,None,OPEN,[])
            self.assertAlmostEqual(r['goal'],50/3.6)
            self.assertFalse(r['emergency'])
    def test_immobility(self):
        a=np.zeros((100,7))
        self.assertIsNone(comfort(a)['active_pct'])
        a[:20,0]=2
        a[50:70,0]=.5
        self.assertEqual(comfort(a)['active_segments'],1)
        a[7,1]=10
        self.assertEqual(comfort(a)['raw_peak'],200)
    def test_stopped_breaks_segments(self):
        a=np.zeros((40,7));a[::2,0]=1
        self.assertIsNone(comfort(a)['moving95'])
        self.assertIsNone(comfort(a)['active_pct'])
class Boundary(unittest.TestCase):
    def test_no_simulator(self):
        forbidden={'get_map','get_waypoint','get_actors','get_traffic_light','get_traffic_light_state','get_stop_waypoints','get_world','get_spawn_points','get_landmarks','get_actor','get_topology','get_snapshot','get_transform','get_location','get_state'}
        for f in Path('src').glob('*.py'):
            for n in ast.walk(ast.parse(f.read_text())):
                if isinstance(n,ast.Attribute):self.assertNotIn(n.attr,forbidden,f)
                if isinstance(n,ast.Import):self.assertFalse(any(x.name.startswith('carla') for x in n.names))
                if isinstance(n,ast.ImportFrom):self.assertFalse((n.module or '').startswith(('carla','stimulus','course','run','world_setup')))
    def test_schematic(self):
        for field in ['light','map','actor','truth','lane_id','wps','event','town','seed','scenario']:
            with self.assertRaises(ValueError):Driver(dict(packet(),**{field:1}))
        for goals in ([[1,0],[2,0]],[[50,0],[52,0]],[[float('nan'),0.]]):
            with self.assertRaises(ValueError):Driver(dict(packet(),goals=goals))
    def test_frame(self):
        with patch('drive_service.Detr'):
            d=Driver(packet())
        d.last=102
        for f in (102,104,101):
            with self.assertRaises(ValueError):d.step(dict(frame=f,state=[],radar_bytes=0),[],b'')
        for key in ['red','truth','wp']:
            with self.assertRaises(ValueError):d.step(dict(frame=103,state=[],radar_bytes=0,**{key:0}),[],b'')
    def test_geometry(self):
        p=(3.,1.,math.pi/2)
        np.testing.assert_allclose(to_world(p,10.,2.),[1.,11.])
        np.testing.assert_allclose(to_body(p,1.,11.),[10.,2.])
        raw=np.array([[-4.,0.,0.,20.]],'f').tobytes()
        np.testing.assert_allclose(points3(raw),[[22.4,0.,.8,-4.]])
        np.testing.assert_allclose(radar_points(raw),[[22.4,0.,-4.]])
    def test_track(self):
        b=[[164,103,220,148,3,.85]]
        a=np.array([[34.,0.,-3],[34.,.2,-3],[34.,-.2,-3]])
        tr=Tracker()
        for f in (10,11):
            tr.step(f,(f*.15,0.,0.),3.,b,a)
            self.assertEqual(tr.tracks[1]['frame'],f)
        self.assertListEqual(list(tr.tracks),[1,0])
        with self.assertRaises(ValueError):tr.step(9,(0.,0.,0.),0.,b,a)
    def test_shadow(self):
        raw=np.array([[-5.,.18,0.,13.],[-5.,.19,.012,13.]],'f').tobytes()
        q=occupancy(raw,[dict(x=15.,y=2.4,width=2.,vx=0.,kind='vehicle')])
        self.assertGreater(q['shadow'],0)
        self.assertGreater(q['occupied'],0)
    def test_camera_sign(self):
        from vision import project
        self.assertLess(project([91,75,150,164,3,.95])[1],0)
        self.assertGreater(project([210,75,290,164,3,.95])[1],0)
    def test_history(self):
        history=[((float(i),i/2,0.),[8.,0.,0.,2.,0.,3,0.]) for i in range(31)]
        p=request([],31,history,1,[0,1],False)
        self.assertEqual(p['history'][0],[-30.,15.,0.])
        self.assertEqual(p['status'][5],-2.)
    def test_blank(self):
        img=np.zeros((540,960,4),np.uint8)
        path,n,ok=Corridor().read(img,(0.,0.,0.),(50,0))
        self.assertFalse(ok)
        self.assertTrue((path[:,1]==0).all())
        self.assertEqual(Lamps().step(img,path,10.),(None,'unknown'))
class Reasoning(unittest.TestCase):
    def test_conflict(self):
        for claim in [None,[[1.,0.,0.,0.,0.,0.]]*2]:
            x=verify(claim,[],dict(shadow=41),False)
            self.assertIn(x[0],['CONFLICT','NO_SAMPLE'])
            self.assertEqual(x[-1],1.)
    def test_verified(self):
        x=verify([[0.,1.,0.,0.,0.,0.]]*2,[],dict(shadow=41),False)
        self.assertEqual(x[:2],('VERIFIED','OCCLUDED'))
    def test_bad_scores(self):
        for scores in [[None],[[1,1,1,1,1,1]]*2]:
            with self.assertRaises(ValueError):verify(scores,[],OCC,False)
    def test_trajectory_validation(self):
        z=np.zeros((6,8,3))
        z[:,:,0]=np.arange(1,9)*5.
        self.assertEqual(len(pool(z,10.,ROAD)),6)
        z[:,:,1]=10.
        self.assertEqual(pool(z,10.,ROAD),[])
        z[:,:,1]=float('nan')
        with self.assertRaises(ValueError):pool(z,10.,ROAD)
    def test_contingency(self):
        a=choose(13.,1.,13.89,0.,dict(blind=12.),('CONFLICT','OPEN',1.),[],set())
        b=choose(13.,1.,13.89,0.,OCC,OPEN,[],set())
        self.assertLess(a[0],b[0])
        self.assertEqual(a[2],'contingency')

