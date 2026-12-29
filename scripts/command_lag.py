"""Isolated simulator identification: separate readback latency from vehicle motion."""
from control import Writer
from world_setup import connect,prepare,carla
from sensors import Sensors,discard
from stimulus import road
import time,os,fcntl,csv,sys
if __name__=='__main__':
    if os.environ['CARLA_PORT']!='28940':raise RuntimeError('world')
    lock=open('.local/tick.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    client=connect()
    w=prepare(client,'Town04',307,False)
    log=csv.writer(sys.stdout)
    log.writerow('mode,frame,n,send,readback,v,ax'.split(','))
    for mode in ('async','batch','batch_tick'):
        items=[]
        try:
            writer=Writer('camera-clock-'+mode)
            ego=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),road(w,107,156)[0])
            items.append(ego)
            rig=Sensors(w,ego,items)
            for i in range(12):frame=w.tick()
            for n,u in enumerate([.55]*70+[.62,.32,.51,.37,.59,.43,.31,.39,.57,.33,.65,.22,.41]):
                auth=writer.send(n,time.monotonic_ns(),(u,0.,0.),True)
                assert auth['accepted']
                cmd=carla.VehicleControl(throttle=auth['cmd'][0])
                if mode=='async':ego.apply_control(cmd)
                else:
                    reply=client.apply_batch_sync([carla.command.ApplyVehicleControl(ego.id,cmd)],mode=='batch_tick')
                    if reply[0].error:raise RuntimeError(reply[0].error)
                if mode=='batch_tick':
                    deadline=time.monotonic()+5
                    while w.get_snapshot().frame==frame and time.monotonic()<deadline:time.sleep(.001)
                    nxt=w.get_snapshot().frame
                else:nxt=w.tick()
                if nxt!=frame+1:raise ValueError((frame,nxt))
                frame=nxt
                rig.read(frame)
                log.writerow([mode,frame,n,u,ego.get_control().throttle,ego.get_velocity().length(),ego.get_acceleration().length()])
        finally:discard(w,items)
    time.sleep(.4)
