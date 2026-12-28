"""M21 in-memory dataset iteration and transfer reporting."""
from collections import Counter
from dataclasses import dataclass
from typing import Callable


class SplitLeakage(ValueError):
    """Related records were assigned to different splits."""


class MissingNuRecAssets(ValueError):
    """An E15 transfer is missing required scene assets."""


@dataclass(frozen=True)
class Record:
    sample_id: str
    log_id: str  # Canonical upstream ID, shared by re-encoded copies.
    scene_origin: str  # Root scene ID, inherited by derived samples.
    route_family: str
    repeat_hash: str
    start_ns: int
    end_ns: int
    label_origin: str
    failure_kind: str | None = None


@dataclass(frozen=True)
class SplitRules:
    assign: Callable[[Record], str]
    rare_failure_kinds: frozenset[str] = frozenset()
    sample_budget: int = 0


@dataclass(frozen=True)
class Transfer:
    run_id: str
    source_domain: str
    target_domain: str
    mode: str
    checkpoint: str  # Injected checkpoint identity.
    required_nurec_assets: tuple[str, ...] = ()
    experiment: str = ''


@dataclass(frozen=True)
class Provenance:
    run_id: str
    source_version: str
    dataset_version: str
    camera_layout: tuple[str, ...]
    label_version: str
    selection_method: str
    tolerances: tuple[tuple[str, int | float], ...] = ()
    transfers: tuple[Transfer, ...] = ()
    asset_available: Callable[[str], bool] | None = None


@dataclass(frozen=True)
class DataVersion:
    provenance: Provenance
    split_summary: tuple[tuple[str, int], ...]
    sample_origins: tuple[tuple[str, str, str, str], ...]
    training_samples: tuple[Record, ...]
    baseline_sample_budget: int
    transfer_table: tuple[Transfer, ...]


_SPLITS = ('train', 'validation', 'test')
_LABEL_ORIGINS = frozenset(('source_model', 'expert', 'geometry'))


def _require_text(*values):
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError('nonempty identity and version metadata required')


def _check_transfers(provenance):
    run_ids = set()
    frozen_pairs = set()
    missing = set()
    for row in provenance.transfers:
        _require_text(row.run_id, row.source_domain, row.target_domain, row.checkpoint)
        if row.run_id in run_ids:
            raise ValueError('transfer runs must have distinct run IDs')
        run_ids.add(row.run_id)
        pair = (row.source_domain, row.target_domain)
        if row.mode == 'frozen':
            frozen_pairs.add(pair)
        elif row.mode == 'retrained':
            if pair not in frozen_pairs:
                raise ValueError('retraining requires an earlier frozen transfer for the same domains')
        else:
            raise ValueError('unknown transfer mode: ' + row.mode)
        if row.experiment == 'E15' and not row.required_nurec_assets:
            raise MissingNuRecAssets('E15 requires a NuRec scene asset inventory')
        for asset in row.required_nurec_assets:
            _require_text(asset)
            if provenance.asset_available is None or not provenance.asset_available(asset):
                missing.add(asset)
    if missing:
        raise MissingNuRecAssets('Missing NuRec scene assets: ' + ', '.join(sorted(missing)))


def build_dataset(records, split_rules, provenance):
    """Audit every input row before returning a train-only rare-failure batch.

    Identities and failure classes come from the caller. Windows are half-open.
    The canonical log identity groups all its windows, even disjoint windows.
    The baseline budget is the actual deduplicated batch size.
    """
    _require_text(provenance.run_id, provenance.source_version,
                  provenance.dataset_version, provenance.label_version,
                  provenance.selection_method, *provenance.camera_layout)
    if not provenance.camera_layout:
        raise ValueError('camera layout is required')
    budget = split_rules.sample_budget
    if type(budget) is not int or budget < 0:
        raise ValueError('sample budget must be a nonnegative integer')

    assignments = []
    owners = {}
    summary = Counter()
    for record in records:
        _require_text(record.sample_id, record.log_id, record.scene_origin,
                      record.route_family, record.repeat_hash)
        if (type(record.start_ns) is not int or type(record.end_ns) is not int
                or not 0 <= record.start_ns < record.end_ns):
            raise ValueError('invalid log window for ' + record.sample_id)
        if record.label_origin not in _LABEL_ORIGINS:
            raise ValueError('invalid label origin for ' + record.sample_id)
        split = split_rules.assign(record)
        if split not in _SPLITS:
            raise ValueError('invalid split for ' + record.sample_id)
        for field in ('log_id', 'scene_origin', 'repeat_hash', 'route_family', 'sample_id'):
            identity = getattr(record, field)
            previous_split = owners.setdefault((field, identity), split)
            if previous_split != split:
                raise SplitLeakage(
                    f'{field} {identity!r} spans {previous_split} and {split}'
                )
        summary[split] += 1
        assignments.append((record, split))

    _check_transfers(provenance)
    training = []
    seen = set()
    for record, split in sorted(assignments, key=lambda item: item[0].sample_id):
        if len(training) == budget:
            break
        if split != 'train' or record.failure_kind not in split_rules.rare_failure_kinds:
            continue
        keys = {('sample', record.sample_id), ('hash', record.repeat_hash),
                ('window', record.log_id, record.start_ns, record.end_ns)}
        if seen.isdisjoint(keys):
            training.append(record)
        seen.update(keys)

    return DataVersion(
        provenance=provenance,
        split_summary=tuple((split, summary[split]) for split in _SPLITS),
        sample_origins=tuple(sorted(
            (record.sample_id, split, record.label_origin, record.scene_origin)
            for record, split in assignments
        )),
        training_samples=tuple(training),
        baseline_sample_budget=len(training),
        transfer_table=tuple(provenance.transfers),
    )
