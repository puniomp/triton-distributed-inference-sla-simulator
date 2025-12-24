from simulator.workload import poisson_arrivals
from simulator.node import Node, NodeConfig
from simulator.metrics import summarize_requests
from simulator.plotting import ensure_outputs_dir, plot_latency_curve

OUTPUTS = "outputs"


def main():
    ensure_outputs_dir(OUTPUTS)

    results = []
    for window in [0.0, 500.0, 2000.0, 5000.0]:
        cfg = NodeConfig(
            node_id=0,
            num_instances=2,
            max_batch_size=8,
            batch_window_us=window,
            base_overhead_us=50.0,
            per_item_us=120.0,
            parallelism=8,
        )
        node = Node(cfg)
        reqs = poisson_arrivals(reqs_per_second=220, duration_s=5.0, seed=4)
        for r in reqs:
            node.enqueue(r)
        node.process()
        summary = summarize_requests(node.queue)
        summary["batch_window_us"] = float(window)
        results.append(summary)

    for r in results:
        print(f"\nBatch window (us) = {int(r['batch_window_us'])}")
        for k in ["avg_latency_ms", "p50_ms", "p95_ms", "p99_ms", "avg_queue_ms"]:
            print(f"{k:14s}: {r[k]:.3f}")

    plot_latency_curve(
        results=results,
        x_key="batch_window_us",
        outpath=f"{OUTPUTS}/batch_window_latency.png",
        title="Batch window vs tail latency (single node)",
    )
    print(f"\nSaved: {OUTPUTS}/batch_window_latency.png")


if __name__ == "__main__":
    main()
