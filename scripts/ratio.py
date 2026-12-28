from identify import *
def ratio(j,p,z,v,a,g,theta):
    return min(p[1],.06*(j+1)),p[0]
for i,h in enumerate([.01,.005,.003125]):
    w=prepare(connect(),'Town04',87,False)
    def test(j,p,z,v,a,g,theta):
        if j==0 and p==[2,.64]:
            s=w.get_settings()
            s.max_substeps=round(.05/h)
            s.max_substep_delta_time=h
            w.apply_settings(s)
        return ratio(j,p,z,v,a,g,theta)
    bench([[g,x] for g in range(2,6) for x in [.64,.85]],190,test,'ratio_valid'+str(i))
