"""Mechanical diff, archived code to 19641. Only limits, isolation, single-state tracking and instrumentation."""
from pathlib import Path
import json
def edit(path):
    global s,out
    out=Path('profile')/path
    s=(Path('frozen')/path).read_text()
def sub(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
def cut(a,b=None,ins=''):
    global s
    i=s.index(a)
    j=s.index(b,i) if b else len(s)
    s=s[:i]+ins+s[j:]
def save():
    compile(s,str(out),'exec')
    out.write_text(s)
edit("src/taudrive/v2/control.py")
sub('2.3/np.maximum','3.2/np.maximum')
sub('filter_jerk_forward(v,min(a,2.),2.,','filter_jerk_forward(v,a,3.5,')
sub('limit=8.5','limit=50/3.6')
cut("    if last in ('HOLD'","    return ('RELEASE'")
cut('        pedal=min(self.pedal+', '        steer=float(states')
save()
edit('src/taudrive/v2/preview.py')
sub('cap=8.5','cap=50/3.6')
sub('1.45/k','3.2/k')
sub('max_speed=4.8','max_speed=50/3.6')
sub('self.max_speed,envelope(pts),self.cap+.025','self.max_speed,envelope(pts),pts[0][2]')
cut('    def solve(self,ref','class Calibrated')
cut('    def reset(self):\n        super().reset()\n        self.queue_hold')
save()
edit('src/taudrive/v2/tactical.py')
sub('np.full(15,8.5)','np.full(15,50/3.6)')
sub('        self.releasing=False\n','')
cut('    def solve(self,ref')
save()
edit('scripts/v2/visual.py')
cut('    def occupancy(', 'class RGB:')
sub('        self.latch=StopLatch()\n','')
cut('        if mode==\'tracks\' and os.getenv','                bp=world.get_blueprint_library().find(\'sensor.other.radar\')','        if mode=="tracks":\n')
sub("self.six=mode.endswith('6') or bool(self.multi and os.getenv('SURROUND')=='1')","self.six=True")
cut("        if getattr(self,'multi',None):","        seen=self.track.seen")
cut('        self.closing=0.', '        self.hits=0')
sub('        self.side=0.\n','')
cut('            self.closing=.7','            self.state=')
cut('        vx=max(-3.', '        actor=dict(')
sub('vx=c*vx-b*vy,vy=b*vx+c*vy','vx=0.,vy=0.')
sub("if actor['kind']=='vehicle' and os.getenv('RGB_VELOCITY','kalman')=='kalman':","if self.mode=='tracks':")
cut('        cap=self.track.limit','    def close', '''        pkt=next((r for r in reversed(self.radar.copy()) if r.frame==self.result),None)
        return dict(self.meta,frame=self.result,fresh=fresh,hits=self.track.hits,
                    latest=[max(i,default=-1) for i in snapshots],state=self.track.state,mode=self.mode,
                    radar_frame=None if pkt is None else pkt.frame, radar_n=None if pkt is None else len(pkt))

''')
save()
edit('workers/taudrive_carla_server.py')
sub('"/tmp/taudrive_carla_acados_ocp"','"/tmp/urban_v2_19641_acados"')
sub('acceleration=max(-6.0, min(4.0, ego_accel))','acceleration=ego_accel')
sub('steering=max(-0.5, min(0.5, ego_steer))','steering=ego_steer')
save()
edit('configs/environment.json')
sub(str(Path('../tdrive').resolve())+'",\n  "reference_root"',str(Path('profile').resolve())+'",\n  "reference_root"')
out.write_text(s)
edit('experiments/carla_extended_campaign.py')
out=Path('naked_client.py')
cut('"""Extended','from __future__','"""CARLA-only phase 1 legacy stimulus and scoring. Descriptive metrics recomputed from logs."""\n')
cut('TDRIVE_ROOT =','class Taudrive')
sub('port: int = 9105','port: int = 19641')
cut('def _select_clean_routes','def run_episode(')
sub('target_speed: float = 8.5','target_speed: float')
sub('steps: int = 280','steps: int = 620')
sub('    launch_first=False,','    target_kmh,')
cut('    from agents.navigation.basic_agent', '    bp_lib')
cut('    latest_cam =', '    # Scenario actors')
cut('    agent = None','    dt = 0.05','    assert is_taudrive and v2_inputs and rgb_config and steps==620 and target_kmh in (30,40,50)\n    agent=None\n')
cut('    shadow=None', '    ped_start=', '    shadow=None\n')
cut('    if scenario in (\'pie_short\'', '    for step in range(steps):','    start_ns=time.monotonic_ns()\n')
cut('            if scenario==\'acc_sample\':','            elif step < 45')
sub('            elif step < 45','            if step < 45')
cut('            if scenario=="merge":', '            elif step < 25')
sub('            elif step < 25','            if step < 25')
cut('            visible = True','            actors_payload.append')
sub('                "visible": visible,','                "yaw":math.radians(atf.rotation.yaw), "extent":[act.bounding_box.extent.x,act.bounding_box.extent.y],')
cut('        if agent is not None:', '            wps = ', '        if is_taudrive:\n')
sub('target_speed=8.5','target_speed=target_kmh/3.6')
sub('"actors": actors_payload,','"actors": [],')
cut('                if scenario=="camera_gap"', '            resp = bridge.call(req)', '''                req['visual_source'],req['actors']=rgb.evidence(observation_frame,tf,spd,visual)
                visual['injected']=req['actors']
                if not visual['fresh']:
                    for wp in wps:
                        wp[2]=0.
''')
cut('        if launch_first', '        veh.apply_control(ctrl)')
sub('        decision_rows.append({','''        decision_rows.append({
            "yaw":yaw_rad,"pitch":tf.rotation.pitch,"signals":signals_payload,"m13_source":resp.get("m13_source"),
            "target_kmh":target_kmh,"m05_class":resp.get('m05_class'),"m10_feasible":resp.get('m10_feasible'),
            "m12_feasible":resp.get("m12_feasible"),"m13_failure":resp.get("m13_failure"),
            "m15_reason":resp.get("m15_reason"),"timings":resp["timings_ms"],"yaw_rate":math.radians(ang.z),''')
cut('        if capture_g17 and step','        new_loc =')
sub('    trace_sum = bridge.call','    wall_s=(time.monotonic_ns()-start_ns)/1e9\n    trace_sum = bridge.call')
sub('    if rgb:rgb.close()', '''    rig_counts=[len(q) for q in rgb.q]
    radar_count=len(rgb.radar)
    if rgb:rgb.close()''')
sub('"first_gear_launch":launch_first','"target_kmh":target_kmh,"wall_s":wall_s,"rig_counts":rig_counts,"radar_count":radar_count,"route":route_xy,"end":[dest_loc.x,dest_loc.y],"scenario_kinds":[k for _,k,_ in scenario_actors]')
cut('def export_standard_csvs')
save()
