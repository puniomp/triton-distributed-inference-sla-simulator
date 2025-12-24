from typing import List, Dict
import numpy as np
from .workload import Request


def percentiles_ms(values_ms: List[float], ps=(50, 95, 99)) -> Dict[str, float]:
    if not values_ms:
        return {f"p{p}_ms": 0.0 for p in ps}
    arr = np.array(values_ms, dtype=float)
    return {f"p{p}_ms": float(np.percentile(arr, p)) for p in ps}


def summarize_requests(reqs: List[Request]) -> Dict[str, float]:
    lat_ms = [((r.end_time_us - r.arrival_time_us) / 1000.0) for r in reqs if r.end_time_us is not None]
    q_ms = [((r.start_time_us - r.arrival_time_us) / 1000.0) for r in reqs if r.start_time_us is not None]
    svc_ms = [((r.end_time_us - r.start_time_us) / 1000.0) for r in reqs if r.end_time_us is not None and r.start_time_us is not None]

    out: Dict[str, float] = {
        "num_requests": float(len(reqs)),
        "avg_latency_ms": float(np.mean(lat_ms)) if lat_ms else 0.0,
        "avg_queue_ms": float(np.mean(q_ms)) if q_ms else 0.0,
        "avg_service_ms": float(np.mean(svc_ms)) if svc_ms else 0.0,
    }
    out.update(percentiles_ms(lat_ms, ps=(50, 95, 99)))
    return out
