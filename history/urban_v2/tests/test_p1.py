import inspect,unittest
from pathlib import Path
from taudrive.v2.control import behavior
from taudrive.v2.preview import envelope
from taudrive.v2.tactical import Tactical
from scripts.v2.visual import Track
from naked_client import _lookahead_waypoints,dispatch_origin,run_episode
class TestUnclamped(unittest.TestCase):
    def test_open(self):
        pts=[(2*i,0) for i in range(20)]
        s,v,n=behavior('YIELD',0,0,[],False,False)
        self.assertEqual((s,v),('RELEASE',50/3.6))
        self.assertEqual(envelope(pts),50/3.6)
        for k in (30,40,50):
            p=_lookahead_waypoints(pts,0,0,k/3.6)
            ctrl=Tactical()
            self.assertEqual(ctrl.plan(p,k/3.6,0,[],False,False),k/3.6)
            self.assertEqual(ctrl.plan(p,k/3.6,0,[],True,False),0)
    def test_mechanisms(self):
        self.assertFalse(hasattr(Track,'limit'))
        self.assertNotIn('manual_gear_shift',inspect.getsource(run_episode))
        self.assertNotIn('launch_first',inspect.getsource(run_episode))
        self.assertNotIn('self.releasing',inspect.getsource(Tactical))
        self.assertEqual(behavior('CRUISE',0,10,[],False,True)[1],0)
        self.assertEqual(dispatch_origin(dict(m15_accepted=False),1,2),'emergency_brake')
