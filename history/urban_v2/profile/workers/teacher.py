"""M03/M04 Non-blocking Semantic Teacher Worker.

Supports:
1. Local deterministic fixture provider (fast, zero-network, reproducible tests)
2. OpenAI-compatible local VLM server (e.g., llama-server / vLLM serving Qwen-Drive or Qwen3.5/3.8)
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import json
from typing import Any, Callable, Optional

from taudrive.semantics.teacher import Reply, Request


@dataclass
class SemanticTeacherWorker:
    """Async submit/poll worker matching M03 Teacher contract."""

    clock_ns: Callable[[], int]
    responder: Callable[[Request], str]
    simulated_latency_ns: int = 0
    _pending: dict[str, tuple[Request, str, int]] = field(default_factory=dict, init=False)
    _serial: int = field(default=0, init=False)

    def submit(self, request: Request) -> None:
        raw = self.responder(request)
        ready_ns = self.clock_ns() + self.simulated_latency_ns
        self._pending[request.request_id] = (request, raw, ready_ns)

    def poll(self, request_id: str) -> Optional[Reply]:
        item = self._pending.get(request_id)
        if item is None:
            return None
        request, raw, ready_ns = item
        now = self.clock_ns()
        if now < ready_ns:
            return None
        self._serial += 1
        self._pending.pop(request_id, None)
        return Reply(
            request_id=request.request_id,
            key=request.key,
            generation=request.generation,
            completed_ns=ready_ns,
            raw=raw,
            inference_id=f"m03-inf-{self._serial}",
        )


def make_openai_vlm_responder(
    base_url: str = "http://127.0.0.1:8080/v1/chat/completions",
    model: str = "local-vlm",
    timeout_s: float = 5.0,
) -> Callable[[Request], str]:
    """Create a responder targeting an OpenAI-compatible local server (optional online mode)."""
    import requests

    def respond(request: Request) -> str:
        payload = {
            "model": model,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": request.prompt},
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "frame_id": request.frame_id,
                            "t0": request.t0,
                            "route": request.route,
                            "image_digest": request.image_digest,
                        }
                    ),
                },
            ],
        }
        resp = requests.post(base_url, json=payload, timeout=timeout_s)
        resp.raise_for_status()
        data = resp.json()
        return str(data["choices"][0]["message"]["content"])

    return respond
