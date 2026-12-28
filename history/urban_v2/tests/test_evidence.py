import time,unittest,math
import numpy as np
from metrics import validate,unpack,BASE,obscured
from evidence import pairs
from bridge import Controller
import vision,vision_fix
class Additional(unittest.TestCase):
    def test_detected_track_with_last_radar_cluster(self):
        # A farther unmatched cluster has key 0 and is inserted last.
        b=[[164,103,220,148,3,.85]]
        d=np.array([[34.,0.,-3.],[34.,.2,-3.],[34.,-.2,-3.]])
        for impl,expected in [(vision,10),(vision_fix,11)]:
            t=impl.Tracker()
            t.step(10,(0,0,0),3.,b,d)
            self.assertListEqual(list(t.tracks),[1,0])
            t.step(11,(.15,0,0),3.,b,d)
            self.assertEqual(t.tracks[1]['frame'],expected)
    def test_doppler_and_rotation(self):
        raw=np.array([[-4.,0.,0.,20.]],dtype='f').tobytes()
        np.testing.assert_allclose(vision.radar_points(raw),[[22.4,0.,-4.]])
        t=vision_fix.Tracker()
        t.step(6,(0,0,math.pi/2),8.,[[164,103,220,148,3,.85]],np.array([[12.,0.,-4.]]))
        s=t.predict(7,(0,.4,math.pi/2))[0]
        self.assertAlmostEqual(s['vx'],4.)
        self.assertAlmostEqual(s['x'],11.8)
    def test_bad_stimulus(self):
        r=[dict(truth=[['car',5,3,0,1,1]],pose=[0,0,0])]*8
        self.assertFalse(validate('cut_in',r,[[0,0],[20,0]],np.zeros(8))['valid'])
        self.assertTrue(obscured([0,0,0],['van',5,0,0,1,1],['ped',9,0]))
        self.assertFalse(obscured([0,0,0],['van',5,4,0,1,1],['ped',9,0]))
    def test_wrong_pair(self):
        row=dict(town='Town04',idx=18,scenario='clear',seed=218,target=40,arm='full',off='')
        with self.assertRaises(KeyError):pairs([row],[dict(row,arm='classic',seed=999)],'mismatch')
    def test_immediate_emergency(self):
        for age,red,gap in [(350,False,35),(0,True,35),(50,False,6)]:
            c=Controller()
            c.reset('test_shield','full',['learned'])
            q=dict(n=0,ts=time.monotonic_ns(),pose=(0,0,0),state=[13.,0,0,0,0,3,0],
                   tracks=[dict(kind='vehicle',x=gap,y=0.,vx=0.,vy=0.)],
                   wps=[[0,0],[50,0]],age=age,wall_age=50,kmh=50,red=red,claim='OPEN')
            out=c.decide(q)
            self.assertTrue(out['accepted'])
            self.assertEqual(out['cmd'][0],0.)
            self.assertAlmostEqual(out['cmd'][2],.95)
            self.assertRaises(ValueError,c.decide,q)
