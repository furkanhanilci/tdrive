from world_setup import *
def job(k=50,sc='clear',arm='core',index=18,town='Town04',off=(),seed=None,length=156):
    return dict(k=k,sc=sc,arm=arm,index=index,town=town,off=list(off),seed=seed or 200+index,length=length)
def rid(j):
    return '_'.join(map(str,[j[k] for k in ('town','index','seed','length','k','sc','arm')]+j['off']))
def position(v):
    tf=v.get_transform()
    return (tf.location.x,tf.location.y,math.radians(tf.rotation.yaw))
def road(w,idx,length):
    m=w.get_map()
    t=m.get_spawn_points()[idx]
    p=m.get_waypoint(t.location)
    pts=[]
    for i in range(length//2+1):
        pts.append(p.transform)
        p=p.next(2.)[0]
    return t,pts

class Traffic:
    def __init__(self,w,spawned,sc,road,seed):
        self.sc=sc
        self.actors=[]
        self.ped_at=None
        self.road=road
        def add(name,pos,d):
            isped=name.startswith('walker')
            bp=w.get_blueprint_library().find(name)
            if bp.has_attribute('is_invincible'):bp.set_attribute('is_invincible','false')
            if bp.has_attribute('color'):
                opts=bp.get_attribute('color').recommended_values
                bp.set_attribute('color',opts[seed%len(opts)])
            t=self.place(pos,d,.9 if isped else (.015 if name.endswith('sprinter') else .25))
            a=w.spawn_actor(bp,t)
            if name.endswith('sprinter'):a.set_simulate_physics(False)
            self.actors.append(a)
            spawned.append(a)
        if sc in ('van_only','occluded_ped'):add('vehicle.mercedes.sprinter',92,2.65)
        if sc in ('occluded_ped','visible_ped'):add('walker.pedestrian.0001',97,2.85)
        if sc in ('lead_brake','lead_resume','low_grip'):add('vehicle.audi.a2',48,0.)
        if sc=='cut_in':add('vehicle.audi.a2',49,3.45)
        if sc in ('parked','queue'):
            add('vehicle.audi.a2',83,2.30 if sc=='parked' else 0.)
            if sc=='parked':
                self.actors[0].set_light_state(carla.VehicleLightState(carla.VehicleLightState.LeftBlinker|carla.VehicleLightState.RightBlinker))
            self.actors[0].apply_control(carla.VehicleControl(brake=1.,hand_brake=True))
    def place(self,x,y,z):
        i=min(int(x/2),len(self.road)-1)
        t=self.road[i]
        loc=t.location+t.get_forward_vector()*(x-i*2)+t.get_right_vector()*y
        loc.z+=z
        return carla.Transform(loc,t.rotation)
    def tick(self,step,ego):
        # NPC trajectories only. The ego always receives ordinary VehicleControl.
        t=.05*step
        if self.sc=='queue' and t>=15:
            self.actors[0].apply_control(carla.VehicleControl())
            r=t-15
            self.move(83+min(r,4)**2+8*max(0,r-4),0.,min(8,2*r))
        if self.sc.startswith('lead') or self.sc=='low_grip':
            rate=6 if self.sc=="low_grip" else 4
            u=min(6/rate,max(0,t-8))
            x=48+6*min(t,8)+6*u-.5*rate*u*u
            if self.sc in ('lead_resume','low_grip'):
                r=max(0,t-17)
                x+=min(r,4)**2+8*max(0,r-4)
            self.move(x,0.,6.-rate*u+(min(8.,2*max(0,t-17)) if self.sc in ('lead_resume','low_grip') else 0.))
        if self.sc=='cut_in':
            u=max(0,min(1,(t-6.)/2.5))
            self.move(49+5*t,3.45*(1-u*u*(3-2*u)),5.,-3.45*6*u*(1-u)/2.5)
        if self.sc in ('occluded_ped','visible_ped'):
            if self.ped_at is None and self.actors[-1].get_location().distance(ego.get_location())<31:self.ped_at=step
            if self.ped_at is not None:
                n=self.road[48].get_right_vector()
                self.actors[-1].apply_control(carla.WalkerControl(direction=carla.Vector3D(x=-n.x,y=-n.y,z=0.),speed=1.35))
    def move(self,x,y,v,vy=0.):
        # Scripted traffic only. Its actual velocity, including physics error, is visible to Doppler.
        a=self.actors[0]
        target=self.place(x,y,.12)
        d=target.location-a.get_location()
        f=target.get_forward_vector()
        n=target.get_right_vector()
        vel=f*v+n*vy
        vel.x+=min(2,max(-2,2*d.x))
        vel.y+=min(2,max(-2,2*d.y))
        a.set_target_velocity(vel)
    def truth(self):
        return [[a.type_id,*position(a),a.bounding_box.extent.x,a.bounding_box.extent.y] for a in self.actors]
