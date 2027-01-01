"""Referee only. The traffic light whose stop line the car is at, also when the simulator no longer links them."""
import math

PORTS = (28940, 28840, 28740, 28640)       # simulators of this project, two on each card

BEFORE, BEHIND, SIDE, TURN = 16., 6., 1.8, 45.


def at(x, y, yaw, stops):
    """Lamp of the nearest line from 16 m ahead to 6 m behind, in the lane and heading of the car. Angles in degrees."""
    best = None
    for sx, sy, syaw, lamp in stops:
        if abs((syaw-yaw+180) % 360-180) > TURN:
            continue
        c, s = math.cos(math.radians(syaw)), math.sin(math.radians(syaw))
        ahead, side = (sx-x)*c+(sy-y)*s, -(sx-x)*s+(sy-y)*c
        if -BEHIND <= ahead <= BEFORE and abs(side) < SIDE and (best is None or abs(ahead) < best[0]):
            best = (abs(ahead), lamp)
    return best[1] if best else None


def lines(world):
    return [(w.transform.location.x, w.transform.location.y, w.transform.rotation.yaw, a)
            for a in world.get_actors().filter('traffic.traffic_light*') for w in a.get_stop_waypoints()]


def state(ego, stops):
    """Red, Yellow or Green as text, None away from any light."""
    if ego.get_traffic_light() is not None:
        return str(ego.get_traffic_light_state())
    t = ego.get_transform()
    lamp = at(t.location.x, t.location.y, t.rotation.yaw, stops)
    return None if lamp is None else str(lamp.get_state())
