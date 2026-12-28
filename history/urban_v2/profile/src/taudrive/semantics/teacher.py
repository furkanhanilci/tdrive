# src/taudrive/semantics/teacher.py
"""M03 synthetic semantic teacher with injected, nonblocking inference."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import count
import json
import logging
from math import isfinite
from typing import Callable, Optional


DEFAULT_PROMPT = (
    'Describe observable actors, their relations, time and uncertainty. '
    'Use unknown for unseen areas. Return a JSON object with actor, '
    'relation, time and uncertainty fields. Do not issue driving commands.'
)


@dataclass(frozen=True)
class Request:
    key: str
    request_id: str
    frame_id: str
    t0: int
    generation: int
    prompt_rev: str
    prompt: str
    model_rev: str
    processor_rev: str
    settings: str
    images: tuple
    history: tuple
    route: tuple
    tokens: tuple
    execution_path: str
    deadline_ns: int
    image_digest: str
    shared_representation: object = None


@dataclass(frozen=True)
class Reply:
    request_id: str
    key: str
    generation: int
    completed_ns: int
    raw: str
    inference_id: Optional[str] = None


@dataclass(frozen=True)
class SharedRepresentation:
    image_digest: str
    tokens: tuple
    execution_path: str
    value: object


@dataclass(frozen=True)
class ClaimDraft:
    frame_id: str
    t0: int
    generation: int
    key: str
    request_id: str
    status: str
    available: bool
    raw: Optional[str] = None
    actor: Optional[str] = None
    relation: Optional[str] = None
    time: Optional[str] = None
    uncertainty: Optional[str] = None
    inference_id: Optional[str] = None
    cached: bool = False


@dataclass
class Teacher:
    """submit and poll must return promptly. poll returns Reply or None.

    Use one instance per ordered decision stream. The generation callback
    identifies the current decision independently of camera frame identity.
    The image selector is responsible for enforcing camera permissions.
    """
    submit: Callable
    poll: Callable
    clock_ns: Callable
    generation: Callable
    select_images: Callable
    tokenize: Callable
    prompts: dict
    processor_rev: str
    execution_path: str
    settings: dict
    timeout_ns: int
    run_id: str
    split: str
    source_version: str
    tolerances: dict
    route: Callable = lambda scene: ()
    shared: Optional[Callable] = None
    audit: list = field(default_factory=list)
    _active: Optional[Request] = field(default=None, init=False)
    _result: Optional[ClaimDraft] = field(default=None, init=False)
    _serial: object = field(default_factory=lambda: count(1), init=False)
    _started_ns: int = field(default=0, init=False)

    def __post_init__(self):
        for value in (self.processor_rev, self.execution_path, self.run_id,
                      self.split, self.source_version):
            if type(value) is not str or not value.strip():
                raise ValueError('missing revision or provenance')
        if type(self.timeout_ns) is not int or self.timeout_ns <= 0:
            raise ValueError('invalid timeout')
        for callback in (self.submit, self.poll, self.clock_ns, self.generation,
                         self.select_images, self.tokenize, self.route):
            if not callable(callback):
                raise ValueError('invalid dependency')
        if self.shared is not None and not callable(self.shared):
            raise ValueError('invalid sharing dependency')
        if not isinstance(self.tolerances, dict) or any(
                type(v) not in (int, float) or not isfinite(v) or v < 0
                for v in self.tolerances.values()):
            raise ValueError('invalid tolerances')
        _json(self.settings)


_current = ContextVar('taudrive_teacher', default=None)


@contextmanager
def using_teacher(teacher):
    if not isinstance(teacher, Teacher):
        raise TypeError('Teacher required')
    token = _current.set(teacher)
    try:
        yield teacher
    finally:
        _current.reset(token)


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False)


def _digest(value):
    return sha256(_json(value).encode('utf-8')).hexdigest()


def _freeze(value):
    if isinstance(value, (tuple, list)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, dict):
        if not all(type(k) is str for k in value):
            raise ValueError('string mapping keys required')
        return tuple((k, _freeze(value[k])) for k in sorted(value))
    if value is None or type(value) in (str, int, float, bool):
        return value
    raise ValueError('unsupported synthetic input')


def _record(teacher, request, draft, now):
    teacher.audit.append({
        'run_id': teacher.run_id, 'split': teacher.split,
        'source_version': teacher.source_version,
        'tolerances': dict(teacher.tolerances), 'observed_ns': now,
        'frame_id': request.frame_id, 't0': request.t0,
        'generation': request.generation, 'key': request.key,
        'request_id': request.request_id, 'prompt_rev': request.prompt_rev,
        'prompt': request.prompt, 'model_rev': request.model_rev,
        'processor_rev': request.processor_rev, 'settings': request.settings,
        'execution_path': request.execution_path,
        'image_digest': request.image_digest, 'deadline_ns': request.deadline_ns,
        'status': draft.status, 'available': draft.available,
        'raw': draft.raw, 'inference_id': draft.inference_id,
        'cached': draft.cached,
    })
    return draft


def _draft(request, status, raw=None, inference_id=None, **fields):
    return ClaimDraft(request.frame_id, request.t0, request.generation,
                      request.key, request.request_id, status, status == 'ok',
                      raw=raw, inference_id=inference_id, **fields)


def _parse(request, reply):
    names = ('actor', 'relation', 'time', 'uncertainty')
    try:
        data = json.loads(reply.raw)
        if type(data) is not dict or set(data) != set(names):
            raise ValueError('unexpected claim structure')
        if any(type(data[k]) is not str or not data[k].strip() for k in names):
            raise ValueError('invalid claim field')
    except (ValueError, TypeError, RecursionError):
        return _draft(request, 'parse_error', reply.raw, reply.inference_id)
    return _draft(request, 'ok', reply.raw, reply.inference_id, **data)


def describe(scene, prompt_rev, model_rev):
    """Return the current semantic draft without waiting for inference.

    A pending or unavailable draft leaves physical evidence processing free
    to continue. Repeated calls poll the same active decision. Only the
    active request can supply a cached result. A changed input retires it.
    """
    teacher = _current.get()
    if teacher is None:
        raise RuntimeError('inject a Teacher with using_teacher')
    if any(type(v) is not str or not v.strip()
           for v in (scene.frame_id, prompt_rev, model_rev)):
        raise ValueError('invalid observation or revision')
    generation = teacher.generation()
    now = teacher.clock_ns()
    if any(type(v) is not int or v < 0 for v in (scene.t0, generation, now)):
        raise ValueError('invalid decision or clock')
    prompt = teacher.prompts.get(prompt_rev)
    if type(prompt) is not str or not prompt.strip():
        teacher._active = teacher._result = None
        raise ValueError('unknown or empty prompt revision')
    images = _freeze(teacher.select_images(scene))
    history = _freeze(scene.history)
    if any(type(t) is not int or t > scene.t0 for t, _ in history):
        teacher._active = teacher._result = None
        raise ValueError('noncausal ego history')
    route = _freeze(teacher.route(scene))
    tokens = tuple(teacher.tokenize(prompt))
    if not all(type(token) is int and token >= 0 for token in tokens):
        raise ValueError('invalid token sequence')
    image_digest = _digest(images)
    settings = _json(teacher.settings)
    key = _digest((teacher.run_id, teacher.split, teacher.source_version,
                   scene.frame_id, scene.t0, generation, image_digest,
                   history, route, teacher.processor_rev, model_rev,
                   prompt_rev, prompt, tokens, teacher.execution_path, settings))
    request = teacher._active
    if request is None or request.key != key:
        teacher._active = teacher._result = None
        shared_value = None
        if teacher.shared is not None:
            try:
                candidate = teacher.shared(scene)
                if (isinstance(candidate, SharedRepresentation)
                        and candidate.image_digest == image_digest
                        and candidate.tokens == tokens
                        and candidate.execution_path == teacher.execution_path):
                    shared_value = candidate.value
            except Exception as exc:
                logging.getLogger(__name__).debug("Shared representation extraction failed: %s", exc)
                shared_value = None
        request = Request(key, f'{teacher.run_id}:{next(teacher._serial)}',
                          scene.frame_id, scene.t0, generation, prompt_rev,
                          prompt, model_rev, teacher.processor_rev, settings,
                          images, history, route, tokens, teacher.execution_path,
                          now + teacher.timeout_ns, image_digest, shared_value)
        teacher._active = request
        teacher._started_ns = now
        if not images:
            teacher._result = _draft(request, 'no_image')
        else:
            try:
                teacher.submit(request)
            except Exception:
                teacher._result = _draft(request, 'backend_error')
        if teacher._result is not None:
            return _record(teacher, request, teacher._result, teacher.clock_ns())
    elif teacher._result is not None:
        from dataclasses import replace
        return _record(teacher, request, replace(teacher._result, cached=True), now)

    try:
        reply = teacher.poll(request.request_id)
    except Exception:
        draft = _draft(request, 'backend_error')
        teacher._result = draft
        return _record(teacher, request, draft, teacher.clock_ns())
    now = teacher.clock_ns()
    if teacher.generation() != request.generation:
        teacher._active = teacher._result = None
        draft = _draft(request, 'stale',
                       reply.raw if isinstance(reply, Reply) else None)
        return _record(teacher, request, draft, now)
    if reply is None:
        status = 'timeout' if now >= request.deadline_ns else 'pending'
        draft = _draft(request, status)
    elif not isinstance(reply, Reply):
        draft = _draft(request, 'backend_error')
    elif (reply.request_id != request.request_id or reply.key != request.key
          or reply.generation != request.generation):
        draft = _draft(request, 'stale', reply.raw, reply.inference_id)
    elif (type(reply.completed_ns) is not int
          or not teacher._started_ns <= reply.completed_ns <= now):
        draft = _draft(request, 'invalid_time', reply.raw, reply.inference_id)
    elif reply.completed_ns > request.deadline_ns or now > request.deadline_ns:
        draft = _draft(request, 'late', reply.raw, reply.inference_id)
    else:
        draft = _parse(request, reply)
    if draft.status not in ('pending', 'stale', 'timeout'):
        teacher._result = draft
    return _record(teacher, request, draft, now)
