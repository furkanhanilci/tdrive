"""End-to-end TAUDRIVE runtime orchestrator connecting M00..M23 (03_Entegrasyon.md §3)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import dataclass, field
import datetime
from hashlib import sha256
import json
import logging
from math import atan2, cos, hypot, sin
from pathlib import Path
from typing import Any, Callable, Optional

_LOG = logging.getLogger(__name__)

import pyarrow as pa
import pyarrow.parquet as pq

from taudrive.contracts.clocks import SimClock, WallClock
from taudrive.contracts.schema import RunManifest
from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from taudrive.grounding import verify as m06
from taudrive.io import observations as m00
from taudrive.io import scene as m01
from taudrive.perception import export as m02
from taudrive.perception import propagate as m23
from taudrive.planners import diffusion as m08
from taudrive.planners import flow as m07
from taudrive.planning import canonical as m09
from taudrive.planning import features as m10
from taudrive.policy import residual as m12
from taudrive.policy import selector as m11
from taudrive.runtime import guardian as m22
from taudrive.runtime import scheduler as m16
from taudrive.semantics import claims as m04
from taudrive.semantics import compact as m05
from taudrive.semantics import teacher as m03
from taudrive.trace import events as m17
from taudrive.vehicle import writer as m15


NS = 1_000_000_000


@dataclass(frozen=True)
class PipelineConfig:
    run_id: str = "tdrive_e2e_001"
    episode_id: str = "ep_001"
    split: str = "validation"
    source_version: str = "taudrive-v0.1"
    profile: str = "P0"  # P0, P1, P2, P3
    selector_mode: str = "heuristic"  # heuristic | learned
    zero_residual: bool = True
    solver_backend: str = "casadi"  # shooting | casadi | acados
    k_flow: int = 3
    k_diffusion: int = 3
    seed: int = 0
    control_deadline_ms: int = 50
    control_expiry_ms: int = 100
    injected_solver_delay_ms: int = 0
    inject_wrong_generation: bool = False


class _InMemorySource:
    def __init__(self, records: dict, allowed_refs: dict) -> None:
        self.records = records
        self.allowed_refs = allowed_refs
        self.audit: list[dict] = []


class _ThreadBackend:
    def __init__(self, max_workers: int = 4) -> None:
        self._pool = ThreadPoolExecutor(max_workers=max_workers)

    def submit(self, service: str, fn: Callable):
        return self._pool.submit(fn)

    def shutdown(self) -> None:
        self._pool.shutdown(wait=True)


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    return obj


def _digest_obj(obj: Any) -> str:
    return sha256(
        json.dumps(_json_safe(obj), sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    ).hexdigest()


def _select_solver_backend(name: str):
    if name == "shooting":
        return m14.shooting_backend
    if name == "casadi":
        from workers.solver import casadi_nmpc_backend
        return casadi_nmpc_backend
    if name == "acados":
        from workers.solver import AcadosNMPCBackend
        return AcadosNMPCBackend()
    raise ValueError(f"unsupported solver_backend: {name}")


def _build_m10_scales() -> dict[str, tuple[float, float]]:
    return {
        "progress": (15.0, 10.0),
        "route_deviation": (0.5, 1.0),
        "clearance": (10.0, 5.0),
        "uncertainty": (0.2, 0.5),
        "lateral_acceleration": (0.5, 1.5),
        "curvature": (0.02, 0.05),
        "jerk": (1.0, 3.0),
        "tracking": (0.2, 0.5),
    }


def _candidate_to_m12_poses(candidate: m09.Candidate, ego_speed: float) -> tuple[m12.Pose, ...]:
    """Convert M09 40-step canonical trajectory into M12 Pose sequence anchored at t=0."""
    poses = [m12.Pose(0.0, 0.0, 0.0, max(0.0, ego_speed), 0.0)]
    prev_x, prev_y, prev_t = 0.0, 0.0, 0.0
    for t_s, (x, y, yaw) in zip(m09.TIMES, candidate.poses):
        dt = t_s - prev_t
        v = hypot(x - prev_x, y - prev_y) / dt
        poses.append(m12.Pose(t_s, x, y, v, yaw))
        prev_x, prev_y, prev_t = x, y, t_s
    return tuple(poses)


def _m12_poses_to_m13_path(
    path_id: str,
    poses: tuple[m12.Pose, ...],
    t0_ns: int,
    ego_pose: tuple[float, float, float],
    parent_id: Optional[str] = None,
) -> m13.Path:
    """Convert ego-frame M12 poses into world-frame nanosecond M13 Path."""
    ex, ey, eyaw = ego_pose
    c, s = cos(eyaw), sin(eyaw)
    samples = []
    for p in poses:
        wx = ex + c * p.x - s * p.y
        wy = ey + s * p.x + c * p.y
        wyaw = atan2(sin(eyaw + p.heading), cos(eyaw + p.heading))
        samples.append((t0_ns + round(p.t * NS), wx, wy, wyaw))
    return m13.Path(path_id=path_id, samples=tuple(samples), parent_id=parent_id)


def _m23_to_m10_scene(snapshot: m23.EvidenceSnapshot) -> m10.Scene:
    modes = []
    for tr in snapshot.tracks:
        unc = 0.25
        if isinstance(tr.uncertainty, dict) and "std_m" in tr.uncertainty:
            unc = float(tr.uncertainty["std_m"])
        for mode in tr.modes:
            if not mode.samples:
                continue
            # M10 expects (absolute_ns, x, y, yaw)
            mode_samples = []
            for idx, (t_ns, x, y) in enumerate(mode.samples):
                if idx + 1 < len(mode.samples):
                    nx, ny = mode.samples[idx + 1][1], mode.samples[idx + 1][2]
                    yaw = atan2(ny - y, nx - x) if hypot(nx - x, ny - y) > 1e-6 else 0.0
                else:
                    yaw = mode_samples[-1][3] if mode_samples else 0.0
                mode_samples.append((t_ns, x, y, yaw))
            is_ped = "ped" in str(tr.track_id).lower()
            modes.append(
                m10.Mode(
                    track_id=tr.track_id,
                    mode_id=mode.mode_id,
                    samples=tuple(mode_samples),
                    length=0.7 if is_ped else 4.2,
                    width=0.7 if is_ped else 1.8,
                    uncertainty_m=unc,
                    valid=True,
                    remaining_ns=mode.remaining_ns,
                    identity=tr.identity,
                )
            )
    return m10.Scene(
        decision_ns=snapshot.decision_ns,
        modes=tuple(modes),
        run_id=snapshot.provenance.run_id,
        split=snapshot.provenance.split,
        source_version=snapshot.provenance.source_version,
        valid=True,
        atol=snapshot.provenance.atol,
        rtol=snapshot.provenance.rtol,
    )


def _build_grounding_snapshot(
    fixture: Any,
    actors: m02.ActorEvidence,
    prop_snapshot: m23.EvidenceSnapshot,
    cfg: PipelineConfig,
) -> m06.Snapshot:
    """Project M02 signals + M23 propagated tracks into M06 Evidence rows."""
    t0 = prop_snapshot.decision_ns
    rows: list[m06.Evidence] = []

    # Forward lane clear check from visible tracks in ego lane (|y| < 2.0, 0 < x < 20)
    near_ego_lane = any(
        tr.visible and 0.0 < tr.position[0] < 20.0 and abs(tr.position[1]) < 2.0
        for tr in prop_snapshot.tracks
    )
    rows.append(
        m06.Evidence(
            predicate="lane_clear",
            region_id="ego_front_lane",
            actor_id=None,
            target_ns=t0,
            measured_ns=t0 - 50_000_000,
            family="bev_tracks",
            source_ref="m23:ego_front_lane",
            truth=not near_ego_lane,
            visible=True,
            prediction=False,
        )
    )

    # Crosswalk check: visibility depends on whether pedestrian track in crosswalk is visible
    ped_tracks = [tr for tr in prop_snapshot.tracks if "ped" in str(tr.track_id)]
    if ped_tracks:
        ped = ped_tracks[0]
        rows.append(
            m06.Evidence(
                predicate="crosswalk_clear",
                region_id="crosswalk_zone",
                actor_id=None,
                target_ns=t0,
                measured_ns=ped.measured_ns,
                family="bev_tracks",
                source_ref=f"m23:{ped.track_id}",
                truth=False if ped.visible else True,  # absence claim requires visible=True!
                visible=ped.visible,
                prediction=False,
            )
        )

    # Ego traffic light evidence (ONLY relevant ego-lane signals count, ignoring irrelevant adjacent signals!)
    if actors.signals.available:
        for idx, sig in enumerate(actors.signals.data):
            if sig.relevant:
                rows.append(
                    m06.Evidence(
                        predicate="ego_signal_green",
                        region_id="ego_signal_zone",
                        actor_id=None,
                        target_ns=t0,
                        measured_ns=actors.signals.source_time,
                        family="traffic_light",
                        source_ref=f"m02:signal:{idx}",
                        truth=(sig.ego_color == "green"),
                        visible=(sig.ego_color != "unknown"),
                        prediction=False,
                    )
                )

    return m06.Snapshot(
        t_decision=t0,
        rows=tuple(rows),
        metadata=m06.Metadata(cfg.run_id, cfg.split, cfg.source_version, (("atol", 1e-6),)),
        frame_id=fixture.frame_id,
    )


def run_cycle_on_fixture(
    fixture: Any,
    cfg: PipelineConfig,
    output_dir: Optional[Path] = None,
) -> dict[str, Any]:
    """Execute one complete M00->M23->M17->M15 TAUDRIVE decision cycle on a ScenarioFixture."""
    from workers.bev import BEVEvidenceModel, default_signal_adapters
    from workers.diffusion import ReCogDriveBackend
    from workers.flow import QwenDriveWorker
    from workers.teacher import SemanticTeacherWorker

    sim_clock = SimClock(fixture.t0_ns)
    wall_clock = WallClock()
    t0_ns = sim_clock.now_ns
    t0_s = sim_clock.now_s
    cycle_num = 1
    generation = 1
    config_hash = _digest_obj(cfg.__dict__)

    # M17 DecisionLog for complete end-to-end cryptographic provenance
    dlog = m17.DecisionLog(
        run_id=cfg.run_id,
        episode_id=cfg.episode_id,
        split=cfg.split,
        source_version=cfg.source_version,
        tolerances={"position_m": 1e-6, "time_ns": 1},
    )

    # Camera root events in M17
    cam_events = []
    cam_records = []
    allowed_refs = {}
    for cam_idx, cam_name in enumerate(("front", "front_left", "front_right")):
        cap_ns = t0_ns - (cam_idx + 1) * 10_000_000
        ref = f"ref:{fixture.frame_id}:{cam_name}"
        cam_records.append({"camera": cam_name, "ref": ref, "capture_ns": cap_ns, "seq": cam_idx})
        allowed_refs[ref] = (cam_name, cap_ns, cam_idx)
        ev = dlog.append_event(
            {
                "id": f"cam:{cam_name}:{cycle_num}",
                "kind": "camera",
                "time_ns": cap_ns,
                "config_hash": config_hash,
                "camera": cam_name,
                "ref": ref,
            },
            parents=(),
            payload_hash=_digest_obj({"ref": ref, "cap_ns": cap_ns}),
        )
        cam_events.append(ev)

    # M00 Observation validation
    source = _InMemorySource(
        records={
            fixture.frame_id: {
                "log": "fixture_log",
                "episode": cfg.episode_id,
                "split": cfg.split,
                "source_sha": cfg.source_version,
                "transform_sha": "calib_v1",
                "frames": cam_records,
                "ego_history": list(fixture.ego_history),
                "route": list(fixture.route),
            }
        },
        allowed_refs=allowed_refs,
    )
    batch = m00.read_batch(source, fixture.frame_id, cutoff_ns=t0_ns)

    # M01 Causal camera & coordinate alignment
    cam_cfg = {
        "front": {"max_age_ns": 100_000_000, "pose": (1.5, 0.0, 0.0), "calibration_version": "calib_v1"},
        "front_left": {"max_age_ns": 100_000_000, "pose": (1.2, 0.6, 0.5), "calibration_version": "calib_v1"},
        "front_right": {"max_age_ns": 100_000_000, "pose": (1.2, -0.6, -0.5), "calibration_version": "calib_v1"},
    }
    m01_audit: list[dict] = []
    frame_graph = m01.FrameGraph(
        cameras=cam_cfg,
        front="front",
        ego_yaw=fixture.ego_yaw,
        tolerance=1e-9,
        run_id=cfg.run_id,
        image_reader=lambda _ref: fixture.front_image_rgb,
        audit=m01_audit,
    )
    envelope = m01.align(batch, t0_ns, frame_graph)
    obs_ev = dlog.append_event(
        {
            "id": f"obs:{cycle_num}",
            "kind": "observation",
            "time_ns": t0_ns,
            "config_hash": config_hash,
            "frame_id": fixture.frame_id,
            "round_trip_error": envelope.validation["round_trip_error"],
        },
        parents=cam_events,
        payload_hash=_digest_obj(envelope.validation),
    )

    # Prepare workers for M16 asynchronous / profile-aware scheduling
    ev_cfg = m02.EvidenceConfig(
        run_id=cfg.run_id,
        split=cfg.split,
        source_version=cfg.source_version,
        dataset="synthetic",
    )

    def _bev_provider(_scene, _hist):
        m02_tracks = [
            {
                "track_id": tr["track_id"],
                "identity": tr["identity"],
                "visible": tr["visible"],
                "class": tr["class"],
                "score": tr["score"],
                "state": {
                    "position": tr["position"],
                    "velocity": tr["velocity"],
                    "measured_ns": tr["measured_ns"],
                    "uncertainty": tr.get("uncertainty"),
                },
            }
            for tr in fixture.tracks
        ]
        return {
            "t0": t0_ns,
            "tracks": {"source_time": t0_ns - 50_000_000, "data": m02_tracks},
            "boxes": {
                "source_time": t0_ns - 50_000_000,
                "data": [
                    {"track_id": tr["track_id"], "identity": tr["identity"], "box": (*tr["position"], 4.2, 1.8, 0.0)}
                    for tr in fixture.tracks
                ],
            },
            "lanes": {"source_time": t0_ns - 50_000_000, "data": [{"lane_id": "lane_ego"}]},
            "occupancy": {"source_time": t0_ns - 50_000_000, "data": {"grid": "ok"}},
            "motion": {"source_time": t0_ns, "data": list(fixture.motion)},
            "primary": {"frame_id": fixture.frame_id, "status": "ok"},
        }

    bev_model = BEVEvidenceModel(_bev_provider)
    det_reg, cls_col, assoc_sig = default_signal_adapters(list(fixture.signals))

    def bev_worker(_req):
        history = m02.ExportHistory(
            model=bev_model,
            config=ev_cfg,
            ego_lane="lane_ego",
            detect_regions=det_reg,
            classify_color=cls_col,
            associate_signal=assoc_sig,
        )
        primary_disabled = m02.forward_test(envelope, history, return_evidence=False)
        primary_enabled, (actors, forecasts) = m02.forward_test(envelope, history, return_evidence=True)
        equiv = m02.compare_outputs(primary_disabled, primary_enabled, ev_cfg)
        assert equiv.equivalent, f"M02 invariance broken: {equiv.differences}"
        # Bridge M02 frozen tracks + forecasts into M23 TrackBatch
        motion_by_key = {}
        if forecasts.motion.available:
            for mrow in forecasts.motion.data:
                motion_by_key[(mrow["track_id"], mrow["identity"])] = mrow
        m23_rows = []
        for trow in (actors.tracks.data if actors.tracks.available else ()):
            st = trow["state"]
            tid, ident = trow["track_id"], trow["identity"]
            row = {
                "track_id": tid,
                "identity": ident,
                "measured_ns": st["measured_ns"],
                "frame_ns": actors.t0,
                "position": st["position"],
                "velocity": st["velocity"],
                "visible": actors.visibility_mask.get(tid, False),
                "uncertainty": st.get("uncertainty"),
            }
            mdata = motion_by_key.get((tid, ident))
            if mdata is not None:
                row["forecast_start_ns"] = forecasts.motion.source_time
                row["modes"] = mdata["modes"]
                row["support_ns"] = int(4.5 * NS)
            m23_rows.append(row)
        track_batch = m23.TrackBatch(
            rows=tuple(m23_rows),
            provenance=m23.Provenance(ev_cfg.run_id, ev_cfg.split, ev_cfg.source_version, ev_cfg.atol, ev_cfg.rtol),
            frame_id=actors.frame_id,
            version=1,
            acceleration_bound=2.0,
        )
        propagated = m23.propagate(track_batch, t0_ns, m23.identity_motion)
        return {"actors": actors, "forecasts": forecasts, "propagated": propagated, "equiv": equiv}

    # M03/M04 or M05 worker
    taxonomy = m04.Taxonomy(
        relations={
            "acik": m04.Relation("lane_clear", kind="observation", polarity="affirmed"),
            "bos": m04.Relation("crosswalk_clear", kind="observation", polarity="affirmed"),
            "yesil": m04.Relation("ego_signal_green", kind="observation", polarity="affirmed"),
        },
        run_id=cfg.run_id,
        split=cfg.split,
        source_version=cfg.source_version,
        tolerances={"atol": 1e-6},
    )
    region_map = {
        "on serit": m04.Resolution(candidates=(), region_id="ego_front_lane"),
        "yaya gecidi": m04.Resolution(candidates=(), region_id="crosswalk_zone"),
        "ego isigi": m04.Resolution(candidates=(), region_id="ego_signal_zone"),
    }

    def teacher_worker(_req):
        tw = SemanticTeacherWorker(
            clock_ns=lambda: t0_ns,
            responder=lambda _r: fixture.teacher_claim_json,
            simulated_latency_ns=0,
        )
        teacher = m03.Teacher(
            submit=tw.submit,
            poll=tw.poll,
            clock_ns=lambda: t0_ns,
            generation=lambda: generation,
            select_images=lambda _s: (fixture.front_image_rgb,),
            tokenize=lambda text: tuple(range(1, len(text.split()) + 1)),
            prompts={"v1": m03.DEFAULT_PROMPT},
            processor_rev="proc-v1",
            execution_path="local_fixture",
            settings={"temperature": 0.0},
            timeout_ns=500_000_000,
            run_id=cfg.run_id,
            split=cfg.split,
            source_version=cfg.source_version,
            tolerances={"atol": 1e-6},
            route=lambda _s: fixture.route,
        )
        with m03.using_teacher(teacher):
            draft = m03.describe(envelope, "v1", "qwen-drive-v1")
        claim_set = m04.parse_claims(draft, taxonomy, region_map)
        return {"draft": draft, "claims": claim_set}

    def compact_worker(_req):
        meta = m05.Metadata(cfg.run_id, cfg.split, cfg.source_version, (("atol", 1e-6),))
        head = m05.CompactHead(
            classes=("lane_clear", "crosswalk_clear", "ego_signal_green"),
            dimensions=(3, 2, 2),
            metadata=meta,
            width=8,
            seed=cfg.seed,
        )
        vh = m05.VisualHistory(
            samples=(m05.Sample(t0_ns - 100_000_000, (0.5, 0.2, 0.1)), m05.Sample(t0_ns, (0.6, 0.2, 0.1))),
            model=head,
        )
        ego_s = m05.Sample(t0_ns, (fixture.ego_speed, fixture.route_curvature))
        route_s = m05.Sample(t0_ns, (fixture.route[-1][0], fixture.route[-1][1]))
        hclaims = m05.infer_horizons(vh, ego_s, route_s)
        return {"claims": hclaims}

    # M07 flow planner worker
    flow_pool = m07.PlannerPool(lambda w, sv: QwenDriveWorker(weights=w, source_version=sv))
    flow_settings = m07.Settings(
        run_id=cfg.run_id,
        split=cfg.split,
        axes=("forward", "left"),
        heading_convention="ccw_rad",
        weights="planner-rl",
    )

    def flow_worker(_req):
        fscene = m07.FlowScene(
            scene=envelope,
            route=fixture.route,
            planners=flow_pool,
            settings=flow_settings,
            sampling={"nominal_speed_mps": fixture.ego_speed, "route_curvature": fixture.route_curvature},
        )
        native = m07.generate_flow(fscene, k=cfg.k_flow, seed=cfg.seed)
        return m09.TimedNative(native=native, source_time=t0_s, available_at=t0_s)

    # M08 diffusion planner worker (enforces K=1 recorded/live parity first!)
    diff_backend = ReCogDriveBackend(nominal_speed_mps=fixture.ego_speed)
    diff_cfg = m08.RunConfig(run_id=cfg.run_id, split=cfg.split, source_version=cfg.source_version)
    diff_adapter = m08.DiffusionAdapter(
        backend=diff_backend,
        config=diff_cfg,
        reader=lambda _ref: fixture.front_image_rgb,
    )

    def diffusion_worker(_req):
        rec_scene = diff_adapter.recorded(
            fixture.frame_id, "disk_ref", (fixture.ego_speed, 0.0), fixture.route_command
        )
        mem_scene = diff_adapter.memory(
            fixture.frame_id, fixture.front_image_rgb, (fixture.ego_speed, 0.0), fixture.route_command
        )
        verified_scene, parity = diff_adapter.verify(rec_scene, mem_scene, noise=(0.1, -0.1))
        assert parity.passed, f"M08 K=1 parity failed at {parity.first_divergence}"
        latents = tuple(((cfg.seed + i) * 0.35 - 0.5, ((cfg.seed + i) % 3 - 1) * 0.45) for i in range(cfg.k_diffusion))
        native = m08.generate_diffusion(verified_scene, k=cfg.k_diffusion, noise=latents)
        return {"native": m09.TimedNative(native=native, source_time=t0_s, available_at=t0_s), "parity": parity}

    # Build M16 Profile & execute (load profile contract from configs/profile/{P0..P3}.json if present)
    repo_root = Path(__file__).resolve().parents[3]
    profile_cfg_path = repo_root / "configs" / "profile" / f"{cfg.profile}.json"
    profile_spec: dict[str, Any] = {}
    if profile_cfg_path.is_file():
        profile_spec = json.loads(profile_cfg_path.read_text(encoding="utf-8"))
    svc_by_name = {
        s["name"]: s for s in profile_spec.get("services", []) if isinstance(s, dict) and "name" in s
    }

    use_compact = cfg.profile in ("P2", "P3")
    sem_service_name = "compact" if use_compact else "teacher"
    def _svc_depth(nm: str) -> int:
        return max(1, int(svc_by_name.get(nm, {}).get("depth", profile_spec.get("queue_depth", 1))))
    def _svc_age(nm: str) -> float:
        return max(0.5, float(svc_by_name.get(nm, {}).get("max_age", 1.0)))
    def _svc_period(nm: str) -> float:
        return max(0.0, float(svc_by_name.get(nm, {}).get("period", 0.0)))
    def _svc_deadline(nm: str) -> float:
        return max(0.05, float(svc_by_name.get(nm, {}).get("deadline", 1.0)))
    def _svc_cond(nm: str, default: bool = False) -> bool:
        return bool(svc_by_name.get(nm, {}).get("conditional", default))

    services = (
        m16.Service("bev", depth=_svc_depth("bev"), max_age=_svc_age("bev"), period=_svc_period("bev"), deadline=_svc_deadline("bev"), conditional=_svc_cond("bev", False)),
        m16.Service(sem_service_name, depth=_svc_depth(sem_service_name), max_age=_svc_age(sem_service_name), period=_svc_period(sem_service_name), deadline=_svc_deadline(sem_service_name), conditional=_svc_cond(sem_service_name, False)),
        m16.Service("flow", depth=_svc_depth("flow"), max_age=_svc_age("flow"), period=_svc_period("flow"), deadline=_svc_deadline("flow"), conditional=_svc_cond("flow", cfg.profile == "P3")),
        m16.Service("diffusion", depth=_svc_depth("diffusion"), max_age=_svc_age("diffusion"), period=_svc_period("diffusion"), deadline=_svc_deadline("diffusion"), conditional=_svc_cond("diffusion", cfg.profile == "P3")),
    )
    policy_name = str(profile_spec.get("policy", "periodic"))
    timeout_s = float(profile_spec.get("timeout_s", 5.0))
    m16_profile = m16.Profile(name=cfg.profile, services=services, policy=policy_name, timeout=timeout_s)
    backend = _ThreadBackend(max_workers=4)
    try:
        scheduler = m16.Scheduler(
            backend=backend,
            workers={
                "bev": bev_worker,
                "teacher": teacher_worker,
                "compact": compact_worker,
                "flow": flow_worker,
                "diffusion": diffusion_worker,
            },
            run_id=cfg.run_id,
            split=cfg.split,
            source_version=cfg.source_version,
            tolerances={"age_s": 0.5},
        )
        sched_obs = m16.Observation(sim_time=t0_s, payload=fixture.frame_id, plan_required=True)
        active = scheduler.schedule(sched_obs, m16_profile)
        if cfg.profile != "P0":
            # For single-cycle cold start of async profiles (P1-P3), wait for initial bootstrap jobs then collect.
            for st in scheduler.states.values():
                for job in tuple(st.jobs):
                    job.future.result(timeout=max(5.0, timeout_s))
            active = scheduler.schedule(
                m16.Observation(sim_time=t0_s + 1e-6, payload=fixture.frame_id, plan_required=False),
                m16_profile,
            )
    finally:
        backend.shutdown()

    bev_res = active.results["bev"].value
    sem_res = active.results[sem_service_name].value
    flow_timed = active.results["flow"].value
    diff_res = active.results["diffusion"].value
    diff_timed = diff_res["native"]

    actors: m02.ActorEvidence = bev_res["actors"]
    propagated: m23.EvidenceSnapshot = bev_res["propagated"]

    ev_node = dlog.append_event(
        {
            "id": f"ev:{cycle_num}",
            "kind": "evidence",
            "time_ns": t0_ns,
            "config_hash": config_hash,
            "evidence_id": f"m23:{cycle_num}",
            "track_count": len(propagated.tracks),
            "m02_equivalent": bev_res["equiv"].equivalent,
        },
        parents=(obs_ev,),
        payload_hash=_digest_obj({"tracks": len(propagated.tracks), "decision_ns": t0_ns}),
    )

    # M06 Grounding
    g_snapshot = _build_grounding_snapshot(fixture, actors, propagated, cfg)
    g_rules = m06.Rules(
        by_label={
            "lane_clear": m06.Rule("lane_clear", max_age_ns=500_000_000, absence_when=True),
            "crosswalk_clear": m06.Rule("crosswalk_clear", max_age_ns=500_000_000, absence_when=True),
            "ego_signal_green": m06.Rule("ego_signal_green", max_age_ns=500_000_000, absence_when=False),
        },
        compact_regions={
            "lane_clear": "ego_front_lane",
            "crosswalk_clear": "crosswalk_zone",
            "ego_signal_green": "ego_signal_zone",
        },
    )
    grounded = m06.ground(sem_res["claims"], g_snapshot, g_rules)
    claim_ev = dlog.append_event(
        {
            "id": f"claim:{cycle_num}",
            "kind": "claims",
            "time_ns": t0_ns,
            "config_hash": config_hash,
            "statuses": [g.status.value for g in grounded],
        },
        parents=(obs_ev, ev_node),
        payload_hash=_digest_obj([g.status.value for g in grounded]),
    )

    # M09 Canonical candidate pool
    ego_pose_world = (*fixture.ego_xy, fixture.ego_yaw)
    pool = m09.canonicalize((flow_timed, diff_timed), t_decision=t0_s, pose_at=lambda _t: ego_pose_world)

    # M10 Control-aware candidate scoring
    m10_constraints = m10.Constraints(
        route=fixture.route,
        scales=_build_m10_scales(),
        evidence_adapter=_m23_to_m10_scene,
        scale_split="train",
        scale_version="pilot_v1",
        max_curvature=0.35,
        max_lateral_acceleration=6.0,
        max_jerk=15.0,
    )
    features = m10.score(pool, propagated, m10_constraints)

    # M11 Selection (heuristic or learned GRU selector)
    m11_meta = m11.Metadata(cfg.run_id, cfg.split, cfg.source_version)
    m11_fb = m11.Feedback(tracking=0.0, intervention=0.0, episode_start=True, cycle_cost=0.0, metadata=m11_meta)
    selector = m11.Selector(draw=lambda: 0.0)
    if cfg.selector_mode == "heuristic" and features.ranking:
        chosen_idx = features.ranking[0]
        eval_res = selector.evaluate(features, grounded, m11_fb, h=None)
        selection = m11.Selection(
            index=chosen_idx,
            key=eval_res.keys[chosen_idx],
            context=eval_res.context,
            probabilities=eval_res.probabilities,
            logp=eval_res.log_probs[chosen_idx],
            reward_value=eval_res.reward_value,
            tail_cost_value=eval_res.tail_cost_value,
            behavior_version="heuristic-m10",
            h_initial=eval_res.h_initial,
            h_next=eval_res.h_next,
            actor_eligible=True,
            exclusion_reason=None,
            cycle_cost=0.0,
            metadata=m11_meta,
            decision_ns=t0_ns,
            mask=eval_res.mask,
            keys=eval_res.keys,
        )
    else:
        selection, _ = selector.select(features, grounded, m11_fb, h=None)

    cand_id = f"cand:{selection.index}:{cycle_num}" if selection.index is not None else f"cand:none:{cycle_num}"
    cand_ev = dlog.append_event(
        {
            "id": cand_id,
            "kind": "candidate",
            "time_ns": t0_ns,
            "config_hash": config_hash,
            "selected": selection.index is not None,
            "candidate_index": selection.index,
            "actual_k": pool.actual_k,
            "feasible_count": sum(features.feasible_mask),
        },
        parents=(obs_ev, ev_node, claim_ev),
        payload_hash=_digest_obj({"idx": selection.index, "actual_k": pool.actual_k}),
    )

    # M12 Bounded trajectory residual
    proposal_m12 = None
    corrected_path = None
    original_path = None
    if selection.index is not None:
        raw_poses = _candidate_to_m12_poses(pool.candidates[selection.index], fixture.ego_speed)
        m12_cand = m12.Candidate(selection=selection, path=raw_poses, embedding=(0.0, 0.0))
        if cfg.zero_residual:
            latent = m12.Latent(head=lambda _c, _e: ((0.0,) * 8, (-10.0,) * 8), draw=lambda: 0.0)
        else:
            latent = m12.Latent(head=lambda _c, _e: ((0.05, 0.02) * 4, (-2.0,) * 8), draw=lambda: 0.1)
        m12_bounds = m12.Bounds(speed=2.0, lateral=0.5, max_speed=35.0, max_acceleration=6.0, max_curvature=0.35)
        proposal_m12 = m12.refine(m12_cand, latent, m12_bounds)
        original_path = _m12_poses_to_m13_path(f"orig_{selection.index}", proposal_m12.raw_path, t0_ns, ego_pose_world)
        corrected_path = _m12_poses_to_m13_path(
            f"corr_{selection.index}",
            proposal_m12.refined_path,
            t0_ns,
            ego_pose_world,
            parent_id=original_path.path_id,
        )

    # Build M13 alternative pool from remaining ranked feasible candidates
    alt_paths = []
    for rank_idx in features.ranking:
        if rank_idx == selection.index:
            continue
        p_alt = _candidate_to_m12_poses(pool.candidates[rank_idx], fixture.ego_speed)
        alt_paths.append(_m12_poses_to_m13_path(f"alt_{rank_idx}", p_alt, t0_ns, ego_pose_world))

    # M13 Physical reference supervisor
    def road_margin(_x: float, y: float) -> float:
        return fixture.road_half_width - abs(y)

    m13_snapshot = m13.Snapshot(
        decision_ns=t0_ns,
        ego_pose=ego_pose_world,
        ego_speed=fixture.ego_speed,
        evidence=propagated,
        road_margin=road_margin,
        limits=m13.Limits(max_curvature=0.35, max_acceleration=8.0, max_lateral_acceleration=6.0, start_speed=4.0),
        evidence_adapter=_m23_to_m10_scene,
        new_id=lambda: f"ref:{cfg.run_id}:{cycle_num}",
    )
    accepted_ref = m13.check_reference(
        m13.Proposal(corrected=corrected_path, original=original_path),
        tuple(alt_paths),
        m13_snapshot,
    )
    ref_ev = dlog.append_event(
        {
            "id": accepted_ref.reference_id or f"ref:none:{cycle_num}",
            "kind": "reference",
            "time_ns": t0_ns,
            "config_hash": config_hash,
            "accepted": accepted_ref.accepted,
            "source": accepted_ref.source,
            "reason": accepted_ref.failure,
        },
        parents=(cand_ev, ev_node),
        payload_hash=_digest_obj({"accepted": accepted_ref.accepted, "source": accepted_ref.source}),
    )

    # M14 Dynamic NMPC solve
    solver_fn = _select_solver_backend(cfg.solver_backend)
    solve_clock_calls = [0]
    opened_ns = t0_ns
    deadline_ns = t0_ns + cfg.control_deadline_ms * 1_000_000
    expires_ns = t0_ns + cfg.control_expiry_ms * 1_000_000
    injected_ns = cfg.injected_solver_delay_ms * 1_000_000

    def solver_clock() -> int:
        solve_clock_calls[0] += 1
        if solve_clock_calls[0] == 1:
            return opened_ns
        return opened_ns + 5_000_000 + injected_ns

    nmpc_ctrl = m14.Controller(backend=solver_fn, clock=solver_clock)
    ego_state = m14.State(x=0.0, y=0.0, yaw=0.0, vx=fixture.ego_speed)
    nmpc_limits = m14.Limits(
        decision_ns=t0_ns,
        deadline_ns=deadline_ns,
        run_id=cfg.run_id,
        split=cfg.split,
        source_version=cfg.source_version,
        episode=cfg.episode_id,
        max_curvature=0.35,
        max_lateral_acceleration=6.0,
        tracking_radius=1.0,
        max_slack=3.0,
    )
    ctrl_result = nmpc_ctrl.solve(accepted_ref, ego_state, nmpc_limits, warm_start=None)

    solve_ev = dlog.append_event(
        {
            "id": f"solve:{cycle_num}",
            "kind": "solve",
            "time_ns": ctrl_result.finished_ns,
            "config_hash": config_hash,
            "status": ctrl_result.status,
            "reason": ctrl_result.reason,
            "eligible": ctrl_result.eligible,
            "backend": cfg.solver_backend,
        },
        parents=(ref_ev,),
        payload_hash=_digest_obj({"status": ctrl_result.status, "reason": ctrl_result.reason}),
    )

    # M15 Calibration for physical -> normalized command mapping
    calibration = m15.Calibration(max_steering=0.55, max_acceleration=4.0, max_braking=7.0, steering_sign=-1)
    primary_m22 = None
    motion_cmd = None
    if ctrl_result.eligible and ctrl_result.command is not None:
        u0 = ctrl_result.command
        motion_cmd = m15.MotionCommand(
            steering=ego_state.steering,
            acceleration=ego_state.acceleration,
            steering_rate=u0.steering_rate,
            jerk=u0.jerk,
            interval_ns=nmpc_ctrl.settings.step_ns,
        )
        mapped_norm = m15.map_command(motion_cmd, calibration).as_tuple()
        primary_m22 = m22.ControlResult(
            generation=(generation + 1 if cfg.inject_wrong_generation else generation),
            reference=accepted_ref.reference_id,
            command=mapped_norm,
            finish_ns=ctrl_result.finished_ns,
            validated=True,
            status="success",
        )

    # M22 Independent Command Guardian
    guardian = m22.Guardian(cfg.run_id, cfg.episode_id)
    cycle_obj = m22.Cycle(
        guardian=guardian,
        number=cycle_num,
        generation=generation,
        opened_ns=opened_ns,
        deadline_ns=deadline_ns,
        expires_ns=expires_ns,
        reference=accepted_ref.reference_id or "none",
    )
    decision_now_ns = max(opened_ns + 5_000_000, ctrl_result.finished_ns)
    auth = m22.authorize(
        cycle_obj,
        primary_m22,
        now=decision_now_ns,
        evidence=m22.Evidence(valid=accepted_ref.accepted),
    )

    auth_ev = dlog.append_event(
        {
            "id": f"auth:{cycle_num}",
            "kind": "authorization",
            "time_ns": auth.issued_ns,
            "config_hash": config_hash,
            "authorized": auth.token is not None,
            "source": auth.source,
            "reason": auth.reason,
            "candidate_id": cand_id,
            "ref_id": accepted_ref.reference_id or "none",
            "solve_id": solve_ev.key,
            "obs_id": obs_ev.key,
        },
        parents=(solve_ev, ev_node),
        payload_hash=_digest_obj({"token": auth.token, "source": auth.source, "reason": auth.reason}),
    )

    # M15 Single-owner Vehicle Writer
    dispatched: list[m15.VehicleControl] = []
    writer = m15.Writer(
        guardian=guardian,
        calibration=calibration,
        clock_ns=lambda: auth.issued_ns,
        current_cycle=lambda: cycle_obj,
        split=cfg.split,
        source_version=cfg.source_version,
        apply_control=dispatched.append,
        mode="direct",
    )
    applied = writer.write_once(auth, motion_cmd if motion_cmd is not None else (0.0, 0.0, 0.0), cycle_obj)

    write_ev = None
    if applied.accepted:
        write_ev = dlog.append_event(
            {
                "id": f"write:{cycle_num}",
                "kind": "write",
                "time_ns": applied.time_ns,
                "config_hash": config_hash,
                "accepted": True,
                "sent": list(applied.sent),
            },
            parents=(auth_ev,),
            payload_hash=_digest_obj({"sent": applied.sent, "token": applied.token}),
        )

    integrity = dlog.integrity_report()
    assert integrity["ok"], f"M17 integrity failed: {integrity['errors']}"

    summary = {
        "run_id": cfg.run_id,
        "fixture": fixture.name,
        "profile": cfg.profile,
        "selector_mode": cfg.selector_mode,
        "solver_backend": cfg.solver_backend,
        "m00_accepted": source.audit[-1]["accepted"],
        "m01_round_trip_error": envelope.validation["round_trip_error"],
        "m02_equivalent": bev_res["equiv"].equivalent,
        "m06_statuses": [g.status.value for g in grounded],
        "m08_parity_passed": diff_res["parity"].passed,
        "m09_k": pool.k,
        "m09_actual_k": pool.actual_k,
        "m10_feasible": sum(features.feasible_mask),
        "m11_selected_index": selection.index,
        "m12_feasible": proposal_m12.feasible if proposal_m12 else False,
        "m13_accepted": accepted_ref.accepted,
        "m13_source": accepted_ref.source,
        "m14_status": ctrl_result.status,
        "m14_reason": ctrl_result.reason,
        "m14_cost": ctrl_result.cost,
        "m22_source": auth.source,
        "m22_reason": auth.reason,
        "m22_authorized": auth.token is not None,
        "m15_accepted": applied.accepted,
        "m15_reason": applied.reason,
        "m15_sent": applied.sent,
        "m15_dispatch_count": len(dispatched),
        "m17_integrity_ok": integrity["ok"],
        "m17_ok": integrity["ok"],
        "m17_event_count": integrity["event_count"],
        "m17_write_cameras": integrity["write_cameras"],
        "m16_wait_wall_s": active.wait_wall,
    }

    if output_dir is not None:
        _export_artifacts(
            output_dir=output_dir,
            cfg=cfg,
            config_hash=config_hash,
            summary=summary,
            dlog=dlog,
            pool=pool,
            selection=selection,
            accepted_ref=accepted_ref,
        )

    return {
        "summary": summary,
        "trace": dlog,
        "pool": pool,
        "features": features,
        "grounded": grounded,
        "accepted_ref": accepted_ref,
        "control_result": ctrl_result,
        "authorization": auth,
        "applied": applied,
        "scheduler_report": scheduler.report(),
    }


def _load_reproducibility_commits() -> dict[str, str]:
    repo_root = Path(__file__).resolve().parents[3]
    pins_path = repo_root.parent / "TAUDRIVE_Entegrasyon" / "05_Sablonlar" / "source_pins.json"
    commits: dict[str, str] = {}
    if pins_path.is_file():
        try:
            raw = json.loads(pins_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for k, v in raw.items():
                    if isinstance(v, dict) and isinstance(v.get("commit"), str):
                        commits[k] = v["commit"]
        except Exception as exc:
            _LOG.warning("Failed to parse source_pins.json at %s: %s", pins_path, exc)
    return commits


def _export_artifacts(
    *,
    output_dir: Path,
    cfg: PipelineConfig,
    config_hash: str,
    summary: dict[str, Any],
    dlog: m17.DecisionLog,
    pool: m09.CandidateSet,
    selection: m11.Selection,
    accepted_ref: m13.AcceptedReference,
) -> None:
    import sys as _sys
    output_dir.mkdir(parents=True, exist_ok=True)
    repo_root = Path(__file__).resolve().parents[3]
    profile_cfg_path = repo_root / "configs" / "profile" / f"{cfg.profile}.json"
    profile_meta = json.loads(profile_cfg_path.read_text(encoding="utf-8")) if profile_cfg_path.is_file() else {}
    manifest = RunManifest(
        run_id=cfg.run_id,
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        profile=cfg.profile,  # type: ignore[arg-type]
        split=cfg.split,
        seed=cfg.seed,
        source_version=cfg.source_version,
        solver_backend=cfg.solver_backend,
        policy_mode=cfg.selector_mode,
        config_hash=config_hash,
        git_commits=_load_reproducibility_commits(),
        environment={
            "zero_residual": cfg.zero_residual,
            "k_flow": cfg.k_flow,
            "k_diffusion": cfg.k_diffusion,
            "python_version": _sys.version.split()[0],
            "profile_spec": profile_meta,
        },
    )
    (output_dir / "manifest.json").write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
    (output_dir / "metrics.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    # Export M17 events to Parquet + CSV
    event_rows = []
    for ev in dlog.events:
        event_rows.append(
            {
                "run_id": cfg.run_id,
                "event_id": ev.key,
                "kind": ev.kind,
                "time_ns": ev.timestamp,
                "parents": ",".join(ev.parents),
                "payload_hash": ev.payload_hash,
                "digest": ev.digest,
                "reason": ev.reason or "",
            }
        )
    table = pa.Table.from_pylist(event_rows)
    pq.write_table(table, output_dir / "events.parquet")

    with (output_dir / "events.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(event_rows[0].keys()))
        w.writeheader()
        w.writerows(event_rows)

    # Export G16 BEV candidate plot CSV compatible with TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/plot.py
    g16_rows = []
    for idx, cand in enumerate(pool.candidates):
        series = f"{cand.producer}_{idx}" + ("_selected" if idx == selection.index else "")
        for step_idx, (t_s, pose, valid) in enumerate(zip(pool.times_s, cand.poses, cand.time_mask)):
            if not valid:
                continue
            g16_rows.append(
                {
                    "figure": "G16",
                    "protocol": cfg.profile,
                    "xlabel": "x (m)",
                    "ylabel": "y (m)",
                    "kind": "bev",
                    "series": series,
                    "order": step_idx,
                    "x": round(pose[0], 4),
                    "y": round(pose[1], 4),
                }
            )
    if g16_rows:
        with (output_dir / "G16.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(
                fh,
                fieldnames=["figure", "protocol", "xlabel", "ylabel", "kind", "series", "order", "x", "y"],
            )
            w.writeheader()
            w.writerows(g16_rows)
