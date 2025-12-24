import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from .workload import Request


@dataclass
class Batch:
    requests: List[Request]
    dispatch_time_us: float
    start_time_us: Optional[float] = None
    end_time_us: Optional[float] = None


@dataclass
class NodeConfig:
    node_id: int
    num_instances: int = 2
    max_batch_size: int = 8
    batch_window_us: float = 2000.0

    # service model knobs (approximate GPU-ish behavior)
    base_overhead_us: float = 50.0
    per_item_us: float = 120.0
    parallelism: int = 8  # how many items effectively processed "in parallel" per step


@dataclass
class Node:
    cfg: NodeConfig
    queue: List[Request] = field(default_factory=list)
    instance_free_us: List[float] = field(default_factory=list)

    def __post_init__(self):
        self.instance_free_us = [0.0 for _ in range(self.cfg.num_instances)]

    def enqueue(self, r: Request):
        r.node_id = self.cfg.node_id
        self.queue.append(r)

    def estimated_queue_delay_us(self) -> float:
        """Rough queue pressure proxy used by load-aware routing."""
        if not self.queue:
            return 0.0
        latest_arrival = max(r.arrival_time_us for r in self.queue)
        next_free = min(self.instance_free_us)
        return max(0.0, next_free - latest_arrival)

    def _form_batches(self) -> List[Batch]:
        reqs = sorted(self.queue, key=lambda r: r.arrival_time_us)
        batches: List[Batch] = []
        cur: List[Request] = []
        first = None

        for r in reqs:
            if not cur:
                cur = [r]
                first = r.arrival_time_us
                continue

            if len(cur) < self.cfg.max_batch_size and (r.arrival_time_us - first) <= self.cfg.batch_window_us:
                cur.append(r)
            else:
                dispatch = max(first + self.cfg.batch_window_us, cur[-1].arrival_time_us)
                batches.append(Batch(cur, dispatch))
                cur = [r]
                first = r.arrival_time_us

        if cur:
            dispatch = max(first + self.cfg.batch_window_us, cur[-1].arrival_time_us)
            batches.append(Batch(cur, dispatch))

        for b in batches:
            for r in b.requests:
                r.batch_size = len(b.requests)

        return batches

    def _service_time_us(self, batch_size: int, kind: str = "generic") -> float:
        """
        Simple service-time model:
        - base overhead + per_item * ceil(batch_size / parallelism)
        - 'kind' allows LLM-style behaviors if you want later (decode heavier, etc.)
        """
        chunks = math.ceil(batch_size / self.cfg.parallelism)
        base = self.cfg.base_overhead_us + self.cfg.per_item_us * chunks

        if kind == "llm_decode":
            # decode tends to be more sequential / memory-bound — bump cost a bit
            base *= 1.6
        elif kind == "llm_prefill":
            # prefill batches well — slightly more efficient
            base *= 0.9

        return float(base)

    def process(self):
        """Process all queued requests through batching + instance scheduling."""
        if not self.queue:
            return

        batches = self._form_batches()

        for b in batches:
            # choose earliest-free instance
            inst = min(range(self.cfg.num_instances), key=lambda i: self.instance_free_us[i])
            start = max(b.dispatch_time_us, self.instance_free_us[inst])
            b.start_time_us = start

            # assume batch kind is dominated by first request kind
            kind = b.requests[0].kind if b.requests else "generic"
            svc = self._service_time_us(len(b.requests), kind=kind)

            b.end_time_us = start + svc
            self.instance_free_us[inst] = b.end_time_us

            for r in b.requests:
                r.start_time_us = b.start_time_us
                r.end_time_us = b.end_time_us

        # keep queue (so metrics can read it), but typically you’d clear it in a real server
        # Here we leave it for analysis; experiments can manage lifecycle.
