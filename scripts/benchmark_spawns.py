"""Survey only. Spawn each ego in a clean map. No control messages or agent imports."""
import csv
import json
import hashlib
import os
import sys
import time
from pathlib import Path

from world_setup import connect, prepare


def survey(output, previous=None):
    if os.getenv("CARLA_PORT") != "28940":
        raise ValueError("isolated world only")
    data = Path("scenarios_manifest.json").read_bytes()
    manifest = json.loads(data)
    folder = Path("reports/pre_antigravity")
    expected = (folder / "scenarios_manifest.sha256").read_text().split()[0]
    roads = folder / "roads.csv"
    if (hashlib.sha256(data).hexdigest() != expected or
            hashlib.sha256(roads.read_bytes()).hexdigest() != manifest["routes_sha256"]):
        raise ValueError("survey version drift")
    cases = list(csv.DictReader(roads.read_text().splitlines()))
    if previous:
        done = {json.loads(line)["id"] for line in previous.read_text().splitlines()}
        cases = [case for case in cases if case["id"] not in done]
    client = connect()
    root = Path(os.environ["CARLA"]) / "CarlaUE4/Content/Carla/Maps/OpenDrive"
    with output.open("x") as log:
        for town in sorted({row["town"] for row in cases}, key=lambda t: (t != "Town04", t)):
            try:
                world = prepare(client, town, 307, False)
            except AssertionError:
                print("map/settings assertion", town, file=sys.stderr)
                for _ in range(40):
                    time.sleep(.5)
                    if client.get_world().get_map().name.split("/")[-1] == town:
                        break
                else:
                    raise
                world = prepare(client, town, 307, False)
            m = world.get_map()
            digest = hashlib.sha256((root/(town+".xodr")).read_bytes()).hexdigest()
            bp = world.get_blueprint_library().find("vehicle.lincoln.mkz_2020")
            for row in cases:
                if row["town"] != town:
                    continue
                if digest != row["map_sha256"]:
                    raise ValueError("map drift")
                info = dict(id=row["id"], route_sha256=row["route_sha256"], town=town)
                actor = None
                try:
                    wp = m.get_waypoint_xodr(int(row["road"]), int(row["lane"]), float(row["s"]))
                    if wp is None or wp.is_junction:
                        raise ValueError("missing or junction waypoint")
                    pose = wp.transform
                    pose.location.z += .6
                    actor = world.try_spawn_actor(bp, pose)
                    if actor is None:
                        raise ValueError("spawn rejected")
                    b = actor.bounding_box.extent
                    frame = world.tick()
                    snapshot = world.get_snapshot()
                    if snapshot.frame != frame or snapshot.find(actor.id) is None:
                        raise ValueError("missing actor in physics snapshot")
                    p = snapshot.find(actor.id).get_transform()
                    err = p.location.distance(pose.location)
                    info.update(frame=frame, error_m=err,
                                requested=[pose.location.x,pose.location.y,pose.location.z])
                    if not 0 <= err <= 1. or (p.location.x==0 and p.location.y==0 and p.location.z==0):
                        raise ValueError("invalid post-tick pose")
                    info.update(status="ego_only", xyz=[p.location.x,p.location.y,p.location.z],
                                yaw=p.rotation.yaw, half_extents=[b.x,b.y,b.z])
                except (RuntimeError, ValueError) as exc:
                    info.update(status="invalid", reason=str(exc))
                finally:
                    if actor is not None and not actor.destroy():
                        raise RuntimeError("ego not destroyed")
                print(json.dumps(info,allow_nan=False), file=log, flush=True)
            print(town, flush=True)


if __name__ == "__main__":
    survey(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else None)
