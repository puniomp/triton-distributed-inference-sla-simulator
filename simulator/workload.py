import math
import random
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Request:
    req_id: int
    arrival_time_us: float
    kind: str = "generic"  # "cv" | "llm_prefill" | "llm_decode" | etc.
    start_time_us: Optional[float] = None
    end_time_us: Optional[float] = None
    batch_size: int = 1
    node_id: Optional[int] = None


def poisson_arrivals(reqs_per_second: float, duration_s: float, seed: int = 0) -> List[Request]:
    """Poisson arrivals (exponential inter-arrival times)."""
    random.seed(seed)
    t = 0.0
    reqs: List[Request] = []
    rid = 0
    lam = reqs_per_second

    while t < duration_s:
        u = random.random()
        dt = -math.log(1.0 - u) / lam
        t += dt
        if t > duration_s:
            break
        reqs.append(Request(req_id=rid, arrival_time_us=t * 1e6))
        rid += 1

    return reqs


def bursty_arrivals(reqs_per_second: float, duration_s: float, burst_every_s: float = 1.0,
                    burst_multiplier: float = 3.0, seed: int = 0) -> List[Request]:
    """
    Simple burst model:
    - baseline Poisson
    - periodic bursts where instantaneous rate is multiplied
    """
    random.seed(seed)
    reqs: List[Request] = []
    rid = 0

    t = 0.0
    while t < duration_s:
        phase = (t % burst_every_s)
        rate = reqs_per_second * (burst_multiplier if phase < (burst_every_s * 0.2) else 1.0)
        u = random.random()
        dt = -math.log(1.0 - u) / rate
        t += dt
        if t > duration_s:
            break
        reqs.append(Request(req_id=rid, arrival_time_us=t * 1e6))
        rid += 1

    return reqs
