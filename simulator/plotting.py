import os
from typing import List, Dict
import matplotlib.pyplot as plt


def ensure_outputs_dir(path: str):
    os.makedirs(path, exist_ok=True)


def plot_latency_curve(results: List[Dict[str, float]], x_key: str, outpath: str, title: str):
    xs = [r[x_key] for r in results]
    p50 = [r["p50_ms"] for r in results]
    p95 = [r["p95_ms"] for r in results]
    p99 = [r["p99_ms"] for r in results]

    plt.figure()
    plt.plot(xs, p50, label="p50")
    plt.plot(xs, p95, label="p95")
    plt.plot(xs, p99, label="p99")
    plt.xlabel(x_key)
    plt.ylabel("latency (ms)")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig(outpath, dpi=160)
    plt.close()
