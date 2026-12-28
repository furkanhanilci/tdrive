import unittest,time,math
from vision import *
from bridge import *
class Tests(unittest.TestCase):
    def test_neutral(self):
        motor=Actuator()
        self.assertEqual(motor.pedal(0,0,0,3.,0,True,False,False),.64)
        motor.pedal(2,0,1,3.,0,True,False,False)
        self.assertEqual(motor.pedal(5,0,0,3.,0,True,False,False),.22)
        self.assertLess(motor.pedal(5,0,0,3.,0,True,True,False),0)
    def test_sign(self):
        p=[10.,-5.,-math.pi/2]
        np.testing.assert_allclose(to_world(p,10,2),[12,-15])
        np.testing.assert_allclose(to_body(p,12,-15),[10,2])
        self.assertLess(project([91,75,150,164,3,.95])[1],0)
        self.assertGreater(project([210,75,290,164,3,.95])[1],0)
    def test_timestamp(self):
        tr=Tracker()
        tr.step(10,(0,0,0),3.,[[164,103,220,148,3,.85]],np.array([[12.,0.,-3.]]))
        self.assertAlmostEqual(tr.predict(11,(.15,0,0))[0]['x'],11.85)
        self.assertEqual(tr.predict(17,(1.,0,0)),[])
        self.assertRaises(ValueError,tr.step,9,(0,0,0),0.,[],[])
    def test_class(self):
        self.assertEqual(len(suppress([[15,1,'vehicle',.93,2,3],[15,.9,'pedestrian',.55,1,1]])),1)
    def test_authority(self):
        w=Writer('testing')
        out=w.send(0,time.monotonic_ns(),(.2,0.,0.),True)
        self.assertTrue(out['accepted'])
        self.assertRaises(ValueError,w.send,0,time.monotonic_ns(),(.8,0.,0.),True)
        out=w.send(1,time.monotonic_ns()-60_000_000,(.1,0.,0.),True)
        self.assertFalse(out['accepted'])
    def test_constraint_and_no_open(self):
        c=Controller()
        c.reset('urban_test','core',[])
        q=dict(n=0,ts=time.monotonic_ns(),pose=(0,0,0),state=[10,4.3,0,0,0,2,0],
               tracks=[],wps=[[0,0],[50,0]],age=0,wall_age=0,kmh=50,red=False)
        out=c.decide(q)
        self.assertTrue(out['info']['initial_constraint'])
        self.assertEqual(out['source'],'alternative')
        q.update(ts=time.monotonic_ns(),n=1,red=True,claim='OPEN')
        self.assertGreater(c.decide(q)['cmd'][2],0)
